# -*- coding: utf-8 -*-
"""
SIX SHOTS, Sheriff WINGBEAT : OUTILS DE GÉOMÉTRIE (importé par build_wingbeat.py, dans Blender). Tout en millimètres.
Repris du Sheriff pirate (formes bmesh, champ de distance, baguettes) et du couteau (classe Maille, vis fendue).
Neuf ici : `panneau` (cadre chanfreiné + cellules creusées, posé sur n'importe quelle surface courbe) et `Maille.solide`.
"""
import bpy, bmesh, math
import numpy as np
from mathutils import Vector, Matrix
from mathutils.bvhtree import BVHTree
from mathutils.geometry import tessellate_polygon, delaunay_2d_cdt
import formes_wingbeat as F
V = np.array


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





# =================================================================== SCULPTURE PAR CHAMP DE DISTANCE (mm)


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


# =================================================================== MAILLE : tout ce qui est posé finit ici
SCENE = COLL = None                                                # posés par build_wingbeat.preparer
ZONES = ("laque", "aile", "jade", "or", "acier", "lame", "chrysalide", "vis", "ame", "dos", "crosse", "jade_crosse", "laiton", "plomb",
         "detente", "abdomen", "point", "email", "cache", "rail")
IZ = {z: i for i, z in enumerate(ZONES)}


def unit(v):
    v = np.asarray(v, float)
    return v / (np.linalg.norm(v, axis=-1, keepdims=True) + 1e-12)


def _plan(v):
    """deux axes dans le plan perpendiculaire à v"""
    v = unit(v)
    a = V([0, 0, 1.0]) if abs(v[2]) < 0.8 else V([0, 1.0, 0])
    u = unit(np.cross(a, v))
    return u, np.cross(v, u)


