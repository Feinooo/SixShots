# -*- coding: utf-8 -*-
"""
SIX SHOTS : le train des finishers ALL ABOARD et END OF THE LINE (couteau LAST TRAIN, id LastTrain).
    "C:\\Program Files\\Blender Foundation\\Blender 5.3\\blender.exe" -b --factory-startup -P <ce fichier>
Livre LastTrain_Effets.fbx (ReplicatedStorage.LastTrainEffets, lu par OutilsPremium.gabarits) et fiche.json.
Repère Blender : -Y = l'avant du train, +Z = le haut, z = 0 sur le rail, 1 unité = 1 stud. Dans le jeu : (x, y, z) -> (-x, z, y).
  Locomotive : la pointe du chasse-pierres en y = 0, l'arrière en y = 9, 6 de haut. Trois tronçons (Proue, Chaudiere, Cabine).
  Wagon : y = 0 à 7. Une MOITIÉ seulement (0 à 3,5) : l'autre est la même, retournée. La queue du train est une moitié à elle (Queue).
UN OBJET PLEIN (2026-12-31, après l'essai en jeu : tout en arêtes de néon, on voyait un dessin en fil de fer). Les matières :
  « Corps » fonte bleu nuit (les reflets et les bords usés sont peints en gris de sommet), « Laiton » cerclages, dôme, cloche, couronne
  de la cheminée, « Loco_Roue » roues pleines ; en lumière, il ne reste que « Traits » (une ligne le long de la caisse, le rond de la
  boîte à fumée, le foyer), les vitres, le fanal, la bielle et les lanternes. Tout est gris de sommet, teinté par le code. Aucune texture.
  Les murs et les vitres n'ont qu'une face, dehors : à travers un wagon on ne traverse qu'une couche, l'adversaire derrière reste visible.
"""
import bpy
import bmesh
import json
import math
import os
from mathutils import Matrix, Vector

D = os.path.dirname(os.path.abspath(__file__))
FBX = os.path.join(D, "LastTrain_Effets.fbx")
ATTR = "Couleur"
BUDGET_NORMAL, BUDGET_SPECIAL = 3996, 8144          # (le compte de la première version, à ne pas dépasser)
C = 3                                               # côtés d'une baguette de lumière
SECTION = [(1.22 * math.cos(2 * math.pi * i / C + math.pi / 2), 1.22 * math.sin(2 * math.pi * i / C + math.pi / 2)) for i in range(C)]
PI = math.pi

# ------------------------------------------------------------------ LES COTES (en studs, train de 6 de haut)
AXE, R_FUMEE, R_CHAUD = 3.05, 1.20, 1.04            # chaudière : hauteur de l'axe, rayons
PONT = 1.50                                         # le dessus du pont avant : le siège d'ALL ABOARD
Y_PONT, Y_FUMEE, Y_CHAUD, Y_CAB, Y_FIN = 1.25, 2.95, 4.35, 6.60, 9.0
ROUES, R_ROUE, X_ROUE = (5.35, 7.75), .98, 1.42
W_PLANCHER, W_HAUT, W_LARG = 1.25, 4.60, 1.70       # wagon : plancher, haut des murs, demi-largeur
APPUI, LINTEAU = 2.45, 4.20                         # fenêtres : bas et haut
X_LIGNE = 1.67                                      # la ligne de lumière, le long de la caisse


# ------------------------------------------------------------------ LES MATIÈRES (gris de sommet)
def biseau(n):
    return max(0.0, 1 - max(abs(n.x), abs(n.y), abs(n.z)))


def fonte(base=.50):
    """fonte : sombre, plus claire dessus, les bords biseautés usés"""
    return lambda p, n: base * (1 + .34 * max(n.z, 0) - .30 * max(-n.z, 0) + .04 * (p.z - 2.5)) + 1.55 * biseau(n) * (.5 + .5 * max(n.z, 0))


def tube(base=.44, eclat=.46):
    """un cylindre couché : un reflet de chaque côté du dessus, un rien de lumière du sol dessous"""
    def g(p, n):
        a = abs(math.atan2(n.x, n.z))
        return base + eclat * math.exp(-((a - .60) / .30) ** 2) + .08 * max(n.z, 0) + .10 * math.exp(-((a - 2.35) / .35) ** 2) - .10 * math.exp(-((a - 1.7) / .35) ** 2)
    return g


def pot(base=.50, eclat=.45):
    """tourné autour d'une verticale : un reflet debout sur chaque flanc, vers l'avant"""
    def g(p, n):
        a = math.atan2(abs(n.x), -n.y)
        return base + eclat * math.exp(-((a - .95) / .42) ** 2) + .22 * max(n.z, 0) - .22 * max(-n.z, 0)
    return g


def uni(k):
    return lambda p, n: k


