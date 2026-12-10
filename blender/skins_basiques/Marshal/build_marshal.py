"""
SIX SHOTS — skin de base « Marshal » du Sheriff (2026-12-10).

Intention : le plus élégant des 5 skins de base : fin, sombre, précis.
  * signature 1 : CANON OCTOGONAL (8 pans nets ; vus en FPS, chaque pan accroche la lumière différemment)
  * signature 2 : crosse « TÊTE D'OISEAU » (dos bombé, bout arrondi en crochet vers l'avant) en palissandre très
    foncé avec 2 goupilles en laiton ; la carcasse de poignée en acier dessine un fin liseré autour du bois
  * acier gris anthracite légèrement prune (jamais noir en jeu), carcasse fine aux arêtes nettes : le pont est
    chanfreiné à 45° (il répond aux pans du canon), barillet à longues cannelures, pontet ovale, guidon demi-lune,
    chien à longue crête courbe striée, fine bague de laiton à la jonction canon / carcasse.
Contrat : docs/skins_basiques/CONTRAT_MODELE.md (axes, repères, noms, budget, textures, livrables).

En direct (MCP, Blender ouvert du user) :
    exec(compile(open(p, encoding="utf-8").read(), p, "exec"), {"__name__": "__main__"})
    -> scène « Skin_Marshal » : aperçu en mode Matériau (rien n'est sauvegardé, aucune autre scène touchée).
Headless (UV, bake, rendus, export) :
    "C:\\Program Files\\Blender Foundation\\Blender 5.3\\blender.exe" -b --factory-startup -P build_marshal.py
    -> Marshal_Couleur/Metal/Rugosite/Normale.png, rendus/*.png, Sheriff_Marshal.fbx, triangles.txt, fiche.json
    Variable d'environnement MARSHAL_ETAPES=test : construction + contrôles seulement (pas de bake ni de rendu).

Convention : mètres, X = flanc GAUCHE vu en jeu (le barillet sort de ce côté), -Y = avant (canon), Z = haut.
"""
import os
import io
import json
import math
import contextlib
import bpy
import bmesh
from mathutils import Vector, Matrix
from mathutils.bvhtree import BVHTree

P = r"C:\Users\User\Documents\SixShots\blender\skins_basiques\commun_basique.py"
B = {"__name__": "commun_basique"}
exec(compile(open(P, encoding="utf-8").read(), P, "exec"), B)

ID = "Marshal"
D = r"C:\Users\User\Documents\SixShots\blender\skins_basiques\Marshal"
EN_DIRECT = B["EN_DIRECT"]
ETAPES = os.environ.get("MARSHAL_ETAPES", "tout")
srgb = B["srgb"]
ANGLE_VIF = 40.0          # au-delà de cet angle entre deux faces, l'arête reste vive (pans du canon = 45°)

B["preparer"](ID)
SCENE = B["SCENE"]
VL = SCENE.view_layers[0]


def coll():
    return B["COLL"]


def ctx(**kw):
    """contexte des opérateurs : NOTRE scène (et la fenêtre du user en direct)."""
    base = dict(scene=SCENE, view_layer=VL)
    if EN_DIRECT:
        win = bpy.context.window or (bpy.context.window_manager.windows[0] if bpy.context.window_manager.windows else None)
        if win:
            base.update(window=win, screen=win.screen)
    base.update(kw)
    return bpy.context.temp_override(**base)


def graphe():
    """depsgraph évalué de notre scène (marche en direct comme en headless)."""
    VL.update()
    try:
        return VL.depsgraph
    except Exception:
        return bpy.context.evaluated_depsgraph_get()


# =================================================================== MATÉRIAUX (un seul Principled BSDF chacun)
class N:
    """petit constructeur de nœuds (entrées du BSDF uniquement : le bake lit Base Color / Metallic / Roughness / Normal)"""

    def __init__(self, nom, base, metal, rugo):
        self.m, self.n, self.l, self.b = B["nouveau_mat"](nom)
        self.b.inputs["Base Color"].default_value = srgb(base)
        self.b.inputs["Metallic"].default_value = metal
        self.b.inputs["Roughness"].default_value = rugo
        self.m.diffuse_color = srgb(base)

    def lien(self, s, d):
        if isinstance(s, (int, float, tuple)):
            d.default_value = s
        else:
            self.l.new(s, d)

    def obj(self, echelle=(1.0, 1.0, 1.0), rotation=(0.0, 0.0, 0.0)):
        tc = self.n.new("ShaderNodeTexCoord")
        mp = self.n.new("ShaderNodeMapping")
        mp.inputs["Scale"].default_value = echelle
        mp.inputs["Rotation"].default_value = rotation
        self.l.new(tc.outputs["Object"], mp.inputs["Vector"])
        return mp.outputs["Vector"]

    def bruit(self, vec, echelle, detail=4.0, rugo=0.55):
        nz = self.n.new("ShaderNodeTexNoise")
        nz.inputs["Scale"].default_value = echelle
        nz.inputs["Detail"].default_value = detail
        nz.inputs["Roughness"].default_value = rugo
        self.l.new(vec, nz.inputs["Vector"])
        return nz.outputs["Fac"]

    def vague(self, vec, echelle, distorsion, detail=2.0, direction="Y"):
        wv = self.n.new("ShaderNodeTexWave")
        wv.wave_type = "BANDS"
        try:
            wv.bands_direction = direction
        except Exception as e:
            print("ATTENTION : direction de vague refusée :", e)
        wv.inputs["Scale"].default_value = echelle
        wv.inputs["Distortion"].default_value = distorsion
        wv.inputs["Detail"].default_value = detail
        self.l.new(vec, wv.inputs["Vector"])
        return wv.outputs["Fac"]

    def math(self, op, a, b=None):
        x = self.n.new("ShaderNodeMath")
        x.operation = op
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

    def val(self, fac, a, b):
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
        """masque d'arête (0 à plat, ~1 sur les arêtes vives) : écart entre la normale arrondie et la vraie"""
        bv = self.n.new("ShaderNodeBevel")
        bv.inputs["Radius"].default_value = rayon
        bv.samples = 8
        geo = self.n.new("ShaderNodeNewGeometry")
        vm = self.n.new("ShaderNodeVectorMath")
        vm.operation = "DOT_PRODUCT"
        self.l.new(bv.outputs["Normal"], vm.inputs[0])
        self.l.new(geo.outputs["Normal"], vm.inputs[1])
        return self.plage(vm.outputs["Value"], 1.0, 0.0, 0.92, 1.0)

    def bosse(self, h, force, dist):
        bp = self.n.new("ShaderNodeBump")
        bp.inputs["Strength"].default_value = force
        bp.inputs["Distance"].default_value = dist
        self.l.new(h, bp.inputs["Height"])
        return bp.outputs["Normal"]

    def sortie(self, couleur=None, metal=None, rugo=None, normale=None):
        if couleur is not None:
            self.lien(couleur, self.b.inputs["Base Color"])
        if metal is not None:
            self.lien(metal, self.b.inputs["Metallic"])
        if rugo is not None:
            self.lien(rugo, self.b.inputs["Roughness"])
        if normale is not None:
            self.l.new(normale, self.b.inputs["Normal"])
        return self.m


