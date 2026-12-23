# -*- coding: utf-8 -*-
"""
Outils du Sheriff « CURSED TREASURE » (exécuté par build_pirate.py dans SON espace de noms : B, CS, SCENE, COLL, MAT, EN_DIRECT).
Géométrie, matériaux, atlas : repris du Reckoning et du Dawnlotus (copiés, pas importés).
Neuf ici : SCULPTURE PAR CHAMP DE DISTANCE (numpy + openvdb) : formes fondues, plis, creux, puis maillage léger + dense.
"""
# =================================================================== OUTILS GÉOMÉTRIE
def bm_prisme(bm, pts, a0, a1, axe="X"):
    if a0 > a1:
        a0, a1 = a1, a0
    propre = []
    for p in pts:
        if not propre or (Vector(p) - Vector(propre[-1])).length > 1e-7:
            propre.append(p)
    if (Vector(propre[0]) - Vector(propre[-1])).length < 1e-7:
        propre.pop()

    def P(u, v, w):
        if axe == "X":
            return Vector((w, u, v))
        if axe == "Y":
            return Vector((u, w, v))
        return Vector((u, v, w))
    v0 = [bm.verts.new(P(u, v, a0)) for (u, v) in propre]
    v1 = [bm.verts.new(P(u, v, a1)) for (u, v) in propre]
    bm.faces.new(v0)
    bm.faces.new(list(reversed(v1)))
    n = len(propre)
    for i in range(n):
        j = (i + 1) % n
        bm.faces.new((v0[i], v0[j], v1[j], v1[i]))


def bm_boite(bm, mini, maxi):
    c = [(mini[i] + maxi[i]) / 2.0 for i in range(3)]
    t = [abs(maxi[i] - mini[i]) for i in range(3)]
    r = bmesh.ops.create_cube(bm, size=1.0)
    for v in r["verts"]:
        v.co = Vector((c[0] + v.co.x * t[0], c[1] + v.co.y * t[1], c[2] + v.co.z * t[2]))


def bm_boite_orient(bm, centre, ax, ay, az, tx, ty, tz):
    r = bmesh.ops.create_cube(bm, size=1.0)
    M = Matrix(((ax[0] * tx, ay[0] * ty, az[0] * tz, centre[0]),
                (ax[1] * tx, ay[1] * ty, az[1] * tz, centre[1]),
                (ax[2] * tx, ay[2] * ty, az[2] * tz, centre[2]),
                (0.0, 0.0, 0.0, 1.0)))
    bmesh.ops.transform(bm, matrix=M, verts=r["verts"])


def bm_cyl(bm, r, a0, a1, c2, seg=16, axe="Y", r2=None, rot=0.0):
    if r2 is None:
        r2 = r
    L = abs(a1 - a0)
    mid = (a0 + a1) / 2.0
    if a1 < a0:
        r, r2 = r2, r
    if axe == "Y":
        M = Matrix.Translation((c2[0], mid, c2[1])) @ Matrix.Rotation(-math.pi / 2.0, 4, "X")
    elif axe == "X":
        M = Matrix.Translation((mid, c2[0], c2[1])) @ Matrix.Rotation(math.pi / 2.0, 4, "Y")
    else:
        M = Matrix.Translation((c2[0], c2[1], mid))
    M = M @ Matrix.Rotation(rot, 4, "Z")
    bmesh.ops.create_cone(bm, cap_ends=True, cap_tris=False, segments=seg, radius1=r, radius2=r2, depth=L, matrix=M)


def bm_revolution(bm, profil, seg, centre, axe="Y", mats=None):
    """Profil FERMÉ [(a, r)] tourné autour de l'axe (Y ou X) passant par centre (2 coords) ; mats = index de
    matériau par segment du profil."""
    cx, cz = centre
    anneaux = []
    for k in range(seg):
        t = 2.0 * math.pi * k / seg
        s, c = math.sin(t), math.cos(t)
        if axe == "Y":
            anneaux.append([bm.verts.new((cx + r * s, a, cz + r * c)) for a, r in profil])
        else:
            anneaux.append([bm.verts.new((a, cx + r * s, cz + r * c)) for a, r in profil])
    n = len(profil)
    for k in range(seg):
        A, Bb = anneaux[k], anneaux[(k + 1) % seg]
        for i in range(n):
            j = (i + 1) % n
            f = bm.faces.new((A[i], A[j], Bb[j], Bb[i]))
            if mats:
                f.material_index = mats[i]


def bm_rev_axe(bm, profil, seg, origine, axe, rot0=0.0):
    """Profil OUVERT [(a, r)] (a le long de axe depuis origine) tourné autour d'un axe quelconque."""
    axe = Vector(axe).normalized()
    u = axe.orthogonal().normalized()
    v = axe.cross(u)
    rings = []
    for a, r in profil:
        c = Vector(origine) + axe * a
        if r < 1e-8:
            rings.append([bm.verts.new(c)])
        else:
            rings.append([bm.verts.new(c + (u * math.cos(rot0 + 2 * math.pi * k / seg) +
                                             v * math.sin(rot0 + 2 * math.pi * k / seg)) * r) for k in range(seg)])
    for A, Bb in zip(rings, rings[1:]):
        if len(A) == 1 and len(Bb) == 1:
            continue
        for k in range(seg):
            j = (k + 1) % seg
            if len(A) == 1:
                bm.faces.new((A[0], Bb[k], Bb[j]))
            elif len(Bb) == 1:
                bm.faces.new((A[k], A[j], Bb[0]))
            else:
                bm.faces.new((A[k], A[j], Bb[j], Bb[k]))
    if len(rings[0]) > 1:
        bm.faces.new(list(reversed(rings[0])))
    if len(rings[-1]) > 1:
        bm.faces.new(rings[-1])
    return rings


def bm_loft(bm, sections, mats=None, fermer=True):
    """Sections fermées de même nombre de points ; mats = index de matériau par arête de section."""
    rings = [[bm.verts.new(p) for p in sec] for sec in sections]
    n = len(rings[0])
    for A_, B_ in zip(rings, rings[1:]):
        for k in range(n):
            f = bm.faces.new((A_[k], A_[(k + 1) % n], B_[(k + 1) % n], B_[k]))
            if mats:
                f.material_index = mats[k]
    if fermer:
        bm.faces.new(list(reversed(rings[0])))
        bm.faces.new(rings[-1])
    return rings


