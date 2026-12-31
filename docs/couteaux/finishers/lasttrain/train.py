# -*- coding: utf-8 -*-
"""
SIX SHOTS : le train de lumière des finishers ALL ABOARD et END OF THE LINE (couteau LAST TRAIN, id LastTrain).
    "C:\\Program Files\\Blender Foundation\\Blender 5.3\\blender.exe" -b --factory-startup -P <ce fichier>
Livre LastTrain_Effets.fbx (ReplicatedStorage.LastTrainEffets, lu par OutilsPremium.gabarits) et fiche.json.
Repère Blender : -Y = l'avant du train, +Z = le haut, z = 0 sur le rail, 1 unité = 1 stud. Dans le jeu : (x, y, z) -> (-x, z, y).
  Locomotive : la pointe du chasse-pierres en y = 0, l'arrière en y = 9, 6 de haut. Trois tronçons (Proue, Chaudiere, Cabine).
  Wagon : y = 0 à 7. Une MOITIÉ seulement (0 à 3,5) : l'autre est la même, retournée. La queue du train est une moitié à elle (Queue).
  Chaque volume a deux pièces : « Corps » (volume bleu nuit, translucide) et « Traits » (les arêtes en lumière) : gris de sommet, teintés par
  le code. Aucune texture. Rails, Traverse, Rond, Roue et Bielle sont centrés sur l'origine.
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
BUDGET_LOCO, BUDGET_TRAIN = 3200, 8500
T = .070        # demi-épaisseur d'une arête de lumière
C = 3           # côtés d'une arête
SECTION = [(1.22 * math.cos(2 * math.pi * i / C + math.pi / 2), 1.22 * math.sin(2 * math.pi * i / C + math.pi / 2)) for i in range(C)]
PI = math.pi

# ------------------------------------------------------------------ LES COTES (en studs, train de 6 de haut)
AXE, R_FUMEE, R_CHAUD = 3.05, 1.18, 1.04            # chaudière : hauteur de l'axe, rayons
PONT = 1.50                                         # le dessus du pont avant : le siège d'ALL ABOARD
Y_PONT, Y_FUMEE, Y_CHAUD, Y_CAB, Y_FIN = 1.25, 2.95, 4.35, 6.60, 9.0
ROUES, R_ROUE, X_ROUE, MANETON = (5.35, 7.75), .98, 1.42, .52
W_PLANCHER, W_HAUT, W_LARG = 1.25, 4.60, 1.70       # wagon : plancher, haut des murs, demi-largeur
APPUI, LINTEAU = 2.45, 4.20                         # fenêtres : bas et haut


class Lot:
    """des morceaux fermés, chacun aux normales sorties, réunis en un maillage"""

    def __init__(self, gris):
        self.v, self.f, self.c, self.l, self.gris = [], [], [], [], gris

    def bm(self, b, lisse=False, k=1.0):
        bmesh.ops.triangulate(b, faces=b.faces[:])
        bmesh.ops.recalc_face_normals(b, faces=b.faces[:])
        b.verts.index_update()
        n = len(self.v)
        self.v += [tuple(v.co) for v in b.verts]
        for f in b.faces:
            self.f.append([n + v.index for v in f.verts])
            self.l.append(lisse and f.smooth)
            f.normal_update()
            for v in f.verts:
                g = max(0, min(1, self.gris(v.co, f.normal) * k))
                self.c.append((g, g, g))
        b.free()

    # -------------------------------------------------------------- formes
    def anneaux(self, A, lisse=True, bouts=True, k=1.0):
        """une peau tendue sur des anneaux (listes de points de même longueur), fermée aux deux bouts"""
        b = bmesh.new()
        R = [[b.verts.new(p) for p in a] for a in A]
        n = len(A[0])
        for P, Q in zip(R, R[1:]):
            for i in range(n):
                f = b.faces.new((P[i], P[(i + 1) % n], Q[(i + 1) % n], Q[i]))
                f.smooth = True
        if bouts:
            for a in (A[0], A[-1]):
                if (Vector(a[0]) - Vector(a[1])).length > 1e-5:
                    b.faces.new([b.verts.new(p) for p in a])
        self.bm(b, lisse, k)

    def cylindre(self, y0, y1, z, r, n=14, k=1.0):
        self.anneaux([[(r * math.sin(2 * PI * i / n), y, z + r * math.cos(2 * PI * i / n)) for i in range(n)] for y in (y0, y1)], k=k)

    def tour(self, x, y, prof, n=12, k=1.0):
        """tourné autour d'une verticale : prof = (rayon, z)..."""
        self.anneaux([[(x + r * math.cos(2 * PI * i / n), y + r * math.sin(2 * PI * i / n), z) for i in range(n)] for r, z in prof], k=k)

    def prisme(self, poly, a, b, axe="y", k=1.0, bouts=True):
        """poly extrudé : axe y -> poly = (x, z) ; axe x -> poly = (y, z)"""
        q = (lambda p, t: (p[0], t, p[1])) if axe == "y" else (lambda p, t: (t, p[0], p[1]))
        self.anneaux([[q(p, a) for p in poly], [q(p, b) for p in poly]], lisse=False, k=k, bouts=bouts)

    def boite(self, x0, x1, y0, y1, z0, z1, k=1.0, bouts=True):
        """bouts=False : ouverte aux deux bouts (là où la moitié voisine la prolonge)"""
        self.prisme([(x0, z0), (x1, z0), (x1, z1), (x0, z1)], y0, y1, k=k, bouts=bouts)

    def trait(self, pts, r=T, boucle=False, k=1.0):
        """une baguette à trois faces le long d'une ligne brisée ; les angles sont coupés à l'onglet"""
        P = [Vector(p) for p in pts]
        n = len(P)
        A = []
        for i, p in enumerate(P):
            av = (P[i] - P[i - 1]).normalized() if (i or boucle) else None
            ap = (P[(i + 1) % n] - P[i]).normalized() if (i < n - 1 or boucle) else None
            t = ((av or ap) + (ap or av)).normalized()
            d = ap or av
            if i == 0:
                u = d.cross(Vector((0, 0, 1)))
                if u.length < .2:
                    u = d.cross(Vector((0, 1, 0)))
                u.normalize()
                w = d.cross(u).normalized()
            else:                                    # la section suit la ligne sans se tordre
                u = (u - t * u.dot(t)).normalized()
                w = t.cross(u).normalized()
            m = 1 / max(t.dot(d), .5)
            A.append([p + (u * a + w * b) * r * min(m, 1.5) for a, b in SECTION])
        if boucle:
            # le premier et le dernier anneau doivent tomber juste : on refait le premier avec la section d'arrivée
            b = bmesh.new()
            R = [[b.verts.new(q) for q in a] for a in A]
            for i in range(n):
                X, Y = R[i], R[(i + 1) % n]
                s = min(range(C), key=lambda s: sum((X[j].co - Y[(j + s) % C].co).length for j in range(C)))
                for j in range(C):
                    b.faces.new((X[j], X[(j + 1) % C], Y[(j + 1 + s) % C], Y[(j + s) % C]))
            self.bm(b, False, k)
        else:
            self.anneaux(A, lisse=False, k=k)

    def cercle(self, c, r, axe, n=16, ep=T, k=1.0, a0=0.0):
        c = Vector(c)
        u, v = {"x": ((0, 1, 0), (0, 0, 1)), "y": ((1, 0, 0), (0, 0, 1)), "z": ((1, 0, 0), (0, 1, 0))}[axe]
        u, v = Vector(u), Vector(v)
        self.trait([c + (u * math.cos(a) + v * math.sin(a)) * r for a in (a0 + 2 * PI * i / n for i in range(n))], ep, True, k)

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