class Lot:
    def __init__(self, ton):
        self.v, self.f, self.c, self.l, self.ton = [], [], [], [], ton

    def bm(self, b, lisse=False, ton=None, dehors=None):
        ton = ton or self.ton
        ton = uni(ton) if isinstance(ton, (int, float)) else ton
        bmesh.ops.triangulate(b, faces=b.faces[:])
        if dehors is None:
            bmesh.ops.recalc_face_normals(b, faces=b.faces[:])
        else:
            for f in b.faces:
                f.normal_update()
                if f.normal.dot(dehors(f.calc_center_median()) if callable(dehors) else Vector(dehors)) < 0:
                    f.normal_flip()
        b.normal_update()
        b.verts.index_update()
        n = len(self.v)
        self.v += [tuple(v.co) for v in b.verts]
        for f in b.faces:
            self.f.append([n + v.index for v in f.verts])
            doux = lisse and f.smooth
            self.l.append(doux)
            for v in f.verts:                       # (sur une face lisse, la normale du sommet : sinon la couleur elle-même fait des facettes)
                g = max(.02, min(1, ton(v.co, v.normal if doux else f.normal)))
                self.c.append((g, g, g))
        b.free()

    # -------------------------------------------------------------- formes
    def anneaux(self, A, lisse=True, bouts=(True, True), ton=None, ferme=True, dehors=None):
        """une peau tendue sur des anneaux ; bouts : les deux fermetures ; ferme=False : des bandes ouvertes"""
        b = bmesh.new()
        R = [[b.verts.new(p) for p in a] for a in A]
        n = len(A[0])
        for P, Q in zip(R, R[1:]):
            for i in range(n if ferme else n - 1):
                P0, P1, Q1, Q0 = P[i], P[(i + 1) % n], Q[(i + 1) % n], Q[i]
                q = [P0, P1, Q1, Q0]
                if (P0.co - P1.co).length < 1e-5:
                    q = [P0, Q1, Q0]
                elif (Q0.co - Q1.co).length < 1e-5:
                    q = [P0, P1, Q0]
                b.faces.new(q).smooth = True
        for ok, a in zip(bouts, (A[0], A[-1])):
            if ok:
                b.faces.new([b.verts.new(p) for p in a])
        if any(bouts):                              # (couvercles soudés le temps d'orienter, puis ressortis : arête vive)
            bmesh.ops.recalc_face_normals(b, faces=b.faces[:])
            m = sum((v.co for v in b.verts), Vector()) / len(b.verts)
            dehors = dehors or (lambda c, m=m: c - m)
            for f in b.faces:
                if len(f.verts) == n and not f.smooth:
                    f.normal_update()
        self.bm(b, lisse, ton, dehors)

    def tourne_y(self, prof, x=0, z=AXE, n=24, ton=None, lisse=True, bouts=(False, False), dehors=None, a0=0):
        """tourné autour d'une horizontale (axe y) : prof = (rayon, y)... Une arête vive = le même rayon répété dans deux appels"""
        A = [[(x + r * math.sin(a0 + 2 * PI * i / n), y, z + r * math.cos(a0 + 2 * PI * i / n)) for i in range(n)] for r, y in prof]
        self.anneaux(A, lisse, bouts, ton, dehors=dehors or (lambda c: (c - Vector((x, c.y, z)))))

    def disque_y(self, y, r1, r0=0, x=0, z=AXE, n=24, ton=None, avant=-1, a0=0):
        """un disque ou une couronne à plat, face à l'avant (-y)"""
        def rond(r):
            return [(x + r * math.sin(a0 + 2 * PI * i / n), y, z + r * math.cos(a0 + 2 * PI * i / n)) for i in range(n)]
        if r0 > 0:
            self.anneaux([rond(r1), rond(r0)], False, (False, False), ton, dehors=(0, avant, 0))
        else:
            b = bmesh.new()
            b.faces.new([b.verts.new(p) for p in rond(r1)])
            self.bm(b, False, ton, (0, avant, 0))

    def tour(self, x, y, prof, n=14, ton=None, haut=False):
        """tourné autour d'une verticale : prof = (rayon, z)..., ouvert en bas ; haut : fermé en haut"""
        A = [[(x + r * math.cos(2 * PI * i / n), y + r * math.sin(2 * PI * i / n), z) for i in range(n)] for r, z in prof]
        self.anneaux(A, True, (False, haut), ton or pot(), dehors=lambda c, m=Vector((x, y, sum(z for r, z in prof) / len(prof))): c - m)

    def prisme(self, poly, a, b, axe="y", ton=None, bouts=(True, True), lisse=False):
        q = (lambda p, t: (p[0], t, p[1])) if axe == "y" else (lambda p, t: (t, p[0], p[1]))
        self.anneaux([[q(p, a) for p in poly], [q(p, b) for p in poly]], lisse, bouts, ton)

    def bloc(self, x0, x1, y0, y1, z0, z1, e=.05, ton=None, bouts=(True, True)):
        """une boîte aux quatre longues arêtes biseautées (e = 0 : vives)"""
        x0, x1 = min(x0, x1), max(x0, x1)
        P = [(x0, z0), (x1, z0), (x1, z1), (x0, z1)] if e <= 0 else [(x0 + e, z0), (x1 - e, z0), (x1, z0 + e), (x1, z1 - e), (x1 - e, z1), (x0 + e, z1), (x0, z1 - e), (x0, z0 + e)]
        self.prisme(P, y0, y1, ton=ton, bouts=bouts)

    def plaque(self, pts, dehors, ton=None):
        """une face seule, tournée vers « dehors »"""
        b = bmesh.new()
        b.faces.new([b.verts.new(p) for p in pts])
        self.bm(b, False, ton, dehors)

    def flanc(self, s, x, y0, y1, z0, z1, ton=None):
        """une plaque verticale sur le flanc s (-1 ou 1)"""
        self.plaque([(s * x, y0, z0), (s * x, y1, z0), (s * x, y1, z1), (s * x, y0, z1)], (s, 0, 0), ton)

    def trait(self, pts, r, ton=None, section=None):
        """une baguette le long d'une ligne brisée ; les angles sont coupés à l'onglet"""
        S = section or SECTION
        P = [Vector(p) for p in pts]
        n = len(P)
        A = []
        for i, p in enumerate(P):
            av = (P[i] - P[i - 1]).normalized() if i else None
            ap = (P[i + 1] - P[i]).normalized() if i < n - 1 else None
            t = ((av or ap) + (ap or av)).normalized()
            d = ap or av
            if i == 0:
                u = d.cross(Vector((0, 0, 1)))
                if u.length < .2:
                    u = d.cross(Vector((0, 1, 0)))
                u.normalize()
            else:                                    # la section suit la ligne sans se tordre
                u = (u - t * u.dot(t)).normalized()
            w = t.cross(u).normalized() if i else d.cross(u).normalized()
            m = 1 / max(t.dot(d), .5)
            A.append([p + (u * a + w * b) * r * min(m, 1.5) for a, b in S])
        b = bmesh.new()
        R = [[b.verts.new(q) for q in a] for a in A]
        for X, Y in zip(R, R[1:]):
            for j in range(len(S)):
                b.faces.new((X[j], X[(j + 1) % len(S)], Y[(j + 1) % len(S)], Y[j]))
        for a in (R[0], R[-1]):
            b.faces.new(a)
        self.bm(b, False, ton)

    def objet(self, nom, mat):
        me = bpy.data.meshes.new(nom)
        me.from_pydata(self.v, [], self.f)
        at = me.color_attributes.new(ATTR, "BYTE_COLOR", "CORNER")
        at.data.foreach_set("color_srgb", [x for c in self.c for x in (*c, 1.0)])
        for p, l in zip(me.polygons, self.l):
            p.use_smooth = l
        me.materials.append(mat)
        o = bpy.data.objects.new(nom, me)
        bpy.context.scene.collection.objects.link(o)
        return o