def bm_tube(bm, pts, rayons, seg=8, haut=(0.0, 0.0, 1.0), couche=None, valeurs=None, mat=0):
    """Tube balayé le long d'une polyligne 3D (repère transporté), rayon par point ; rayon 0 -> pointe."""
    P = [Vector(p) for p in pts]
    n = len(P)
    T = [(P[min(i + 1, n - 1)] - P[max(i - 1, 0)]).normalized() for i in range(n)]
    h = Vector(haut)
    N = h - T[0] * h.dot(T[0])
    if N.length < 1e-6:
        N = T[0].orthogonal()
    N.normalize()
    rings = []
    for i in range(n):
        if i > 0:
            N = T[i - 1].rotation_difference(T[i]) @ N
            N = (N - T[i] * N.dot(T[i])).normalized()
        Bv = T[i].cross(N)
        r = rayons[i]
        if r < 1e-7:
            ring = [bm.verts.new(P[i])]
        else:
            ring = [bm.verts.new(P[i] + (N * math.cos(2 * math.pi * k / seg) + Bv * math.sin(2 * math.pi * k / seg)) * r)
                    for k in range(seg)]
        if couche is not None and valeurs is not None:
            for v in ring:
                v[couche] = valeurs[i]
        rings.append(ring)
    faces = []
    for A_, B_ in zip(rings, rings[1:]):
        if len(A_) == 1 and len(B_) == 1:
            continue
        for k in range(seg):
            j = (k + 1) % seg
            if len(A_) == 1:
                faces.append(bm.faces.new((A_[0], B_[k], B_[j])))
            elif len(B_) == 1:
                faces.append(bm.faces.new((A_[k], A_[j], B_[0])))
            else:
                faces.append(bm.faces.new((A_[k], A_[j], B_[j], B_[k])))
    if len(rings[0]) > 1:
        faces.append(bm.faces.new(list(reversed(rings[0]))))
    if len(rings[-1]) > 1:
        faces.append(bm.faces.new(rings[-1]))
    for f in faces:
        f.material_index = mat
    return rings


def bm_ellipsoide(bm, c, ax, ay, az, su=10, sv=6, mat=0):
    res = bmesh.ops.create_uvsphere(bm, u_segments=su, v_segments=sv, radius=1.0)
    M = Matrix(((ax[0], ay[0], az[0], c[0]), (ax[1], ay[1], az[1], c[1]), (ax[2], ay[2], az[2], c[2]), (0, 0, 0, 1)))
    bmesh.ops.transform(bm, matrix=M, verts=res["verts"])
    for f in set(f for v in res["verts"] for f in v.link_faces):
        f.material_index = mat
    return res["verts"]


def spline(pts, par_segment=4, ferme=False):
    """Catmull-Rom : courbe douce passant par les points."""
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


def ruban(chemin, largeur):
    n = len(chemin)
    g, d = [], []
    for i, p in enumerate(chemin):
        a = Vector(chemin[max(i - 1, 0)])
        b = Vector(chemin[min(i + 1, n - 1)])
        t = (b - a).normalized()
        nn = Vector((-t.y, t.x)) * (largeur / 2.0)
        g.append(tuple(Vector(p) + nn))
        d.append(tuple(Vector(p) - nn))
    return g + list(reversed(d))


def reechantillonner(pts, n):
    P = [Vector(p) for p in pts]
    L = [0.0]
    for a, b in zip(P, P[1:]):
        L.append(L[-1] + (b - a).length)
    out, j = [], 0
    for k in range(n):
        s = L[-1] * k / (n - 1)
        while j < len(P) - 2 and L[j + 1] < s:
            j += 1
        t = (s - L[j]) / max(1e-12, L[j + 1] - L[j])
        out.append(P[j].lerp(P[j + 1], min(1.0, max(0.0, t))))
    return out


def le_long(poly, t):
    P = [Vector(p) for p in poly]
    L = [0.0]
    for a, b in zip(P, P[1:]):
        L.append(L[-1] + (b - a).length)
    s = L[-1] * t
    for i in range(len(P) - 1):
        if L[i + 1] >= s:
            u = (s - L[i]) / max(1e-12, L[i + 1] - L[i])
            return P[i].lerp(P[i + 1], u), (P[i + 1] - P[i]).normalized()
    return P[-1], (P[-1] - P[-2]).normalized()


def interp(liste, s):
    x = min(max(s, 0.0), 1.0) * (len(liste) - 1)
    i = min(int(x), len(liste) - 2)
    t = x - i
    return liste[i] * (1 - t) + liste[i + 1] * t


def enveloppe(pts):
    P = sorted(set((round(a, 7), round(b, 7)) for a, b in pts))

    def cross(o, a, b):
        return (a[0] - o[0]) * (b[1] - o[1]) - (a[1] - o[1]) * (b[0] - o[0])
    bas, haut = [], []
    for p in P:
        while len(bas) >= 2 and cross(bas[-2], bas[-1], p) <= 0:
            bas.pop()
        bas.append(p)
    for p in reversed(P):
        while len(haut) >= 2 and cross(haut[-2], haut[-1], p) <= 0:
            haut.pop()
        haut.append(p)
    return bas[:-1] + haut[:-1]


def couche(bm, nom):
    return bm.verts.layers.float.get(nom) or bm.verts.layers.float.new(nom)



def bm_tube_ell(bm, pts, seg=14, cote=(1.0, 0.0, 0.0), ex=2.0):
    """Tube fermé à section super-elliptique le long de pts = [(x, y, z, a, b)] : a = demi-largeur vers « cote »,
    b = demi-épaisseur dans l'autre sens."""
    P = [Vector(p[:3]) for p in pts]
    n = len(P)
    rings = []
    for i in range(n):
        T = (P[min(i + 1, n - 1)] - P[max(i - 1, 0)]).normalized()
        S = Vector(cote)
        S = (S - T * S.dot(T)).normalized()
        U = T.cross(S)
        a, b = pts[i][3], pts[i][4]
        ring = []
        for k in range(seg):
            t = 2.0 * math.pi * k / seg
            c, s = math.cos(t), math.sin(t)
            ring.append(bm.verts.new(P[i] + S * (a * math.copysign(abs(c) ** (2 / ex), c))
                                     + U * (b * math.copysign(abs(s) ** (2 / ex), s))))
        rings.append(ring)
    for A_, B_ in zip(rings, rings[1:]):
        for k in range(seg):
            j = (k + 1) % seg
            bm.faces.new((A_[k], A_[j], B_[j], B_[k]))
    bm.faces.new(list(reversed(rings[0])))
    bm.faces.new(rings[-1])
    return rings


def mm(pts):
    """liste de points en millimètres -> mètres."""
    return [tuple(c / 1000.0 for c in p) for p in pts]


def lisse_nd(pts, par_segment=4):
    """Catmull-Rom sur des points de dimension quelconque (position + demi-axes)."""
    n, out = len(pts), []
    for i in range(n - 1):
        p0, p1, p2, p3 = pts[max(i - 1, 0)], pts[i], pts[i + 1], pts[min(i + 2, n - 1)]
        for k in range(par_segment):
            t = k / par_segment
            out.append(tuple(0.5 * (2 * b + (c - a) * t + (2 * a - 5 * b + 4 * c - d) * t * t
                                    + (3 * b - a - 3 * c + d) * t ** 3) for a, b, c, d in zip(p0, p1, p2, p3)))
    out.append(tuple(pts[-1]))
    return out