def corps():
    """volume : clair dessus, plus dense dessous, pour que la forme se lise même sans soleil"""
    return Lot(lambda p, n: .70 + .30 * max(n.z, 0) - .16 * max(-n.z, 0) + .02 * (p.z - 3))


def traits():
    return Lot(lambda p, n: .93 + .07 * n.z)


def cote(f):
    for s in (-1, 1):
        f(s)


# ------------------------------------------------------------------ LA LOCOMOTIVE
def proue():
    """chasse-pierres, pont avant (le siège), tampons"""
    c, t = corps(), traits()
    bas, haut = .22, PONT - .28
    # le chasse-pierres : un soc, étroit devant, large derrière
    c.anneaux([[(-.16, 0, bas), (.16, 0, bas), (.16, 0, bas + .20), (-.16, 0, bas + .20)],
               [(-1.50, Y_PONT + .1, bas), (1.50, Y_PONT + .1, bas), (1.32, Y_PONT + .1, haut), (-1.32, Y_PONT + .1, haut)]], lisse=False)
    c.boite(-1.70, 1.70, Y_PONT, Y_FUMEE, PONT - .30, PONT)
    t.trait([(-1.56, Y_PONT + .06, bas), (-.10, -.02, bas), (.10, -.02, bas), (1.56, Y_PONT + .06, bas)])
    for x in (-1.02, -.51, 0, .51, 1.02):           # les barreaux
        t.trait([(x * .14, -.02, bas + .16), (x, Y_PONT + .02, haut)], T * .8)
    t.trait([(-1.72, Y_FUMEE, PONT), (-1.72, Y_PONT, PONT), (1.72, Y_PONT, PONT), (1.72, Y_FUMEE, PONT)])
    t.trait([(-1.72, Y_PONT, PONT - .32), (1.72, Y_PONT, PONT - .32)])
    return {"Corps": c, "Traits": t}


