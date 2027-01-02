# -*- coding: utf-8 -*-
"""
SIX SHOTS, Sheriff BLACKTHORN : OUTILS DE GÉOMÉTRIE (dans Blender). Tout en millimètres.
Repris du Sheriff WINGBEAT : formes bmesh, classe Maille (normales choisies, faces à coins).
`plaque` (tôle usinée : chanfreins francs, vrais trous, poches), `lentille` (lame d'épaisseur variable en UN seul maillage, avec ou sans fente dessous).
Neuf : `galet` (plaque à bords ronds), `coussin` (volume bombé d'un seul côté : plaquettes de la crosse, flancs de la carcasse), `boulon` (tête ronde fendue).
loc (par coin) = (genre, a, b) : genre 0 face, 1 chanfrein ou arrondi, 2 chant, 3 paroi de rainure, 4 fond de rainure, 5 paroi de trou, 6 chanfrein de trou, 7 fond de poche ; lames : 20 + région, 28 dedans de la fente, 29 tranche.
"""
import bpy, bmesh, math
import numpy as np
from mathutils import Vector, Matrix
from mathutils.geometry import tessellate_polygon, delaunay_2d_cdt
import formes_blackthorn as F
V = np.array
SCENE = COLL = None                                                # posés par build_blackthorn.commun
ZONES = ("garde", "lame", "tube", "micarta", "boulon", "laiton", "etui", "plomb", "ame", "cache", "barillet", "cannelure", "chien", "detente", "hausse", "soie", "acier")
IZ = {z: i for i, z in enumerate(ZONES)}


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


# =================================================================== PLAQUE USINÉE
class Repere:
    """plan de la plaque : (u, v) dans le plan, w = épaisseur"""

    def __init__(s, eu, ev, ew, o=(0, 0, 0)):
        s.eu, s.ev, s.ew, s.o = (V(x, float) for x in (eu, ev, ew, o))

    def p(s, u, v, w):
        return s.o + s.eu * u + s.ev * v + s.ew * w

    def n(s, a, b, c):
        return unit(s.eu * a + s.ev * b + s.ew * c)


FLANC = {1: Repere((0, 1, 0), (0, 0, 1), (1, 0, 0)), -1: Repere((0, 1, 0), (0, 0, 1), (-1, 0, 0))}


def remplir(boucles, plus=None, lignes=()):
    """triangles d'une région plane à trous (boucles[0] = dehors) ; plus = points au milieu, lignes = lignes brisées imposées -> (points, triangles)"""
    P, ar = [], []
    for b in boucles:
        i = len(P)
        P += [tuple(map(float, p)) for p in b]
        ar += [(i + k, i + (k + 1) % len(b)) for k in range(len(b))]
    for b in lignes:
        i = len(P)
        P += [tuple(map(float, p)) for p in b]
        ar += [(i + k, i + k + 1) for k in range(len(b) - 1)]
    if plus is not None:
        P += [tuple(map(float, p)) for p in plus]
    v, _, f, ov, _, _ = delaunay_2d_cdt([Vector(p) for p in P], ar, [], 0, 1e-5)
    Q = V([P[o[0]] if o else tuple(x) for x, o in zip(v, ov)], float)
    T = V([list(t) for t in f])
    c = Q[T].mean(1)
    ok = F.dedans(c[:, 0], c[:, 1], V(boucles[0]))
    for b in boucles[1:]:
        ok &= ~F.dedans(c[:, 0], c[:, 1], V(b))
    return Q, T[ok]


def _nseg(P, vif=36.0):
    """normales de début et de fin de chaque segment d'un contour direct ; les angles doux sont lissés, les vifs restent vifs"""
    n = F.normales(P)
    avant, apres = np.roll(n, 1, 0), np.roll(n, -1, 0)
    c = math.cos(math.radians(vif))
    d = np.where(np.sum(n * avant, 1, keepdims=True) > c, n + avant, n)
    f = np.where(np.sum(n * apres, 1, keepdims=True) > c, n + apres, n)
    return unit(d), unit(f)