# =================================================================== MATÉRIAUX (un seul Principled BSDF chacun)
class Graphe:
    def __init__(self, nom):
        self.m, self.n, self.l, self.b = B["nouveau_mat"](nom)
        self.b.inputs["Emission Strength"].default_value = 0.0

    def nd(self, typ):
        return self.n.new(typ)

    def brancher(self, src, dst):
        if isinstance(src, (int, float)):
            dst.default_value = src
        else:
            self.l.new(src, dst)

    def coords(self, ech=(1.0, 1.0, 1.0)):
        tc = self.nd("ShaderNodeTexCoord")
        mp = self.nd("ShaderNodeMapping")
        mp.inputs["Scale"].default_value = ech
        self.l.new(tc.outputs["Object"], mp.inputs["Vector"])
        return mp.outputs["Vector"]

    def xyz(self):
        tc = self.nd("ShaderNodeTexCoord")
        sp = self.nd("ShaderNodeSeparateXYZ")
        self.l.new(tc.outputs["Object"], sp.inputs[0])
        return sp.outputs["X"], sp.outputs["Y"], sp.outputs["Z"]

    def attr(self, nom):
        a = self.nd("ShaderNodeAttribute")
        try:
            a.attribute_type = "GEOMETRY"
        except Exception:
            pass
        a.attribute_name = nom
        return a.outputs["Fac"]

    def bruit(self, vec, echelle, detail=3.0, rugo=0.5):
        nz = self.nd("ShaderNodeTexNoise")
        nz.inputs["Scale"].default_value = echelle
        nz.inputs["Detail"].default_value = detail
        nz.inputs["Roughness"].default_value = rugo
        self.l.new(vec, nz.inputs["Vector"])
        return nz.outputs["Fac"]

    def voronoi(self, vec, echelle, mode="F1"):
        vo = self.nd("ShaderNodeTexVoronoi")
        try:
            vo.feature = mode
        except Exception:
            pass
        vo.inputs["Scale"].default_value = echelle
        self.l.new(vec, vo.inputs["Vector"])
        return vo

    def cellules(self, vec, echelle):
        """valeur aléatoire 0..1 par cellule de Voronoi."""
        vo = self.voronoi(vec, echelle, "F1")
        sp = self.nd("ShaderNodeSeparateColor")
        self.l.new(vo.outputs["Color"], sp.inputs[0])
        return sp.outputs[0]

    def plage(self, v, a, b, c, d):
        mr = self.nd("ShaderNodeMapRange")
        self.brancher(v, mr.inputs["Value"])
        mr.inputs["From Min"].default_value = a
        mr.inputs["From Max"].default_value = b
        self.brancher(c, mr.inputs["To Min"])
        self.brancher(d, mr.inputs["To Max"])
        return mr.outputs["Result"]

    def op(self, operation, a, b=None):
        x = self.nd("ShaderNodeMath")
        x.operation = operation
        self.brancher(a, x.inputs[0])
        if b is not None:
            self.brancher(b, x.inputs[1])
        return x.outputs[0]

    def couleur(self, canaux):
        cc = self.nd("ShaderNodeCombineColor")
        for i, v in enumerate(canaux):
            self.brancher(v, cc.inputs[i])
        return cc.outputs[0]

    def melange(self, f, ca, cb):
        return [self.plage(f, 0.0, 1.0, ca[i], cb[i]) for i in range(3)]

    def bosse(self, hauteur, force, distance):
        bp = self.nd("ShaderNodeBump")
        bp.inputs["Strength"].default_value = force
        bp.inputs["Distance"].default_value = distance
        self.brancher(hauteur, bp.inputs["Height"])
        self.l.new(bp.outputs["Normal"], self.b.inputs["Normal"])

    def sortie(self, couleur, metal, rugo):
        self.brancher(self.couleur(couleur) if isinstance(couleur, list) else couleur, self.b.inputs["Base Color"])
        self.brancher(metal, self.b.inputs["Metallic"])
        self.brancher(rugo, self.b.inputs["Roughness"])


def masque_arete(g, distance=0.0012, a=0.975, b=0.86):
    """Arêtes saillantes (AO « intérieure »). 1 = arête, 0 = plat."""
    ao = g.nd("ShaderNodeAmbientOcclusion")
    ao.inside = True
    ao.only_local = True
    ao.samples = 16
    ao.inputs["Distance"].default_value = distance
    return g.plage(ao.outputs["AO"], a, b, 0.0, 1.0)


def masque_creux(g, distance=0.0025, a=0.97, b=0.6):
    """Creux (AO extérieure locale) : 1 = fond de creux."""
    ao = g.nd("ShaderNodeAmbientOcclusion")
    ao.only_local = True
    ao.samples = 16
    ao.inputs["Distance"].default_value = distance
    return g.plage(ao.outputs["AO"], a, b, 0.0, 1.0)




def rampe(g, t, arrets):
    """dégradé [(position, couleur sRGB)], en linéaire."""
    r = g.nd("ShaderNodeValToRGB")
    e = r.color_ramp.elements
    e[0].position, e[1].position = arrets[0][0], arrets[-1][0]
    e[0].color, e[1].color = (*lin(arrets[0][1]), 1.0), (*lin(arrets[-1][1]), 1.0)
    for m, c in arrets[1:-1]:
        e.new(m).color = (*lin(c), 1.0)
    g.l.new(t, r.inputs["Fac"])
    sp = g.nd("ShaderNodeSeparateColor")
    g.l.new(r.outputs["Color"], sp.inputs[0])
    return [sp.outputs[i] for i in range(3)]


def triangle(g, v, k):
    """onde triangulaire 0..1..0 de v * k (1 = au milieu de chaque période)."""
    x = g.op("PINGPONG", g.op("MULTIPLY", v, k), 0.5)
    return g.op("MULTIPLY", x, 2.0)


def mat_simple(nom, c, metal, rugo, bruit=0.0):
    g = Graphe(nom)
    if bruit:
        n = g.bruit(g.coords((200.0, 200.0, 200.0)), 1.0, 3.0)
        g.sortie(g.melange(g.plage(n, 0.3, 0.7, 0.0, 1.0), lin(c), [x * (1.0 - 3.0 * bruit) for x in lin(c)]), metal,
                 g.plage(n, 0.3, 0.7, rugo - bruit / 2, rugo + bruit / 2))
    else:
        g.sortie(list(lin(c)), metal, rugo)
    return g.m


def mat_lueur(nom, c, force):
    g = Graphe(nom)
    g.sortie(list(lin(c)), 0.0, 0.4)
    g.b.inputs["Emission Color"].default_value = B["srgb"](c)
    g.b.inputs["Emission Strength"].default_value = force
    return g.m


# ------------------------------------------------------------------ pièces, coupes, figer
PIECES = []
COUPEURS = []
MAT = {}


def piece(nom, construire, groupe, mat, biseau=0.0, segs=2, angle=30, profil=0.5, lisse=True, pondere=False, vif=50,
          recalc=True):
    """mat = clé de matériau, ou liste de clés (les faces choisissent par material_index)."""
    bm = bmesh.new()
    construire(bm)
    if recalc:
        bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    for f in bm.faces:
        f.smooth = lisse
    if vif:
        lim = math.radians(vif)
        for e in bm.edges:
            if len(e.link_faces) == 2 and e.calc_face_angle(0.0) > lim:
                e.smooth = False
    o = B["obj_bm"](nom, bm)
    for cle in ([mat] if isinstance(mat, str) else mat):
        o.data.materials.append(MAT[cle])
    rec = dict(o=o, groupe=groupe, reglage=(biseau, segs, angle, profil, pondere), coupes=[])
    PIECES.append(rec)
    rafraichir(0.04)
    return rec