def chaudiere():
    """boîte à fumée, cheminée évasée, chaudière, dômes, cloche, cylindres, petites roues"""
    c, t = corps(), traits()
    c.cylindre(Y_FUMEE, Y_CHAUD, AXE, R_FUMEE)
    c.cylindre(Y_CHAUD, Y_CAB, AXE, R_CHAUD)
    c.boite(-1.05, 1.05, Y_FUMEE, Y_CAB, 1.20, 2.12)                 # châssis
    # la cheminée évasée : LA signature de la silhouette
    ch = 3.62
    c.tour(0, ch, [(.44, 4.05), (.40, 4.72), (.92, 5.50), (.98, 5.66), (.72, 5.98)])
    t.cercle((0, ch, 5.56), .99, "z", 14)
    t.cercle((0, ch, 5.97), .72, "z", 12, T * .9)
    t.cercle((0, ch, 4.68), .44, "z", 10, T * .8)
    for i in range(4):
        a = PI / 4 + i * PI / 2
        x, y = math.cos(a), math.sin(a)
        t.trait([(x * .45, ch + y * .45, 4.10), (x * .42, ch + y * .42, 4.72), (x * .97, ch + y * .97, 5.52)], T * .7)
    # le fanal
    c.boite(-.44, .44, Y_FUMEE - .30, Y_FUMEE + .42, 4.12, 4.98)
    t.trait([(-.46, Y_FUMEE - .32, 4.14), (.46, Y_FUMEE - .32, 4.14), (.46, Y_FUMEE - .32, 5.00), (-.46, Y_FUMEE - .32, 5.00)], T * .8, True)
    # dômes et cloche
    c.tour(0, 4.95, [(.46, 3.95), (.46, 4.42), (.34, 4.70), (.02, 4.80)])
    t.cercle((0, 4.95, 4.40), .47, "z", 10, T * .8)
    c.tour(0, 6.02, [(.40, 3.95), (.40, 4.72), (.28, 5.00), (.02, 5.08)])
    t.cercle((0, 6.02, 4.70), .41, "z", 10, T * .8)
    # cerclages et grandes lignes ; la ligne du dessus dit « chaudière » de profil
    t.trait([(0, Y_FUMEE, AXE + R_FUMEE), (0, Y_CHAUD, AXE + R_FUMEE), (0, Y_CHAUD, AXE + R_CHAUD), (0, Y_CAB, AXE + R_CHAUD)], T * .9)
    t.cercle((0, Y_FUMEE - .02, AXE), R_FUMEE, "y", 18, T * 1.1)
    t.cercle((0, Y_FUMEE - .02, AXE), .62, "y", 12, T * .7)
    for y in (Y_CHAUD, 5.48):
        t.cercle((0, y, AXE), (R_FUMEE if y == Y_CHAUD else R_CHAUD) + .02, "y", 16, T * .8)

    def f(s):
        t.trait([(s * 1.14, Y_CHAUD, AXE + .16), (s * 1.14, Y_CAB, AXE + .16)], T * .7)        # la main courante
        c.boite(min(s * 1.05, s * 1.62), max(s * 1.05, s * 1.62), Y_CHAUD - .2, Y_CAB, 2.02, 2.14)     # le tablier
        t.trait([(s * 1.64, Y_FUMEE, PONT), (s * 1.64, Y_CHAUD - .25, PONT), (s * 1.64, Y_CHAUD - .25, 2.10), (s * 1.64, Y_CAB, 2.10)])
        c.boite(min(s * 1.05, s * 1.66), max(s * 1.05, s * 1.66), Y_FUMEE + .1, Y_FUMEE + 1.30, .72, 1.40)     # le cylindre
        t.trait([(s * 1.68, Y_FUMEE + .1, .74), (s * 1.68, Y_FUMEE + 1.30, .74), (s * 1.68, Y_FUMEE + 1.30, 1.38), (s * 1.68, Y_FUMEE + .1, 1.38)], T * .8, True)
        for y in (3.05, 4.20):                       # les petites roues
            t.cercle((s * 1.20, y, .46), .44, "x", 10, T * .8)
    cote(f)
    return {"Corps": c, "Traits": t}