def m_acier():
    """acier anthracite légèrement prune, brossé dans la longueur, arêtes usées plus claires.
    Roblox : base >= ~85/255, métal 0,78, rugosité >= 0,34 (sinon noir pur ou ciel blanc)."""
    g = N("MRS_Acier", (88, 82, 92), 0.78, 0.38)
    brosse = g.bruit(g.obj((900.0, 10.0, 900.0)), 1.3, 5.0, 0.6)
    nuage = g.bruit(g.obj(), 45.0, 3.0, 0.5)                     # bleuissage irrégulier (nuance prune)
    ar = g.arete(0.0007)
    c = g.mix(g.plage(brosse, 0.0, 1.0, 0.3, 0.7), srgb((83, 77, 88)), srgb((96, 90, 102)))
    c = g.mix(g.plage(nuage, 0.0, 0.55, 0.35, 0.68), c, srgb((97, 83, 102)))
    c = g.mix(g.math("MULTIPLY", ar, 0.8), c, srgb((160, 154, 168)))
    c = g.mix(g.plage(g.ao(0.004), 1.0, 0.0, 0.3, 1.0), c, srgb((60, 55, 64)))
    rugo = g.plage(brosse, 0.35, 0.43, 0.3, 0.7)
    return g.sortie(c, g.val(ar, 0.78, 0.92), g.val(g.math("MULTIPLY", ar, 0.9), rugo, 0.27),
                    g.bosse(g.bruit(g.obj((2600.0, 40.0, 2600.0)), 1.0, 3.0), 0.05, 0.0001))


def m_acier_poli():
    """acier poli plus clair (chien, détente, vis, goupilles d'axes, étoile, tige) : contraste avec la carcasse"""
    g = N("MRS_AcierPoli", (140, 136, 148), 0.86, 0.31)
    brosse = g.bruit(g.obj((700.0, 700.0, 12.0)), 1.2, 4.0)
    ar = g.arete(0.0005)
    c = g.mix(g.plage(brosse, 0.0, 1.0, 0.3, 0.7), srgb((132, 128, 140)), srgb((150, 146, 158)))
    c = g.mix(g.math("MULTIPLY", ar, 0.7), c, srgb((198, 194, 206)))
    c = g.mix(g.plage(g.ao(0.003), 1.0, 0.0, 0.3, 1.0), c, srgb((78, 74, 84)))
    return g.sortie(c, 0.86, g.val(ar, g.plage(brosse, 0.30, 0.36, 0.3, 0.7), 0.26))


def m_bois():
    """palissandre / ébène très foncé mais veiné et lisible (>= ~45/255) ; fil incliné comme la crosse"""
    g = N("MRS_Bois", (60, 38, 33), 0.0, 0.5)
    v = g.obj((1.0, 1.0, 1.0), (-0.12, 0.0, 0.0))                 # fil dans l'axe de la crosse
    fil = g.vague(v, 420.0, 1.6, 2.0, "Y")
    veine = g.vague(v, 70.0, 3.5, 2.5, "Y")
    pores = g.bruit(g.obj((2200.0, 2200.0, 140.0)), 1.0, 4.0)
    c = g.mix(g.plage(fil, 0.0, 1.0, 0.15, 0.85), srgb((56, 35, 31)), srgb((84, 52, 41)))
    sombre = g.plage(veine, 1.0, 0.0, 0.0, 0.22)                   # 1 dans une veine sombre
    c = g.mix(g.math("MULTIPLY", sombre, 0.8), c, srgb((47, 30, 28)))
    c = g.mix(g.math("MULTIPLY", g.plage(pores, 0.0, 1.0, 0.55, 0.80), 0.35), c, srgb((50, 32, 29)))
    c = g.mix(g.plage(g.ao(0.004), 1.0, 0.0, 0.35, 1.0), c, srgb((45, 29, 27)))
    c = g.mix(g.math("MULTIPLY", g.arete(0.0012), 0.35), c, srgb((98, 64, 50)))    # arêtes patinées
    h = g.math("ADD", g.math("MULTIPLY", fil, 0.5), g.math("MULTIPLY", sombre, -0.6))
    h = g.math("ADD", h, g.math("MULTIPLY", pores, 0.3))
    return g.sortie(c, 0.0, g.plage(pores, 0.44, 0.58, 0.3, 0.7), g.bosse(h, 0.14, 0.0002))


def m_laiton():
    g = N("MRS_Laiton", (198, 158, 86), 1.0, 0.34)
    brosse = g.bruit(g.obj((700.0, 700.0, 700.0)), 1.0, 4.0)
    ar = g.arete(0.0004)
    c = g.mix(g.plage(brosse, 0.0, 1.0, 0.3, 0.7), srgb((190, 150, 80)), srgb((208, 168, 94)))
    c = g.mix(g.math("MULTIPLY", ar, 0.6), c, srgb((232, 202, 132)))
    c = g.mix(g.plage(g.ao(0.002), 1.0, 0.0, 0.3, 1.0), c, srgb((122, 92, 48)))
    return g.sortie(c, 1.0, g.plage(brosse, 0.30, 0.40, 0.3, 0.7))


def m_simple(nom, base, metal, rugo, sombre):
    g = N(nom, base, metal, rugo)
    c = g.mix(g.plage(g.ao(0.002), 1.0, 0.0, 0.3, 1.0), srgb(base), srgb(sombre))
    return g.sortie(c)


MAT = {
    "Acier": m_acier(),
    "AcierPoli": m_acier_poli(),
    "Bois": m_bois(),
    "Laiton": m_laiton(),
    "Amorce": m_simple("MRS_Amorce", (178, 172, 164), 1.0, 0.34, (110, 106, 100)),
    "Ogive": m_simple("MRS_Ogive", (186, 112, 76), 1.0, 0.38, (110, 64, 44)),
}


# =================================================================== OUTILS GÉOMÉTRIE (repris de build_sheriff_rgx / gaia_v3)
PIECES, COUPEURS = [], []