def _morceaux(bm):
    vus, out = set(), []
    for v in bm.verts:
        if v.index in vus:
            continue
        pile, comp = [v], []
        vus.add(v.index)
        while pile:
            a = pile.pop()
            comp.append(a)
            for e in a.link_edges:
                b = e.other_vert(a)
                if b.index not in vus:
                    vus.add(b.index)
                    pile.append(b)
        out.append(comp)
    return out


def couper(rec, construire, mat=None, apres=False):
    """Creuse la pièce (booléen EXACT, morceaux répartis en lots sans chevauchement) ; le coupeur reçoit le matériau
    de la cible (ou mat) : pas de slot vide au bake."""
    bm = bmesh.new()
    construire(bm)
    bm.verts.index_update()
    comps = _morceaux(bm)
    boites = []
    for comp in comps:
        lo = Vector((min(v.co.x for v in comp), min(v.co.y for v in comp), min(v.co.z for v in comp)))
        hi = Vector((max(v.co.x for v in comp), max(v.co.y for v in comp), max(v.co.z for v in comp)))
        boites.append((lo, hi))
    lots = []
    for i, (lo, hi) in enumerate(boites):
        for lot in lots:
            if all(any(hi[k] < boites[j][0][k] - 1e-6 or lo[k] > boites[j][1][k] + 1e-6 for k in range(3)) for j in lot):
                lot.append(i)
                break
        else:
            lots.append([i])
    for lot in lots:
        b2 = bmesh.new()
        garder = set()
        for i in lot:
            garder.update(v.index for v in comps[i])
        me_tmp = bpy.data.meshes.new("tmp")
        bm.to_mesh(me_tmp)
        b2.from_mesh(me_tmp)
        bpy.data.meshes.remove(me_tmp)
        b2.verts.ensure_lookup_table()
        bmesh.ops.delete(b2, geom=[v for v in b2.verts if v.index not in garder], context="VERTS")
        bmesh.ops.recalc_face_normals(b2, faces=b2.faces)
        c = B["obj_bm"](rec["o"].name + "_coupe", b2)
        c.data.materials.append(MAT[mat] if mat else rec["o"].data.materials[0])
        c.display_type = "WIRE"
        c.hide_render = True
        if EN_DIRECT:
            c.hide_set(True)
        COUPEURS.append(c)
        rec["coupes"].append((c, apres))
    bm.free()


def figer():
    for rec in PIECES:
        o = rec["o"]
        b, s, a, prof, pond = rec["reglage"]

        def booleen(c):
            m = o.modifiers.new("Coupe", "BOOLEAN")
            m.operation = "DIFFERENCE"
            m.solver = "EXACT"
            m.use_self = True
            m.material_mode = "TRANSFER"
            m.object = c
        for c, apres in rec["coupes"]:
            if not apres:
                booleen(c)
        if b > 0:
            m = o.modifiers.new("Biseau", "BEVEL")
            m.width = b
            m.segments = int(s)
            m.limit_method = "ANGLE"
            m.angle_limit = math.radians(a)
            m.use_clamp_overlap = True
            m.profile = prof
            m.harden_normals = True
        for c, apres in rec["coupes"]:
            if apres:
                booleen(c)
        if pond:
            w = o.modifiers.new("Normales", "WEIGHTED_NORMAL")
            w.keep_sharp = True
            w.weight = 50
        t = o.modifiers.new("Tri", "TRIANGULATE")
        t.min_vertices = 4
        t.keep_custom_normals = True
    vl = SCENE.view_layers[0]                     # NOTRE scène, jamais la scène active d'un autre
    vl.update()
    deps = vl.depsgraph
    groupes, detail = {}, {}
    for rec in PIECES:
        o = rec["o"]
        me = bpy.data.meshes.new_from_object(o.evaluated_get(deps), preserve_all_data_layers=True, depsgraph=deps)
        cle = (rec["groupe"], B["base"](o.name))
        detail[cle] = detail.get(cle, 0) + sum(len(p.vertices) - 2 for p in me.polygons)
        n = bpy.data.objects.new(rec["groupe"], me)
        COLL.objects.link(n)
        groupes.setdefault(rec["groupe"], []).append(n)
    for rec in PIECES:
        me = rec["o"].data
        bpy.data.objects.remove(rec["o"], do_unlink=True)
        if me.users == 0:
            bpy.data.meshes.remove(me)
    for c in COUPEURS:
        me = c.data
        bpy.data.objects.remove(c, do_unlink=True)
        if me.users == 0:
            bpy.data.meshes.remove(me)
    finaux = {}
    for g, objs in groupes.items():
        if len(objs) > 1:
            with ctx(active_object=objs[0], object=objs[0], selected_objects=objs, selected_editable_objects=objs):
                bpy.ops.object.join()
        j = objs[0]
        j.name = g
        j.data.name = g
        finaux[g] = j
    return finaux, detail



def miroir(f):
    """construit f(bm, s) pour les deux flancs (s = +1 : flanc gauche +X, s = -1 : flanc droit -X)."""
    return lambda bm: (f(bm, 1.0), f(bm, -1.0))

_CACHE = {}


def arbre1(o):
    """(arbre BVH, boîte) d'un objet à sa place ; gardé en mémoire tant que l'objet ne bouge pas."""
    mw = o.matrix_world
    cle = (o.name, len(o.data.polygons), tuple(round(x, 7) for l in mw for x in l))
    if cle not in _CACHE:
        if len(_CACHE) > 4000:
            _CACHE.clear()
        vs = [mw @ v.co for v in o.data.vertices]
        _CACHE[cle] = (BVHTree.FromPolygons(vs, [tuple(p.vertices) for p in o.data.polygons], epsilon=0.0),
                       [min(v[i] for v in vs) for i in range(3)], [max(v[i] for v in vs) for i in range(3)])
    return _CACHE[cle]


def arbre(liste, M=None):
    verts, polys = [], []
    for o in liste:
        mw = M if M is not None else o.matrix_world
        i0 = len(verts)
        verts += [mw @ v.co for v in o.data.vertices]
        polys += [tuple(i0 + i for i in p.vertices) for p in o.data.polygons]
    return BVHTree.FromPolygons(verts, polys, epsilon=0.0)


def autres(objs, sauf):
    return [o for b, o in objs.items() if o.type == "MESH" and not b.startswith("Marqueur") and o not in sauf]


def paires(objs, mobiles, fixes):
    """{ "mobile/fixe" : milieu (mm) des triangles en contact }"""
    out = {}
    for m in mobiles:
        tm, a0, a1 = arbre1(m)
        for f in fixes:
            tf, b0, b1 = arbre1(f)
            if any(a0[i] > b1[i] or b0[i] > a1[i] for i in range(3)):
                continue
            L = tm.overlap(tf)
            if L:
                c = Vector()
                for i, _ in L:
                    c += sum((m.matrix_world @ m.data.vertices[v].co for v in m.data.polygons[i].vertices), Vector()) / len(m.data.polygons[i].vertices)
                c = c / len(L) * 1000
                out["%s/%s" % (B["base"](m.name), B["base"](f.name))] = "%d vers %.0f %.0f %.0f" % (len(L), c.x, c.y, c.z)
    return out