def toit(larg, z0, z1, m=5):
    """un toit bombé (contour x, z)"""
    return [(larg, z0 - .12)] + [(larg * math.cos(PI * i / m), z0 + (z1 - z0) * math.sin(PI * i / m)) for i in range(m + 1)] + [(-larg, z0 - .12)]


def cabine():
    c, t = corps(), traits()
    x, y0, y1, zb, zh = 1.68, Y_CAB, Y_FIN - .12, 1.50, 5.05
    f0, f1, a, b = 7.15, 8.45, 3.25, 4.62            # la fenêtre
    c.boite(-1.05, 1.05, y0, y1, 1.10, zb)

    def f(s):
        # le mur, percé d'une fenêtre
        for (p, q, r, v) in ((y0, y1, zb, a), (y0, y1, b, zh), (y0, f0, a, b), (f1, y1, a, b)):
            c.boite(min(s * x, s * (x - .10)), max(s * x, s * (x - .10)), p, q, r, v)
        t.trait([(s * (x + .02), y0, zb), (s * (x + .02), y1, zb), (s * (x + .02), y1, zh), (s * (x + .02), y0, zh)], T, True)
        t.trait([(s * (x + .02), f0, a), (s * (x + .02), f1, a), (s * (x + .02), f1, b), (s * (x + .02), f0, b)], T * .9, True)
    cote(f)
    c.boite(-x + .1, x - .1, y0, y0 + .10, zb, zh)   # le mur avant
    c.prisme(toit(1.92, 5.10, 5.62), y0 - .42, Y_FIN)
    H = toit(1.94, 5.12, 5.64)
    for y in (y0 - .42, Y_FIN):
        t.trait([(p[0], y, p[1]) for p in H[1:-1]])
    cote(lambda s: t.trait([(s * 1.94, y0 - .42, 5.10), (s * 1.94, Y_FIN, 5.10)], T * 1.2))
    return {"Corps": c, "Traits": t}


def roue():
    """un essieu : deux roues à cinq rayons (celles du couteau), centré sur l'axe"""
    t = traits()

    def f(s):
        t.cercle((s * X_ROUE, 0, 0), R_ROUE - T, "x", 18, T * 1.15)
        t.cercle((s * X_ROUE, 0, 0), .17, "x", 6, T)
        for i in range(5):
            a = PI / 2 + 2 * PI * i / 5
            t.trait([(s * X_ROUE, .2 * math.cos(a), .2 * math.sin(a)), (s * X_ROUE, (R_ROUE - .1) * math.cos(a), (R_ROUE - .1) * math.sin(a))], T * .75, k=.86)
    cote(f)
    return {"": t}


def bielle():
    t = traits()
    d = (ROUES[1] - ROUES[0]) / 2

    def f(s):
        x = s * (X_ROUE + .20)
        t.trait([(x, -d - .16, 0), (x, d + .16, 0)], T * 1.35)
        for y in (-d, d):
            t.cercle((x, y, 0), .17, "x", 6, T * .9)
    cote(f)
    return {"": t}


def phare():
    c = Lot(lambda p, n: 1.0)
    c.cylindre(Y_FUMEE - .42, Y_FUMEE - .31, 4.56, .36, 14)
    return {"": c}


