# -*- coding: utf-8 -*-
"""Outils de maillage CURSED TREASURE (repris de blender/moustique/effets/maille.py) : triangles, groupes de lissage (« ~nom » = lissage par
angle), matières peintes par sommet (rampes creux / base / arête, patine de l'or, fil du bois), occlusion peinte, nappes en relief (Delaunay)."""
import bpy
import bmesh
import math

from mathutils import Vector, Matrix
from mathutils.bvhtree import BVHTree
from mathutils.geometry import delaunay_2d_cdt

ATTR = "Couleur"
PI = math.pi

# matière -> (creux, base, arête) en sRGB 0-255 (docs/pirate/DIRECTION_ARTISTIQUE.md, §4)
RAMPES = {
    "bois": ((14, 9, 8), (46, 29, 23), (104, 68, 46)),            # bois noir du coffre, presque de l'ébène, usé aux arêtes
    "bois_int": ((14, 9, 8), (38, 24, 19), (72, 46, 32)),
    "or": ((52, 31, 15), (164, 116, 50), (232, 186, 104)),          # or ancien : creux bruns, arêtes polies
    "or_sombre": ((32, 20, 12), (102, 69, 32), (176, 128, 62)),     # fond des reliefs, or qui n'a pas été touché
    "or_vif": ((96, 56, 20), (226, 168, 72), (255, 232, 158)),     # pièces du tas, juste au-dessus de la lueur
    "bronze": ((44, 32, 26), (118, 86, 54), (182, 140, 90)),
    "fonte": ((22, 20, 21), (52, 48, 50), (112, 102, 94)),
    "vide": ((8, 6, 6), (17, 12, 11), (34, 24, 20)),                # orbites, nez, intérieur du col
    "os": ((66, 40, 22), (212, 178, 122), (255, 236, 190)),         # le Capitaine : un ivoire d'or
    "dent": ((70, 44, 26), (226, 198, 144), (255, 242, 204)),
    "drap": ((18, 13, 12), (54, 39, 33), (104, 78, 60)),            # manteau et tricorne : fumée brune
    "drap_b": ((13, 9, 9), (34, 24, 21), (66, 48, 38)),             # doublure, gilet, dessous
    "meche": ((14, 10, 10), (40, 28, 24), (92, 66, 48)),
    "dentelle": ((84, 58, 36), (190, 158, 112), (240, 216, 168)),
    "turquoise": ((6, 58, 56), (28, 168, 150), (150, 255, 236)),
    "grenat": ((44, 6, 12), (136, 24, 34), (236, 104, 92)),
    "blanc": ((255, 255, 255),) * 3,
    "lueur": ((255, 255, 255),) * 3,
}
TAGS = list(RAMPES)
SANS_OMBRE = {"lueur", "blanc"}
ORS = {"or", "or_sombre", "or_vif", "bronze"}


def mel(a, b, t):
    t = max(0.0, min(1.0, t))
    return tuple(a[i] + (b[i] - a[i]) * t for i in range(3))


def ramp(tag, v):
    """v = 0 creux, 0,5 base, 1 arête."""
    a, b, c = RAMPES[tag]
    return mel(a, b, v * 2) if v < .5 else mel(b, c, v * 2 - 1)


def lin(t, pts):
    if t <= pts[0][0]:
        return pts[0][1]
    for (a, va), (b, vb) in zip(pts, pts[1:]):
        if t <= b:
            return va + (vb - va) * (t - a) / (b - a)
    return pts[-1][1]


def adouci(t, pts):
    """Interpolation monotone adoucie (Catmull-Rom sur table)."""
    if t <= pts[0][0]:
        return pts[0][1]
    for i in range(len(pts) - 1):
        (a, va), (b, vb) = pts[i], pts[i + 1]
        if t <= b:
            h = b - a
            ma = (vb - pts[i - 1][1]) / (b - pts[i - 1][0]) if i > 0 else (vb - va) / h
            mb = (pts[i + 2][1] - va) / (pts[i + 2][0] - a) if i + 2 < len(pts) else (vb - va) / h
            u = (t - a) / h
            return ((2 * u ** 3 - 3 * u * u + 1) * va + (u ** 3 - 2 * u * u + u) * h * ma + (-2 * u ** 3 + 3 * u * u) * vb + (u ** 3 - u * u) * h * mb)
    return pts[-1][1]