def bras_jeu(objs):
    """Bras du jeu (Bras.fbx) posé EXACTEMENT comme dans B["rendu_jeu"]. Renvoie l'arbre BVH de la peau (coordonnées
    de l'arme), ou None en direct / sans fichier."""
    f = os.path.join(B["RACINE"], "Bras.fbx")
    if EN_DIRECT or not os.path.exists(f):
        return None
    prise = B["pos"](objs["Marqueur_Prise"])
    bout = B["pos"](objs["Marqueur_Bout"])
    haut = (B["pos"](objs["Marqueur_Haut"]) - prise).normalized()
    av = bout - prise
    av = av - haut * av.dot(haut)
    k = 2.3 / av.length
    rbx = Matrix(((-1.0 / k, 0.0, 0.0, prise.x), (0.0, 0.0, 1.0 / k, prise.y), (0.0, 1.0 / k, 0.0, prise.z),
                  (0.0, 0.0, 0.0, 1.0)))
    avant = set(bpy.data.objects)
    bpy.ops.import_scene.fbx(filepath=f)
    nouv = [o for o in bpy.data.objects if o not in avant]
    mm = {B["base"](o.name): o for o in nouv}
    arbre_bras = None
    try:
        peau = mm["Peau_Bras"]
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
        me = peau.data.copy()
        me.transform(rep.inverted() @ peau.matrix_world)
        me.transform(Matrix.Diagonal((ech * 0.6, ech * 0.6, ech, 1.0)))

        def regard(pos, cible, up=Vector((0, 1, 0))):
            lk = (cible - pos).normalized()
            dr = lk.cross(up).normalized()
            u = dr.cross(lk)
            return Matrix(((dr.x, u.x, -lk.x, pos.x), (dr.y, u.y, -lk.y, pos.y), (dr.z, u.z, -lk.z, pos.z), (0, 0, 0, 1)))
        h0 = Matrix.Translation((1.05, -1.25, -2.6)) @ B["_angles"](0.12, 0.24, 0.16)
        grip = h0 @ Vector((0.0, -0.12, 0.14))
        coude = Vector((0.9, -1.05, 1.5)).normalized()
        M = rbx @ (h0.inverted() @ regard(grip, grip - coude))
        arbre_bras = BVHTree.FromPolygons([M @ v.co for v in me.vertices], [tuple(p.vertices) for p in me.polygons],
                                          epsilon=0.0)
        bpy.data.meshes.remove(me)
    finally:
        for o in nouv:
            me = o.data if o.type == "MESH" else None
            bpy.data.objects.remove(o, do_unlink=True)
            if me is not None and me.users == 0:
                bpy.data.meshes.remove(me)
    return arbre_bras


def facteur_ilot(o, mats, cache=0.0):
    """densité de texture : plus pour ce que le joueur regarde (doublons, crâne), moins pour ce qui est caché."""
    if cache > 0.95:
        return 0.12                                              # jamais visible, quelle que soit la pose
    if mats and all(m == "PR_Ame" for m in mats):
        return 0.25
    if mats and mats <= {"PR_Laiton", "PR_Plomb"}:
        return 0.40
    if mats and mats & {"PR_OrRose", "PR_OrCrane"}:
        return 1.45
    if mats and "PR_BronzeBarillet" in mats:
        return 1.15
    if mats and mats & {"PR_OrCulot", "PR_OrCalotte"}:
        return 1.20
    return 1.0


def reduire_ilots(tex):
    total = 0
    for o in tex:
        me = o.data
        bm = bmesh.new()
        bm.from_mesh(me)
        uv = bm.loops.layers.uv.active
        bm.faces.ensure_lookup_table()
        parent = list(range(len(bm.faces)))

        def tr(a):
            while parent[a] != a:
                parent[a] = parent[parent[a]]
                a = parent[a]
            return a
        for e in bm.edges:
            if len(e.link_loops) != 2:
                continue
            l1, l2 = e.link_loops
            if ((l1[uv].uv - l2.link_loop_next[uv].uv).length < 1e-6 and
                    (l1.link_loop_next[uv].uv - l2[uv].uv).length < 1e-6):
                a, b = tr(l1.face.index), tr(l2.face.index)
                if a != b:
                    parent[a] = b
        ilots = {}
        for f in bm.faces:
            ilots.setdefault(tr(f.index), []).append(f)
        noms = [m.name if m else "" for m in me.materials]
        for faces in ilots.values():
            cache = CACHEES.get(o.name, ())
            k = facteur_ilot(o, set(noms[f.material_index] for f in faces if f.material_index < len(noms)), sum(f.calc_area() for f in faces if f.index in cache) / max(1e-12, sum(f.calc_area() for f in faces)))
            if abs(k - 1.0) < 1e-3:
                continue
            lps = [l for f in faces for l in f.loops]
            c = sum((l[uv].uv for l in lps), Vector((0.0, 0.0))) / len(lps)
            for l in lps:
                l[uv].uv = c + (l[uv].uv - c) * k
            total += 1
        bm.to_mesh(me)
        bm.free()
    print("atlas : %d îlots remis à l'échelle (âme et douilles réduites, doublons et crâne agrandis)" % total)


def neutraliser_uv(objs):
    """Faces d'aire nulle et UV qui se chevauchent : UV ramenés sur une voisine saine (repris du Service)."""
    tris, voisins = [], {}
    for o in textures_arme(objs):
        uvd = o.data.uv_layers.active.data
        par_arete = {}
        base = len(tris)
        for p in o.data.polygons:
            tris.append((uvd, list(p.loop_indices), p.area, [uvd[li].uv.copy() for li in p.loop_indices]))
            for ek in p.edge_keys:
                par_arete.setdefault(ek, []).append(base + p.index)
        for fs in par_arete.values():
            for a in fs:
                voisins.setdefault(a, set()).update(b for b in fs if b != a)
    G = 512
    grille = {}
    for k, (_, _, _, uv) in enumerate(tris):
        xs, ys = [v.x for v in uv], [v.y for v in uv]
        for gx in range(int(min(xs) * G), int(max(xs) * G) + 1):
            for gy in range(int(min(ys) * G), int(max(ys) * G) + 1):
                grille.setdefault((gx, gy), []).append(k)
    cibles, nulles = set(), 0
    for k, (_, _, ar, uv) in enumerate(tris):
        if ar < 1e-10:
            cibles.add(k)
            nulles += 1
            continue
        c = sum(uv, Vector((0.0, 0.0))) / len(uv)
        for k2 in grille.get((int(c.x * G), int(c.y * G)), ()):
            if k2 != k:
                uv2 = tris[k2][3]
                if any(intersect_point_tri_2d(c, uv2[0], uv2[i], uv2[i + 1]) for i in range(1, len(uv2) - 1)):
                    cibles.add(k if ar <= tris[k2][2] else k2)
    for k in cibles:
        uvd, lis, _, uv = tris[k]
        point, vus, front = uv[0], {k}, [k]
        for _ in range(6):
            suivant = []
            for a in front:
                for b in voisins.get(a, ()):
                    if b not in vus:
                        vus.add(b)
                        suivant.append(b)
            saines = [b for b in suivant if b not in cibles]
            if saines:
                uvb = tris[max(saines, key=lambda b: tris[b][2])][3]
                point = sum(uvb, Vector((0.0, 0.0))) / len(uvb)
                break
            front = suivant
        for li in lis:
            uvd[li].uv = point
    print("atlas : %d faces nulles + %d faces en chevauchement neutralisées" % (nulles, len(cibles) - nulles))


