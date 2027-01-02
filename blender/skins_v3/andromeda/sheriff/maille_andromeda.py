# -*- coding: utf-8 -*-
"""
SIX SHOTS, Sheriff ANDROMEDA : L'OUTIL DE MAILLAGE (celui du Sheriff LAST TRAIN, recopié ici pour que le dossier se suffise à lui-même).
Tout est fait de volumes FERMÉS, en millimètres. Chaque face sait dans quelle « planche » de l'atlas elle se déplie, et de quelle matière elle est.
Une face « copie » relit le dessin d'une autre (miroir, rivets...) : elle ne prend pas de place dans l'atlas et n'est pas cuite.
"""
import bpy, bmesh, math
import numpy as np
from mathutils import Vector, Matrix
from mathutils.geometry import delaunay_2d_cdt
Z = np.array
RES, MARGE = 2048, 5
ESSAI = False                                      # vrai : on signale les contours fautifs sans s'arrêter
NOIR, GALAXIE, ARGENT, ACIER, FIL, ROUGE, SUIE, LAITON, PLOMB, LISSE = range(10)      # polymère quadrillé, laque de galaxie, vis et culots, acier brossé, fil poli, point rouge, suie, laiton, plomb, polymère lisse
OR = ARGENT


def norme(v):
    v = Z(v, float)
    return v / (np.linalg.norm(v) + 1e-12)


class Repere:
    """origine et axes : point(u, v, h) = O + u U + v V + h N"""
    def __init__(s, O=(0, 0, 0), U=(1, 0, 0), V=(0, 1, 0), N=None):
        s.O, s.U, s.V = Z(O, float), norme(U), norme(V)
        s.N = norme(np.cross(s.U, s.V)) if N is None else norme(N)

    def __call__(s, u, v, h):
        return tuple(s.O + u * s.U + v * s.V + h * s.N)


FLANC = Repere((0, 0, 0), (0, 1, 0), (0, 0, 1))       # contours (y, z), h = x (flanc gauche : h > 0)
DOS = Repere((0, 0, 0), (1, 0, 0), (0, 0, 1), (0, 1, 0))      # contours (x, z), h = y (vers le joueur)
DESSUS = Repere((0, 0, 0), (1, 0, 0), (0, 1, 0))      # contours (x, y), h = z


class Planches:
    def __init__(s):
        s.d = {}

    def note(s, nom, uv, dens):
        a = s.d.setdefault(nom, [9e9, 9e9, -9e9, -9e9, dens])
        a[0], a[1] = min(a[0], uv[0]), min(a[1], uv[1])
        a[2], a[3] = max(a[2], uv[0]), max(a[3], uv[1])


PL = Planches()
_vol = [0]
_vus = set()


def remise_a_zero():
    PL.d.clear()
    _vus.clear()
    _vol[0] = 0


def decaler(P, d):
    """contour fermé décalé vers l'extérieur de d (bissectrices)"""
    P = np.asarray(P, float)
    e = np.roll(P, -1, 0) - P
    e /= np.linalg.norm(e, axis=1, keepdims=True) + 1e-12
    aire = 0.5 * np.sum(P[:, 0] * np.roll(P[:, 1], -1) - np.roll(P[:, 0], -1) * P[:, 1])
    n = np.stack([e[:, 1], -e[:, 0]], 1) * (1 if aire > 0 else -1)
    m = n + np.roll(n, 1, 0)
    m /= np.linalg.norm(m, axis=1, keepdims=True) + 1e-12
    c = np.clip(np.sum(m * n, 1), 0.45, 1)
    return P + m * (d / c)[:, None]


def arrondir(P, r, n=3):
    """coins d'un contour arrondis ; r = rayon commun ou un par coin"""
    P = [Z(p, float) for p in P]
    r = [r] * len(P) if not isinstance(r, (list, tuple)) else r
    out = []
    for i, p in enumerate(P):
        a, b = P[i - 1] - p, P[(i + 1) % len(P)] - p
        la, lb = np.linalg.norm(a), np.linalg.norm(b)
        a, b = a / la, b / lb
        ang = math.acos(np.clip(a @ b, -1, 1))
        if r[i] <= 0 or ang > math.pi - 0.05:
            out.append(tuple(p))
            continue
        t = min(r[i] / math.tan(ang / 2), 0.48 * la, 0.48 * lb)
        rr = t * math.tan(ang / 2)
        c = p + norme(a + b) * (rr / math.sin(ang / 2))
        u, v = p + a * t - c, p + b * t - c
        w = math.acos(np.clip(norme(u) @ norme(v), -1, 1))
        for k in range(n + 1):
            f = k / n
            out.append(tuple(c + (math.sin((1 - f) * w) * u + math.sin(f * w) * v) / math.sin(w)))
    return out


def arc(cu, cv, r, a0, a1, n):
    return [(cu + r * math.cos(math.radians(a0 + (a1 - a0) * i / n)), cv + r * math.sin(math.radians(a0 + (a1 - a0) * i / n))) for i in range(n + 1)]