def seg(x, a, b):
    return 0.0 if x <= a else 1.0 if x >= b else (x - a) / (b - a)


def doux(x):
    x = max(0.0, min(1.0, x))
    return x * x * (3 - 2 * x)


def sp(v, p):
    """Puissance signée (superellipse)."""
    return math.copysign(abs(v) ** p, v)


def bezier(p, n):
    """Courbe lisse passant par les points p (Catmull-Rom centripète simplifié), n intervalles par tronçon."""
    p = [Vector(q) for q in p]
    out = []
    for i in range(len(p) - 1):
        a, b = p[i], p[i + 1]
        ta = (b - p[i - 1]) / 2 if i else (b - a)
        tb = (p[i + 2] - a) / 2 if i + 2 < len(p) else (b - a)
        for k in range(n):
            u = k / n
            out.append(a * (2 * u ** 3 - 3 * u * u + 1) + ta * (u ** 3 - 2 * u * u + u) + b * (-2 * u ** 3 + 3 * u * u) + tb * (u ** 3 - u * u))
    return out + [p[-1]]


class Mail:
    angle = 40.0
    """v sommets ; f triangles ; g groupe de lissage ; t matière ; k modulation peinte par coin (1 = neutre)."""

    def __init__(self):
        self.v, self.f, self.g, self.t, self.k = [], [], [], [], []
        self.nfix = {}                                             # sommet -> normale imposée (surfaces implicites)

    def pt(self, p):
        self.v.append(Vector(p))
        return len(self.v) - 1

    def tri(self, a, b, c, g, t, ka=1.0, kb=None, kc=None):
        if len({a, b, c}) < 3:
            return
        self.f.append((a, b, c))
        self.g.append(g)
        self.t.append(t)
        self.k.append((ka, ka if kb is None else kb, ka if kc is None else kc))

    def quad(self, a, b, c, d, g, t, ka=1.0, kb=None, kc=None, kd=None, diag=None):
        kb, kc, kd = ka if kb is None else kb, ka if kc is None else kc, ka if kd is None else kd
        if diag == "ac" or (diag is None and (self.v[a] - self.v[c]).length <= (self.v[b] - self.v[d]).length + 1e-7):
            self.tri(a, b, c, g, t, ka, kb, kc)
            self.tri(a, c, d, g, t, ka, kc, kd)
        else:
            self.tri(a, b, d, g, t, ka, kb, kd)
            self.tri(b, c, d, g, t, kb, kc, kd)

    def loft(self, anneaux, g="s", t="blanc", k=None, cap0=None, cap1=None, ferme=True):
        """anneaux = listes de points (même nombre) ou [un point] = pôle. g / t : valeur ou fonction (bande i, côté j).
        k(i, j) = peinture du sommet j de l'anneau i. cap0 / cap1 = (groupe, matière) : bouchon plat en éventail."""
        fg = g if callable(g) else (lambda i, j: g)
        ft = t if callable(t) else (lambda i, j: t)
        fk = k if k else (lambda i, j: 1.0)
        L = [[self.pt(p) for p in a] for a in anneaux]
        n = max(len(a) for a in L)
        cotes = n if ferme else n - 1
        for i in range(len(L) - 1):
            a, b = L[i], L[i + 1]
            for j in range(cotes):
                j2 = (j + 1) % n
                if len(a) == 1 and len(b) == 1:
                    continue
                if len(a) == 1:
                    self.tri(a[0], b[j2], b[j], fg(i, j), ft(i, j), fk(i, 0), fk(i + 1, j2), fk(i + 1, j))
                elif len(b) == 1:
                    self.tri(a[j], a[j2], b[0], fg(i, j), ft(i, j), fk(i, j), fk(i, j2), fk(i + 1, 0))
                else:
                    self.quad(a[j], a[j2], b[j2], b[j], fg(i, j), ft(i, j), fk(i, j), fk(i, j2), fk(i + 1, j2), fk(i + 1, j))
        for cap, li, sens, i in ((cap0, L[0], -1, 0), (cap1, L[-1], 1, len(L) - 1)):
            if cap and len(li) > 1:
                c = self.pt(sum((self.v[q] for q in li), Vector()) / len(li)) if len(li) > 4 else None
                if c is None:
                    o = li if sens > 0 else list(reversed(li))
                    for j in range(1, len(o) - 1):
                        self.tri(o[0], o[j], o[j + 1], cap[0], cap[1])
                else:
                    for j in range(n):
                        j2 = (j + 1) % n
                        x, y = (li[j], li[j2]) if sens > 0 else (li[j2], li[j])
                        kx, ky = (fk(i, j), fk(i, j2)) if sens > 0 else (fk(i, j2), fk(i, j))
                        self.tri(c, x, y, cap[0], cap[1], 1.0, kx, ky)
        return L

    def revolution(self, profil, n, axe="Z", centre=(0, 0, 0), g="s", t="blanc", k=None, phase=0.0, mod=None, cap0=None, cap1=None):
        """profil = [(rayon, hauteur)] le long de l'axe ; rayon 0 = pôle. mod(i, j) = facteur de rayon."""
        c = Vector(centre)

        def P(r, h, a):
            x, y = r * math.cos(a), r * math.sin(a)
            return c + (Vector((x, y, h)) if axe == "Z" else Vector((h, x, y)) if axe == "X" else Vector((y, h, x)))
        an = []
        for i, (r, h) in enumerate(profil):
            an.append([P(0, h, 0)] if r <= 1e-9 else [P(r * (mod(i, j) if mod else 1), h, phase + 2 * PI * j / n) for j in range(n)])
        return self.loft(an, g, t, k, cap0, cap1)

    def balayage(self, chemin, section, g="s", t="or", k=None, haut=(0, 0, 1), cap0=("c0", "or"), cap1=("c1", "or"), pointe0=False, pointe1=False):
        """Balaie une section (fonction (i, u) -> [(a, b)], a vers `cote`, b vers `haut`) le long d'un chemin."""
        P = [Vector(p) for p in chemin]
        an = []
        for i, p in enumerate(P):
            tg = (P[min(i + 1, len(P) - 1)] - P[max(i - 1, 0)]).normalized()
            h = Vector(haut[i]) if isinstance(haut, list) else Vector(haut)
            co = tg.cross(h)
            co = co.normalized() if co.length > 1e-6 else Vector((1, 0, 0))
            h = co.cross(tg)
            if (pointe0 and i == 0) or (pointe1 and i == len(P) - 1):
                an.append([p])
            else:
                an.append([p + co * a + h * b for a, b in section(i, i / (len(P) - 1))])
        return self.loft(an, g, t, k, None if pointe0 else cap0, None if pointe1 else cap1)

    def transformer(self, fn, debut=0):
        for i in range(debut, len(self.v)):
            self.v[i] = Vector(fn(self.v[i]))

    def composantes(self):
        par = list(range(len(self.v)))

        def rac(i):
            while par[i] != i:
                par[i] = par[par[i]]
                i = par[i]
            return i
        for a, b, c in self.f:
            par[rac(a)] = rac(b)
            par[rac(b)] = rac(c)
        return rac

    def orienter(self):
        """Chaque coque fermée : faces vers l'extérieur. Renvoie (arêtes ouvertes, arêtes doublées)."""
        rac = self.composantes()
        vol = {}
        for a, b, c in self.f:
            r = rac(a)
            o = self.v[r]
            vol[r] = vol.get(r, 0.0) + (self.v[a] - o).dot((self.v[b] - o).cross(self.v[c] - o)) / 6
        for i, (a, b, c) in enumerate(self.f):
            if vol[rac(a)] < 0:
                self.f[i] = (a, c, b)
                ka, kb, kc = self.k[i]
                self.k[i] = (ka, kc, kb)
        dirige = {}
        for f in self.f:
            for i in range(3):
                e = (f[i], f[(i + 1) % 3])
                dirige[e] = dirige.get(e, 0) + 1
        return sum(1 for (a, b) in dirige if (b, a) not in dirige), sum(1 for n in dirige.values() if n > 1)

    def normales(self):
        som = {}
        for f, g in zip(self.f, self.g):
            p = [self.v[i] for i in f]
            n = (p[1] - p[0]).cross(p[2] - p[0])
            if n.length < 1e-14:
                continue
            n.normalize()
            for q in range(3):
                u, w = p[(q + 1) % 3] - p[q], p[(q + 2) % 3] - p[q]
                som[(f[q], g)] = som.get((f[q], g), Vector()) + n * u.angle(w, 0.0)
        nor = {q: (n.normalized() if n.length > 1e-9 else Vector((0, 0, 1))) for q, n in som.items()}
        out = [[nor.get((v, g), Vector((0, 0, 1))) for v in f] for f, g in zip(self.f, self.g)]
        # groupes « ~ » : lissage par angle (arête vive au-delà de LIM)
        LIM = math.cos(math.radians(self.angle))
        fn, autour_ = {}, {}
        for i, (f, g) in enumerate(zip(self.f, self.g)):
            if str(g).startswith("~"):
                p = [self.v[q] for q in f]
                n = (p[1] - p[0]).cross(p[2] - p[0])
                fn[i] = n.normalized() if n.length > 1e-14 else Vector((0, 0, 1))
                for q in f:
                    autour_.setdefault((q, g), []).append(i)
        for i, n0 in fn.items():
            f, g = self.f[i], self.g[i]
            for q in range(3):
                s = Vector()
                for j in autour_[(f[q], g)]:
                    if fn[j].dot(n0) >= LIM:
                        h = self.f[j]
                        r = h.index(f[q])
                        s += fn[j] * (self.v[h[(r + 1) % 3]] - self.v[f[q]]).angle(self.v[h[(r + 2) % 3]] - self.v[f[q]], 0.0)
                out[i][q] = s.normalized() if s.length > 1e-9 else n0
        for i, f in enumerate(self.f):
            for q in range(3):
                if f[q] in self.nfix and str(self.g[i]).startswith("sdf"):
                    out[i][q] = self.nfix[f[q]]
        return out

    def convexite(self):
        """Par sommet : > 0 arête saillante, < 0 creux (cosinus moyen entre la normale et les voisins)."""
        N = [Vector() for _ in self.v]
        vois = [set() for _ in self.v]
        for f in self.f:
            p = [self.v[i] for i in f]
            n = (p[1] - p[0]).cross(p[2] - p[0])
            for q in range(3):
                N[f[q]] += n
                vois[f[q]] |= {f[(q + 1) % 3], f[(q + 2) % 3]}
        out = []
        for i, v in enumerate(self.v):
            n = N[i].normalized() if N[i].length > 1e-12 else Vector((0, 0, 1))
            d = [(self.v[j] - v) for j in vois[i]]
            d = [x.normalized().dot(n) for x in d if x.length > 1e-7]
            out.append(-sum(d) / len(d) if d else 0.0)
        return out