CACHEES = {}                                                       # pièce -> indices des faces que rien ne montre jamais


def faces_cachees(tex, portee=0.045):
    """Faces enfermées pour de bon : aucun rayon ne sort de l'ensemble rigide (carcasse, canon, fût, crosse et calotte ensemble ; barillet et
    doublons ensemble ; les autres pièces seules). Ce qui bouge ne cache rien : un barillet ouvert montre sa chambre."""
    ens = lambda b: "Corps" if b.startswith("Corps_") else "Barillet" if b.startswith(("Barillet_Doublon", "Barillet")) and "Cartouche" not in b else b
    familles = {}
    for o in tex:
        familles.setdefault(ens(o.name), []).append(o)
    g = (1 + 5 ** 0.5) / 2
    dirs = [Vector((math.cos(2 * math.pi * i / g) * math.sqrt(1 - z * z), math.sin(2 * math.pi * i / g) * math.sqrt(1 - z * z), z)) for i in range(90) for z in (1 - (2 * i + 1) / 90,)]
    n = aire = tot = 0
    for L in familles.values():
        vs, fs = [], []
        for o in L:
            i0 = len(vs)
            vs += [v.co.copy() for v in o.data.vertices]
            fs += [tuple(i0 + i for i in p.vertices) for p in o.data.polygons]
        T = BVHTree.FromPolygons(vs, fs, epsilon=0.0)
        for o in L:
            c = set()
            for p in o.data.polygons:
                tot += p.area
                co = [o.data.vertices[i].co for i in p.vertices]
                pts = [p.center] + [p.center.lerp(v, 0.8) for v in co]
                if all(T.ray_cast(q + p.normal * 2e-5, d, portee)[0] is not None for q in pts for d in dirs if d.dot(p.normal) > 0.08):
                    c.add(p.index)
                    aire += p.area
            CACHEES[o.name] = c
            n += len(c)
    print("atlas : %d faces jamais visibles, %.0f %% de la surface" % (n, 100 * aire / tot))


def uv_main(o):
    """dépliages écrits à la main, sans couture visible : flancs du barillet déroulés, calotte à plat du crâne jusqu'au bourrelet.
    Renvoie les faces traitées."""
    me, faits = o.data, set()
    uv = me.uv_layers.active.data
    noms = [m.name if m else "" for m in me.materials]
    if o.name == "Barillet":
        for p in me.polygons:
            c = p.center * 1000
            if noms[p.material_index] == "PR_BronzeBarillet" and abs(p.normal.y) < 0.6 and math.hypot(c.x, c.z - ZC) > 15.5:
                a0 = math.atan2(c.x, c.z - ZC)
                for li in p.loop_indices:
                    v = me.vertices[me.loops[li].vertex_index].co * 1000
                    a = math.atan2(v.x, v.z - ZC)
                    a += 2 * math.pi * round((a0 - a) / (2 * math.pi))
                    uv[li].uv = (a * R_BAR / 200 + 0.5, v.y / 200 + 0.5)
                faits.add(p.index)
    if o.name == "Corps_Calotte":
        KR, HF = 1.055, 6.6
        r = np.linspace(0, 1, 200)
        prof = np.stack([r * (CAL_RU + CAL_RV) / 2 * KR, HF * (1 - r * r) ** 0.62], 1)
        arc = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(prof, axis=0), axis=1))])

        def plan(v):
            q = v * 1000 - CAL_C
            a, b, h = q.dot(CAL_U) / CAL_RU, q.dot(CAL_V) / CAL_RV, q.dot(CAL_N)
            k = math.hypot(a, b)
            t = float(np.interp(k / KR, r, arc)) if h > 2.39 else float(arc[-1]) + (2.4 - h) * 1.05
            return (0.5 + t * a / max(k, 1e-6) * CAL_RU / 1800 * 0.5, 0.5 + t * b / max(k, 1e-6) * CAL_RV / 1800 * 0.5)
        for p in me.polygons:
            if noms[p.material_index] == "PR_OrCalotte":
                for li in p.loop_indices:
                    uv[li].uv = plan(me.vertices[me.loops[li].vertex_index].co)
                faits.add(p.index)
    return faits


def uv_atlas(objs, angle=66, marge=0.0008):
    """Pétales : dépliage propre écrit à la construction (attribut de face « ile ») ; le reste en smart project ;
    puis même densité partout, petites pièces cachées réduites, paupières agrandies, et rangement commun."""
    tex = textures_arme(objs)
    vl = bpy.context.view_layer
    vl.update()
    faces_cachees(tex)
    ile = {}                                                     # 0 : dépliage automatique, 1 : écrit à la main, 2 : jamais visible
    for o in tex:
        me = o.data
        if not me.uv_layers:
            me.uv_layers.new(name="UVMap")
        me.uv_layers.active = me.uv_layers["UVMap"]
        m = uv_main(o)
        ile[o.name] = [1 if i in m else 2 if i in CACHEES[o.name] else 0 for i in range(len(me.polygons))]
    for o in vl.objects:
        if o is not None:
            o.select_set(False)
    for o in tex:
        o.select_set(True)
    vl.objects.active = tex[0]
    bpy.context.scene.tool_settings.mesh_select_mode = (False, False, True)
    with bpy.context.temp_override(active_object=tex[0], object=tex[0], selected_objects=tex, selected_editable_objects=tex):
        for passe in (0, 2):
            for o in tex:
                me = o.data
                me.vertices.foreach_set("select", [False] * len(me.vertices))
                me.edges.foreach_set("select", [False] * len(me.edges))
                me.polygons.foreach_set("select", [i == passe for i in ile[o.name]])
            bpy.ops.object.mode_set(mode="EDIT")
            bpy.ops.uv.smart_project(angle_limit=math.radians(angle), island_margin=0.002, area_weight=0.0, correct_aspect=True, scale_to_bounds=False)
            bpy.ops.object.mode_set(mode="OBJECT")
        bpy.ops.object.mode_set(mode="EDIT")
        bpy.ops.mesh.select_all(action="SELECT")
        bpy.ops.uv.select_all(action="SELECT")
        bpy.ops.uv.average_islands_scale()
        bpy.ops.object.mode_set(mode="OBJECT")
        reduire_ilots(tex)
        bpy.ops.object.mode_set(mode="EDIT")
        bpy.ops.mesh.select_all(action="SELECT")
        bpy.ops.uv.select_all(action="SELECT")
        bpy.ops.uv.pack_islands(udim_source="CLOSEST_UDIM", rotate=True, rotate_method="CARDINAL", margin=marge, margin_method="SCALED", shape_method="CONCAVE")     # 56 % occupés, 2 px au moins entre îlots (mesuré)
        bpy.ops.object.mode_set(mode="OBJECT")
    us = np.array([tuple(d.uv) for o in tex for d in o.data.uv_layers.active.data])
    bas, cote = us.min(0), float((us.max(0) - us.min(0)).max())                # le rangement « SCALED » peut déborder d'un pour cent : tout est ramené dans l'atlas
    for o in tex:
        for d in o.data.uv_layers.active.data:
            d.uv = (0.002 + (d.uv[0] - bas[0]) / cote * 0.996, 0.002 + (d.uv[1] - bas[1]) / cote * 0.996)
    occ = sum(abs(sum(a.x * b.y - b.x * a.y for a, b in zip(uv, uv[1:] + uv[:1]))) / 2
              for o in tex for uv in ([o.data.uv_layers.active.data[li].uv for li in p.loop_indices] for p in o.data.polygons))
    print("atlas : occupation %.0f %%" % (occ * 100))