def ceinture(M, R, A, wa, B, wb, N, pa, pb, zone, genre, dehors=1.0):
    """bande entre deux boucles de même longueur ; pa, pb = part de la normale portée par l'épaisseur (ew) en A et en B"""
    d, f = N
    n = len(A)
    for i in range(n):
        j = (i + 1) % n
        qa, qb = math.sqrt(max(0.0, 1 - pa * pa)), math.sqrt(max(0.0, 1 - pb * pb))
        co = lambda P, w, k, nn, q, p: (R.p(P[k][0], P[k][1], w), R.n(dehors * nn[0] * q, dehors * nn[1] * q, p), (genre, 0, 0), None)
        M.face([co(A, wa, i, d[i], qa, pa), co(A, wa, j, f[i], qa, pa), co(B, wb, j, f[i], qb, pb), co(B, wb, i, d[i], qb, pb)], zone)


def face_plane(M, R, boucles, w, sens, zone, genre=0, plus=None):
    Q, T = remplir(boucles, plus)
    n = R.n(0, 0, sens)
    c = [(R.p(q[0], q[1], w), n, (genre, 0, 0), None) for q in Q]
    for t in T:
        M.face([c[i] for i in t], zone)


def plaque(M, R, contour, w0, w1, trous=(), rainures=(), ch=1.25, ch0=0.0, ch_trou=0.55, zone="garde", zone_dos="cache", zone_trou=None, zone_rain=None, double=False):
    """tôle w0..w1 ; dessus (w1) chanfreiné de ch ; dessous (w0) chanfreiné de ch0 (0 = face cachée, zone_dos). trous = contours directs, traversants.
    rainures = (dehors, dedans ou None, profondeur[, zone du fond]) creusées dans le dessus (et dans le dessous si double)."""
    M.nouvelle()
    C = F.direct(V(contour, float))
    N = _nseg(C)
    zt, zr = zone_trou or zone, zone_rain or zone
    s2 = math.sqrt(0.5)
    Ci = F.decaler(C, -ch)
    C0 = F.decaler(C, -ch0) if ch0 else C
    T = [F.direct(V(t, float)) for t in trous]
    dessus = [F.decaler(t, ch_trou) for t in T]
    dessous = dessus if ch0 else T
    rd = [F.direct(V(r[0], float)) for r in rainures]
    face_plane(M, R, [Ci] + dessus + rd, w1, 1, zone)
    face_plane(M, R, [C0] + dessous + (rd if double else []), w0, -1, zone if ch0 else zone_dos)
    ceinture(M, R, Ci, w1, C, w1 - ch, N, s2, s2, zone, 1)
    if ch0:
        ceinture(M, R, C, w1 - ch, C, w0 + ch0, N, 0, 0, zone, 2)
        ceinture(M, R, C, w0 + ch0, C0, w0, N, -s2, -s2, zone, 1)
    else:
        ceinture(M, R, C, w1 - ch, C, w0, N, 0, 0, zone, 2)
    for t, d in zip(T, dessus):
        n = _nseg(t)
        ceinture(M, R, d, w1, t, w1 - ch_trou, n, s2, s2, zt, 6, -1.0)
        if ch0:
            ceinture(M, R, t, w1 - ch_trou, t, w0 + ch_trou, n, 0, 0, zt, 5, -1.0)
            ceinture(M, R, t, w0 + ch_trou, d, w0, n, -s2, -s2, zt, 6, -1.0)
        else:
            ceinture(M, R, t, w1 - ch_trou, t, w0, n, 0, 0, zt, 5, -1.0)
    for r, d in zip(rainures, rd):
        for w, sg in ((w1, 1),) + (((w0, -1),) if double else ()):
            b = w - sg * r[2]
            zf = r[3] if len(r) > 3 else zr
            di = F.decaler(d, -0.28)
            ceinture(M, R, d, w, di, b, _nseg(d), 0.3 * sg, 0.3 * sg, zr, 3, -1.0)
            if r[1] is None:
                face_plane(M, R, [di], b, sg, zf, 7)
            else:
                i = F.direct(V(r[1], float))
                ie = F.decaler(i, 0.28)
                face_plane(M, R, [di, ie], b, sg, zf, 4)
                ceinture(M, R, i, w, ie, b, _nseg(i), 0.3 * sg, 0.3 * sg, zr, 3, 1.0)
                face_plane(M, R, [i], w, sg, zone)


def anneau(M, R, c, r0, r1, w0, w1, zone, n=24, ch=0.25):
    """rondelle plate"""
    M.nouvelle()
    A, B = F.cercle(c, r1, n), F.cercle(c, r0, n)
    s2 = math.sqrt(0.5)
    Ai = F.decaler(A, -ch)
    ceinture(M, R, A, w0, A, w1 - ch, _nseg(A), 0, 0, zone, 2)
    ceinture(M, R, A, w1 - ch, Ai, w1, _nseg(A), s2, s2, zone, 1)
    face_plane(M, R, [Ai, B], w1, 1, zone)
    face_plane(M, R, [A, B], w0, -1, "cache")
    ceinture(M, R, B, w1, B, w0, _nseg(B), 0, 0, zone, 5, -1.0)