class Maille:
    """faces à coins (position, normale, repère local, uv en mm ou None) ; les normales sont choisies, pas subies"""

    def __init__(s, nom):
        s.nom, s.f, s.coque = nom, [], 0

    def nouvelle(s):
        s.coque += 1
        return s

    def face(s, coins, zone, ile=None):
        coins = [c for i, c in enumerate(coins) if np.linalg.norm(V(c[0]) - V(coins[i - 1][0])) > 2e-3]
        if len(coins) < 3:
            return
        p = V([c[0] for c in coins], float)
        g = np.zeros(3)
        for i in range(1, len(p) - 1):
            g += np.cross(p[i] - p[0], p[i + 1] - p[0])
        if np.linalg.norm(g) < 1e-7:
            return
        if g @ np.sum([c[1] for c in coins], 0) < 0:
            coins = coins[::-1]
        s.f.append((coins, IZ[zone], ile, s.coque))

    def bande(s, a, b, zone, ile=None, ferme=True):
        n = len(a)
        for i in range(n if ferme else n - 1):
            j = (i + 1) % n
            s.face([a[i], a[j], b[j], b[i]], zone, ile)

    def pleine(s, boucles, zone, ile=None):
        """face plane (ou presque) à trous"""
        tous = [c for b in boucles for c in b]
        p = V([c[0] for c in tous], float)
        u, v = _plan(np.sum([c[1] for c in boucles[0]], 0))
        plat, i = [], 0
        for b in boucles:
            plat.append([Vector((q @ u, q @ v, 0)) for q in p[i:i + len(b)]])
            i += len(b)
        for t in tessellate_polygon(plat):
            s.face([tous[i] for i in t], zone, ile)

    def solide(s, bm, zone, biseau=0.0, angle=32, vif=None, loc=None, recalc=True):
        """verse un bmesh : biseau d'un segment sur les arêtes vives + normales pesées par la surface (les grandes faces restent plates)."""
        s.nouvelle()
        if recalc:
            bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
        if biseau:
            ar = [e for e in bm.edges if len(e.link_faces) == 2 and e.calc_face_angle(0.0) > math.radians(angle)]
            bmesh.ops.bevel(bm, geom=ar, offset=biseau, segments=1, affect="EDGES", clamp_overlap=True, profile=0.5)
            bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=1e-3)
        for f in bm.faces:
            f.smooth = True
        for e in bm.edges:
            e.smooth = not (vif and len(e.link_faces) == 2 and e.calc_face_angle(0.0) > math.radians(vif))
        me = bpy.data.meshes.new("tmp")
        bm.to_mesh(me)
        bm.free()
        o = bpy.data.objects.new("tmp", me)
        COLL.objects.link(o)
        w = o.modifiers.new("N", "WEIGHTED_NORMAL")
        w.keep_sharp, w.weight = True, 50
        vl = SCENE.view_layers[0]
        vl.update()
        m2 = bpy.data.meshes.new_from_object(o.evaluated_get(vl.depsgraph), depsgraph=vl.depsgraph)
        bpy.data.objects.remove(o, do_unlink=True)
        s.verser(m2, zone, loc)
        bpy.data.meshes.remove(m2)
        bpy.data.meshes.remove(me)

    def verser(s, me, zone, loc=None, ech=1.0):
        co = V([v.co for v in me.vertices], float) * ech
        cn = V([c.vector for c in me.corner_normals], float)
        for f in me.polygons:
            z = zone[f.material_index] if isinstance(zone, (list, tuple)) else zone
            c, n0 = [], V(f.normal, float)
            for li in f.loop_indices:
                p = co[me.loops[li].vertex_index]
                c.append((p, cn[li] if cn[li] @ n0 > 0.05 else n0, loc(p) if loc else (0, 0, 0), None))
            if len(c) > 4:
                for t in tessellate_polygon([[Vector(x[0]) for x in c]]):
                    s.face([c[i] for i in t], z)
            else:
                s.face(c, z)

    def triangles(s):
        return sum(len(f[0]) - 2 for f in s.f)

    def objet(s, mat):
        """-> objet Blender en mètres ; zone par face, repère local et uv par coin"""
        ids, pos, faces, coins, zo, il = {}, [], [], [], [], []
        for c, z, ile, coque in s.f:
            q = []
            for x in c:
                k = (coque, *(round(float(t), 3) for t in x[0]))
                if k not in ids:
                    ids[k] = len(pos)
                    pos.append([float(t) / 1000 for t in x[0]])
                q.append(ids[k])
            if len(set(q)) == len(q):
                faces.append(q); coins.append(c); zo.append(z); il.append(ile)
        me = bpy.data.meshes.new(s.nom)
        me.from_pydata(pos, [], faces)
        plat = [x for c in coins for x in c]
        assert len(me.loops) == len(plat) and len(me.polygons) == len(faces), s.nom
        u = me.uv_layers.new(name="UVMap")
        u.data.foreach_set("uv", V([x[3] if x[3] is not None else (0, 0) for x in plat], np.float32).ravel())
        a = me.attributes.new("loc", "FLOAT_VECTOR", "CORNER")
        a.data.foreach_set("vector", V([x[2] for x in plat], np.float32).ravel())
        a = me.attributes.new("zone", "INT", "FACE")
        a.data.foreach_set("value", V(zo, np.int32))
        noms = sorted({i for i in il if i is not None})
        a = me.attributes.new("ile", "INT", "FACE")
        a.data.foreach_set("value", V([noms.index(i) if i is not None else -1 for i in il], np.int32))
        me.polygons.foreach_set("use_smooth", [True] * len(me.polygons))
        me.normals_split_custom_set([tuple(v) for v in unit(V([x[1] for x in plat], float))])
        me.materials.append(mat)
        me.update()
        o = bpy.data.objects.new(s.nom, me)
        o["iles"] = "|".join(noms)
        COLL.objects.link(o)
        return o


# =================================================================== PANNEAU : cadre chanfreiné, cellules creusées, sur une surface courbe
def repere(carte, a, b, h):
    """(P, Ta, Tb, N) unitaires, N vers les h croissants"""
    e = 0.04
    P = carte(a, b, h)
    Ta, Tb = unit(carte(a + e, b, h) - carte(a - e, b, h)), unit(carte(a, b + e, h) - carte(a, b - e, h))
    N = unit(np.cross(Ta, Tb))
    s = np.sign(np.sum(N * (carte(a, b, h + e) - carte(a, b, h - e)), -1, keepdims=True))
    return P, Ta, Tb, N * s