def obj_bm(nom, bm):
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    me = bpy.data.meshes.new(nom)
    bm.to_mesh(me)
    bm.free()
    o = bpy.data.objects.new(nom, me)
    coll().objects.link(o)
    return o


def piece(nom, construire, groupe, mat, biseau=0.0, segs=1, angle=30, lisse=True, poids=False):
    """une pièce = un bmesh construit par construire(bm), rangée dans un groupe (= objet final du jeu)."""
    bm = bmesh.new()
    construire(bm)
    o = obj_bm(nom, bm)
    o.data.materials.append(MAT[mat])
    o["biseau"] = (biseau, segs, angle, 1 if poids else 0)
    o["lisse"] = 1 if lisse else 0
    o["coupes"] = []
    PIECES.append((o, groupe))
    return o


def couper(o, construire):
    """creuse o (booléen EXACT) ; le coupeur prend le matériau de la cible (sinon slot vide au bake)."""
    bm = bmesh.new()
    construire(bm)
    c = obj_bm(o.name + "_coupe", bm)
    c.data.materials.append(o.data.materials[0])
    c.display_type = "WIRE"
    c.hide_render = True
    if EN_DIRECT:
        try:
            c.hide_set(True, view_layer=VL)
        except Exception:
            pass
    COUPEURS.append(c)
    o["coupes"] = list(o["coupes"]) + [c.name]


def bm_prisme(bm, pts, a0, a1, axe="X"):
    """profil 2D extrudé ; axe X : pts = (y, z) ; axe Y : pts = (x, z). Renvoie (anneau a0, anneau a1)."""
    if a0 > a1:
        a0, a1 = a1, a0

    def P(u, v, w):
        if axe == "X":
            return Vector((w, u, v))
        if axe == "Y":
            return Vector((u, w, v))
        return Vector((u, v, w))
    vs0 = [bm.verts.new(P(u, v, a0)) for (u, v) in pts]
    vs1 = [bm.verts.new(P(u, v, a1)) for (u, v) in pts]
    bm.faces.new(vs0)
    bm.faces.new(list(reversed(vs1)))
    n = len(pts)
    for i in range(n):
        j = (i + 1) % n
        bm.faces.new((vs0[i], vs0[j], vs1[j], vs1[i]))
    return vs0, vs1


def bm_loft(bm, sections):
    rings = [[bm.verts.new(Vector(p)) for p in sec] for sec in sections]
    n = len(rings[0])
    for r0, r1 in zip(rings, rings[1:]):
        for i in range(n):
            j = (i + 1) % n
            bm.faces.new((r0[i], r0[j], r1[j], r1[i]))
    bm.faces.new(list(reversed(rings[0])))
    bm.faces.new(rings[-1])


def bm_boite(bm, mini, maxi, xform=None):
    c = [(mini[i] + maxi[i]) / 2.0 for i in range(3)]
    t = [abs(maxi[i] - mini[i]) for i in range(3)]
    r = bmesh.ops.create_cube(bm, size=1.0)
    for v in r["verts"]:
        co = Vector((c[0] + v.co.x * t[0], c[1] + v.co.y * t[1], c[2] + v.co.z * t[2]))
        v.co = (xform @ co) if xform else co
    return r["verts"]


def bm_cyl(bm, r1, y0, y1, centre, seg=16, axe="Y", r2=None, rot=0.0):
    """cylindre (ou cône si r2) de y0 à y1 ; axe Y : centre = (x, z) ; axe X : centre = (y, z). r1 en y0, r2 en y1."""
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
    bmesh.ops.create_cone(bm, cap_ends=True, cap_tris=False, segments=seg, radius1=r1, radius2=r2, depth=L, matrix=M)


def bm_capsule(bm, r, y0, y1, cx, cz, u=12, v=9):
    """gélule le long de Y (cannelure du barillet)"""
    tmp = bmesh.new()
    bmesh.ops.create_uvsphere(tmp, u_segments=u, v_segments=v, radius=r)
    h = max(0.0, abs(y1 - y0) / 2.0 - r)
    yc = (y0 + y1) / 2.0
    for vv in tmp.verts:
        x, y, z = vv.co
        z += h if z > 0 else -h
        vv.co = Vector((x + cx, z + yc, y + cz))
    me = bpy.data.meshes.new("tmp_capsule")
    tmp.to_mesh(me)
    tmp.free()
    bm.from_mesh(me)
    bpy.data.meshes.remove(me)


def octogone(a, y, zc, x0=0.0):
    """8 sommets (x, y, z) d'un octogone d'apothème a, pans à plat en haut / en bas / sur les côtés"""
    R = a / math.cos(math.radians(22.5))
    pts = []
    for k in range(8):
        phi = math.radians(22.5 + 45.0 * k)          # angle depuis +Z vers +X
        pts.append((x0 + R * math.sin(phi), y, zc + R * math.cos(phi)))
    return pts


def spline(pts, par=3, ferme=False):
    """Catmull-Rom : courbe douce qui passe par les points"""
    Pv = [Vector(p) for p in pts]
    n = len(Pv)
    out = []
    nseg = n if ferme else n - 1
    for i in range(nseg):
        p0 = Pv[(i - 1) % n] if ferme else Pv[max(i - 1, 0)]
        p1, p2 = Pv[i], Pv[(i + 1) % n]
        p3 = Pv[(i + 2) % n] if ferme else Pv[min(i + 2, n - 1)]
        for k in range(par):
            t = k / par
            t2, t3 = t * t, t * t * t
            out.append(tuple(0.5 * ((2 * p1) + (-p0 + p2) * t + (2 * p0 - 5 * p1 + 4 * p2 - p3) * t2
                                    + (-p0 + 3 * p1 - 3 * p2 + p3) * t3)))
    if not ferme:
        out.append(tuple(Pv[-1]))
    return out


def sans_doublons(pts, eps=1e-6):
    out = []
    for p in pts:
        if not out or (Vector(p) - Vector(out[-1])).length > eps:
            out.append(p)
    if len(out) > 2 and (Vector(out[0]) - Vector(out[-1])).length <= eps:
        out.pop()
    return out


def contour_lisse(pts, coins, par=3):
    """contour fermé lissé (Catmull-Rom) qui garde des coins vifs aux indices « coins »"""
    n = len(pts)
    coins = sorted(coins)
    out = []
    for i, c in enumerate(coins):
        c2 = coins[(i + 1) % len(coins)]
        fin = c2 if c2 > c else c2 + n
        seg = [pts[k % n] for k in range(c, fin + 1)]
        s = spline(seg, par) if len(seg) > 2 else seg
        out += s[:-1]
    return sans_doublons(out)