CARRE = [(1, 1), (-1, 1), (-1, -1), (1, -1)]


def corps():
    return Lot(fonte())


def laiton():
    return Lot(lambda p, n: .74 + .26 * max(n.z, 0) - .30 * max(-n.z, 0) + .8 * biseau(n))


def lumiere():
    return Lot(uni(1.0))


def cote(f):
    for s in (-1, 1):
        f(s)


def petite_roue(c, s, x, y, z, r, n=10, dos=False):
    """une roue de bogie, pleine : bandage clair, voile sombre ; dos : fermée aussi derrière (pas sur les wagons : une couche de plus à voir à travers)"""
    R = lambda q, X: [(s * X, y + q * math.sin(2 * PI * i / n), z + q * math.cos(2 * PI * i / n)) for i in range(n)]
    c.anneaux([R(r, x - .14), R(r, x)], True, (False, False), ton=uni(.34), dehors=lambda p: p - Vector((p.x, y, z)))
    c.anneaux([R(r, x), R(r * .74, x)], False, (False, False), ton=uni(.92), dehors=(s, 0, 0))
    b = bmesh.new()
    b.faces.new([b.verts.new(p) for p in R(r * .74, x - .02)])
    c.bm(b, False, .30, (s, 0, 0))
    if dos:
        b = bmesh.new()
        b.faces.new([b.verts.new(p) for p in R(r, x - .14)])
        c.bm(b, False, .16, (-s, 0, 0))


# ------------------------------------------------------------------ LA LOCOMOTIVE
def proue():
    """le chasse-pierres à lames, la traverse de tête, le pont avant (le siège)"""
    c, t = corps(), lumiere()
    # le chasse-pierres : un coin sombre, et neuf lames claires devant, de la pointe à la traverse
    b = bmesh.new()
    N, BG, BD, HG, HD = (b.verts.new(p) for p in ((0, .10, .22), (-1.40, 1.24, .22), (1.40, 1.24, .22), (-1.26, 1.24, 1.12), (1.26, 1.24, 1.12)))
    for q in ((N, BG, HG), (N, HD, BD), (N, HG, HD), (BG, BD, HD, HG), (N, BD, BG)):
        b.faces.new(q)
    c.bm(b, False, .16)
    for i in range(9):
        u = (i - 4) / 4
        c.trait([(1.40 * u, abs(u) * 1.16 + .10, .26), (1.33 * u, 1.16, 1.12)], .062, ton=lambda p, n: .50 + .30 * max(n.z, 0) + .22 * max(-n.y, 0), section=CARRE)
    c.bloc(-1.74, 1.74, 1.14, 1.50, 1.06, PONT, .07, fonte(.60))
    c.bloc(-1.56, 1.56, 1.50, Y_FUMEE + .1, 1.24, PONT - .01, 0, fonte(.52), bouts=(False, False))
    c.bloc(-.92, .92, 1.50, Y_FUMEE, .74, 1.24, 0, fonte(.30), bouts=(False, False))
    # la lumière : le V au ras du rail, et le début de la ligne qui file le long de la caisse
    t.trait([(-1.60, 1.24, .20), (0, -.04, .20), (1.60, 1.24, .20)], .046)
    t.trait([(-X_LIGNE, Y_FUMEE, PONT - .06), (-X_LIGNE - .08, 1.12, PONT - .06), (X_LIGNE + .08, 1.12, PONT - .06), (X_LIGNE, Y_FUMEE, PONT - .06)], .040)
    return {"Corps": c, "Traits": t}


def cinq(l, y, z, h, ep=.05):
    """un « 5 » en relief, vu de face : le numéro de la machine (celui de la lame)"""
    a, e = h * .30, h * .085
    for p, q in (((a, h / 2), (-a, h / 2)), ((-a, h / 2), (-a, .06 * h)), ((-a, .06 * h), (a, .06 * h)), ((a, .06 * h), (a, -h / 2)), ((a, -h / 2), (-a, -h / 2))):
        x0, x1, z0, z1 = min(p[0], q[0]) - e, max(p[0], q[0]) + e, min(p[1], q[1]) - e, max(p[1], q[1]) + e
        l.plaque([(x0, y, z + z0), (x1, y, z + z0), (x1, y, z + z1), (x0, y, z + z1)], (0, -1, 0), 1.0)