def galbe_dense(objs):
    """Carte normale de la carcasse : le relief de la version dense cuit sur la version légère. Seules les faces de la COQUE (matière
    PR_FonteCoque) reçoivent ce relief : les plaques du thorax, posées à 1 ou 2 mm au-dessus, seraient sinon « déchirées » par ce qu'elles cachent."""
    img = bpy.data.images[ID + "_Normale"]
    for nom, haut in DENSES.items():
        c = objs[nom].copy()
        c.data = objs[nom].data.copy()
        COLL.objects.link(c)
        COLL.objects.link(haut)
        i = next(k for k, s in enumerate(c.material_slots) if s.material.name == "PR_FonteCoque")
        bm = bmesh.new()
        bm.from_mesh(c.data)
        nor = {}                                                 # normales de coin d'origine : supprimer des faces ne doit pas changer l'ombrage
        coins = [tuple(x.vector) for x in objs[nom].data.corner_normals]
        for f in bm.faces:
            for l in f.loops:
                nor[(f.index, l.vert.index)] = coins[l.index]
        lay = bm.faces.layers.int.new("orig")
        lv = bm.verts.layers.int.new("origv")
        for f in bm.faces:
            f[lay] = f.index
        for v in bm.verts:
            v[lv] = v.index
        bmesh.ops.delete(bm, geom=[f for f in bm.faces if f.material_index != i], context="FACES")
        bm.faces.index_update()
        cles = [(f[lay], l.vert[lv]) for f in bm.faces for l in f.loops]
        bm.to_mesh(c.data)
        bm.free()
        c.data.normals_split_custom_set([nor[k] for k in cles])
        noeuds = []
        for m in set(s.material for s in c.material_slots):
            t = m.node_tree.nodes.new("ShaderNodeTexImage")
            t.image = img
            m.node_tree.nodes.active = t
            noeuds.append((m, t))
        bpy.ops.object.select_all(action="DESELECT")
        haut.select_set(True)
        c.select_set(True)
        bpy.context.view_layer.objects.active = c
        cache = [o for o in objs.values() if not o.hide_render]
        for o in cache:                                          # rien d'autre dans la scène pendant ce passage
            o.hide_render = True
        bpy.ops.object.bake(type="NORMAL", normal_space="TANGENT", use_selected_to_active=True, use_clear=False, margin=2,
                            cage_extrusion=0.0010, max_ray_distance=0.0026)
        for o in cache:
            o.hide_render = False
        for m, t in noeuds:
            m.node_tree.nodes.remove(t)
        COLL.objects.unlink(haut)
        me = c.data
        bpy.data.objects.remove(c, do_unlink=True)
        bpy.data.meshes.remove(me)
        print("relief dense cuit dans la normale : " + nom)
    img.save()


def combler_fond(objs, dossier):
    """Remplit le fond NOIR des 4 cartes par la couleur de l'îlot le plus proche : en jeu l'arme est petite, Roblox lit les
    versions réduites de l'atlas (mipmaps) et le noir baverait sur le bord des pétales et des tiges. L'intérieur des
    îlots (masque tracé d'après les UV) n'est pas touché."""
    import numpy as np
    n = None
    for nom in ("Couleur", "Metal", "Rugosite", "Normale", "Masques"):
        f = os.path.join(dossier, ID + "_" + nom + ".png")
        img = bpy.data.images.load(f, check_existing=False)
        img.colorspace_settings.name = "Non-Color"                    # valeurs brutes du fichier
        if n is None:
            n = img.size[0]
            plein = np.zeros((n, n), dtype=bool)
            for o in textures_arme(objs):
                uv, me = o.data.uv_layers.active.data, o.data
                me.calc_loop_triangles()
                for t in me.loop_triangles:
                    P = np.array([uv[i].uv[:] for i in t.loops]) * n - 0.5
                    x0, y0 = np.maximum(np.floor(P.min(0)).astype(int), 0)
                    x1, y1 = np.minimum(np.ceil(P.max(0)).astype(int), n - 1)
                    d = (P[1, 0] - P[0, 0]) * (P[2, 1] - P[0, 1]) - (P[1, 1] - P[0, 1]) * (P[2, 0] - P[0, 0])
                    if abs(d) < 1e-9 or x1 < x0 or y1 < y0:
                        continue
                    X, Y = np.meshgrid(np.arange(x0, x1 + 1), np.arange(y0, y1 + 1))
                    a = ((P[1, 0] - X) * (P[2, 1] - Y) - (P[1, 1] - Y) * (P[2, 0] - X)) / d
                    b = ((P[2, 0] - X) * (P[0, 1] - Y) - (P[2, 1] - Y) * (P[0, 0] - X)) / d
                    plein[y0:y1 + 1, x0:x1 + 1] |= (a >= 0) & (b >= 0) & (a + b <= 1)
        px = np.empty(n * n * 4, dtype=np.float32)
        img.pixels.foreach_get(px)
        px = px.reshape(n, n, 4)
        avant = px[plein].copy()
        # réductions successives (moyenne des seuls pixels pleins), puis remontée dans les trous
        niveaux = [(px[..., :3] * plein[..., None], plein.astype(np.float32))]
        while niveaux[-1][1].shape[0] > 1:
            c, w = niveaux[-1]
            k = w.shape[0] // 2
            cs = (c * w[..., None]).reshape(k, 2, k, 2, 3).sum((1, 3))
            ws = w.reshape(k, 2, k, 2).sum((1, 3))
            niveaux.append((cs / np.maximum(ws, 1e-6)[..., None], (ws > 0).astype(np.float32)))
        c = niveaux[-1][0]
        for cf, wf in reversed(niveaux[:-1]):
            g = c.repeat(2, 0).repeat(2, 1)
            c = np.where(wf[..., None] > 0, cf, g)
        px[..., :3] = c
        assert np.abs(px[plein] - avant).max() < 1e-6
        img.pixels.foreach_set(px.ravel())
        img.filepath_raw, img.file_format = f, "PNG"
        img.save()
        bpy.data.images.remove(img)
        ancienne = bpy.data.images.get(ID + "_" + nom)
        if ancienne is not None and ancienne.filepath_raw:
            ancienne.reload()
    print("fond des cartes comblé (%.0f %% de l'atlas est occupé)" % (100.0 * plein.mean()))




# =================================================================== SCULPTURE PAR CHAMP DE DISTANCE (mm)
import numpy as np


def smin(a, b, k):
    h = np.clip(0.5 + 0.5 * (b - a) / k, 0.0, 1.0)
    return b * (1.0 - h) + a * h - k * h * (1.0 - h)


def smax(a, b, k):
    return -smin(-a, -b, k)


def rampe_np(x, a, b):
    """0 en a, 1 en b, douce (a > b accepté)."""
    t = np.clip((x - a) / (b - a), 0.0, 1.0)
    return t * t * (3.0 - 2.0 * t)