def ruban(chemin, w0, w1):
    """bande de largeur w0 -> w1 autour d'un chemin 2D (pontet)"""
    n = len(chemin)
    g, d = [], []
    for i, p in enumerate(chemin):
        a = Vector(chemin[max(i - 1, 0)])
        b = Vector(chemin[min(i + 1, n - 1)])
        t = (b - a).normalized()
        nn = Vector((-t.y, t.x))
        w = (w0 + (w1 - w0) * i / (n - 1)) / 2.0
        g.append(tuple(Vector(p) + nn * w))
        d.append(tuple(Vector(p) - nn * w))
    return g + list(reversed(d))


def aire(pts):
    n = len(pts)
    return 0.5 * sum(pts[i][0] * pts[(i + 1) % n][1] - pts[(i + 1) % n][0] * pts[i][1] for i in range(n))


def decaler(pts, d):
    """décale un contour fermé vers l'INTÉRIEUR de d (normales moyennes)"""
    n = len(pts)
    s = 1.0 if aire(pts) > 0 else -1.0
    out = []
    for i in range(n):
        t = (Vector(pts[(i + 1) % n]) - Vector(pts[i - 1])).normalized()
        nrm = Vector((-t.y, t.x)) * s
        out.append(tuple(Vector(pts[i]) + nrm * d))
    return out


def interp(ligne, y):
    """ligne = [(y, z)] croissante en y -> z(y), prolongée aux deux bouts"""
    if y <= ligne[0][0]:
        (y0, z0), (y1, z1) = ligne[0], ligne[1]
    elif y >= ligne[-1][0]:
        (y0, z0), (y1, z1) = ligne[-2], ligne[-1]
    else:
        for (y0, z0), (y1, z1) in zip(ligne, ligne[1:]):
            if y0 <= y <= y1:
                break
    return z0 + (z1 - z0) * (y - y0) / (y1 - y0)


def sous_ligne(contour, ligne, marge):
    """garde la partie d'un contour fermé SOUS la ligne (moins marge), referme le long de la ligne"""
    s = [p[1] - (interp(ligne, p[0]) - marge) for p in contour]
    n = len(contour)
    debut = next(i for i in range(n) if s[i - 1] >= 0 > s[i])

    def inter(i, j):
        t = s[i] / (s[i] - s[j])
        return tuple(Vector(contour[i]).lerp(Vector(contour[j]), t))
    chaine = [inter((debut - 1) % n, debut)]
    k = debut
    while s[k % n] < 0:
        chaine.append(contour[k % n])
        k += 1
    chaine.append(inter((k - 1) % n, k % n))
    y_sortie, y_entree = chaine[-1][0], chaine[0][0]
    entre = [(y, z - marge) for (y, z) in ligne if min(y_sortie, y_entree) < y < max(y_sortie, y_entree)]
    entre.sort(key=lambda p: -p[0] if y_sortie > y_entree else p[0])
    return sans_doublons(chaine + entre)


def poids_anneau(bm, anneau):
    """poids de biseau 1 sur les arêtes d'un anneau (biseau limité par poids : seulement ces arêtes s'arrondissent)"""
    lay = bm.edges.layers.float.get("bevel_weight_edge") or bm.edges.layers.float.new("bevel_weight_edge")
    n = len(anneau)
    for i in range(n):
        e = bm.edges.get((anneau[i], anneau[(i + 1) % n]))
        if e:
            e[lay] = 1.0


# =================================================================== COTES (mètres) — repères du contrat
ZB, ZC, YC = 0.060, 0.0465, -0.0185      # axe du canon, axe du barillet
OFF_CH, R_CYL = 0.0135, 0.0212           # cercle des chambres, rayon du barillet (Ø 42,4)
CY0, CY1 = -0.042, 0.005                 # avant / arrière du barillet (47 mm)
Y_BOUCHE = -0.235
DEMI = 0.0125                            # demi-épaisseur de la carcasse (fine : le barillet déborde de 8,7 mm)
TOP0, TOP1 = 0.0790, 0.0815              # dessus du pont (avant Y -0.0546, arrière Y 0.013)
VISEE_Z = 0.0942                         # ligne de visée (Marqueur_Visee, caméra ADS)
CRAN_Z = 0.0925                          # fond du cran de mire : 1,7 mm sous la ligne de visée
GUIDON_Z = 0.0948                        # sommet du guidon : 0,6 mm au-dessus (vu de face, pas par la tranche)
AXE_CHIEN = Vector((0.0, 0.021, 0.041))
AXE_DET = Vector((0.0, -0.0075, 0.0150))
AG = (0.008, 0.0185)                     # axe de la grue (x, z) : Centre + (0.008, ., -0.028)
Y_GRUE0, Y_GRUE1 = -0.0553, -0.0436
FEN = (-0.0435, 0.0068, 0.0232, 0.0700)  # fenêtre du barillet : y0, y1, z0, z1
Y_CANON0 = -0.0556
A0, A1 = 0.0102, 0.0097                  # apothème de l'octogone (arrière, bouche) : 20,4 -> 19,4 mm sur plats
Y_FENTE = 0.0128                         # début de la fente du chien (fin du pont)
BAGUE_LAITON = True


def z_pont(y):
    return TOP0 + (TOP1 - TOP0) * (y + 0.0546) / (0.0130 + 0.0546)


def a_canon(y):
    return A0 + (A1 - A0) * (Y_CANON0 - y) / (Y_CANON0 - Y_BOUCHE)


# =================================================================== 1) CARCASSE (acier anthracite prune)
CARCASSE = [
    (-0.0560, 0.0225), (-0.0560, 0.0768), (-0.0546, 0.0790), (0.0130, 0.0815),          # avant, pont
    (0.0158, 0.0803), (0.0182, 0.0770), (0.0205, 0.0700), (0.0240, 0.0635), (0.0290, 0.0585),
    (0.0350, 0.0553), (0.0420, 0.0532), (0.0475, 0.0510), (0.0506, 0.0472), (0.0516, 0.0425),
    (0.0514, 0.0385),                                                                      # joues basses : chien apparent
    (0.0522, 0.0305), (0.0545, 0.0225),                                                    # rejoint le dos de la poignée
    (0.0470, 0.0188), (0.0415, 0.0164), (0.0300, 0.0118), (0.0150, 0.0101),                # dessous (haut des plaquettes)
    (-0.0420, 0.0100), (-0.0492, 0.0110), (-0.0536, 0.0140), (-0.0556, 0.0180),
]
BAS_CARCASSE = [(0.0100, 0.0100), (0.0150, 0.0101), (0.0300, 0.0118), (0.0415, 0.0164), (0.0470, 0.0188),
                (0.0545, 0.0225), (0.0640, 0.0272)]

