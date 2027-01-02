# -*- coding: utf-8 -*-
"""
ANDROMEDA : le moteur de maille (volumes fermés, atlas rangé tout seul, normales de coin). Repris de blender/couteaux/lasttrain/build_lasttrain.py.
Coordonnées locales (x, u, v) : x = -w (x- = vers l'oeil), u et v de formes_andromeda.py.
"""
import bpy, math
import numpy as np
from mathutils import Vector
from mathutils.geometry import tessellate_polygon
Z = np.array
RES = 2048
MARGE = 6
DENS_FIXE = {}                                      # planches à densité imposée (px par stud)


def norme(v):
    v = Z(v, float)
    return v / (np.linalg.norm(v) + 1e-12)


def decaler_contour(P, d):
    """décale un contour fermé vers l'extérieur (d > 0), point par point (bissectrice). -> (points, directions)"""
    P = np.asarray(P, float)
    e = np.roll(P, -1, 0) - P
    e /= np.linalg.norm(e, axis=1, keepdims=True) + 1e-12
    aire = 0.5 * np.sum(P[:, 0] * np.roll(P[:, 1], -1) - np.roll(P[:, 0], -1) * P[:, 1])
    n = np.stack([e[:, 1], -e[:, 0]], 1) * (1 if aire > 0 else -1)
    m = n + np.roll(n, 1, 0)
    m /= np.linalg.norm(m, axis=1, keepdims=True) + 1e-12
    c = np.clip(np.sum(m * n, 1), 0.5, 1)
    return P + m * (d / c)[:, None], m


class Planches:
    """les dessins de l'atlas : nom -> [min u, min v, max u, max v, densité]. Coordonnées locales en studs."""
    def __init__(s):
        s.d = {}

    def note(s, nom, uv, dens):
        a = s.d.setdefault(nom, [9e9, 9e9, -9e9, -9e9, dens])
        a[0], a[1] = min(a[0], uv[0]), min(a[1], uv[1])
        a[2], a[3] = max(a[2], uv[0]), max(a[3], uv[1])


PL = Planches()
_vol = [0]


class Maille:
    def __init__(s, nom):
        s.nom, s.f = nom, []                      # face = (points, uv locaux, planche, matière, volume, copie, polygone, lissage)
        s.v, s.np, s.liss = 0, 0, -1              # lissage : -1 = selon l'angle ; sinon, on ne lisse qu'entre faces du même numéro

    def volume(s):
        """un nouveau volume fermé commence"""
        _vol[0] += 1
        s.v = _vol[0]
        return s.v

    def face(s, pts, uvs, pl, mat, dens=1.0, copie=False, suite=False):
        s.np += not suite                         # suite : un triangle de plus du même polygone plat
        q = [(tuple(map(float, p)), tuple(map(float, u))) for p, u in zip(pts, uvs)]
        q = [c for i, c in enumerate(q) if max(abs(a - b) for a, b in zip(c[0], q[i - 1][0])) > 2e-6]
        if len(q) < 3:
            return
        if not copie:
            for c in q:
                PL.note(pl, c[1], dens)
        s.f.append(([c[0] for c in q], [c[1] for c in q], pl, mat, s.v, copie, s.np, s.liss))

    def bande(s, A, B, UA, UB, pl, mat, ferme=False, dens=1.0, copie=False):
        n = len(A)
        for i in range(n if ferme else n - 1):
            j = (i + 1) % n
            s.face([A[i], A[j], B[j], B[i]], [UA[i], UA[j], UB[j], UB[i]], pl, mat, dens, copie)

    def pleine(s, boucles, uvs, pl, mat, dens=1.0, copie=False):
        """face plane à trous (boucles[0] = dehors)"""
        P, U = [p for b in boucles for p in b], [u for b in uvs for u in b]
        a = Z(boucles[0], float)
        n = np.zeros(3)
        for i in range(len(a)):
            n += np.cross(a[i], a[(i + 1) % len(a)])
        k = int(np.argmax(np.abs(n)))
        ax = [i for i in range(3) if i != k]
        s.np += 1
        for t in tessellate_polygon([[Vector((p[ax[0]], p[ax[1]], 0)) for p in b] for b in boucles]):
            s.face([P[i] for i in t], [U[i] for i in t], pl, mat, dens, copie, True)

    def miroir(s, debut, meme=False):
        """copie en x -> -x des faces depuis « debut ». meme = la moitié se recoud au plan x = 0 ; sinon un autre volume."""
        neuf, dec = {}, s.np + 1
        s.np += dec
        for (P, U, pl, m, v, c, q, l) in s.f[debut:]:
            if not meme and v not in neuf:
                _vol[0] += 1
                neuf[v] = _vol[0]
            s.f.append(([(-p[0], p[1], p[2]) for p in P][::-1], U[::-1], pl, m, v if meme else neuf[v], True, q + dec, l))