def _remplir(boucles, pas, marge=2.2):
    """triangles d'une région à trous, avec des points au milieu (la surface est courbe) -> (points, triangles)"""
    P = [tuple(map(float, p)) for b in boucles for p in b]
    ar, i = [], 0
    for b in boucles:
        ar += [(i + k, i + (k + 1) % len(b)) for k in range(len(b))]
        i += len(b)
    nb = len(P)
    lo, hi = np.min(boucles[0], 0), np.max(boucles[0], 0)
    if pas:
        A, B = np.meshgrid(np.arange(lo[0] + pas[0] / 2, hi[0], pas[0]), np.arange(lo[1] + pas[1] / 2, hi[1], pas[1]))
        A = A + (np.arange(A.shape[0]) % 2)[:, None] * pas[0] / 2
        ok = F.dedans(A, B, boucles[0]) & (F.dist_ligne(A, B, np.concatenate([boucles[0], boucles[0][:1]])) > marge)
        for t in boucles[1:]:
            ok &= ~F.dedans(A, B, t) & (F.dist_ligne(A, B, np.concatenate([t, t[:1]])) > marge)
        P += [(float(a), float(b)) for a, b in zip(A[ok], B[ok])]
    v, _, f, ov, _, _ = delaunay_2d_cdt([Vector(p) for p in P], ar, [], 0, 1e-5)
    Q = V([P[o[0]] if o else tuple(x) for x, o in zip(v, ov)])
    T = []
    for t in f:
        c = Q[list(t)].mean(0)
        g = (c[:1], c[1:])
        if F.dedans(*g, boucles[0])[0] and not any(F.dedans(*g, t2)[0] for t2 in boucles[1:]):
            T.append(list(t))
    return Q, T


def panneau(M, contour, cells, carte, haut, bas, zone, ile, ch=0.9, prof=0.95, pente=0.65, pas=(13.0, 7.5), zone_dos=None, pas_dos=(16.0, 8.0), chb=0.7, zone_cote=None):
    """haut : hauteur h du dessus. bas : hauteur h du dessous (peint en zone_dos), ou fonction (a, b) -> points cachés (simplement fermé)."""
    M.nouvelle()
    C = V(contour, float)
    Ci, _ = F.decaler_sur(C, -ch)
    _, m = F.decaler_contour(C, 1.0)
    _, Ta, Tb, N = repere(carte, C[:1, 0], C[:1, 1], V([haut]))
    sens = 1.0 if np.cross(Ta[0], Tb[0]) @ N[0] > 0 else -1.0

    def coins(Q, h, nn=1.0, dehors=None, uvq=None, dos=False):
        """nn = part de la normale de la surface, dehors = direction 2D qui s'y ajoute"""
        Q = V(Q, float)
        P, Ta, Tb, N = repere(carte, Q[:, 0], Q[:, 1], np.full(len(Q), float(h)))
        n = N * nn
        if dehors is not None:
            n = n + Ta * dehors[:, :1] + Tb * dehors[:, 1:]
        U = Q if uvq is None else uvq
        k = -sens if dos else sens
        return [(P[i], n[i], (Q[i, 0], Q[i, 1], h), (k * U[i, 0], U[i, 1])) for i in range(len(Q))]

    def remplit(boucles, h, nn, z, il, p, dos=False):
        Q, T = _remplir(boucles, p)
        c = coins(Q, h, nn, dos=dos)
        for t in T:
            M.face([c[i] for i in t], z, il)
    f_, d_ = ile + "_face", ile + "_dos"
    zc = zone_cote or zone
    remplit([Ci] + list(cells), haut, 1.0, zone, f_, pas)
    M.bande(coins(Ci, haut), coins(C, haut - ch, 0.25, m), zc, f_)
    if callable(bas):
        pb = bas(C[:, 0], C[:, 1])
        ht = np.linalg.norm(pb - carte(C[:, 0], C[:, 1], haut - ch), axis=1)
        U = C + m * np.minimum(ht, 4.0)[:, None]
        a = coins(C, haut - ch, 0.0, m)
        b = [(pb[i], a[i][1], (C[i, 0], C[i, 1], haut - ch - ht[i]), (sens * U[i, 0], U[i, 1])) for i in range(len(C))]
        M.bande(coins(C, haut - ch, 0.25, m), b, zc, f_)
        nb = -V([x[1] for x in coins(C, haut)]).mean(0)
        M.pleine([[(x[0], nb, x[2], None) for x in b]], "cache")
    else:
        U = C + m * (haut - ch - bas - chb)
        M.bande(coins(C, haut - ch, 0.25, m), coins(C, bas + chb, -0.25, m, U), zc, f_)
        Cj, _ = F.decaler_sur(C, -chb)
        M.bande(coins(C, bas + chb, -0.25, m, dos=True), coins(Cj, bas, -1.0, dos=True), zone_dos, d_)
        remplit([Cj], bas, -1.0, zone_dos, d_, pas_dos, dos=True)
    for c in cells:
        c1, mc = F.decaler_sur(c, -pente)
        k = math.hypot(pente, prof)
        M.bande(coins(c, haut, pente / k, -mc * prof / k), coins(c1, haut - prof, pente / k, -mc * prof / k), zone, f_)
        remplit([c1], haut - prof, 1.0, zone, f_, pas)