carcasse = piece("Carcasse", lambda bm: bm_prisme(bm, CARCASSE, -DEMI, DEMI), "Corps_Carcasse", "Acier",
                 biseau=0.0007, segs=1, angle=40)


def grue_poly():
    """section (x, z) de la grue : dessus en arc centré sur l'axe de la grue, tube de pivot en bas à gauche.
    Rien au bas-gauche hors du tube : en basculant de 80° (les points à gauche de l'axe descendent), la grue ne
    rentre jamais dans la carcasse. Le logement creusé dans la carcasse = ce contour décalé de 0,3 mm."""
    ax, az = AG
    rt, rtube = 0.0318, 0.0045
    xr, xl = -DEMI, DEMI
    pts = []
    for i in range(13):
        x = xr + (xl - xr) * i / 12.0
        pts.append((x, az + math.sqrt(max(0.0, rt * rt - (x - ax) ** 2))))
    pts.append((xl, az + 0.0041))
    for k in range(5):                                   # raccord TANGENT au tube (à 80°), par-dessus l'axe
        a = math.radians(80.0 + 20.0 * k)
        pts.append((ax + rtube * math.cos(a), az + rtube * math.sin(a)))
    pts.append((xr, 0.0255))
    return sans_doublons(pts)


def grue_logement():
    return sans_doublons(decaler(grue_poly(), -0.0003))


def _grue(bm):
    bm_prisme(bm, grue_poly(), Y_GRUE0, Y_GRUE1, axe="Y")
    bm_cyl(bm, 0.0045, Y_GRUE0, Y_GRUE1, AG, seg=16)          # tube de pivot (axe de la grue)


def _chanfreins_pont(bm):
    """chanfreins à 45° sur les arêtes du pont et du dos de la carcasse (répondent aux pans du canon)"""
    secs_yz = [(-0.0600, z_pont(-0.0600)), (Y_FENTE, z_pont(Y_FENTE)), (0.0158, 0.0803), (0.0182, 0.0770),
               (0.0205, 0.0700), (0.0240, 0.0635), (0.0290, 0.0585), (0.0350, 0.0553), (0.0420, 0.0532),
               (0.0475, 0.0510), (0.0506, 0.0472), (0.0560, 0.0440)]
    for sx in (1, -1):
        secs = []
        for (y, zt) in secs_yz:
            tri = [(sx * 0.0065, zt + 0.0010), (sx * 0.0150, zt + 0.0010), (sx * 0.0150, zt - 0.0075)]
            secs.append([(x, y, z) for (x, z) in tri])
        bm_loft(bm, secs)


couper(carcasse, lambda bm: bm_boite(bm, (-0.03, FEN[0], FEN[2]), (0.03, FEN[1], FEN[3])))          # fenêtre du barillet
couper(carcasse, lambda bm: bm_boite(bm, (-0.0036, Y_FENTE, 0.031), (0.0036, 0.062, 0.10)))         # fente du chien
couper(carcasse, lambda bm: bm_boite(bm, (-0.0034, -0.0140, 0.000), (0.0034, 0.0012, 0.0218)))      # fente de la détente
couper(carcasse, lambda bm: bm_prisme(bm, grue_logement(), -0.0575, -0.0430, axe="Y"))              # logement de la grue
couper(carcasse, lambda bm: bm_cyl(bm, 0.0048, -0.0575, -0.0430, AG, seg=16))                       # ... et de son tube
couper(carcasse, lambda bm: bm_boite(bm, (AG[0], -0.0575, AG[1]), (DEMI + 0.002, -0.0430, AG[1] + 0.0047)))  # dégagement (bascule)
couper(carcasse, _chanfreins_pont)

# cran de mire : bloc à rampe avant sur l'arrière du pont, cran carré (rien ne cache la cible en visée)
HAUSSE = [(-0.0240, z_pont(-0.0240) - 0.0006), (-0.0010, 0.0962), (0.0128, 0.0962), (0.0128, z_pont(0.0128) - 0.0006)]
hausse = piece("Hausse", lambda bm: bm_prisme(bm, HAUSSE, -0.0058, 0.0058), "Corps_Carcasse", "Acier",
               biseau=0.0004, segs=1, angle=40)
couper(hausse, lambda bm: bm_boite(bm, (-0.0024, -0.0300, CRAN_Z), (0.0024, 0.0160, 0.110)))

# carcasse de poignée « tête d'oiseau » (acier) : dos bombé, bout arrondi, bec vers l'avant
GRIP = [
    (0.0118, 0.0110), (0.0128, 0.0000), (0.0150, -0.0150), (0.0182, -0.0310), (0.0218, -0.0460),   # avant creusé
    (0.0250, -0.0600), (0.0268, -0.0720), (0.0262, -0.0810), (0.0238, -0.0880), (0.0205, -0.0945),
    (0.0185, -0.1000), (0.0192, -0.1040), (0.0230, -0.1070),                                        # BEC vers l'avant
    (0.0300, -0.1090), (0.0390, -0.1110), (0.0480, -0.1118), (0.0570, -0.1100), (0.0650, -0.1058),
    (0.0715, -0.0990), (0.0762, -0.0900), (0.0785, -0.0800), (0.0782, -0.0700), (0.0755, -0.0605),  # TÊTE ronde
    (0.0705, -0.0510), (0.0650, -0.0400), (0.0605, -0.0270), (0.0572, -0.0130), (0.0552, 0.0020),   # cou (dos creusé)
    (0.0545, 0.0130), (0.0545, 0.0225), (0.0522, 0.0305), (0.0514, 0.0385), (0.0480, 0.0420), (0.0300, 0.0250),
]
GRIP_L = contour_lisse(GRIP, (0, 31, 32, 33), par=2)
piece("Poignee", lambda bm: bm_prisme(bm, GRIP_L, -0.0100, 0.0100), "Corps_Carcasse", "Acier",
      biseau=0.0012, segs=1, angle=40)

# plaquettes en palissandre : contour de la poignée décalé de 2,4 mm vers l'intérieur, sous la carcasse
PANNEAU = sous_ligne(decaler(GRIP_L, 0.0024), BAS_CARCASSE, 0.0010)


def _plaquette(bm, sx):
    a, b = sorted((sx * 0.0096, sx * 0.0160))
    vs0, vs1 = bm_prisme(bm, PANNEAU, a, b)
    poids_anneau(bm, vs1 if sx > 0 else vs0)       # seul le bord extérieur s'arrondit