def trianguler(boucles):
    """boucles 2D (la première = dehors) -> triangles d'indices dans la liste mise bout à bout (Delaunay contraint)"""
    V, E, k = [], [], 0
    for b in boucles:
        n = len(b)
        V += [Vector((float(p[0]), float(p[1]))) for p in b]
        E += [(k + i, k + (i + 1) % n) for i in range(n)]
        k += n
    v, e, f, ov, oe, of = delaunay_2d_cdt(V, E, [], 1, 1e-6)
    idx = [o[0] if o else -1 for o in ov]
    if len(v) != len(V) or min(idx) < 0:
        raise RuntimeError("triangulation : contour qui se croise (%d -> %d points)" % (len(V), len(v)))
    out = []
    for t in f:
        c = (v[t[0]] + v[t[1]] + v[t[2]]) / 3
        d = 0
        for b in boucles:
            for (x0, y0), (x1, y1) in zip(b, list(b[1:]) + [b[0]]):
                if (y0 > c.y) != (y1 > c.y) and c.x < (x1 - x0) * (c.y - y0) / (y1 - y0) + x0:
                    d ^= 1
        if d:
            out.append([idx[i] for i in t])
    return out


class Maille:
    def __init__(s, nom):
        s.nom, s.f = nom, []                      # face = (points, uv locaux, planche, matière, volume, copie, polygone, lissage)
        s.v, s.np, s.liss = 0, 0, -1

    def volume(s):
        _vol[0] += 1
        s.v = _vol[0]
        return s.v

    def face(s, pts, uvs, pl, mat, dens=1.0, copie=False, suite=False):
        s.np += not suite
        q = [(tuple(map(float, p)), tuple(map(float, u))) for p, u in zip(pts, uvs)]
        q = [c for i, c in enumerate(q) if max(abs(a - b) for a, b in zip(c[0], q[i - 1][0])) > 2e-4]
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

    def pleine(s, plans, pts, uvs, pl, mat, dens=1.0, copie=False):
        """face plane à trous. plans = boucles 2D qui servent à trianguler ; pts, uvs = les mêmes boucles en 3D et en uv"""
        P, U = [p for b in pts for p in b], [u for b in uvs for u in b]
        s.np += 1
        try:
            T = trianguler(plans)
        except RuntimeError as e:
            if not ESSAI:
                raise RuntimeError("%s (%s) : %s" % (pl, s.nom, e))
            print("!!", s.nom, pl, e, [tuple(round(float(c), 1) for c in p) for p in plans[0]], flush=True)
            T = []
        for t in T:
            s.face([P[i] for i in t], [U[i] for i in t], pl, mat, dens, copie, True)

    def transformer(s, debut, f, copie=True, garder=False, fin=None):
        """copie des faces depuis « debut » par la fonction f(point) ; garder=False : on remplace (pas de copie)"""
        neuf, dec = {}, s.np + 1
        s.np += dec
        src = s.f[debut:fin]
        if not garder:
            pass
        for (P, U, pl, m, v, c, q, l) in src:
            if v not in neuf:
                _vol[0] += 1
                neuf[v] = _vol[0]
            s.f.append(([f(p) for p in P], U, pl, m, neuf[v], copie, q + dec, l))

    def miroir(s, debut=0, fin=None):
        s.transformer(debut, lambda p: (-p[0], p[1], p[2]), fin=fin)