def galet(M, R, contour, w0, w1, r=2.2, n=2, zone="garde", trous=(), ch_trou=0.5):
    """plaque dont les deux bords sont ronds (rayon r, n facettes lissées) ; trous = contours directs traversants"""
    M.nouvelle()
    C = F.direct(V(contour, float))
    N = _nseg(C)
    T = [F.direct(V(t, float)) for t in trous]
    bt = [F.decaler(t, ch_trou) for t in T]
    fi = [math.pi / 2 * k / n for k in range(n + 1)]                 # 0 = chant, 90 = face
    A = [F.decaler(C, -r * (1 - math.cos(a))) if a else C for a in fi]
    for w, sg in ((w1, 1), (w0, -1)):
        face_plane(M, R, [A[-1]] + bt, w, sg, zone)
        for k in range(n):
            ceinture(M, R, A[k], w - sg * r * (1 - math.sin(fi[k])), A[k + 1], w - sg * r * (1 - math.sin(fi[k + 1])), N, sg * math.sin(fi[k]), sg * math.sin(fi[k + 1]), zone, 1)
    ceinture(M, R, C, w1 - r, C, w0 + r, N, 0, 0, zone, 2)
    for t, d in zip(T, bt):
        nt = _nseg(t)
        s2 = math.sqrt(0.5)
        ceinture(M, R, d, w1, t, w1 - ch_trou, nt, s2, s2, zone, 6, -1.0)
        ceinture(M, R, t, w1 - ch_trou, t, w0 + ch_trou, nt, 0, 0, zone, 5, -1.0)
        ceinture(M, R, t, w0 + ch_trou, d, w0, nt, -s2, -s2, zone, 6, -1.0)


def coussin(M, R, contour, w0, e, bord=(2.2, 2.2), n=2, zone="garde", zone_dos="cache", lignes=(), pas=9.0, plus=()):
    """volume bombé : dos plat à w0, dessus à la hauteur e(u, v), bord arrondi sur bord = (vers l'intérieur, en hauteur)"""
    M.nouvelle()
    C = F.direct(V(contour, float))
    d, f = _nseg(C)
    a, b = bord
    fi = [math.pi / 2 * k / n for k in range(n + 1)]
    a, B = (q(C[:, 0], C[:, 1]) if callable(q) else np.full(len(C), float(q)) for q in (a, b))      # l'arrondi peut changer le long du bord
    fond = F.decaler(C, -a)                                         # chaque point avance tout droit vers son arrivée : les étages ne se croisent jamais
    a = np.maximum(np.hypot(*(fond - C).T), 0.2)
    A = [C + (fond - C) * (1 - math.cos(x)) for x in fi]
    H = [e(P[:, 0], P[:, 1]) - B * (1 - math.sin(x)) for P, x in zip(A, fi)]

    def pente(P):
        h = 0.05
        gu = (e(P[:, 0] + h, P[:, 1]) - e(P[:, 0] - h, P[:, 1])) / (2 * h)
        gv = (e(P[:, 0], P[:, 1] + h) - e(P[:, 0], P[:, 1] - h)) / (2 * h)
        return unit(np.stack([-gu, -gv, np.ones(len(P))], 1))
    G = [pente(P) for P in A]
    m = len(C)
    for k in range(n):
        def coin(i, l, nn):
            c_, s_ = math.cos(fi[l]) / a[i], math.sin(fi[l]) / B[i]
            q = unit(V([nn[0] * c_ + G[l][i, 0] * s_, nn[1] * c_ + G[l][i, 1] * s_, G[l][i, 2] * s_]))
            return (R.p(A[l][i, 0], A[l][i, 1], H[l][i]), R.n(*q), (1, 0, 0), None)
        for i in range(m):
            j = (i + 1) % m
            M.face([coin(i, k, d[i]), coin(j, k, f[i]), coin(j, k + 1, f[i]), coin(i, k + 1, d[i])], zone)
    for i in range(m):                                              # le chant, jusqu'au dos
        j = (i + 1) % m
        M.face([(R.p(*C[i], H[0][i]), R.n(*d[i], 0), (2, 0, 0), None), (R.p(*C[j], H[0][j]), R.n(*f[i], 0), (2, 0, 0), None), (R.p(*C[j], w0), R.n(*f[i], 0), (2, 0, 0), None), (R.p(*C[i], w0), R.n(*d[i], 0), (2, 0, 0), None)], zone)
    face_plane(M, R, [C], w0, -1, zone_dos)
    P = A[-1]
    lo, hi = P.min(0), P.max(0)
    g = np.stack(np.meshgrid(np.arange(lo[0] + pas / 2, hi[0], pas), np.arange(lo[1] + pas / 2, hi[1], pas)), -1).reshape(-1, 2)
    g[::2] += 0.31
    F_ = np.concatenate([P, P[:1]])
    k = F.dedans(g[:, 0], g[:, 1], P) & (F.dist_ligne(g[:, 0], g[:, 1], F_) > pas * 0.38)
    for l in lignes:
        k &= F.dist_ligne(g[:, 0], g[:, 1], V(l, float)) > pas * 0.38
    g = g[k]
    if len(plus):                                                   # points choisis : la grille s'écarte d'eux
        q = V(plus, float)
        q = q[F.dedans(q[:, 0], q[:, 1], P) & (F.dist_ligne(q[:, 0], q[:, 1], F_) > 0.9)]
        g = np.concatenate([g[[np.hypot(*(q - x).T).min() > pas * 0.55 for x in g]], q])
    Q, T = remplir([P], g if len(g) else None, lignes)
    w, no = e(Q[:, 0], Q[:, 1]), pente(Q)
    c = [(R.p(*Q[i], w[i]), R.n(*no[i]), (0, 0, 0), None) for i in range(len(Q))]
    for t in T:
        M.face([c[i] for i in t], zone)