def vis(M, centre, axe, haut, R=4.0, h=1.7, n=6, angle=30.0, fente=0.17, enfonce=1.2):
    """la vis du couteau : tête ronde fendue, deux demi-lunes bombées sur une collerette ; repère local = (u, v) / R, hauteur"""
    axe, haut = unit(axe), V(haut, float)
    w = unit(haut - axe * (haut @ axe))
    u = np.cross(w, axe)
    c, s_ = math.cos(math.radians(angle)), math.sin(math.radians(angle))
    U, W = u * c + w * s_, -u * s_ + w * c
    centre = V(centre, float)
    pt = lambda a, b, x: centre + U * a + W * b + axe * x
    nn = lambda a, b, x: unit(U * a + W * b + axe * x)
    k = lambda a, b, x: (a / R, b / R, x)
    R1 = R
    R = R1 / 1.16
    co = lambda q, x, nx: (pt(*q, x), nn(*q, nx), k(*q, x), None)
    M.nouvelle()
    cer = lambda r, m: [(r * math.cos(2 * math.pi * i / m), r * math.sin(2 * math.pi * i / m)) for i in range(m)]
    m = 2 * n
    hc = h * 0.34
    c0, c1 = cer(R1, m), cer(R1 - h * 0.22, m)
    M.bande([co(q, -enfonce, 0) for q in c0], [co(q, hc - h * 0.12, R1 * 0.5) for q in c0], "vis")
    M.bande([co(q, hc - h * 0.12, R1 * 0.5) for q in c0], [(pt(*q, hc), axe, k(*q, hc), None) for q in c1], "vis")
    M.pleine([[(pt(*q, hc), axe, k(*q, hc), None) for q in c1]], "vis")
    M.pleine([[(pt(*q, -enfonce), -axe, k(*q, -enfonce), None) for q in c0]], "cache")
    f = R * fente
    t0 = math.asin(f / R)
    for sg in (1, -1):
        M.nouvelle()
        arc = [(R * math.cos(t), sg * R * math.sin(t)) for t in np.linspace(t0, math.pi - t0, n)]
        r2 = R * 0.80
        t2 = math.asin(f / r2)
        arc2 = [(r2 * math.cos(t), sg * r2 * math.sin(t)) for t in np.linspace(t2, math.pi - t2, n)]
        pied, mil, top = [co(q, hc - 0.5, 0) for q in arc], [co(q, h * 0.78, R * 0.35) for q in arc], [co(q, h, 3.0 * R) for q in arc2]
        M.bande(pied, mil, "vis", ferme=False)
        M.bande(mil, top, "vis", ferme=False)
        M.pleine([[(x[0], axe, x[2], None) for x in top]], "vis")
        M.pleine([[(x[0], -axe, x[2], None) for x in pied]], "cache")
        for a, b in ((pied, mil), (mil, top)):
            M.face([(x[0], -W * sg, x[2], None) for x in (a[0], a[-1], b[-1], b[0])], "vis")


def dome(M, centre, axe, r, h, zone, n=10, enfonce=0.8, aplati=1.0, haut=(0, 1, 0)):
    """goutte bombée, fermée dessous"""
    axe = unit(axe)
    w = unit(V(haut, float) - axe * (V(haut, float) @ axe))
    u = np.cross(w, axe)
    M.nouvelle()
    centre = V(centre, float)
    an = [(math.cos(2 * math.pi * (i + 0.5) / n), math.sin(2 * math.pi * (i + 0.5) / n)) for i in range(n)]
    an3 = [(u * a + w * b * aplati) for a, b in an]
    R_ = [[(centre + d * r * k + axe * x, unit(d * kn_ + axe * (1 - kn_) + 1e-9), (r * k / r, 0, x), None) for d in an3] for k, x, kn_ in ((1.0, -enfonce, 1.0), (1.0, 0.0, 0.85), (0.72, h * 0.72, 0.42))]
    M.bande(R_[0], R_[1], zone)
    M.bande(R_[1], R_[2], zone)
    c = (centre + axe * h, axe, (0, 0, h), None)
    for i in range(n):
        M.face([R_[2][i], R_[2][(i + 1) % n], c], zone)
    M.pleine([[(x[0], -axe, x[2], None) for x in R_[0]]], zone if zone == "point" else "cache")