def cache(n):
    """uv d'une face cachée : elle lit un petit carré uni"""
    return [(0.1 * (i % 2), 0.1 * (i // 2 % 2)) for i in range(n)]


def nc(mat):
    return "cache_%d" % mat


# ------------------------------------------------------------------ FORMES
def prisme(M, nom, F, contour, h0, h1, mat, c1=0.0, c0=0.0, seg=1, trous=(), dens=1.0, dens_chant=0.8, bout0=False, bout1=True, mat_chant=None, copie=False, chant=True):
    """contour (u, v) extrudé de h0 à h1 dans le repère F. c0 / c1 : chanfrein des deux bouts. bout0 : la face h0 se voit (dessinée à part).
    trous : dict(c=contour, fond=h du fond ou None (percé de part en part), ct=chanfrein, mat=..., dens=...)"""
    M.volume()
    P = Z(contour, float)
    n = len(P)
    L = np.concatenate([[0], np.cumsum(np.linalg.norm(np.roll(P, -1, 0) - P, axis=1))])
    sens = 1 if h1 > h0 else -1
    mc = mat if mat_chant is None else mat_chant
    nb = seg if seg > 0 else 1
    ang = [math.pi / 2 * i / nb for i in range(nb + 1)]

    def bord(h, c, s_):
        """anneaux du chanfrein : du chant vers la face"""
        if c <= 0:
            return [(h, P)]
        return [(h - s_ * c * (1 - math.sin(a)), decaler(P, -c * (1 - math.cos(a)))) for a in ang]
    haut, bas = bord(h1, c1, sens), bord(h0, c0, -sens)
    pt = lambda Q, h: [F(p[0], p[1], h) for p in Q]
    uv = lambda Q: [tuple(p) for p in Q]
    A, B = pt(P, bas[0][0]), pt(P, haut[0][0])
    d = abs(haut[0][0] - bas[0][0])
    for i in range(n):
        j = (i + 1) % n
        q = [(L[i], 0), (L[i + 1], 0), (L[i + 1], d), (L[i], d)] if chant else cache(4)
        M.face([A[i], A[j], B[j], B[i]], q, nom + "_chant" if chant else nc(mc), mc, dens_chant if chant else 0.2, copie)
    for (ha, qa), (hb, qb) in zip(haut, haut[1:]):
        M.bande(pt(qa, ha), pt(qb, hb), uv(qa), uv(qb), nom, mat, True, dens, copie)
    for (ha, qa), (hb, qb) in zip(bas, bas[1:]):
        M.bande(pt(qa, ha), pt(qb, hb), uv(qa), uv(qb), nom + "_b" if bout0 else nom, mat, True, dens, copie)
    H, HB = [haut[-1][1]], [bas[-1][1]]
    for t, T in enumerate(trous):
        C, ct, mt, fo, dt = Z(T["c"], float), T.get("ct", 0.0), T.get("mat", mat), T.get("fond"), T.get("dens", dens_chant)
        m = len(C)
        LT = np.concatenate([[0], np.cumsum(np.linalg.norm(np.roll(C, -1, 0) - C, axis=1))])
        E = decaler(C, ct) if ct > 0 else C
        H.append(E)
        htop = h1 - sens * ct
        if ct > 0:
            M.bande(pt(E, h1), pt(C, htop), uv(E), uv(C), nom, T.get("mat_bord", mt), True, dens, copie)
        hf = h0 if fo is None else fo
        hbas = hf
        if fo is None:
            E0 = decaler(C, ct) if (ct > 0 and T.get("deux", False)) else C
            HB.append(E0)
            if ct > 0 and T.get("deux", False):
                hbas = h0 + sens * ct
                M.bande(pt(E0, h0), pt(C, hbas), uv(E0), uv(C), nom + "_b" if bout0 else nom, mt, True, dens, copie)
        a, b = pt(C, htop), pt(C, hbas)
        dl = abs(htop - hbas)
        for i in range(m):
            j = (i + 1) % m
            q = [(LT[i], 0), (LT[i + 1], 0), (LT[i + 1], dl), (LT[i], dl)] if dt > 0 else cache(4)
            M.face([a[i], a[j], b[j], b[i]], q, nom + "_trou%d" % t if dt > 0 else nc(mt), mt, dt if dt > 0 else 0.2, copie)
        if fo is not None:
            mf = T.get("mat_fond", mt)
            if T.get("fond_dessine"):
                M.pleine([C], [pt(C, hf)], [uv(C)], nom + "_fond%d" % t, mf, dt if dt > 0 else 0.4, copie)
            else:
                M.pleine([C], [pt(C, hf)], [cache(m)], nc(mf), mf, 0.2, copie)
    if bout1:
        M.pleine(H, [pt(q, h1) for q in H], [uv(q) for q in H], nom, mat, dens, copie)
    else:
        M.pleine(H, [pt(q, h1) for q in H], [cache(len(q)) for q in H], nc(mat), mat, 0.2, copie)
    if bout0:
        M.pleine(HB, [pt(q, h0) for q in HB], [uv(q) for q in HB], nom + "_b", mat, dens * (bout0 if bout0 is not True else 1), copie)
    else:
        M.pleine(HB, [pt(q, h0) for q in HB], [cache(len(q)) for q in HB], nc(mat), mat, 0.2, copie)


def tour(M, nom, F, profil, n, mats, dens=1.0, plat=(), angle0=0.0, copie=False, caches=(), ferme=False, etages=None):
    """pièce tournée autour de F.N : profil [(h, r)...], r = 0 aux deux bouts ; mats = une matière par tronçon.
    plat : tronçons dessinés à plat (planche nom_face) ; caches : tronçons jamais vus ; ferme : le profil est une boucle (bague) ;
    etages : {tronçon: nom de planche}, pour des disques qui se recouvriraient vus de face"""
    M.volume()
    e = lambda h, r, a: F(r * math.cos(a), r * math.sin(a), h)
    A = [angle0 + 2 * math.pi * i / n for i in range(n + 1)]
    R = max(r for _, r in profil)
    pr = list(profil) + ([profil[0]] if ferme else [])
    s = 0.0
    for i, ((h0, r0), (h1, r1)) in enumerate(zip(pr, pr[1:])):
        l = math.hypot(h1 - h0, r1 - r0)
        m = mats[i] if isinstance(mats, (list, tuple)) else mats
        a, b = [e(h0, r0, t) for t in A], [e(h1, r1, t) for t in A]
        pt = lambda r, t: (r * math.cos(t), r * math.sin(t))
        if i in caches:
            ua, ub, pl, de = None, None, nc(m), 0.2
        elif etages and i in etages:
            ua, ub, pl, de = [pt(r0, t) for t in A], [pt(r1, t) for t in A], nom + "_" + etages[i], dens
        elif i in plat:
            ua, ub, pl, de = [pt(r0, t) for t in A], [pt(r1, t) for t in A], nom + "_face", dens
        else:
            ua, ub, pl, de = [(R * (t - angle0), s) for t in A], [(R * (t - angle0), s + l) for t in A], nom + "_tour", dens
        s += l
        if r0 < 1e-9 or r1 < 1e-9:
            P, U, r = (b, ub, r1) if r0 < 1e-9 else (a, ua, r0)
            if abs(h0 - h1) < 1e-9:               # un disque plein
                q = [pt(r, t) for t in A[:-1]]
                u = cache(n) if ua is None or pl.endswith("_tour") else U[:-1]
                M.pleine([q], [P[:-1]], [u], nc(m) if ua is None or pl.endswith("_tour") else pl, m, 0.2 if ua is None or pl.endswith("_tour") else de, copie)
                continue
        if ua is None:
            for k in range(n):
                M.face([a[k], a[k + 1], b[k + 1], b[k]], cache(4), pl, m, de, copie)
        else:
            M.bande(a, b, ua, ub, pl, m, False, de, copie)


def loft(M, nom, rings, mat, dens=1.0, copie=False, mats=None, bouts=(False, False), plans=None):
    """tube à section fermée quelconque : rings = anneaux de même nombre de points 3D. mats = matière par côté (facultatif).
    bouts : True = le bout se voit. plans = boucle 2D qui sert à trianguler les bouts (sinon la section est supposée convexe)."""
    M.volume()
    R = Z(rings, float)
    k = R.shape[1]
    lu = np.linalg.norm(np.roll(R, -1, 1) - R, axis=2).max(0)
    U = np.concatenate([[0], np.cumsum(lu)])
    c = R.mean(1)
    V = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(c, axis=0), axis=1))])
    for i in range(len(R) - 1):
        for j in range(k):
            q = (j + 1) % k
            m = mat if mats is None else mats[j][i] if isinstance(mats[j], list) else mats[j]
            M.face([tuple(R[i, j]), tuple(R[i, q]), tuple(R[i + 1, q]), tuple(R[i + 1, j])], [(U[j], V[i]), (U[j + 1], V[i]), (U[j + 1], V[i + 1]), (U[j], V[i + 1])], nom, m, dens, copie)
    for q, vu, sg in ((R[0], bouts[0], 0), (R[-1], bouts[1], 1)):
        o = q.mean(0)
        x = norme(q[0] - o)
        nn = norme(np.sum([np.cross(q[i] - o, q[(i + 1) % k] - o) for i in range(k)], 0))
        y = np.cross(nn, x)
        p2 = [((p - o) @ x, (p - o) @ y) for p in q]
        mt = mat
        if vu:
            M.pleine([plans or p2], [[tuple(p) for p in q]], [p2], nom + "_bout%d" % sg, mt, dens, copie)
        else:
            M.pleine([plans or p2], [[tuple(p) for p in q]], [cache(k)], nc(mt), mt, 0.2, copie)