class Piece:
    """Un objet livré : maillage Mail -> bmesh (normales, peinture, matière) ; veines découpées ; couleurs finales."""

    def __init__(self, nom, m, budget=None):
        self.nom, self.budget = nom, budget
        self.defauts = m.orienter()
        nor, cvx = m.normales(), m.convexite()
        bm = self.bm = bmesh.new()
        self.ln, self.lk = bm.loops.layers.float_vector.new("nn"), bm.loops.layers.float.new("kk")
        self.lc, self.lt = bm.loops.layers.float.new("cc"), bm.faces.layers.int.new("tt")
        vs = [bm.verts.new(p) for p in m.v]
        self.rates = 0
        for f, n, k, t in zip(m.f, nor, m.k, m.t):
            try:
                x = bm.faces.new([vs[i] for i in f])
            except ValueError:
                self.rates += 1
                continue
            x[self.lt] = TAGS.index(t)
            for q, l in enumerate(x.loops):
                l[self.ln], l[self.lk], l[self.lc] = n[q], k[q], cvx[f[q]]
        for v in [v for v in bm.verts if not v.link_faces]:
            bm.verts.remove(v)
        bm.normal_update()
        self.base = len(bm.faces)

    # ------------------------------------------------ fin
    def nettoyer(self):
        """Fusionne les faces coplanaires de même matière laissées par les découpes (les bords des veines restent)."""
        for f in self.bm.faces:
            f.material_index = f[self.lt]
        bmesh.ops.dissolve_limit(self.bm, angle_limit=math.radians(.35), use_dissolve_boundaries=False, verts=self.bm.verts[:], edges=self.bm.edges[:], delimit={"MATERIAL"})
        for f in self.bm.faces:
            f.material_index = 0

    def trianguler(self):
        bmesh.ops.triangulate(self.bm, faces=[f for f in self.bm.faces if len(f.verts) > 3], quad_method="BEAUTY", ngon_method="BEAUTY")
        self.bm.verts.index_update()
        self.bm.faces.index_update()

    def geometrie(self):
        return [v.co.copy() for v in self.bm.verts], [[v.index for v in f.verts] for f in self.bm.faces]