def vitre_cabine():
    c = Lot(lambda p, n: 1.0)
    cote(lambda s: c.boite(min(s * 1.60, s * 1.63), max(s * 1.60, s * 1.63), 7.15, 8.45, 3.25, 4.62))
    return {"": c}


# ------------------------------------------------------------------ LES WAGONS : une moitié, de y = 0 (l'attelage) à 3,5 (le milieu)
BOUT = .22
FENETRES = ((.62, 1.72), (2.08, 3.18))


def moitie(fenetres, balcon=False):
    c, t = corps(), traits()
    x = W_LARG
    y0 = .92 if balcon else BOUT                     # (la queue a un balcon)
    c.boite(-x, x, BOUT, 3.5, W_PLANCHER - .28, W_PLANCHER, bouts=balcon)

    def f(s):
        bords = [y0] + [y for q in fenetres for y in q] + [3.5]
        lo, hi = min(s * x, s * (x - .10)), max(s * x, s * (x - .10))
        c.boite(lo, hi, y0, 3.5, W_PLANCHER, APPUI, bouts=False)
        c.boite(lo, hi, y0, 3.5, LINTEAU, W_HAUT, bouts=False)
        for a, b in zip(bords[::2], bords[1::2]):
            c.boite(lo, hi, a, b, APPUI, LINTEAU, bouts=b < 3.5)
        X = s * (x + .02)
        for a, b in fenetres:
            t.trait([(X, a, APPUI), (X, b, APPUI), (X, b, LINTEAU), (X, a, LINTEAU)], T * .95, True)
        t.trait([(X, 3.5, W_PLANCHER - .14), (X, y0, W_PLANCHER - .14), (X, y0, W_HAUT)], T * 1.1)
        if balcon:
            t.trait([(X, y0, W_PLANCHER - .14), (X, BOUT, W_PLANCHER - .14)], T * 1.1)
            t.trait([(X, BOUT, W_PLANCHER - .14), (X, BOUT, 2.45), (X, y0, 2.45)], T * .8)          # la rambarde
        t.trait([(s * 1.86, 3.5, W_HAUT + .06), (s * 1.86, -.02, W_HAUT + .06)], T * 1.25)          # la rive du toit
        for y in (1.05, 2.05):                       # le bogie
            t.cercle((s * 1.30, y, .50), .46, "x", 10, T * .85)
        t.trait([(s * 1.32, .72, .52), (s * 1.32, 2.38, .52)], T * .8)
    cote(f)
    c.boite(-x + .1, x - .1, y0, y0 + .10, W_PLANCHER, W_HAUT)       # le mur du bout
    # toit bombé et lanterneau
    H = [(1.84, W_HAUT - .02), (1.84, W_HAUT + .10), (1.20, W_HAUT + .46), (-1.20, W_HAUT + .46), (-1.84, W_HAUT + .10), (-1.84, W_HAUT - .02)]
    c.prisme(H, 0, 3.5, bouts=False)
    c.boite(-.80, .80, .50, 3.5, W_HAUT + .46, 5.56, bouts=False)
    t.trait([(p[0], -.02, p[1] + .02) for p in H[1:-1]])
    cote(lambda s: t.trait([(s * .82, 3.5, 5.58), (s * .82, .48, 5.58), (s * .82, .48, W_HAUT + .48)], T))
    t.trait([(-.82, .48, 5.58), (.82, .48, 5.58)], T)
    if balcon:
        t.trait([(-x, BOUT, 2.45), (x, BOUT, 2.45)], T * .8)
        for u in (-.85, 0, .85):
            t.trait([(u, BOUT, W_PLANCHER), (u, BOUT, 2.45)], T * .6)
    else:
        c.boite(-.16, .16, -.02, BOUT, W_PLANCHER - .26, W_PLANCHER - .06)      # l'attelage
    return {"Corps": c, "Traits": t}


def vitres():
    c = Lot(lambda p, n: 1.0)
    for a, b in FENETRES:
        cote(lambda s: c.boite(min(s * 1.62, s * 1.65), max(s * 1.62, s * 1.65), a, b, APPUI, LINTEAU))
    return {"": c}