def axes_grille(lo, hi, pas):
    """demi-espace x >= 0 (la pièce est symétrique) ; tableaux « creux » : numpy les étend au besoin."""
    ax = [np.arange(a, b + pas * 0.5, pas, dtype=np.float32) for a, b in zip((0.0, lo[1], lo[2]), hi)]
    return ax[0][:, None, None], ax[1][None, :, None], ax[2][None, None, :]


def dist_poly(poly, Y, Z):
    """distance signée (négative dedans) à un polygone fermé, dans le plan (y, z)."""
    P = np.asarray(poly, dtype=np.float32)
    y, z = np.broadcast_arrays(Y[0], Z[0])
    d = np.full(y.shape, 1e9, dtype=np.float32)
    s = np.ones(y.shape, dtype=np.float32)
    n = len(P)
    for i in range(n):
        a, b = P[i], P[i - 1]
        ey, ez = b[0] - a[0], b[1] - a[1]
        wy, wz = y - a[0], z - a[1]
        t = np.clip((wy * ey + wz * ez) / max(1e-9, ey * ey + ez * ez), 0.0, 1.0)
        d = np.minimum(d, (wy - ey * t) ** 2 + (wz - ez * t) ** 2)
        c1, c2, c3 = z >= a[1], z < b[1], ey * wz > ez * wy
        s = np.where((c1 & c2 & c3) | (~c1 & ~c2 & ~c3), -s, s)
    return (s * np.sqrt(d))[None, :, :]


def dist_ellipsoide(p, r):
    """p = (a, b, c) dans le repère de l'ellipsoïde, r = demi-axes."""
    k0 = np.sqrt((p[0] / r[0]) ** 2 + (p[1] / r[1]) ** 2 + (p[2] / r[2]) ** 2) + 1e-6
    k1 = np.sqrt((p[0] / r[0] ** 2) ** 2 + (p[1] / r[1] ** 2) ** 2 + (p[2] / r[2] ** 2) ** 2) + 1e-6
    return k0 * (k0 - 1.0) / k1


def dist_tube(X, Y, Z, pts, rayons, k=0.0):
    """tube à rayon variable le long d'une polyligne (x >= 0)."""
    d = None
    for (a, ra), (b, rb) in zip(zip(pts, rayons), list(zip(pts, rayons))[1:]):
        e = [b[i] - a[i] for i in range(3)]
        L2 = max(1e-9, sum(c * c for c in e))
        t = np.clip(((X - a[0]) * e[0] + (Y - a[1]) * e[1] + (Z - a[2]) * e[2]) / L2, 0.0, 1.0)
        q = np.sqrt((X - a[0] - e[0] * t) ** 2 + (Y - a[1] - e[1] * t) ** 2 + (Z - a[2] - e[2] * t) ** 2) - (ra + (rb - ra) * t)
        d = q if d is None else (np.minimum(d, q) if k <= 0 else smin(d, q, k))
    return d


def mailler_champ(nom, champ, lo, pas):
    """champ (mm, x >= 0) -> maillage Blender symétrique, en mètres."""
    import openvdb
    plein = np.concatenate([champ[:0:-1], champ], axis=0).astype(np.float32)
    g = openvdb.FloatGrid(9.0)
    g.copyFromArray(np.clip(plein, -9.0, 9.0))
    pts, quads = g.convertToQuads(isovalue=0.0)
    pts = np.asarray(pts, dtype=np.float32) * pas
    pts[:, 0] -= (champ.shape[0] - 1) * pas
    pts[:, 1] += lo[1]
    pts[:, 2] += lo[2]
    me = bpy.data.meshes.new(nom)
    me.from_pydata((pts / 1000.0).tolist(), [], np.asarray(quads).tolist())
    me.update()
    return me


def alleger(nom, me_dense, triangles, lissages=2, symetrie=True):
    """(léger, dense) : lissage discret puis allègement symétrique ; le dense sert à cuire le relief."""
    o = bpy.data.objects.new("tmp_" + nom, me_dense)
    COLL.objects.link(o)
    s = o.modifiers.new("S", "SMOOTH")
    s.factor, s.iterations = 0.5, lissages
    vl = SCENE.view_layers[0]

    def evaluer():
        vl.update()
        return bpy.data.meshes.new_from_object(o.evaluated_get(vl.depsgraph), depsgraph=vl.depsgraph)
    dense = evaluer()
    n = sum(len(p.vertices) - 2 for p in dense.polygons)
    d = o.modifiers.new("D", "DECIMATE")
    d.ratio = min(1.0, triangles / n)
    if symetrie:
        d.use_symmetry = True
        d.symmetry_axis = "X"
    leger = evaluer()
    bpy.data.objects.remove(o, do_unlink=True)
    print("sculpture %s : %d -> %d triangles" % (nom, n, sum(len(p.vertices) - 2 for p in leger.polygons)))
    return leger, dense


# =================================================================== BAGUETTES (moulures balayées sur une surface)
def balayer(bm, pts, normales, profil, echelles=None, ferme=False, mat=0, mats=None):
    """profil FERMÉ [(a, h)] (a = travers, h = hauteur le long de la normale, en m) balayé le long de pts."""
    P = [Vector(p) for p in pts]
    n, m = len(P), len(profil)
    rings = []
    for i in range(n):
        a, b = (P[(i - 1) % n], P[(i + 1) % n]) if ferme else (P[max(i - 1, 0)], P[min(i + 1, n - 1)])
        T = (b - a).normalized()
        N = Vector(normales[i])
        N = (N - T * N.dot(T)).normalized()
        S = T.cross(N)
        k = echelles[i] if echelles else 1.0
        rings.append([bm.verts.new(P[i] + S * (q * k) + N * (h * k)) for q, h in profil])
    paires_ = list(zip(rings, rings[1:])) + ([(rings[-1], rings[0])] if ferme else [])
    for A_, B_ in paires_:
        for j in range(m):
            f = bm.faces.new((A_[j], A_[(j + 1) % m], B_[(j + 1) % m], B_[j]))
            f.material_index = mats[j] if mats else mat
    if not ferme:
        for r in (list(reversed(rings[0])), rings[-1]):
            bm.faces.new(r).material_index = mat
    return rings


def lisser_vecteurs(L, tours=2, ferme=False):
    L = [Vector(v) for v in L]
    n = len(L)
    for _ in range(tours):
        L = [((L[(i - 1) % n] if (ferme or i) else L[0]) + L[i] * 2 + (L[(i + 1) % n] if (ferme or i < n - 1) else L[-1])).normalized()
             for i in range(n)]
    return L


class Surface:
    """projection sur un maillage : arbre BVH + normales lissées."""
    def __init__(self, me):
        bm = bmesh.new()
        bm.from_mesh(me)
        bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
        self.t = BVHTree.FromBMesh(bm)
        bm.free()

    def rayon(self, p, d):
        q, n, _, _ = self.t.ray_cast(Vector(p), Vector(d).normalized())
        if q is None:
            return None, None
        return q, (n if n.dot(Vector(d)) < 0 else -n)

    def pres(self, p):
        q, n, _, _ = self.t.find_nearest(Vector(p))
        return q, n