RAYONS = []
for _i in range(72):                                              # hémisphère pondérée en cosinus (suite régulière)
    _u, _a = (_i + .5) / 72, _i * PI * (3 - math.sqrt(5))
    RAYONS.append(Vector((math.sqrt(_u) * math.cos(_a), math.sqrt(_u) * math.sin(_a), math.sqrt(1 - _u))))


def arbre_de(pieces):
    v, f = [], []
    for p in pieces:
        a, b = p.geometrie()
        d = len(v)
        v += a
        f += [[d + i for i in q] for q in b]
    return BVHTree.FromPolygons(v, f)


def occlusion(T, p, n, portee):
    t = n.orthogonal().normalized()
    b = n.cross(t)
    o = p + n * .0025
    s = 0.0
    for r in RAYONS:
        d = t * r.x + b * r.y + n * r.z
        h = T.ray_cast(o, d, portee)
        if h[0] is not None:
            s += (1 - h[3] / portee) ** .6
    return 1 - s / len(RAYONS)


def patine(c, n, p, v, tag):
    """Or ancien : reflet chaud en haut, dessous plus brun ; bois : fil horizontal. Peint dans la couleur, le jeu n'a pas de texture."""
    if tag in ORS:
        c = mel(c, (62, 38, 20), .46 * doux(seg(-n.z, -.10, .95)))
        h = Vector((.38 if n.x >= 0 else -.38, -.62, .68)).normalized()
        return mel(c, (250, 218, 150), .30 * max(0.0, n.dot(h)) ** 10 * doux(seg(v, .3, .6)))
    if tag in ("bois", "drap", "meche"):
        h = Vector((0, -.55, .83)).normalized()
        return mel(c, (150, 112, 82), .16 * max(0.0, n.dot(h)) ** 6)
    return c