def boulon(M, R, c, w0, w1, r, zone="boulon", n=18, tourne=0.6, fente=(0.93, 0.17, 0.6)):
    """boulon à tête ronde bombée, fendue ; loc = (10 + genre, 0, 0) : 10 dessus, 11 bombé, 12 chant, 13 parois de la fente, 14 fond"""
    M.nouvelle()
    c = V(c, float)
    C = F.cercle(c, r, n)
    N = _nseg(C)
    h = 0.30 * r
    niv = [(1.0, 0.0, 0.25), (0.94, 0.52, 0.60), (0.80, 0.86, 0.88), (0.60, 1.0, 0.97)]      # (rayon, hauteur, part de la normale vers le dessus)
    ceinture(M, R, C, w0, C, w1 - h, N, 0, 0, zone, 12)
    L = [c + (C - c) * q[0] for q in niv]
    for a, b, p, q in zip(L, L[1:], niv, niv[1:]):
        ceinture(M, R, a, w1 - h * (1 - p[1]), b, w1 - h * (1 - q[1]), N, p[2], q[2], zone, 11)
    u, v = V([math.cos(tourne), math.sin(tourne)]), V([-math.sin(tourne), math.cos(tourne)])
    l, e = 0.60 * r * fente[0], r * fente[1]
    S = F.direct(V([c + u * l + v * e, c - u * l + v * e, c - u * l - v * e, c + u * l - v * e]))
    face_plane(M, R, [L[-1], S], w1, 1, zone, 10)
    ceinture(M, R, S, w1, S, w1 - fente[2], _nseg(S), 0, 0, zone, 13, -1.0)
    face_plane(M, R, [S], w1 - fente[2], 1, zone, 14)
    face_plane(M, R, [C], w0, -1, "cache", 12)