def lisse(pts, n=4):
    """Catmull-Rom centripète en dimension quelconque"""
    P = [Z(p, float) for p in pts]
    P = [2 * P[0] - P[1]] + P + [2 * P[-1] - P[-2]]
    out = []
    for i in range(1, len(P) - 2):
        p0, p1, p2, p3 = P[i - 1], P[i], P[i + 1], P[i + 2]
        t = [0.0]
        for a, b in ((p0, p1), (p1, p2), (p2, p3)):
            t.append(t[-1] + max(1e-6, np.linalg.norm(b - a)) ** 0.5)
        for k in range(n):
            u = t[1] + (t[2] - t[1]) * k / n
            A1 = (t[1]-u)/(t[1]-t[0])*p0 + (u-t[0])/(t[1]-t[0])*p1
            A2 = (t[2]-u)/(t[2]-t[1])*p1 + (u-t[1])/(t[2]-t[1])*p2
            A3 = (t[3]-u)/(t[3]-t[2])*p2 + (u-t[2])/(t[3]-t[2])*p3
            B1 = (t[2]-u)/(t[2]-t[0])*A1 + (u-t[0])/(t[2]-t[0])*A2
            B2 = (t[3]-u)/(t[3]-t[1])*A2 + (u-t[1])/(t[3]-t[1])*A3
            out.append((t[2]-u)/(t[2]-t[1])*B1 + (u-t[1])/(t[2]-t[1])*B2)
    out.append(P[-2])
    return np.array(out)


def tube(M, nom, pts, r, mat, seg=8, dens=1.0, copie=False, bouts=(False, False)):
    """tuyau rond le long d'un chemin 3D"""
    P = Z(pts, float)
    T = np.gradient(P, axis=0)
    ref = Z((0, 0, 1.0)) if abs(norme(P[-1] - P[0])[2]) < 0.8 else Z((1.0, 0, 0))
    rings = []
    for i, (p, t) in enumerate(zip(P, T)):
        t = norme(t)
        ref = norme(ref - t * (ref @ t))
        b = np.cross(t, ref)
        ri = r[i] if hasattr(r, "__len__") else r
        rings.append([p + ri * (math.cos(a) * ref + math.sin(a) * b) for a in (2 * math.pi * (k + 0.5) / seg for k in range(seg))])
    loft(M, nom, rings, mat, dens, copie, bouts=bouts)