for sx in (1, -1):
    piece("Plaquette", lambda bm, sx=sx: _plaquette(bm, sx), "Corps_Crosse", "Bois",
          biseau=0.0026, segs=3, poids=True)
    # 2 goupilles en laiton qui traversent le bois
    for (gy, gz) in ((0.0380, -0.0080), (0.0505, -0.0830)):
        piece("Goupille", lambda bm, sx=sx, gy=gy, gz=gz: bm_cyl(bm, 0.0021, sx * 0.0150, sx * 0.0166, (gy, gz),
                                                                 seg=10, axe="X"),
              "Corps_Crosse", "Laiton", biseau=0.0, lisse=True)

# pontet ovale (bande arrondie le long d'une demi-ellipse)
GARDE = [(-0.0145 + 0.0281 * math.cos(t), -0.0015 + 0.0236 * math.sin(t))
         for t in [math.radians(147.0 + (392.0 - 147.0) * i / 20.0) for i in range(21)]]
piece("Pontet", lambda bm: bm_prisme(bm, ruban(GARDE, 0.0038, 0.0038), -0.0032, 0.0032), "Corps_Carcasse", "Acier",
      biseau=0.0011, segs=1, angle=40)


# vis de platine (flanc DROIT -X, celui que voit la caméra), axes du chien et de la détente (deux flancs)
def _visserie(bm):
    for (vy, vz) in ((-0.0330, 0.0166), (0.0405, 0.0425), (0.0335, 0.0192)):
        bm_cyl(bm, 0.0019, -DEMI - 0.00035, -DEMI + 0.0004, (vy, vz), seg=8, axe="X")
    for sx in (1, -1):
        bm_cyl(bm, 0.0021, sx * (DEMI - 0.0004), sx * (DEMI + 0.0004), (AXE_CHIEN.y, AXE_CHIEN.z), seg=10, axe="X")
        bm_cyl(bm, 0.0016, sx * (DEMI - 0.0004), sx * (DEMI + 0.00035), (AXE_DET.y, AXE_DET.z), seg=8, axe="X")


piece("Visserie", _visserie, "Corps_Carcasse", "AcierPoli", biseau=0.0, lisse=True)

# poussoir du barillet (flanc GAUCHE +X, derrière le barillet) strié
loquet = piece("Loquet", lambda bm: bm_prisme(bm, [(0.0105, 0.0458), (0.0238, 0.0458), (0.0254, 0.0490), (0.0238, 0.0522),
                                                   (0.0105, 0.0522)], DEMI - 0.0005, DEMI + 0.0017),
               "Corps_Carcasse", "AcierPoli", biseau=0.0003, segs=1, angle=40)
couper(loquet, lambda bm: [bm_boite(bm, (DEMI + 0.0011, 0.0140 + i * 0.0030, 0.0450), (DEMI + 0.0030, 0.0152 + i * 0.0030, 0.0530))
                           for i in range(3)])


# =================================================================== 2) CANON OCTOGONAL + GUIDON DEMI-LUNE
def _canon(bm):
    secs = [octogone(a_canon(y), y, ZB) for y in (Y_CANON0, Y_BOUCHE)]
    bm_loft(bm, secs)


canon = piece("Canon", _canon, "Corps_Canon", "Acier", biseau=0.0005, segs=1, angle=40)
couper(canon, lambda bm: bm_cyl(bm, 0.0046, Y_BOUCHE - 0.002, Y_BOUCHE + 0.036, (0.0, ZB), seg=16))       # âme
couper(canon, lambda bm: bm_cyl(bm, 0.0080, Y_BOUCHE - 0.002, Y_BOUCHE + 0.0015, (0.0, ZB), seg=16, r2=0.0046))  # couronne
Z_PLAT = ZB + a_canon(-0.214)
piece("Embase_Guidon", lambda bm: bm_prisme(bm, [(-0.2290, Z_PLAT - 0.0008), (-0.2290, 0.0790), (-0.2270, 0.0800),
                                                 (-0.2035, 0.0800), (-0.1860, Z_PLAT - 0.0008)], -0.0030, 0.0030),
      "Corps_Canon", "Acier", biseau=0.0004, segs=1, angle=40)
DEMI_LUNE = [(-0.2150 + 0.0105 * math.cos(math.radians(t)), 0.0794 + (GUIDON_Z - 0.0794) * math.sin(math.radians(t)))
             for t in range(0, 181, 12)]
piece("Guidon", lambda bm: bm_prisme(bm, DEMI_LUNE, -0.0016, 0.0016), "Corps_Canon", "Acier",
      biseau=0.0003, segs=1, angle=40)
if BAGUE_LAITON:
    piece("Bague", lambda bm: bm_loft(bm, [octogone(a_canon(y) + 0.00035, y, ZB) for y in (-0.0607, -0.0587)]),
          "Corps_Canon", "Laiton", biseau=0.0, lisse=True)


# =================================================================== 3) BARILLET : 6 chambres percées, 6 longues cannelures
def ang_ch(k):
    return math.radians(60.0 * k)


def pos_ch(k, r=OFF_CH):
    a = ang_ch(k)
    return (r * math.sin(a), ZC + r * math.cos(a))


barillet = piece("Barillet_Corps", lambda bm: bm_cyl(bm, R_CYL, CY0, CY1, (0.0, ZC), seg=48), "Barillet", "Acier",
                 biseau=0.0011, segs=1, angle=40)
couper(barillet, lambda bm: [bm_cyl(bm, 0.0049, CY0 - 0.002, CY1 + 0.002, pos_ch(k), seg=14) for k in range(6)])
couper(barillet, lambda bm: [bm_cyl(bm, 0.0058, CY1 - 0.0010, CY1 + 0.002, pos_ch(k), seg=14) for k in range(6)])
couper(barillet, lambda bm: bm_cyl(bm, 0.0097, CY1 - 0.0012, CY1 + 0.002, (0.0, ZC), seg=24))       # logement de l'étoile


def _cannelures(bm):
    for k in range(6):
        a = math.radians(30.0 + 60.0 * k)
        rc = R_CYL + 0.0010
        bm_capsule(bm, 0.0040, CY0 + 0.0075, CY1 - 0.0095, rc * math.sin(a), ZC + rc * math.cos(a), u=10, v=7)


def _crans_arret(bm):
    for k in range(6):
        M = Matrix.Translation((0.0, 0.0, ZC)) @ Matrix.Rotation(ang_ch(k), 4, "Y")
        bm_boite(bm, (-0.0013, CY1 - 0.0068, R_CYL - 0.0011), (0.0013, CY1 - 0.0022, R_CYL + 0.002), xform=M)