# =================================================================== LENTILLE : lame d'épaisseur variable, d'un seul tenant
def lentille(M, contour, lignes, epais, region, zone="lame", plus=None, fente=None):
    """contour direct ; lignes = arêtes imposées ; epais(y, z) -> demi-épaisseur ; region(y, z) -> numéro (les normales sont lissées dans une même région).
    fente = (est_dessous(a, b) -> bool, demi-largeur, hauteur du plafond) : ces segments du bord sont ouverts, avec deux parois, un plafond et deux bouts."""
    M.nouvelle()
    Q, T = remplir([contour], plus, lignes)
    e = epais(Q[:, 0], Q[:, 1])
    c = Q[T].mean(1)
    reg = region(c[:, 0], c[:, 1])
    P = np.stack([e, Q[:, 0], Q[:, 1]], 1)
    g = np.cross(P[T[:, 1]] - P[T[:, 0]], P[T[:, 2]] - P[T[:, 0]])
    g = g * np.sign(g[:, :1] + 1e-12)
    som = {}
    for t, r, n in zip(T, reg, g):
        for i in t:
            som[(i, r)] = som.get((i, r), 0) + n
    mi = V([-1, 1, 1])
    for t, r, gn in zip(T, reg, g):
        co = []
        for i in t:
            n = unit(som[(i, r)])
            if n @ unit(gn) < 0.6:                                  # un pli à l'intérieur d'une région garde sa facette
                n = unit(gn)
            co.append((P[i], n, (20 + r, e[i], 0), None))
        M.face(co, zone)
        M.face([(p * mi, n * mi, l, None) for p, n, l, _ in co], zone)
    # le chant : les vrais bords du maillage (les arêtes qui ne servent qu'une fois), donc aucun trou
    ar = {}
    for t in T:
        a2 = np.cross(Q[t[1]] - Q[t[0]], Q[t[2]] - Q[t[0]])
        t = t if a2 > 0 else t[::-1]
        for k in range(3):
            ar[(t[k], t[(k + 1) % 3])] = 1
    suite = {a: b for a, b in ar if (b, a) not in ar}
    while suite:
        d0 = next(iter(suite))
        L = [d0]
        while suite[L[-1]] != d0:
            L.append(suite[L[-1]])
        for k in L:
            del suite[k]
        C, ec = Q[L], e[L]
        d, f = _nseg(C, 30)
        n = len(C)
        ouv = [bool(fente and fente[0](C[i], C[(i + 1) % n])) for i in range(n)]
        for i in range(n):
            j = (i + 1) % n
            a, b = C[i], C[j]
            na, nb = (0, *d[i]), (0, *f[i])
            k = lambda x, q, m, l=29: ((x, *q), m, (l, 0, 0), None)
            if not ouv[i]:
                A, Z = (ouv[i - 1], ouv[j])
                if not A and not Z:
                    M.face([k(ec[i], a, na), k(ec[j], b, nb), k(-ec[j], b, nb), k(-ec[i], a, na)], zone)
                else:                                               # voisin de la fente : ses sommets s'ajoutent au bord commun
                    x = fente[1]
                    Ga = [ec[i], x, -x, -ec[i]] if A else [ec[i], -ec[i]]
                    Gb = [ec[j], x, -x, -ec[j]] if Z else [ec[j], -ec[j]]
                    if A and Z:
                        for q in range(3):
                            M.face([k(Ga[q], a, na), k(Gb[q], b, nb), k(Gb[q + 1], b, nb), k(Ga[q + 1], a, na)], zone)
                    elif A:
                        M.face([k(Gb[0], b, nb), k(Gb[1], b, nb), k(Ga[3], a, na)], zone)
                        for q in range(3):
                            M.face([k(Gb[0], b, nb), k(Ga[q + 1], a, na), k(Ga[q], a, na)], zone)
                    else:
                        M.face([k(Ga[0], a, na), k(Ga[1], a, na), k(Gb[3], b, nb)], zone)
                        for q in range(3):
                            M.face([k(Ga[0], a, na), k(Gb[q], b, nb), k(Gb[q + 1], b, nb)], zone)
                continue
            x, h = fente[1], fente[2]
            ah, bh = (a[0], h), (b[0], h)
            for s in (1, -1):
                M.face([k(s * ec[i], a, na), k(s * ec[j], b, nb), k(s * x, b, nb), k(s * x, a, na)], zone)
                M.face([k(s * x, a, (-s, 0, 0), 28), k(s * x, b, (-s, 0, 0), 28), k(s * x, bh, (-s, 0, 0), 28), k(s * x, ah, (-s, 0, 0), 28)], "ame")
            M.face([k(x, ah, (0, 0, -1), 28), k(x, bh, (0, 0, -1), 28), k(-x, bh, (0, 0, -1), 28), k(-x, ah, (0, 0, -1), 28)], "ame")
            for bout, q, qh, o in ((not ouv[i - 1], a, ah, b), (not ouv[j], b, bh, a)):
                if bout:
                    m = (0, math.copysign(1, o[0] - q[0]), 0)
                    M.face([k(x, q, m, 28), k(-x, q, m, 28), k(-x, qh, m, 28), k(x, qh, m, 28)], "ame")
