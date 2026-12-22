# -*- coding: utf-8 -*-
"""Outils de maillage RECKONING : triangles, groupes de lissage, matières peintes par sommet (rampes creux / base / arête),
veines de marbre DÉCOUPÉES dans la surface (bmesh, coque toujours fermée), occlusion calculée par lancer de rayons et peinte."""
import bpy
import bmesh
import math
import random
from mathutils import Vector, Matrix
from mathutils.bvhtree import BVHTree

ATTR = "Couleur"
PI = math.pi

# matière -> (creux, base, arête) en sRGB 0-255
RAMPES = {
    "blanc": ((74, 74, 104), (194, 194, 208), (236, 236, 242)),
    "noir": ((28, 25, 35), (56, 52, 65), (104, 97, 114)),
    "or": ((92, 46, 16), (212, 150, 58), (255, 222, 138)),
    "or_sombre": ((70, 38, 18), (150, 98, 42), (206, 154, 78)),
    "rouge": ((78, 6, 20), (166, 22, 38), (214, 58, 64)),
    "vide": ((16, 13, 20), (34, 29, 40), (60, 52, 66)),
    "pupille": ((14, 11, 16), (22, 18, 25), (40, 34, 44)),
    "veine_or": ((120, 70, 26), (232, 178, 86), (255, 222, 146)),
    "veine_grise": ((62, 64, 88), (118, 122, 146), (150, 154, 174)),
    "lueur": ((255, 255, 255),) * 3,
}
TAGS = list(RAMPES)
SANS_OMBRE = {"lueur"}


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
    """v sommets ; f triangles ; g groupe de lissage ; t matière ; k modulation peinte par coin (1 = neutre)."""

    def __init__(self):
        self.v, self.f, self.g, self.t, self.k = [], [], [], [], []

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
        return [[nor.get((v, g), Vector((0, 0, 1))) for v in f] for f, g in zip(self.f, self.g)]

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

    # ------------------------------------------------ veines
    def arbre(self):
        bmesh.ops.triangulate(self.bm, faces=[f for f in self.bm.faces if len(f.verts) > 3])
        self.bm.faces.ensure_lookup_table()
        return BVHTree.FromBMesh(self.bm)

    def marcher(self, depart, direction, longueur, pas, graine, zigzag=.55, sur=None):
        """Marche à la surface en zigzag (cassure de marbre). sur = matières permises : s'arrête quand elle en sort."""
        al = random.Random(graine)
        T = self.arbre()
        p, n, i, _ = T.find_nearest(Vector(depart))
        d = Vector(direction)
        pts, fait, sens = [p.copy()], 0.0, al.choice((-1, 1))
        while fait < longueur - 1e-6:
            d = (d - n * d.dot(n))
            if d.length < 1e-6:
                break
            d.normalize()
            q = Matrix.Rotation(sens * zigzag * al.uniform(.35, 1.0), 3, n) @ d
            sens = -sens if al.random() < .8 else sens
            e = pas * al.uniform(.7, 1.3)
            p2, n2, i2, _ = T.find_nearest(p + q * e)
            if p2 is None or (p2 - p).length < pas * .2 or n2.dot(n) < .1:
                break
            if sur and TAGS[self.bm.faces[i2][self.lt]] not in sur:
                break
            fait += e
            p, n = p2, n2
            pts.append(p.copy())
        return pts

    def veine(self, pts, larg, tag="veine_or", sur=("noir",), prof=.03, effile=(True, True), k=1.0):
        """Découpe un ruban de largeur `larg` le long de la ligne brisée et lui donne la matière `tag`."""
        if len(pts) < 2:
            return
        pts = [Vector(p) for p in pts]
        bm = self.bm
        T = self.arbre()
        idt = TAGS.index(tag)
        permis = {TAGS.index(s) for s in sur} | {idt}
        n = len(pts)
        W = []
        for i in range(n):
            u = i / (n - 1)
            w = larg * (1 + .25 * math.sin(i * 2.4))
            if effile[0] and i == 0 or effile[1] and i == n - 1:
                w = larg * .25
            W.append(w)
        nor = [T.find_nearest(p)[1] for p in pts]
        S = []
        for i in range(n):
            d = (pts[min(i + 1, n - 1)] - pts[max(i - 1, 0)])
            s = nor[i].cross(d)
            S.append(s.normalized() if s.length > 1e-9 else Vector((1, 0, 0)))
        for i in range(n - 1):
            A, B = pts[i], pts[i + 1]
            nn = (nor[i] + nor[i + 1]).normalized()
            a1, a2, b1, b2 = A + S[i] * W[i] / 2, A - S[i] * W[i] / 2, B + S[i + 1] * W[i + 1] / 2, B - S[i + 1] * W[i + 1] / 2
            mid, tg = (A + B) / 2, (B - A).normalized()

            def plan(p, q, vers):
                x = nn.cross(q - p)
                x = x.normalized() if x.length > 1e-9 else tg
                if x.dot(vers - p) < 0:
                    x = -x
                return p, x                                          # demi-espace intérieur : (x - p).n >= 0
            plans = [plan(a1, b1, mid), plan(a2, b2, mid), plan(a1, a2, mid), plan(b1, b2, mid)]

            def touche(f):
                if f[self.lt] not in permis or f.normal.dot(nn) < .12:
                    return False
                poly = [v.co for v in f.verts]
                if min(abs((p - mid).dot(nn)) for p in poly) > prof and abs((f.calc_center_median() - mid).dot(nn)) > prof * 2:
                    return False
                for p0, x in plans:
                    out = []
                    for j in range(len(poly)):
                        p, q = poly[j], poly[(j + 1) % len(poly)]
                        dp, dq = (p - p0).dot(x), (q - p0).dot(x)
                        if dp >= 0:
                            out.append(p)
                        if (dp > 0 > dq) or (dp < 0 < dq):
                            out.append(p + (q - p) * (dp / (dp - dq)))
                    poly = out
                    if len(poly) < 3:
                        return False
                ar = sum(((poly[j] - poly[0]).cross(poly[j + 1] - poly[0])).length / 2 for j in range(1, len(poly) - 1))
                return ar > 1e-8 and abs((sum(poly, Vector()) / len(poly) - mid).dot(nn)) < prof
            faces = [f for f in bm.faces if touche(f)]
            for p0, x in plans:
                if not faces:
                    break
                geom = list({e for f in faces for e in f.edges}) + list({v for f in faces for v in f.verts}) + faces
                r = bmesh.ops.bisect_plane(bm, geom=geom, dist=2e-5, plane_co=p0, plane_no=x)
                fs = {e for e in r["geom"] if isinstance(e, bmesh.types.BMFace) and e.is_valid} | {f for f in faces if f.is_valid}
                for f in fs:
                    f.normal_update()
                faces = [f for f in fs if touche(f)]
            for f in faces:
                c = f.calc_center_median()
                if all((c - p0).dot(x) > -1e-5 for p0, x in plans):
                    f[self.lt] = idt
                    for l in f.loops:
                        l[self.lk] = l[self.lk] * k

    def veine_auto(self, depart, direction, longueur, larg, graine, pas=.05, tag="veine_or", sur=("noir",), branches=1, zigzag=.55, prof=.03, k=1.0):
        al = random.Random(graine * 7 + 1)
        pts = self.marcher(depart, direction, longueur, pas, graine, zigzag, sur)
        self.veine(pts, larg, tag, sur, prof, k=k)
        for b in range(branches):
            if len(pts) < 3:
                break
            i = al.randrange(1, len(pts) - 1)
            d = (pts[i + 1] - pts[i - 1]).normalized()
            _, n, _, _ = self.arbre().find_nearest(pts[i])
            d2 = Matrix.Rotation(al.choice((-1, 1)) * al.uniform(.6, 1.0), 3, n) @ d
            pb = self.marcher(pts[i], d2, longueur * al.uniform(.3, .5), pas * .8, graine * 13 + b, zigzag, tuple(sur) + (tag,))
            self.veine(pb, larg * .65, tag, sur, prof, effile=(False, True), k=k)
        return pts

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