couper(barillet, _cannelures)
couper(barillet, _crans_arret)
etoile = piece("Barillet_Etoile", lambda bm: bm_cyl(bm, 0.0095, CY1 - 0.0012, CY1 - 0.0001, (0.0, ZC), seg=24),
               "Barillet", "AcierPoli", biseau=0.0, lisse=True)
couper(etoile, lambda bm: [bm_cyl(bm, 0.0059, CY1 - 0.003, CY1 + 0.002, pos_ch(k), seg=14) for k in range(6)])


def _barillet_poli(bm):
    bm_cyl(bm, 0.0034, CY1 - 0.0004, CY1 + 0.0009, (0.0, ZC), seg=12)                     # rochet
    bm_cyl(bm, 0.0020, -0.0856, CY0 + 0.001, (0.0, ZC), seg=12)                           # tige d'éjection (coaxiale)
    bm_cyl(bm, 0.0023, -0.0920, -0.0852, (0.0, ZC), seg=12)                               # tête de la tige
    bm_cyl(bm, 0.0012, -0.0934, -0.0919, (0.0, ZC), seg=12, r2=0.0023)                    # bout arrondi


piece("Barillet_Poli", _barillet_poli, "Barillet", "AcierPoli", biseau=0.0, lisse=True)
piece("Barillet_Bague", lambda bm: bm_cyl(bm, 0.0040, CY0 - 0.0008, CY0 + 0.0005, (0.0, ZC), seg=16), "Barillet", "Acier",
      biseau=0.0, lisse=True)


# 6 cartouches : culots laiton + amorces (arrière), pointes de balles en retrait (avant)
def _culots(bm):
    for k in range(6):
        bm_cyl(bm, 0.0056, CY1 - 0.0009, CY1 + 0.0007, pos_ch(k), seg=14)


def _amorces(bm):
    for k in range(6):
        bm_cyl(bm, 0.0017, CY1 + 0.0005, CY1 + 0.0009, pos_ch(k), seg=10)


def _ogives(bm):
    for k in range(6):
        bm_cyl(bm, 0.0014, CY0 + 0.0025, CY0 + 0.0060, pos_ch(k), seg=10, r2=0.0045)


piece("Culots", _culots, "Barillet_Cartouches", "Laiton", biseau=0.0, lisse=True)
piece("Amorces", _amorces, "Barillet_Cartouches", "Amorce", biseau=0.0, lisse=True)
piece("Ogives", _ogives, "Barillet_Cartouches", "Ogive", biseau=0.0, lisse=True)

# =================================================================== 4) GRUE (bascule à gauche avec le barillet)
piece("Grue_Bras", _grue, "Grue", "Acier", biseau=0.0004, segs=1, angle=40)

# =================================================================== 5) CHIEN (modelé ABATTU) à longue crête courbe striée
CHIEN = [
    (0.0132, 0.0400), (0.0132, 0.0742), (0.0148, 0.0776), (0.0185, 0.0790),                         # face, nez
    (0.0240, 0.0800), (0.0300, 0.0814), (0.0360, 0.0834), (0.0415, 0.0856), (0.0458, 0.0870),       # dos de la crête
    (0.0482, 0.0864), (0.0490, 0.0846), (0.0478, 0.0826),                                           # bout arrondi
    (0.0430, 0.0800), (0.0375, 0.0770), (0.0328, 0.0735), (0.0296, 0.0690),                         # dessous de crête
    (0.0282, 0.0610), (0.0281, 0.0520), (0.0282, 0.0440), (0.0272, 0.0372), (0.0242, 0.0338),
    (0.0200, 0.0334), (0.0165, 0.0348), (0.0142, 0.0372),
]
chien = piece("Chien_Corps", lambda bm: bm_prisme(bm, CHIEN, -0.0034, 0.0034), "Chien", "AcierPoli",
              biseau=0.0005, segs=1, angle=40)


def _stries_chien(bm):
    """6 stries transversales sur le dos de la crête (là où se pose le pouce)"""
    arc = [Vector(p) for p in CHIEN[4:10]]
    longs = [(b - a).length for a, b in zip(arc, arc[1:])]
    total = sum(longs)
    for i in range(6):
        s = total * (0.12 + 0.76 * i / 5.0)
        for (a, b), L in zip(zip(arc, arc[1:]), longs):
            if s <= L:
                p = a.lerp(b, s / L)
                t = (b - a).normalized()
                break
            s -= L
        alpha = math.atan2(t.y, t.x)
        M = Matrix.Translation((0.0, p.x, p.y)) @ Matrix.Rotation(alpha, 4, "X")
        bm_boite(bm, (-0.006, -0.00035, -0.0006), (0.006, 0.00035, 0.0006), xform=M)


couper(chien, _stries_chien)

# =================================================================== 6) DÉTENTE (lame courbe, axe en haut)
DETENTE = [
    (-0.0112, 0.0190), (-0.0040, 0.0190), (-0.0036, 0.0080), (-0.0048, 0.0010), (-0.0062, -0.0060),
    (-0.0074, -0.0118), (-0.0094, -0.0150), (-0.0116, -0.0162), (-0.0134, -0.0158), (-0.0138, -0.0148),
    (-0.0123, -0.0122), (-0.0110, -0.0076), (-0.0104, -0.0020), (-0.0106, 0.0040), (-0.0114, 0.0100),
]
piece("Detente_Lame", lambda bm: bm_prisme(bm, DETENTE, -0.0028, 0.0028), "Detente", "AcierPoli",
      biseau=0.0007, segs=1, angle=40)