def chaudiere():
    """boîte à fumée et sa porte, cheminée évasée, chaudière cerclée, cloche, dôme, cylindres, bogie avant"""
    c, l, t = corps(), laiton(), lumiere()
    # --- la fonte
    c.tourne_y([(R_FUMEE, Y_FUMEE + .06), (R_FUMEE, Y_CHAUD)], ton=tube(.42, .50))
    c.tourne_y([(R_FUMEE, Y_CHAUD), (R_CHAUD, Y_CHAUD + .10)], ton=uni(.30))
    c.tourne_y([(R_CHAUD, Y_CHAUD + .05), (R_CHAUD, Y_CAB)], ton=tube(.46, .54))
    c.tourne_y([(R_FUMEE - .08, Y_FUMEE), (R_FUMEE, Y_FUMEE + .06)], ton=uni(.80), dehors=lambda p: Vector((p.x, -1, p.z - AXE)))
    c.disque_y(Y_FUMEE, R_FUMEE - .08, .84, ton=uni(.46))
    porte = lambda p, n: .50 + .34 * max(n.z, 0) - .16 * max(-n.z, 0) + .10 * abs(n.x)      # la porte bombée
    c.anneaux([[(r * math.sin(2 * PI * i / 20), y, AXE + r * math.cos(2 * PI * i / 20)) for i in range(20)] for r, y in ((.86, Y_FUMEE), (.80, Y_FUMEE - .08), (.46, Y_FUMEE - .17))],
              True, (False, True), ton=porte, dehors=lambda p: Vector((p.x * .5, -1, (p.z - AXE) * .5)))
    c.bloc(-.98, .98, Y_FUMEE + .05, Y_CAB, 1.12, 2.10, 0, fonte(.30), bouts=(True, False))              # le châssis
    ch = 3.62                                        # la cheminée évasée : LA signature de la silhouette
    c.tour(0, ch, [(.60, 4.08), (.46, 4.22), (.40, 4.72), (.93, 5.42)], 16, pot(.42, .52))
    c.tour(0, ch, [(.97, 5.62), (.72, 5.94)], 16, pot(.46, .46))
    c.plaque([(.70 * math.cos(2 * PI * i / 16), ch + .70 * math.sin(2 * PI * i / 16), 5.92) for i in range(16)], (0, 0, 1), .06)
    c.bloc(-.42, .42, Y_FUMEE - .30, Y_FUMEE + .36, 4.10, 4.96, .06, fonte(.54))                           # la caisse du fanal
    c.prisme([(-.52, 4.94), (.52, 4.94), (.30, 5.12), (-.30, 5.12)], Y_FUMEE - .36, Y_FUMEE + .42, ton=fonte(.66))

    def f(s):
        c.bloc(s * 1.00, s * 1.62, Y_FUMEE + .05, Y_CAB, 2.00, 2.14, 0, fonte(.58), bouts=(True, False))     # le tablier
        c.flanc(s, .99, Y_CHAUD + .2, Y_CAB, 1.2, 2.0, .20)
        x = s * 1.30                                 # le cylindre
        c.tourne_y([(.45, Y_FUMEE + .12), (.45, Y_FUMEE + 1.34)], x, 1.10, 14, tube(.42, .50))
        c.disque_y(Y_FUMEE + .12, .45, x=x, z=1.10, n=14, ton=.40)
        c.disque_y(Y_FUMEE + 1.34, .45, x=x, z=1.10, n=14, ton=.24, avant=1)
        c.bloc(s * .98, s * 1.58, Y_FUMEE + .22, Y_FUMEE + 1.24, 1.50, 2.00, 0, fonte(.44))
        for y in (3.10, 4.18):
            petite_roue(c, s, 1.30, y, .46, .44, dos=True)
        # --- le laiton
        l.anneaux([[(x + r * math.sin(2 * PI * i / 12), y, 1.10 + r * math.cos(2 * PI * i / 12)) for i in range(12)] for r, y in ((.33, Y_FUMEE + .11), (.24, Y_FUMEE + .03))], True, (False, True),
                  dehors=lambda p: Vector(((p.x - x) * .5, -1, (p.z - 1.10) * .5)))
        l.trait([(s * 1.19, Y_CHAUD + .1, AXE + .34), (s * 1.19, Y_CAB, AXE + .34)], .034, section=CARRE)     # la main courante
        # --- la lumière : la ligne monte sur le tablier et file jusqu'à la cabine
        t.trait([(s * X_LIGNE, Y_FUMEE, PONT - .06), (s * X_LIGNE, Y_FUMEE + .22, 2.07), (s * X_LIGNE, Y_CAB, 2.07)], .040)
    cote(f)
    for y, r in ((Y_CHAUD - .07, R_FUMEE), (5.36, R_CHAUD), (6.40, R_CHAUD)):       # les cerclages
        l.tourne_y([(r, y - .10), (r + .055, y - .04), (r + .055, y + .04), (r, y + .10)], ton=lambda p, n, g=tube(.62, .40): g(p, n))
    l.tour(0, ch, [(.94, 5.40), (1.02, 5.46), (1.02, 5.58), (.95, 5.64)], 16, pot(.66, .40))                 # la couronne de la cheminée
    l.tour(0, ch, [(.62, 4.06), (.62, 4.16), (.47, 4.24)], 14, pot(.60, .40))
    l.tour(0, 6.00, [(.50, 3.94), (.42, 4.06), (.42, 4.66), (.32, 4.90), (.13, 5.02)], 14, pot(.62, .42), True)     # le dôme
    l.tour(0, 4.92, [(.36, 4.20), (.31, 4.28), (.24, 4.60), (.13, 4.76)], 12, pot(.66, .40), True)                  # la cloche, sur son étrier
    c.plaque([(.34 * math.cos(2 * PI * i / 12), 4.92 + .34 * math.sin(2 * PI * i / 12), 4.21) for i in range(12)], (0, 0, -1), .10)
    cote(lambda s: c.bloc(s * .36, s * .46, 4.84, 5.00, 3.90, 4.72, 0, fonte(.50)))
    c.bloc(-.46, .46, 4.84, 5.00, 4.72, 4.82, 0, fonte(.62))
    l.disque_y(Y_FUMEE - .315, .47, .34, z=4.54, n=16, ton=.95)                                             # la bague du fanal
    cinq(l, Y_FUMEE - .185, AXE, .74)
    t.disque_y(Y_FUMEE - .012, 1.04, .95, n=24)                                                             # le rond de la boîte à fumée
    return {"Corps": c, "Laiton": l, "Traits": t}