_al = random.Random(3)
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


def finir(piece, ombres, portee=.22, force=1.0, blanc=None, bosse=1.0, colonne=None):
    """Peint et crée l'objet Blender. ombres = pièces qui font de l'ombre (elle comprise). colonne(p) = facteur de peinture selon la position."""
    if piece.base != len(piece.bm.faces):
        piece.nettoyer()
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
            if tag in SANS_OMBRE:
                plat += [1.0, 1.0, 1.0, 1.0]
                continue
            cle = (l.vert.index, round(n.x, 2), round(n.y, 2), round(n.z, 2))
            if cle not in cache:
                cache[cle] = occlusion(T, l.vert.co, n, portee)
            ao = 1 - (1 - cache[cle]) * force
            v = .5 + bosse * max(-.35, min(.35, l[piece.lc] * .9))
            v = v * (.22 + .78 * ao) * l[piece.lk] - .10 * (1 - ao)
            if colonne:
                v *= colonne(l.vert.co)
            c = ramp(tag, max(0.0, min(1.0, v)))
            s = .62 + .38 * ao
            plat += [c[0] * s / 255, c[1] * s / 255, c[2] * s / 255, 1.0]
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
    print("  %-22s %4d tri (base %4d)%s%s" % (piece.nom, n, piece.base, " / %d" % piece.budget if piece.budget else "",
          "" if piece.defauts == (0, 0) and not piece.rates else "   DEFAUTS ouvertes/doublées %s, faces refusées %d" % (piece.defauts, piece.rates)))
    return o