def _tete(M, F, prof, n, mat, nom, tourne, dens=1.6):
    copie = nom in _vus
    _vus.add(nom)
    M.volume()
    A = [tourne + 2 * math.pi * i / n for i in range(n)]
    an = [[F(r * math.cos(t), r * math.sin(t), h) for t in A] for h, r in prof]
    R = prof[0][1]
    un = [[(r * k * math.cos(t), r * k * math.sin(t)) for t in A] for (h, r), k in zip(prof, [1.45 if len(prof) > 2 else 1.5] + [1.0] * (len(prof) - 1))]
    q = [(math.cos(t), math.sin(t)) for t in A]
    M.pleine([q], [an[0]], [cache(n)], nc(mat), mat, 0.2, copie)
    for a, b, u, v in zip(an, an[1:], un, un[1:]):
        M.bande(a, b, u, v, nom, mat, True, dens, copie)
    M.pleine([q], [an[-1]], [un[-1]], nom, mat, dens, copie)


def rivet(M, F, r=2.1, h=1.5, n=7, mat=OR, nom="rivet", enfonce=2.2):
    """tête ronde posée à l'origine de F, vers F.N. Tous les rivets du même nom partagent un dessin."""
    _tete(M, F, [(-enfonce, r), (0.42 * h, 0.96 * r), (0.92 * h, 0.56 * r)] if r > 1.7 else [(-enfonce, r), (0.8 * h, 0.72 * r)], n if r > 1.7 else 6, mat, nom, math.pi / n)


def boulon(M, F, r=2.1, h=1.5, mat=OR, nom="boulon", enfonce=2.2, tourne=0.0):
    _tete(M, F, [(-enfonce, r), (h, 0.86 * r)], 6, mat, nom, tourne)


def anneau(M, nom, F, ext, inte, h0, h1, c, mat, dens=1.0, mat_int=None):
    """cadre en relief : deux contours de même nombre de points, arêtes abattues, volume fermé"""
    M.volume()
    E, I = Z(ext, float), Z(inte, float)
    e2, i2 = decaler(E, -c), decaler(I, c)
    dv = abs(h1 - h0) - c
    an = [(h0, I, decaler(I, -dv)), (h1 - c, I, I), (h1, i2, i2), (h1, e2, e2), (h1 - c, E, E), (h0, E, decaler(E, dv))]
    for k, ((a, P, u), (b, Q, v)) in enumerate(zip(an, an[1:])):
        M.bande([F(*p, a) for p in P], [F(*p, b) for p in Q], [tuple(p) for p in u], [tuple(p) for p in v], nom, mat_int if (k == 0 and mat_int is not None) else mat, True, dens)
    for i in range(len(E)):
        j = (i + 1) % len(E)
        M.face([F(*E[i], h0), F(*E[j], h0), F(*I[j], h0), F(*I[i], h0)], cache(4), nc(mat), mat, 0.2)


# ------------------------------------------------------------------ ATLAS
def ranger(D):
    """nom -> [u0, v0, u1, v1, densité] ; rend nom -> (x, y, px par mm, tourné, u0, v0), à la plus grande densité commune qui tient"""
    def essai(k):
        L = np.array([[0, 0, RES, RES]], np.int64)          # rectangles libres : x0, y0, x1, y1
        out, T = {}, []
        for n, (u0, v0, u1, v1, d) in D.items():
            dd = k * d
            T.append((n, max(3, math.ceil((u1 - u0) * dd)) + 2 * MARGE, max(3, math.ceil((v1 - v0) * dd)) + 2 * MARGE, dd))
        if sum(t[1] * t[2] for t in T) > RES * RES:
            return None
        for n, w, h, dd in sorted(T, key=lambda t: -max(t[1], t[2]) * 4096 - min(t[1], t[2])):
            W, H = L[:, 2] - L[:, 0], L[:, 3] - L[:, 1]
            mieux = None
            for a, b, t in ((w, h, False), (h, w, True)):
                ok = (W >= a) & (H >= b)
                if ok.any():
                    s = np.where(ok, np.minimum(W - a, H - b) * 10000 + np.maximum(W - a, H - b), 10 ** 9)
                    i = int(np.argmin(s))
                    if mieux is None or s[i] < mieux[0]:
                        mieux = (s[i], int(L[i, 0]), int(L[i, 1]), a, b, t)
            if mieux is None:
                return None
            _, x, y, a, b, t = mieux
            out[n] = (x + MARGE, y + MARGE, dd, t, D[n][0], D[n][1])
            X, Y = x + a, y + b
            touche = (x < L[:, 2]) & (X > L[:, 0]) & (y < L[:, 3]) & (Y > L[:, 1])
            Q = L[touche]
            N = [L[~touche]]
            for cond, col, val in ((x > Q[:, 0], 2, x), (X < Q[:, 2], 0, X), (y > Q[:, 1], 3, y), (Y < Q[:, 3], 1, Y)):
                q = Q[cond].copy()
                q[:, col] = val
                N.append(q)
            L = np.unique(np.concatenate(N), axis=0)
            L = L[(L[:, 2] - L[:, 0] > 12) & (L[:, 3] - L[:, 1] > 12)]
            dans = (L[:, None, 0] >= L[None, :, 0]) & (L[:, None, 1] >= L[None, :, 1]) & (L[:, None, 2] <= L[None, :, 2]) & (L[:, None, 3] <= L[None, :, 3])
            np.fill_diagonal(dans, False)
            L = L[~dans.any(1)]
        return out
    bas, haut, bon = 1.5, 12.0, None
    for _ in range(10):
        k = (bas + haut) / 2
        r = essai(k)
        if r:
            bon, bas = (k, r), k
        else:
            haut = k
    print("  atlas : %d planches, %.2f px par mm (densité 1)" % (len(D), bon[0]), flush=True)
    return bon[1], bon[0]