def arche(y0, y1, z0, z1, h, n=6):
    """le contour (y, z) d'une baie en plein cintre aplati"""
    m, r = (y0 + y1) / 2, (y1 - y0) / 2
    return [(y0, z0), (y1, z0)] + [(m + r * math.cos(PI * i / n), z1 - h + h * math.sin(PI * i / n)) for i in range(n + 1)]


def cadre(l, s, x, dedans, e, ton):
    """un cadre plat autour d'une baie : la même forme, plus grande de e"""
    m = [sum(p[i] for p in dedans) / len(dedans) for i in (0, 1)]
    dehors = []
    n = len(dedans)
    for i, p in enumerate(dedans):
        a, b = Vector(dedans[i - 1]), Vector(dedans[(i + 1) % n])
        q = Vector(p)
        u, v = (q - a), (b - q)
        u = u.normalized() if u.length > 1e-6 else v.normalized()
        v = v.normalized() if v.length > 1e-6 else u
        nu, nv = Vector((u.y, -u.x)), Vector((v.y, -v.x))
        k = (nu + nv).normalized()
        dehors.append(q + k * e / max(k.dot(nu), .5))
    if (dehors[0] - Vector(m)).length < (Vector(dedans[0]) - Vector(m)).length:
        dehors = [Vector(p) * 2 - q for p, q in zip(dedans, dehors)]
    l.anneaux([[(s * x, p[0], p[1]) for p in dehors], [(s * x, p[0], p[1]) for p in dedans]], False, (False, False), ton=ton, dehors=(s, 0, 0))


BAIE = arche(7.12, 8.42, 3.42, 4.70, .22)            # la fenêtre de la cabine
FOYER = arche(6.98, 8.56, 1.98, 3.02, .52, 8)        # la gueule du foyer : l'arche grillagée du couteau, en grand


def toit(larg, z0, z1, m=8):
    return [(larg * math.cos(PI * i / m), z0 + (z1 - z0) * math.sin(PI * i / m)) for i in range(m + 1)]


def cabine():
    c, t = corps(), lumiere()
    x, y0, y1, zb, zh = 1.68, Y_CAB, Y_FIN - .12, 1.50, 5.06
    c.bloc(-1.02, 1.02, y0, y1, 1.02, zb, 0, fonte(.28))
    c.bloc(-x, x, y0, y1, zb, zh, .08, lambda p, n: fonte(.44)(p, n) + (.10 if n.z < -.9 else 0))

    def f(s):
        # la baie et le foyer : des cadres clairs posés sur le flanc
        cadre(c, s, x + .035, BAIE, .10, .92)
        cadre(c, s, x + .035, FOYER, .12, .86)
        c.flanc(s, x + .03, y0 + .10, y1 - .10, 3.20, 3.27, .80)                          # une moulure entre les deux
        for y in (7.33, 7.63, 7.91, 8.21):                                                 # les barreaux du foyer
            h = 2.50 + .52 * math.sqrt(max(0, 1 - ((y - 7.77) / .79) ** 2))
            c.flanc(s, x + .045, y - .045, y + .045, 1.98, h, .22)
        t.plaque([(s * (x + .02), p[0], p[1]) for p in FOYER], (s, 0, 0))
        t.trait([(s * (X_LIGNE + .05), y0, 1.56), (s * (X_LIGNE + .05), y1, 1.56)], .040)
    cote(f)
    # le dos : ouvert sur la lueur du foyer, comme une vraie cabine (c'est la dernière chose qu'on voit partir)
    porte = arche(-.62, .62, 1.72, 4.40, .34)
    t.plaque([(p[0], y1 + .012, p[1]) for p in porte], (0, 1, 0), lambda p, n: 1.0 - .50 * max(0, (p.z - 1.72) / 2.7))
    for a, b in ((-.74, -.62), (.62, .74)):
        c.plaque([(a, y1 + .02, 1.60), (b, y1 + .02, 1.60), (b, y1 + .02, 4.10), (a, y1 + .02, 4.10)], (0, 1, 0), .90)
    c.plaque([(-.74, y1 + .02, 1.60), (.74, y1 + .02, 1.60), (.74, y1 + .02, 1.72), (-.74, y1 + .02, 1.72)], (0, 1, 0), .90)
    c.plaque([(-1.55, y1 + .02, 3.16), (-.74, y1 + .02, 3.16), (-.74, y1 + .02, 3.25), (-1.55, y1 + .02, 3.25)], (0, 1, 0), .80)
    c.plaque([(.74, y1 + .02, 3.16), (1.55, y1 + .02, 3.16), (1.55, y1 + .02, 3.25), (.74, y1 + .02, 3.25)], (0, 1, 0), .80)
    # le toit : épais, bombé, il déborde
    T = toit(1.94, 5.08, 5.66)
    c.anneaux([[(p[0], y, p[1]) for p in T] for y in (y0 - .42, Y_FIN)], True, (False, False), ferme=False, dehors=lambda p: Vector((p.x * .3, 0, 1)),
              ton=lambda p, n: .56 + .34 * math.exp(-((abs(math.atan2(n.x, n.z)) - .42) / .22) ** 2))
    for y, v in ((y0 - .42, -1), (Y_FIN, 1)):
        c.plaque([(p[0], y, p[1]) for p in T], (0, v, 0), .40)
    c.plaque([(-1.94, y0 - .42, 5.08), (1.94, y0 - .42, 5.08), (1.94, Y_FIN, 5.08), (-1.94, Y_FIN, 5.08)], (0, 0, -1), .20)
    cote(lambda s: c.flanc(s, 1.945, y0 - .42, Y_FIN, 5.02, 5.14, .95))
    return {"Corps": c, "Traits": t}