# =================================================================== FIGER : biseau + creux -> arêtes vives -> normales -> triangles
def figer():
    for o, g in PIECES:
        b, s, a, poids = o["biseau"]
        if b > 0:
            m = o.modifiers.new("Biseau", "BEVEL")
            m.width = b
            m.segments = int(s)
            m.use_clamp_overlap = True
            if poids:
                m.limit_method = "WEIGHT"
            else:
                m.limit_method = "ANGLE"
                m.angle_limit = math.radians(a)
        for nc in o["coupes"]:
            mb = o.modifiers.new("Creux", "BOOLEAN")
            mb.operation = "DIFFERENCE"
            try:
                mb.solver = "EXACT"
            except TypeError:
                pass
            mb.object = bpy.data.objects[nc]
    deps = graphe()
    passe2 = []
    for o, g in PIECES:
        me = bpy.data.meshes.new_from_object(o.evaluated_get(deps), preserve_all_data_layers=True, depsgraph=deps)
        bm = bmesh.new()
        bm.from_mesh(me)
        lisse = bool(o["lisse"])
        for f in bm.faces:
            f.smooth = lisse
        for e in bm.edges:
            if (not e.is_manifold) or e.calc_face_angle(0.0) > math.radians(ANGLE_VIF):
                e.smooth = False
        bm.to_mesh(me)
        bm.free()
        n = bpy.data.objects.new(g, me)
        coll().objects.link(n)
        w = n.modifiers.new("Normales", "WEIGHTED_NORMAL")
        w.keep_sharp = True
        w.weight = 50
        t = n.modifiers.new("Tri", "TRIANGULATE")
        t.min_vertices = 4
        try:
            t.keep_custom_normals = True
        except Exception:
            pass
        passe2.append((n, g, me))
    for o, g in PIECES:
        me = o.data
        bpy.data.objects.remove(o, do_unlink=True)
        bpy.data.meshes.remove(me)
    for c in COUPEURS:
        me = c.data
        bpy.data.objects.remove(c, do_unlink=True)
        bpy.data.meshes.remove(me)
    deps = graphe()
    groupes = {}
    for n, g, me0 in passe2:
        me = bpy.data.meshes.new_from_object(n.evaluated_get(deps), preserve_all_data_layers=True, depsgraph=deps)
        f = bpy.data.objects.new(g, me)
        coll().objects.link(f)
        groupes.setdefault(g, []).append(f)
        bpy.data.objects.remove(n, do_unlink=True)
        bpy.data.meshes.remove(me0)
    finaux = {}
    for g, liste in groupes.items():
        if len(liste) > 1:
            with ctx(active_object=liste[0], object=liste[0], selected_objects=liste, selected_editable_objects=liste):
                bpy.ops.object.join()
        j = liste[0]
        j.name = g
        j.data.name = g
        finaux[g] = j
    return finaux


FINAUX = figer()

# repères du serveur (cubes de 3 mm cachés)
B["marqueur"]("Prise", (0.0, 0.028, -0.014))
B["marqueur"]("Haut", (0.0, 0.028, 0.106))
B["marqueur"]("Bout", (0.0, Y_BOUCHE, ZB))
B["marqueur"]("Centre", (0.0, YC, ZC))
B["marqueur"]("Visee", (0.0, 0.0090, VISEE_Z))
B["marqueur"]("AxeChien", tuple(AXE_CHIEN))
B["marqueur"]("AxeDetente", tuple(AXE_DET))
B["marqueur"]("AxeGrue", (AG[0], (Y_GRUE0 + Y_GRUE1) / 2.0, AG[1]))


# =================================================================== CONTRÔLES
def arbre(liste):
    verts, polys = [], []
    for o in liste:
        mw = o.matrix_world
        i0 = len(verts)
        verts += [mw @ v.co for v in o.data.vertices]
        polys += [tuple(i0 + i for i in p.vertices) for p in o.data.polygons]
    return BVHTree.FromPolygons(verts, polys, epsilon=0.0)


def collisions(objs):
    """croise les pièces animées (poses du jeu) avec les pièces fixes : nombre de paires de triangles qui se coupent"""
    fixes = [o for b, o in objs.items() if b.startswith("Corps_")]
    tf = arbre(fixes)
    barils, grue, chiens, detentes = B["pieces_animees"](objs)
    poses = [("chien armé 24°", dict(chien=0.42), chiens), ("chien abattu", {}, chiens),
             ("détente au repos", {}, detentes), ("détente tirée 26°", dict(detente=0.45), detentes)]
    for a in (0, 15, 30, 45, 60):
        poses.append(("barillet tourné %d°" % a, dict(chien=0.42, barillet=math.radians(a)), barils + grue))
    for a in range(10, 81, 10):
        poses.append(("ouverture %d°" % a, dict(ouverture=math.radians(a)), barils + grue))
    lignes = []
    for nom, kw, mobiles in poses:
        rem = B["poser"](objs, **kw)
        n = len(tf.overlap(arbre(mobiles)))
        rem()
        lignes.append("  %-22s %s" % (nom, "OK" if n == 0 else "%d paires de triangles se coupent" % n))
    return lignes


objs = B["objets"]()
tampon = io.StringIO()
with contextlib.redirect_stdout(tampon):
    print("Triangles par pièce (B[\"compter\"]) :")
    COMPTE = B["compter"](objs)
    print("")
    print("Vérification du contrat (B[\"verifier\"]) :")
    ERREURS = B["verifier"](objs)
RAPPORT = tampon.getvalue()
COLL_RAPPORT = collisions(objs)
RAPPORT += "\nCollisions des pièces animées (contrôle maison, arbres BVH, poses du jeu) :\n" + "\n".join(COLL_RAPPORT) + "\n"
print(RAPPORT)

if EN_DIRECT:
    B["montrer"]()
elif ETAPES != "test":
    os.makedirs(os.path.join(D, "rendus"), exist_ok=True)
    with open(os.path.join(D, "triangles.txt"), "w", encoding="utf-8") as f:
        f.write("SIX SHOTS — skin de base « Marshal » : compte de triangles et vérification\n\n" + RAPPORT)
    fiche = {
        "id": ID, "nom": "Marshal", "prix": 450, "niveau": 3, "famille": "Marshal", "profil": "Basique",
        "finisher": "Ragdoll", "modele": "SheriffMesh_Marshal",
        "corps": [88, 82, 92], "matCorps": "Metal", "crosse": [60, 38, 33], "matCrosse": "Wood",
        "detail": [198, 158, 86], "accent": [198, 158, 86],
        "textures": {"couleur": "Marshal_Couleur.png", "metal": "Marshal_Metal.png",
                     "rugosite": "Marshal_Rugosite.png", "normale": "Marshal_Normale.png"},
    }
    with open(os.path.join(D, "fiche.json"), "w", encoding="utf-8") as f:
        json.dump(fiche, f, ensure_ascii=False, indent=2)
    B["uv_atlas"](objs)
    B["cuire_atlas"](objs, D, ID)
    B["appliquer_cuit"](objs, D, ID)
    R = os.path.join(D, "rendus")
    B["rendu_jeu"](objs, os.path.join(R, "vue_jeu.png"))
    B["rendu_jeu"](objs, os.path.join(R, "vue_ads.png"), mode="ads")
    B["rendu_jeu"](objs, os.path.join(R, "vue_jeu_sombre.png"), ciel=(0.16, 0.18, 0.24), soleil=1.6)
    B["rendu_planche_mecanique"](objs, R)
    B["rendu_vitrine"](objs, R)
    B["exporter_fbx"](objs, os.path.join(D, "Sheriff_" + ID + ".fbx"))
    print("MARSHAL : terminé.")