def poser_uv(place, pl, u, v):
    x, y, d, t, u0, v0 = place[pl]
    a, b = (u - u0) * d, (v - v0) * d
    if t:
        a, b = b, a
    return ((x + a) / RES, (y + b) / RES)


def souder(M, place):
    """-> tableaux : sommets (mm), faces, uv et normales par coin, matière, volume, copie, planche. Faces orientées vers l'extérieur."""
    ids, pos, F, garde = {}, [], [], []
    for f in M.f:
        q = []
        for p in f[0]:
            k = (f[4],) + tuple(round(c, 3) for c in p)
            if k not in ids:
                ids[k] = len(pos)
                pos.append(p)
            q.append(ids[k])
        r, u = [], []
        for i, a in enumerate(q):
            if a != q[i - 1]:
                r.append(a)
                u.append(f[1][i])
        if len(set(r)) != len(r) or len(r) < 3:
            continue
        if len(r) == 4:
            d = lambda a, b: np.linalg.norm(Z(pos[r[a]]) - Z(pos[r[b]]))
            T = ((0, 1, 2), (0, 2, 3)) if d(0, 2) <= d(1, 3) else ((0, 1, 3), (1, 2, 3))
        else:
            T = [(0, i, i + 1) for i in range(1, len(r) - 1)]
        for t in T:
            P = [Z(pos[r[i]]) for i in t]
            if np.linalg.norm(np.cross(P[1] - P[0], P[2] - P[0])) < 1e-6:
                continue
            F.append([r[i] for i in t])
            garde.append(([u[i] for i in t], f[2], f[3], f[4], f[5], f[6], f[7]))
    bm = bmesh.new()
    vs = [bm.verts.new(p) for p in pos]
    bf = []
    for t, g in zip(F, garde):
        try:
            bf.append(bm.faces.new([vs[i] for i in t]))
        except ValueError:
            raise RuntimeError("face en double dans %s (%s) : %s" % (M.nom, g[1], [pos[i] for i in t]))
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    bm.verts.index_update()
    faces, uvs = [], []
    for f, t, g in zip(bf, F, garde):
        o = [v.index for v in f.verts]
        faces.append(o)
        uvs.append([poser_uv(place, g[1], *g[0][t.index(i)]) for i in o])
    bm.free()
    pos, faces = Z(pos), Z(faces)
    N = np.cross(pos[faces[:, 1]] - pos[faces[:, 0]], pos[faces[:, 2]] - pos[faces[:, 0]])
    vol = Z([g[3] for g in garde])
    uvs = Z(uvs)
    # sens : le volume signé de chaque volume fermé doit être positif
    sv = np.einsum("ij,ij->i", pos[faces[:, 0]], np.cross(pos[faces[:, 1]], pos[faces[:, 2]]))
    for v in np.unique(vol):
        k = vol == v
        if sv[k].sum() < 0:
            faces[k] = faces[k][:, ::-1]
            uvs[k] = uvs[k][:, ::-1]
            N[k] = -N[k]
    n = N / np.linalg.norm(N, axis=1, keepdims=True)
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
            cn[i, k] = norme(sum(PN[j] for j, l in voisins[v].items() if l == liss[i] and a @ un[j] > (0.20 if liss[i] >= 1000 else 0.66)))      # lissage >= 1000 : pièce ronde, jamais d'arête vive
    return dict(pos=pos, faces=faces, uv=uvs, nor=cn, nf=n, mat=Z([g[2] for g in garde]), vol=vol, copie=Z([g[4] for g in garde]), pl=[g[1] for g in garde])


def maillage(nom, g, mat, quoi=None, ech=0.001):
    k = np.ones(len(g["faces"]), bool) if quoi is None else quoi
    me = bpy.data.meshes.new(nom)
    f = g["faces"][k]
    u, inv = np.unique(f, return_inverse=True)
    f = inv.reshape(f.shape)
    me.from_pydata([tuple(p * ech) for p in g["pos"][u]], [], [tuple(map(int, t)) for t in f])
    me.uv_layers.new(name="UVMap").data.foreach_set("uv", g["uv"][k].astype(np.float32).ravel())
    me.polygons.foreach_set("use_smooth", [True] * len(f))
    me.normals_split_custom_set([tuple(v) for v in g["nor"][k].reshape(-1, 3)])
    me.materials.append(mat)
    me.update()
    return me