def finir(piece, ombres, portee=.22, force=1.0, blanc=None, bosse=1.0, teinte=None):
    """Peint et crée l'objet Blender. ombres = pièces qui font de l'ombre (elle comprise).
    teinte(p, n, matière, couleur 0-255, k) -> couleur : retouche locale (dégradés)."""
    piece.trianguler()
    for q in ombres:
        q.trianguler()
    T = arbre_de(ombres)
    bm = piece.bm
    cache, plat, nors = {}, [], []
    for f in bm.faces:
        tag = TAGS[f[piece.lt]]
        for l in f.loops:
            n = Vector(l[piece.ln])
            n = n.normalized() if n.length > 1e-6 else f.normal.copy()
            nors.append(tuple(n))
            k = l[piece.lk]
            if tag in SANS_OMBRE:
                c = RAMPES[tag][1]
                if tag == "blanc":
                    c = tuple(x * min(1.0, k) for x in c)
            else:
                cle = (l.vert.index, round(n.x, 2), round(n.y, 2), round(n.z, 2))
                if cle not in cache:
                    cache[cle] = occlusion(T, l.vert.co, n, portee)
                ao = 1 - (1 - cache[cle]) * force
                v = .5 + bosse * max(-.35, min(.35, l[piece.lc] * .9))
                v = v * (.22 + .78 * ao) * k - .10 * (1 - ao)
                c = ramp(tag, max(0.0, min(1.0, v)))
                c = patine(c, n, l.vert.co, v, tag)
                s = .66 + .34 * ao
                c = tuple(x * s for x in c)
            if teinte:
                c = teinte(l.vert.co, n, tag, c, k)
            plat += [max(0.0, min(1.0, x / 255)) for x in c] + [1.0]
    me = bpy.data.meshes.new(piece.nom)
    me.from_pydata([tuple(v.co) for v in bm.verts], [], [[v.index for v in f.verts] for f in bm.faces])
    for p in me.polygons:
        p.use_smooth = True
    at = me.color_attributes.new(ATTR, "BYTE_COLOR", "CORNER")
    at.data.foreach_set("color_srgb", plat)
    me.color_attributes.active_color = at
    me.color_attributes.render_color_index = 0
    me.normals_split_custom_set(nors)
    me.materials.append(blanc)
    o = bpy.data.objects.new(piece.nom, me)
    bpy.context.scene.collection.objects.link(o)
    n = len(me.polygons)
    print("  %-20s %4d tri%s%s" % (piece.nom, n, " / %d" % piece.budget if piece.budget else "",
          "" if piece.defauts == (0, 0) and not piece.rates else "   DEFAUTS ouvertes/doublées %s, faces refusées %d" % (piece.defauts, piece.rates)))
    return o