def vitre_cabine():
    c = lumiere()
    chaud = lambda p, n: .78 + .22 * (p.z - 3.4) / 1.3
    cote(lambda s: c.plaque([(s * 1.70, p[0], p[1]) for p in BAIE], (s, 0, 0), chaud))
    cote(lambda s: c.plaque([(s * 1.16, Y_CAB - .012, 3.72), (s * 1.50, Y_CAB - .012, 3.72), (s * 1.50, Y_CAB - .012, 4.62), (s * 1.00, Y_CAB - .012, 4.62), (s * 1.00, Y_CAB - .012, 4.05)], (0, -1, 0), .9))
    return {"": c}


def roue():
    """un essieu : deux roues pleines à cinq rayons (celles du couteau), centré sur l'axe"""
    c = Lot(uni(1.0))
    n = 20

    def f(s):
        R = lambda q, X: [(s * X, q * math.sin(2 * PI * i / n), q * math.cos(2 * PI * i / n)) for i in range(n)]
        x = X_ROUE + .10
        c.anneaux([R(R_ROUE, x - .24), R(R_ROUE, x)], True, (False, False), ton=.45, dehors=lambda p: p - Vector((p.x, 0, 0)))      # le bandage
        c.anneaux([R(R_ROUE, x), R(R_ROUE - .17, x)], False, (False, False), ton=1.0, dehors=(s, 0, 0))
        c.anneaux([R(R_ROUE - .17, x), R(R_ROUE - .17, x - .10)], False, (False, False), ton=.28, dehors=lambda p: Vector((0, -p.y, -p.z)))
        b = bmesh.new()
        b.faces.new([b.verts.new(p) for p in R(R_ROUE - .16, x - .10)])
        c.bm(b, False, .13, (s, 0, 0))                # le fond, sombre : les rayons se découpent dessus
        b = bmesh.new()
        b.faces.new([b.verts.new(p) for p in R(R_ROUE, x - .24)])
        c.bm(b, False, .16, (-s, 0, 0))               # l'arrière : vue de dessous (victime en l'air), la roue d'en face n'était qu'un arc
        for i in range(5):
            a = PI / 2 + 2 * PI * i / 5
            u, v = Vector((0, math.cos(a), math.sin(a))), Vector((0, -math.sin(a), math.cos(a)))
            p, q = u * .14, u * (R_ROUE - .15)
            X0, X1 = Vector((s * (x - .10), 0, 0)), Vector((s * (x - .02), 0, 0))
            c.plaque([X1 + p + v * .10, X1 + q + v * .075, X1 + q - v * .075, X1 + p - v * .10], (s, 0, 0), .84)
            for w in (1, -1):
                c.plaque([X0 + p + v * .10 * w, X0 + q + v * .075 * w, X1 + q + v * .075 * w, X1 + p + v * .10 * w], tuple(v * w), .40)
        h = [(.21 * math.sin(2 * PI * i / 8), .21 * math.cos(2 * PI * i / 8)) for i in range(8)]
        c.anneaux([[(s * (x - .04), *p) for p in h], [(s * (x + .04), *p) for p in h]], False, (False, True), ton=1.0, dehors=lambda p: p - Vector((s * (x - .2), 0, 0)))
    cote(f)
    return {"": c}


def bielle():
    t = lumiere()
    d = (ROUES[1] - ROUES[0]) / 2

    def f(s):
        x = X_ROUE + .22
        n = 8
        # une barre et deux têtes rondes, d'un seul tenant
        t.bloc(s * (x - .05), s * (x + .05), -d, d, -.075, .075, 0)
        for y in (-d, d):
            R = lambda X: [(s * X, y + .17 * math.sin(2 * PI * i / n), .17 * math.cos(2 * PI * i / n)) for i in range(n)]
            t.anneaux([R(x - .06), R(x + .07)], False, (False, True), ton=1.0, dehors=lambda p, y=y: p - Vector((s * (x - .3), y, 0)))
    cote(f)
    return {"": t}


def phare():
    c = lumiere()
    n = 14
    R = lambda r, y: [(r * math.sin(2 * PI * i / n), y, 4.54 + r * math.cos(2 * PI * i / n)) for i in range(n)]
    c.anneaux([R(.35, Y_FUMEE - .31), R(.30, Y_FUMEE - .38), R(.14, Y_FUMEE - .42)], True, (False, True), dehors=lambda p: Vector((p.x, -1, p.z - 4.54)))
    return {"": c}


# ------------------------------------------------------------------ LES WAGONS : une moitié, de y = 0 (l'attelage) à 3,5 (le milieu)
BOUT = .22
FENETRES = ((.58, 1.72), (2.06, 3.20))