# ------------------------------------------------------------------ AJOUTS v3
def delaunay(P):
    """Bowyer-Watson, quelques centaines de points -> triangles (indices), sens direct"""
    P = np.asarray(P, float)
    n = len(P)
    c, r = P.mean(0), 50 * np.ptp(P, axis=0).max()
    rng = np.random.default_rng(5)
    Q = np.vstack([P + rng.normal(0, 1e-7 * r, P.shape), c + Z([[-r, -r], [r, -r], [0, r]])])
    T, C = [(n, n + 1, n + 2)], []

    def cercle(t):
        a, b, d = Q[list(t)]
        M = 2 * Z([b - a, d - a])
        o = np.linalg.solve(M, Z([b @ b - a @ a, d @ d - a @ a]))
        return (o[0], o[1], (o - a) @ (o - a))
    C = [cercle(T[0])]
    for i in np.random.default_rng(1).permutation(n):
        A = Z(C)
        k = (A[:, 0] - Q[i, 0]) ** 2 + (A[:, 1] - Q[i, 1]) ** 2 < A[:, 2]
        bord = {}
        for j in np.nonzero(k)[0]:
            t = T[j]
            for e in ((t[0], t[1]), (t[1], t[2]), (t[2], t[0])):
                if (e[1], e[0]) in bord:
                    del bord[(e[1], e[0])]
                else:
                    bord[e] = 1
        g = np.nonzero(~k)[0]
        T, C = [T[j] for j in g], [C[j] for j in g]
        for a, b in bord:
            T.append((a, b, int(i)))
            C.append(cercle(T[-1]))
    return [t for t in T if max(t) < n]


def distance_contour(P, C):
    """distance signée au contour fermé (positive dedans), et le pied"""
    P, C = np.asarray(P, float), np.asarray(C, float)
    a, d = C, np.roll(C, -1, 0) - C
    q = P[:, None] - a
    t = np.clip((q * d).sum(-1) / np.maximum((d * d).sum(1), 1e-15), 0, 1)
    v = q - t[..., None] * d
    r = np.sqrt((v ** 2).sum(-1)).min(1)
    b = np.roll(C, -1, 0)
    y = P[:, 1][:, None]
    k = (a[:, 1] <= y) != (b[:, 1] <= y)
    with np.errstate(divide="ignore", invalid="ignore"):
        x = a[:, 0] + (y - a[:, 1]) / (b[:, 1] - a[:, 1]) * d[:, 0]
    return np.where((k & (P[:, 0][:, None] < x)).sum(1) % 2 == 1, r, -r)


def coussin(M, nom, F, contour, mur, haut, niveaux, pas, mat, dens=1.0, dens_chant=0.8, points=(), trous=(), dens_trou=0.8):
    """Plaque aux bords arrondis, suivant exactement un contour (y, z) : le chant va de -mur à +mur, puis l'épaule monte jusqu'à haut(P, d).
    mur(P) et haut(P, d) en mm (d = distance au bord) ; niveaux = distances des rangs de l'épaule ; pas = maille du plat ; points = points imposés ; trous = contours percés."""
    B = [[tuple(p) for p in np.asarray(contour, float)]] + [[tuple(p) for p in np.asarray(t, float)] for t in trous]
    ajouts = np.zeros((0, 2))
    for essai in range(12):
        D = [Z(b) for b in B]
        dist = lambda P: np.minimum(distance_contour(P, D[0]), np.min([-distance_contour(P, t) for t in D[1:]], 0) if len(D) > 1 else 1e9)
        I = [Z(points, float).reshape(-1, 2)] if len(points) else []
        pris = I[0].copy() if I else np.zeros((0, 2))
        for d in niveaux:
            C = []
            for k, b in enumerate(D):
                q = decaler(b, -d if k == 0 else d)
                C += [q, (q + np.roll(q, -1, 0)) / 2]
            C = np.concatenate(C)
            C = C[dist(C) > 0.90 * d]
            for p in C:
                if not len(pris) or np.min(np.hypot(*(pris - p).T)) > 0.80 * max(d, 0.9):
                    pris = np.vstack([pris, p])
        lo, hi = D[0].min(0), D[0].max(0)
        X, Y = np.meshgrid(np.arange(lo[0], hi[0], pas), np.arange(lo[1], hi[1], pas * 0.87))
        X = X + (np.arange(X.shape[0])[:, None] % 2) * pas / 2
        G = np.stack([X.ravel(), Y.ravel()], 1)
        G = G[dist(G) > niveaux[-1] + 0.45 * pas]
        for p in G:
            if not len(pris) or np.min(np.hypot(*(pris - p).T)) > 0.75 * pas:
                pris = np.vstack([pris, p])
        pris = np.vstack([pris, ajouts])
        nb = [len(b) for b in B]
        V = np.vstack(D + [pris])
        T = delaunay(V)
        E = {frozenset(e) for t in T for e in ((t[0], t[1]), (t[1], t[2]), (t[2], t[0]))}
        o, manque, N = 0, 0, []
        for b in B:
            n, r = len(b), []
            for i in range(n):
                r.append(b[i])
                if frozenset((o + i, o + (i + 1) % n)) not in E:
                    manque += 1
                    r.append(tuple((Z(b[i]) + Z(b[(i + 1) % n])) / 2))
            N.append(r)
            o += n
        if not manque:
            # une arête qui va d'un bord à un autre sans passer par le plat creuserait une rigole en travers : un point au milieu
            nc_ = sum(nb)
            cote = {frozenset((s + i, s + (i + 1) % len(b))) for s, b in zip(np.cumsum([0] + nb), B) for i in range(len(b))}
            m = Z([(V[a] + V[b]) / 2 for a, b in (tuple(e) for e in E if e not in cote) if a < nc_ and b < nc_]).reshape(-1, 2)
            m = m[dist(m) > 0.9 * niveaux[0]] if len(m) else m
            if not len(m):
                break
            ajouts = np.vstack([ajouts, m])
            manque = len(m)
            continue
        B = N
    if manque:
        raise RuntimeError("coussin %s : %d bords perdus" % (nom, manque))
    cen = V[Z(T)].mean(1)
    T = [t for t, k in zip(T, dist(cen)) if k > 0]
    nc_ = sum(nb)
    d = np.concatenate([np.zeros(nc_), dist(pris)])
    h = np.where(np.arange(len(V)) < nc_, mur(V), haut(V, np.maximum(d, 0)))
    M.volume()
    for s, cp in ((1, False), (-1, True)):
        for t in T:
            M.face([F(V[i, 0], V[i, 1], s * h[i]) for i in t], [tuple(V[i]) for i in t], nom, mat, dens, cp)
    o = 0
    for k, n in enumerate(nb):
        b = V[o:o + n]
        L = np.concatenate([[0], np.cumsum(np.linalg.norm(np.roll(b, -1, 0) - b, axis=1))])
        for i in range(n):
            j = (i + 1) % n
            a, c = h[o + i], h[o + j]
            M.face([F(*b[i], -a), F(*b[j], -c), F(*b[j], c), F(*b[i], a)], [(L[i], -a), (L[i + 1], -c), (L[i + 1], c), (L[i], a)], nom + ("_chant" if k == 0 else "_trou%d" % k), mat, dens_chant if k == 0 else dens_trou)
        o += n
    return dict(points=V, hauteur=h, triangles=T)