# ------------------------------------------------ nappes en relief : des lignes à hauteur donnée, triangulées (Delaunay contraint)
def dans(p, poly):
    r, n = False, len(poly)
    for i in range(n):
        (x0, y0), (x1, y1) = poly[i][:2], poly[(i + 1) % n][:2]
        if (y0 > p[1]) != (y1 > p[1]) and p[0] < x0 + (p[1] - y0) * (x1 - x0) / (y1 - y0):
            r = not r
    return r


class Nappe:
    """Points (a, b, h, k) et lignes à respecter ; poser() la triangule dans un contour et l'envoie dans un Mail par carte(a, b, h)."""

    def __init__(self):
        self.p, self.e, self.cle = [], [], {}

    def pt(self, a, b, h=0.0, k=1.0):
        c = (round(a, 5) + 0.0, round(b, 5) + 0.0)
        if c not in self.cle:
            self.cle[c] = len(self.p)
            self.p.append((a, b, h, k))
        return self.cle[c]

    def ligne(self, pts, ferme=False, miroir=False):
        out = [self.pt(*p) for p in pts]
        self.e += [(i, j) for i, j in zip(out, out[1:] + out[:1] if ferme else out[1:]) if i != j]
        if miroir:
            self.ligne([(-p[0],) + tuple(p[1:]) for p in pts], ferme)
        return out

    def triangles(self, contour, trous=()):
        P2 = [Vector((q[0], q[1])) for q in self.p]
        v, _, f, ov, _, _ = delaunay_2d_cdt(P2, list(dict.fromkeys(self.e)), [], 0, 1e-6)
        if len(v) != len(P2):
            raise ValueError("lignes qui se croisent : %s" % [tuple(round(c, 4) for c in v[i]) for i, o in enumerate(ov) if not o])
        idx = [o[0] for o in ov]
        out = []
        for t in f:
            c = sum((v[i] for i in t), Vector((0, 0))) / 3
            if dans(c, contour) and not any(dans(c, tr) for tr in trous):
                out.append(tuple(idx[i] for i in t))
        return out

    def poser(self, m, carte, contour, g, t, trous=(), ids=None, inv=False):
        """ids : sommets déjà posés {indice: sommet du Mail}. t : matière ou fonction (centre a, b, hauteur moyenne)."""
        ids = {} if ids is None else ids
        tri = self.triangles(contour, trous)
        for i in {i for q in tri for i in q}:
            if i not in ids:
                ids[i] = m.pt(carte(*self.p[i][:3]))
        for a, b, c in tri:
            if inv:
                a, b, c = a, c, b
            q = [self.p[i] for i in (a, b, c)]
            ce = [sum(x[j] for x in q) / 3 for j in range(3)]
            m.tri(ids[a], ids[b], ids[c], g(*ce) if callable(g) else g, t(*ce) if callable(t) else t, *(x[3] for x in q))
        return ids