def moitie(fenetres, balcon=False):
    c, t = corps(), lumiere()
    x = W_LARG
    y0 = .92 if balcon else BOUT                     # (la queue a un balcon)

    def f(s):
        # sous les fenêtres : des planches debout, une claire, une sombre
        n = 6 if balcon else 7
        for i in range(n):
            a, b = y0 + (3.5 - y0) * i / n, y0 + (3.5 - y0) * (i + 1) / n
            c.flanc(s, x, a, b, W_PLANCHER, APPUI - .12, .60 if i % 2 else .46)
        c.flanc(s, x + .05, y0, 3.5, APPUI - .14, APPUI, 1.0)                              # la ceinture
        c.plaque([(s * x, y0, APPUI), (s * (x + .05), y0, APPUI), (s * (x + .05), 3.5, APPUI), (s * x, 3.5, APPUI)], (0, 0, 1), 1.0)
        bords = [y0] + [y for q in fenetres for y in q] + [3.5]
        for a, b in zip(bords[::2], bords[1::2]):
            if b - a > .01:
                c.flanc(s, x, a, b, APPUI, LINTEAU, .62)
        for a, b in fenetres:                        # (le haut des fenêtres est coupé en biais : une voiture d'autrefois)
            for y, v in ((a, .26), (b, -.26)):
                c.plaque([(s * x, y, LINTEAU), (s * x, y + v, LINTEAU), (s * x, y, LINTEAU - .26)], (s, 0, 0), .62)
        c.flanc(s, x, y0, 3.5, LINTEAU, W_HAUT + .02, .40)                                 # le bandeau
        c.flanc(s, x - .02, BOUT, 3.5, W_PLANCHER - .34, W_PLANCHER, .30)                  # le longeron
        for y in (1.05, 2.05):
            petite_roue(c, s, 1.36, y, .46, .45, 9)
        c.flanc(s, 1.40, .52, 2.58, .40, .56, .60)
        # la lumière : une ligne au ras du plancher, une sous le toit
        t.trait([(s * (x + .02), 3.5, W_PLANCHER - .02), (s * (x + .02), BOUT, W_PLANCHER - .02)], .034)
    cote(f)
    # le bout : un mur, une porte
    c.plaque([(-x, y0, W_PLANCHER), (x, y0, W_PLANCHER), (x, y0, W_HAUT), (-x, y0, W_HAUT)], (0, -1, 0), .42)
    c.plaque([(-.46, y0 - .02, W_PLANCHER), (.46, y0 - .02, W_PLANCHER), (.46, y0 - .02, 3.95), (-.46, y0 - .02, 3.95)], (0, -1, 0), .64)
    # le toit bombé et son lanterneau
    H = [(-1.88, W_HAUT - .02), (-1.84, W_HAUT + .12), (-1.45, W_HAUT + .32), (-.80, W_HAUT + .46)]
    clair = lambda p, n: .52 + .34 * max(n.z, 0) ** 2 + .25 * (abs(n.x) > .9)
    for s in (-1, 1):
        c.anneaux([[(-s * p[0], y, p[1]) for p in H] for y in (0, 3.5)], True, (False, False), ton=clair, ferme=False, dehors=(s * .6, 0, 1))
        c.flanc(s, .80, .50, 3.5, W_HAUT + .44, 5.56, .50)
    c.plaque([(-.92, .42, 5.56), (.92, .42, 5.56), (.92, 3.5, 5.56), (-.92, 3.5, 5.56)], (0, 0, 1), .92)
    cote(lambda s: c.flanc(s, .92, .42, 3.5, 5.50, 5.60, .95))
    c.plaque([(-.80, .50, W_HAUT + .44), (.80, .50, W_HAUT + .44), (.80, .50, 5.56), (-.80, .50, 5.56)], (0, -1, 0), .44)
    c.plaque([(p[0], 0, p[1]) for p in H] + [(-p[0], 0, p[1]) for p in reversed(H)], (0, -1, 0), .36)
    if balcon:
        c.plaque([(-x, BOUT, W_PLANCHER), (x, BOUT, W_PLANCHER), (x, y0, W_PLANCHER), (-x, y0, W_PLANCHER)], (0, 0, 1), .56)
        c.plaque([(-x, BOUT, W_PLANCHER - .34), (x, BOUT, W_PLANCHER - .34), (x, BOUT, W_PLANCHER), (-x, BOUT, W_PLANCHER)], (0, -1, 0), .44)
        for u in (-1.62, -1.08, -.54, 0, .54, 1.08, 1.62):                                # la rambarde
            c.trait([(u, BOUT + .04, W_PLANCHER), (u, BOUT + .04, 2.42)], .034, .70, CARRE)
        cote(lambda s: c.trait([(s * 1.64, y0 - .02, W_PLANCHER), (s * 1.64, y0 - .02, W_HAUT)], .05, .70, CARRE))
        t.trait([(-x, y0, 2.45), (-x, BOUT, 2.45), (x, BOUT, 2.45), (x, y0, 2.45)], .036)
        (a, b), = fenetres                            # SA fenêtre, la seule du train qui a un cadre de lumière

        def g(s):
            X = s * (x + .03)
            t.trait([(X, a, APPUI + .02), (X, a, LINTEAU - .26), (X, a + .26, LINTEAU), (X, b - .26, LINTEAU), (X, b, LINTEAU - .26), (X, b, APPUI + .02)], .036)
        cote(g)
    else:
        c.bloc(-.16, .16, -.02, BOUT, W_PLANCHER - .30, W_PLANCHER - .08, 0)                # l'attelage
    return {"Corps": c, "Traits": t}