def cache(P):
    """uv d'une face cachée : elle lit un petit carré uni"""
    return [(0.001 * (i % 2), 0.001 * (i // 2 % 2)) for i in range(len(P))]


def plaque(M, nom, contour, X, c, mat, trous=(), xt=0.0, xa=None, dens=1.0, seg=2, mat_trou=None, dens_chant=0.8, fond=None):
    """pièce plate vue de côté : face en |x| = X, bord arrondi de rayon c, chants jusqu'à xa (None : la pièce traverse, elle se recoud en x = 0).
    trous : contours percés jusqu'à |x| = xt, avec un fond."""
    M.volume()
    d0 = len(M.f)
    P = Z(contour, float)
    _, m = decaler_contour(P, 0.0)
    ang = [math.pi / 2 * i / seg for i in range(seg + 1)]
    L = np.concatenate([[0], np.cumsum(np.linalg.norm(np.roll(P, -1, 0) - P, axis=1))])
    anneaux = []
    for a in ang:
        q, _ = decaler_contour(P, -c * (1 - math.cos(a)))
        anneaux.append(([(-(X - c + c * math.sin(a)), *p) for p in q], q))
    xb = 0.0 if xa is None else xa
    # chants : déroulés le long du contour, coupés à chaque coin vif (planche en longueur)
    n = len(P)
    pc = nom + "_chant"
    for i in range(n):
        j = (i + 1) % n
        A, B = anneaux[0][0][i], anneaux[0][0][j]
        M.face([(-xb, *P[i]), (-xb, *P[j]), B, A], [(L[i], 0), (L[i + 1], 0), (L[i + 1], X - c - xb), (L[i], X - c - xb)], pc, mat, dens_chant)
    for (a, qa), (b, qb) in zip(anneaux, anneaux[1:]):
        M.bande(a, b, [tuple(p) for p in qa], [tuple(p) for p in qb], nom, mat, True, dens)
    haut = [anneaux[-1][0]]
    hu = [[tuple(p) for p in anneaux[-1][1]]]
    for t, (T, ct) in enumerate(trous):
        T = Z(T, float)
        LT = np.concatenate([[0], np.cumsum(np.linalg.norm(np.roll(T, -1, 0) - T, axis=1))])
        prec = None
        for a in ang[::-1]:                       # du dessus vers le trou : le bord du trou s'arrondit
            q, _ = decaler_contour(T, ct * (1 - math.cos(a)))
            an = [(-(X - ct + ct * math.sin(a)), *p) for p in q]
            if prec is None:
                haut.append(an)
                hu.append([tuple(p) for p in q])
            else:
                M.bande(prec[0], an, prec[1], [tuple(p) for p in q], nom, mat_trou or mat, True, dens)
            prec = (an, [tuple(p) for p in q])
        n = len(T)
        for i in range(n):
            j = (i + 1) % n
            M.face([prec[0][i], prec[0][j], (-xt, *T[j]), (-xt, *T[i])], [(LT[i], 0), (LT[i + 1], 0), (LT[i + 1], X - ct - xt), (LT[i], X - ct - xt)],
                   nom + "_trou%d" % t, mat_trou or mat, dens_chant)
        if xt > 0:                                # sinon le trou traverse de part en part
            f = [(-xt, *p) for p in T]
            M.pleine([f], [cache(f)], "cache_%d" % mat, mat, 0.2)
    M.pleine(haut, hu, nom, mat, dens)
    if xa is not None:
        f = [(-xa, *p) for p in P]
        M.pleine([f], [cache(f)], "cache_%d" % mat, mat, 0.2)
    M.miroir(d0, xa is None)


def ranger(D):
    """D : nom -> [u0, v0, u1, v1, densité]. Rend nom -> (x px, y px, px par stud, tourné, u0, v0). La plus grande densité commune qui tient."""
    def essai(k):
        libres = [(0, 0, RES, RES)]
        out = {}
        tailles = []
        for n, (u0, v0, u1, v1, d) in D.items():
            dd = DENS_FIXE[n] if n in DENS_FIXE else k * d
            tailles.append((n, max(4, math.ceil((u1 - u0) * dd)) + 2 * MARGE, max(4, math.ceil((v1 - v0) * dd)) + 2 * MARGE, dd))
        for n, w, h, dd in sorted(tailles, key=lambda t: -max(t[1], t[2]) * 4096 - min(t[1], t[2])):
            mieux = None
            for (x, y, W, H) in libres:
                for (a, b, t) in ((w, h, False), (h, w, True)):
                    if a <= W and b <= H:
                        s = (min(W - a, H - b), max(W - a, H - b))
                        if mieux is None or s < mieux[0]:
                            mieux = (s, x, y, a, b, t)
            if mieux is None:
                return None
            _, x, y, a, b, t = mieux
            out[n] = (x + MARGE, y + MARGE, dd, t, D[n][0], D[n][1])
            neuf = []
            for (X, Y, W, H) in libres:
                if x >= X + W or x + a <= X or y >= Y + H or y + b <= Y:
                    neuf.append((X, Y, W, H))
                    continue
                if x > X:
                    neuf.append((X, Y, x - X, H))
                if x + a < X + W:
                    neuf.append((x + a, Y, X + W - x - a, H))
                if y > Y:
                    neuf.append((X, Y, W, y - Y))
                if y + b < Y + H:
                    neuf.append((X, y + b, W, Y + H - y - b))
            libres = [r for i, r in enumerate(neuf) if not any(i != j and r[0] >= q[0] and r[1] >= q[1] and r[0] + r[2] <= q[0] + q[2] and r[1] + r[3] <= q[1] + q[3] and (r != q or i > j)
                                                              for j, q in enumerate(neuf))]
        return out
    bas, haut, bon = 300.0, 1800.0, None
    for _ in range(11):
        k = (bas + haut) / 2
        r = essai(k)
        if r:
            bon, bas = (k, r), k
        else:
            haut = k
    print("  atlas : %d planches, %.0f px par stud" % (len(D), bon[0]))
    return bon[1]


def poser_uv(place, pl, u, v):
    x, y, d, t, u0, v0 = place[pl]
    a, b = (u - u0) * d, (v - v0) * d
    if t:
        a, b = b, a
    return ((x + a) / RES, (y + b) / RES)


def souder(M, place):
    """-> dict de tableaux : sommets, faces, uv par coin, normales par coin, matière, volume, copie. Faces orientées vers l'extérieur."""
    import bmesh
    ids, pos, F, garde = {}, [], [], []
    for f in M.f:
        q = []
        for p in f[0]:
            k = (f[4],) + tuple(round(c, 5) for c in p)
            if k not in ids:
                ids[k] = len(pos)
                pos.append(p)
            q.append(ids[k])
        r, u = [], []
        for i, a in enumerate(q):
            if a != q[i - 1]:
                r.append(a)
                u.append(f[1][i])
        if len(set(r)) == len(r) and len(r) >= 3:
            # tout en triangles, coupés par la diagonale la plus courte
            if len(r) == 4:
                d = lambda a, b: np.linalg.norm(Z(pos[r[a]]) - Z(pos[r[b]]))
                T = ((0, 1, 2), (0, 2, 3)) if d(0, 2) <= d(1, 3) else ((0, 1, 3), (1, 2, 3))
            else:
                T = [(0, i, i + 1) for i in range(1, len(r) - 1)]
            for t in T:
                P = [Z(pos[r[i]]) for i in t]
                if np.linalg.norm(np.cross(P[1] - P[0], P[2] - P[0])) < 1e-12:
                    continue
                F.append([r[i] for i in t])
                garde.append(([u[i] for i in t], f[2], f[3], f[4], f[5], f[6], f[7]))
    # orientation : par volume, avec bmesh
    bm = bmesh.new()
    vs = [bm.verts.new(p) for p in pos]
    bf = []
    for t in F:
        try:
            bf.append(bm.faces.new([vs[i] for i in t]))
        except ValueError:
            raise RuntimeError("face en double dans %s : %s" % (M.nom, [pos[i] for i in t]))
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    bm.verts.index_update()
    faces, uvs = [], []
    for f, t, g in zip(bf, F, garde):
        o = [v.index for v in f.verts]
        faces.append(o)
        uvs.append([poser_uv(place, g[1], *g[0][t.index(i)]) for i in o])
    bm.free()
    pos = Z(pos)
    faces = Z(faces)
    N = np.cross(pos[faces[:, 1]] - pos[faces[:, 0]], pos[faces[:, 2]] - pos[faces[:, 0]])
    aire = np.linalg.norm(N, axis=1)
    n = N / aire[:, None]
    # normales de coin : moyenne pondérée par la surface, entre faces du même volume à moins de 50 degrés
    # (un polygone coupé en triangles ne compte qu'une fois, avec sa surface entière : sinon l'ombrage dépend de la coupe)
    po, liss = Z([g[5] for g in garde]), Z([g[6] for g in garde])
    _, po = np.unique(po, return_inverse=True)
    PN = np.zeros((po.max() + 1, 3))
    np.add.at(PN, po, N)
    un = PN / (np.linalg.norm(PN, axis=1, keepdims=True) + 1e-12)
    voisins = [{} for _ in pos]
    for i, f in enumerate(faces):
        for v in f:
            voisins[v][po[i]] = liss[i]
    cn = np.zeros((len(faces), 3, 3))
    for i, f in enumerate(faces):
        a = un[po[i]]
        for k, v in enumerate(f):
            cn[i, k] = norme(sum(PN[j] for j, l in voisins[v].items() if l == liss[i] and a @ un[j] > 0.64))
    return dict(pos=pos, faces=faces, uv=Z(uvs), nor=cn, nf=n, mat=Z([g[2] for g in garde]), vol=Z([g[3] for g in garde]), copie=Z([g[4] for g in garde]), pl=[g[1] for g in garde])


def maillage(nom, g, mat, quoi=None):
    k = np.ones(len(g["faces"]), bool) if quoi is None else quoi
    me = bpy.data.meshes.new(nom)
    f = g["faces"][k]
    u, inv = np.unique(f, return_inverse=True)
    f = inv.reshape(f.shape)
    me.from_pydata([tuple(p) for p in g["pos"][u]], [], [tuple(map(int, t)) for t in f])
    me.uv_layers.new(name="UVMap").data.foreach_set("uv", g["uv"][k].astype(np.float32).ravel())
    me.polygons.foreach_set("use_smooth", [True] * len(f))
    me.normals_split_custom_set([tuple(v) for v in g["nor"][k].reshape(-1, 3)])
    me.materials.append(mat)
    me.update()
    return me


def cube(nom, p, c=0.02):
    h = c / 2
    v = [(p[0] + a * h, p[1] + b * h, p[2] + d * h) for a in (-1, 1) for b in (-1, 1) for d in (-1, 1)]
    me = bpy.data.meshes.new(nom)
    me.from_pydata(v, [], [(0, 1, 3, 2), (4, 6, 7, 5), (0, 4, 5, 1), (2, 3, 7, 6), (0, 2, 6, 4), (1, 5, 7, 3)])
    me.uv_layers.new(name="UVMap")
    return me