def retrait(poly, d):
    """Polygone (sens direct ou non) rentré de d (coins en onglet, bornés)."""
    n = len(poly)
    aire = sum(poly[i][0] * poly[(i + 1) % n][1] - poly[(i + 1) % n][0] * poly[i][1] for i in range(n))
    s = 1 if aire > 0 else -1
    out = []
    for i in range(n):
        p, a, b = Vector(poly[i][:2]), Vector(poly[i - 1][:2]), Vector(poly[(i + 1) % n][:2])
        u, w = (p - a).normalized(), (b - p).normalized()
        nu, nw = Vector((-u.y, u.x)) * s, Vector((-w.y, w.x)) * s
        h = nu + nw
        q = max(.45, h.length_squared / 2)
        out.append(tuple(p + h * d / q))
    return out


def direct(c, plis=()):
    """Contour remis dans le sens direct ; les plis suivent."""
    n = len(c)
    if sum(c[i][0] * c[(i + 1) % n][1] - c[(i + 1) % n][0] * c[i][1] for i in range(n)) < 0:
        return list(reversed(c)), [(n - 1 - a, n - 1 - b) for a, b in plis]
    return list(c), list(plis)


def plaque(m, contour, carte, ep, bis, g, t, k=1.0, ka=1.3, plis=(), fond=-.004, dos=True):
    """Tôle découpée posée sur une surface : flanc, biseau (arête usée), dessus. plis = lignes à respecter [(a, b), ...] (coin plié)."""
    contour, plis = direct(contour, plis)
    n = len(contour)
    haut = retrait(contour, bis) if bis else contour
    tk = t if callable(t) else (lambda i: t)
    A = [m.pt(carte(a, b, fond)) for a, b in contour]
    B = [m.pt(carte(a, b, ep * (.45 if bis else 1))) for a, b in contour]
    C = [m.pt(carte(a, b, ep)) for a, b in haut] if bis else B
    for i in range(n):
        j = (i + 1) % n
        m.quad(A[i], A[j], B[j], B[i], g + "f%d" % i, tk(0), .7, .7, 1.0, 1.0)
        if bis:
            m.quad(B[i], B[j], C[j], C[i], g + "b%d" % i, tk(1), ka)
    N = Nappe()
    ids = [N.pt(a, b) for a, b in haut]
    N.e += [(ids[i], ids[(i + 1) % n]) for i in range(n)]
    for l in plis:
        N.e += [(ids[l[0]], ids[l[1]])]
    tri = N.triangles(haut)
    for a, b, c in tri:
        m.tri(C[a], C[b], C[c], g + ("d" if not plis else "d%d" % (sum(haut[q][0] for q in (a, b, c)) > 0)), tk(2), k)
        if dos:
            m.tri(A[a], A[c], A[b], g + "z", tk(0), .5)
    return C


def agrandir(pieces, k, reperes=None):
    """Met un groupe entier à la taille exacte du contrat (les dégradés peints suivent)."""
    for p in pieces:
        for v in p.bm.verts:
            v.co *= k
        t = getattr(p, "teinte", None)
        if t:
            p.teinte = lambda q, n, tag, c, w, t=t: t(q / k, n, tag, c, w)
    for n, q in (reperes or {}).items():
        reperes[n] = tuple(x * k for x in q)