def lanternes():
    c = Lot(lambda p, n: 1.0)
    cote(lambda s: c.tour(s * 1.36, BOUT - .02, [(.02, 2.55), (.20, 2.62), (.25, 2.85), (.20, 3.10), (.02, 3.22)], 8))
    return {"": c}


# ------------------------------------------------------------------ LA VOIE ET LES RONDS
def rails():
    """longueur 1 : étirés par le code"""
    c = Lot(lambda p, n: .94 + .06 * n.z)
    for s in (-1, 1):
        q = s * 1.60
        c.prisme([(q - .13, 0), (q + .13, 0), (q + .05, .06), (q + .05, .15), (q - .05, .15), (q - .05, .06)], -.5, .5)
    return {"": c}


def traverse():
    c = Lot(lambda p, n: .80 + .20 * max(n.z, 0))
    c.anneaux([[(-2.10, -.24, -.10), (2.10, -.24, -.10), (2.10, .24, -.10), (-2.10, .24, -.10)],
               [(-2.02, -.17, 0), (2.02, -.17, 0), (2.02, .17, 0), (-2.02, .17, 0)]], lisse=False)
    return {"": c}


def rond():
    """un rond de vapeur joufflu, axe Y, rayon 1 : dix bosses"""
    N, M, B = 40, 6, 10
    b = bmesh.new()
    R = []
    for i in range(N):
        a = 2 * PI * i / N
        bosse = abs(math.cos(a * B / 2)) ** .7
        r = .115 + .085 * bosse + .012 * math.sin(3 * a + 1)
        g = 1.0 + .02 * math.sin(2 * a)
        R.append([b.verts.new(((g + r * math.cos(q)) * math.cos(a), r * 1.15 * math.sin(q), (g + r * math.cos(q)) * math.sin(a))) for q in (2 * PI * j / M for j in range(M))])
    for i in range(N):
        for j in range(M):
            b.faces.new((R[i][j], R[(i + 1) % N][j], R[(i + 1) % N][(j + 1) % M], R[i][(j + 1) % M])).smooth = True
    c = Lot(lambda p, n: .86 + .14 * n.z)
    c.bm(b, True)
    return {"": c}


PIECES = {"Loco_Proue": proue, "Loco_Chaudiere": chaudiere, "Loco_Cabine": cabine, "Loco_Roue": roue, "Loco_Bielle": bielle, "Loco_Phare": phare,
          "Loco_Vitre": vitre_cabine, "Wagon": lambda: moitie(FENETRES), "Wagon_Vitres": vitres,
          "Queue": lambda: moitie(((1.10, 3.42),), True), "Queue_Lanternes": lanternes, "Rails": rails, "Traverse": traverse, "Rond": rond}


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
            print("  %-22s %5d triangles%s   y %.2f à %.2f" % (q, N[q], "  !!! %d triangles nuls" % nul if nul else "", fiche["objets"][q]["min"][1], fiche["objets"][q]["max"][1]))
    loco = sum(v for k, v in N.items() if k.startswith("Loco_")) + N["Loco_Roue"]
    wagon = 2 * (N["Wagon_Corps"] + N["Wagon_Traits"] + N["Wagon_Vitres"])
    queue = wagon // 2 + N["Queue_Corps"] + N["Queue_Traits"] + N["Queue_Lanternes"]
    normal = loco + 2 * N["Rond"]
    special = loco + 2 * wagon + queue + N["Rails"] + 10 * N["Traverse"] + 2 * N["Rond"]
    fiche["affiches"] = {"locomotive": loco, "wagon": wagon, "dernier wagon": queue, "ALL ABOARD": normal, "END OF THE LINE": special}
    print("  locomotive %d (budget %d), wagon %d, dernier wagon %d ; ALL ABOARD %d, END OF THE LINE %d (budget %d)" % (loco, BUDGET_LOCO, wagon, queue, normal, special, BUDGET_TRAIN),
          "OK" if loco <= BUDGET_LOCO and special <= BUDGET_TRAIN else "!!! HORS BUDGET")
    for nom, p in {"Origine": (0, 0, 0), "Haut": (0, 0, 1), "Avant": (0, -1, 0)}.items():
        m = Lot(lambda p, n: 1.0)
        c = .005
        m.boite(p[0] - c, p[0] + c, p[1] - c, p[1] + c, p[2] - c, p[2] + c)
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