def loft_sym(M, nom, rings, mat, dens=1.0, mats=None, dens_mil=None, bouts=(False, False), plans=None):
    """loft d'une section symétrique en x : rings = anneaux [milieu avant?, côté gauche..., côté droit...] ; le droit relit le dessin du gauche.
    Les faces à cheval sur le milieu (leurs deux bouts sont le miroir l'un de l'autre) ont leur planche nom_mil<k>."""
    M.volume()
    R = Z(rings, float)
    k = R.shape[1]
    # miroir de chaque point
    mi = [int(np.argmin(np.abs(R[:, :, 0] + R[:, j:j + 1, 0]).sum(0) + np.linalg.norm(R[:, :, 1:] - R[:, j:j + 1, 1:], axis=2).sum(0))) for j in range(k)]
    g = [j for j in range(k) if R[:, j, 0].mean() >= -1e-6]
    lu = np.linalg.norm(np.roll(R, -1, 1) - R, axis=2).max(0)
    # abscisse le long du côté gauche
    U, s = {}, 0.0
    dep = next(j for j in g if (j - 1) % k not in g or mi[j] == j)
    j = dep
    while j in g and j not in U:
        U[j] = s
        s += lu[j]
        j = (j + 1) % k
    for j in range(k):
        if j not in U:
            U[j] = U[mi[j]]
    c = R.mean(1)
    V = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(c, axis=0), axis=1))])
    for i in range(len(R) - 1):
        for j in range(k):
            q = (j + 1) % k
            m = mat if mats is None else mats[j][i] if isinstance(mats[j], list) else mats[j]
            P = [tuple(R[i, j]), tuple(R[i, q]), tuple(R[i + 1, q]), tuple(R[i + 1, j])]
            if mi[j] == q and q != j:
                M.face(P, [(P[0][0], V[i]), (P[1][0], V[i]), (P[2][0], V[i + 1]), (P[3][0], V[i + 1])], "%s_mil%d" % (nom, j), m, dens if dens_mil is None else dens_mil)
            else:
                droit = R[:, j, 0].mean() + R[:, q, 0].mean() < 0
                M.face(P, [(U[j], V[i]), (U[q], V[i]), (U[q], V[i + 1]), (U[j], V[i + 1])], nom, m, dens, droit)
    for q, vu, sg in ((R[0], bouts[0], 0), (R[-1], bouts[1], 1)):
        o = q.mean(0)
        x = norme(q[0] - o)
        nn = norme(np.sum([np.cross(q[i] - o, q[(i + 1) % k] - o) for i in range(k)], 0))
        y = np.cross(nn, x)
        p2 = [((p - o) @ x, (p - o) @ y) for p in q]
        if vu:
            M.pleine([plans or p2], [[tuple(p) for p in q]], [p2], nom + "_bout%d" % sg, mat, dens)
        else:
            M.pleine([plans or p2], [[tuple(p) for p in q]], [cache(k)], nc(mat), mat, 0.2)