def vitres():
    c = lumiere()
    chaud = lambda p, n: .74 + .26 * (p.z - APPUI) / (LINTEAU - APPUI)
    e = .26

    def f(s):
        X = s * (W_LARG - .03)
        for a, b in FENETRES:
            c.plaque([(X, a, APPUI), (X, b, APPUI), (X, b, LINTEAU - e), (X, b - e, LINTEAU), (X, a + e, LINTEAU), (X, a, LINTEAU - e)], (s, 0, 0), chaud)
        c.flanc(s, .81, .74, 3.5, W_HAUT + .60, 5.46, .9)                                   # les petites vitres du lanterneau, d'un trait
    cote(f)
    return {"": c}


def lanternes():
    c = lumiere()
    cote(lambda s: c.tour(s * 1.36, BOUT - .02, [(.03, 2.55), (.20, 2.62), (.25, 2.85), (.20, 3.10), (.03, 3.22)], 8, uni(1.0), True))
    return {"": c}


# ------------------------------------------------------------------ LA VOIE
def rails():
    """longueur 1 : étirés par le code"""
    c = Lot(lambda p, n: .80 + .20 * max(n.z, 0))
    for s in (-1, 1):
        q = s * 1.60
        c.prisme([(q - .10, 0), (q + .10, 0), (q + .045, .15), (q - .045, .15)], -.5, .5)
    return {"": c}


def traverse():
    c = Lot(lambda p, n: .80 + .20 * max(n.z, 0))
    c.anneaux([[(-2.10, -.24, -.10), (2.10, -.24, -.10), (2.10, .24, -.10), (-2.10, .24, -.10)],
               [(-2.02, -.17, 0), (2.02, -.17, 0), (2.02, .17, 0), (-2.02, .17, 0)]], lisse=False)
    return {"": c}


PIECES = {"Loco_Proue": proue, "Loco_Chaudiere": chaudiere, "Loco_Cabine": cabine, "Loco_Roue": roue, "Loco_Bielle": bielle, "Loco_Phare": phare,
          "Loco_Vitre": vitre_cabine, "Wagon": lambda: moitie(FENETRES), "Wagon_Vitres": vitres,
          "Queue": lambda: moitie(((1.10, 3.42),), True), "Queue_Lanternes": lanternes, "Rails": rails, "Traverse": traverse}


def main():
    for o in list(bpy.context.scene.objects):
        bpy.data.objects.remove(o, do_unlink=True)
    mat = bpy.data.materials.new("LastTrain_Blanc")
    mat.use_nodes = True
    next(n for n in mat.node_tree.nodes if n.type == "BSDF_PRINCIPLED").inputs["Base Color"].default_value = (1, 1, 1, 1)
    fiche, N, objs = {"repere": "Blender : -Y l'avant du train, +Z le haut, 1 = 1 stud. Dans le jeu : (-x, z, y).", "objets": {}}, {}, []
    for nom, f in PIECES.items():
        for suffixe, lot in f().items():
            q = nom + ("_" + suffixe if suffixe else "")
            o = lot.objet(q, mat)
            objs.append(o)
            N[q] = len(lot.f)
            fiche["objets"][q] = {"triangles": len(lot.f), "min": [round(min(v[i] for v in lot.v), 3) for i in range(3)], "max": [round(max(v[i] for v in lot.v), 3) for i in range(3)]}
            nul = sum(1 for p in o.data.polygons if p.area < 1e-7)
            print("  %-22s %5d triangles%s   y %.2f à %.2f, z %.2f à %.2f, x %.2f" % (q, N[q], "  !!! %d triangles nuls" % nul if nul else "", fiche["objets"][q]["min"][1], fiche["objets"][q]["max"][1], fiche["objets"][q]["min"][2], fiche["objets"][q]["max"][2], fiche["objets"][q]["max"][0]))
    loco = sum(v for k, v in N.items() if k.startswith("Loco_")) + N["Loco_Roue"]
    wagon = 2 * (N["Wagon_Corps"] + N["Wagon_Traits"] + N["Wagon_Vitres"])
    queue = wagon // 2 + N["Queue_Corps"] + N["Queue_Traits"] + N["Queue_Lanternes"]
    special = loco + 2 * wagon + queue + N["Rails"] + 10 * N["Traverse"]
    fiche["affiches"] = {"locomotive": loco, "wagon": wagon, "dernier wagon": queue, "ALL ABOARD": loco, "END OF THE LINE": special}
    print("  wagon %d, dernier wagon %d ; ALL ABOARD %d (budget %d), END OF THE LINE %d (budget %d)" % (wagon, queue, loco, BUDGET_NORMAL, special, BUDGET_SPECIAL),
          "OK" if loco <= BUDGET_NORMAL and special <= BUDGET_SPECIAL else "!!! HORS BUDGET")
    for nom, p in {"Origine": (0, 0, 0), "Haut": (0, 0, 1), "Avant": (0, -1, 0)}.items():
        m = Lot(uni(1.0))
        c = .005
        m.bloc(p[0] - c, p[0] + c, p[1] - c, p[1] + c, p[2] - c, p[2] + c, 0)
        m.objet("Marqueur_" + nom, mat)
    with open(os.path.join(D, "fiche.json"), "w", encoding="utf-8") as h:
        json.dump(fiche, h, ensure_ascii=False, indent=1)
    for o in bpy.context.scene.objects:
        o.select_set(True)
    bpy.context.view_layer.objects.active = objs[0]
    bpy.ops.export_scene.fbx(filepath=FBX, use_selection=True, object_types={"MESH"}, use_mesh_modifiers=False, mesh_smooth_type="FACE", use_tspace=False,
                             apply_unit_scale=True, apply_scale_options="FBX_SCALE_ALL", axis_forward="-Z", axis_up="Y", path_mode="STRIP", colors_type="SRGB")
    print("EXPORT", FBX, os.path.getsize(FBX), "octets")


main()
