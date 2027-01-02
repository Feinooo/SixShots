# -*- coding: utf-8 -*-
"""
SIX SHOTS, Sheriff SWITCHBACK : LES PIÈCES SANS BLENDER (la file d'attente est longue). Python seul : python.exe -I -B sans_blender.py
Écrit _cache/libre.npz (triangles : pos mm, nor, loc, zone, piece) pour apercu_numpy.py. Le FBX livré vient toujours de build_switchback.py. (delaunay : repris du couteau)
"""
import sys, os, types, math, time
sys.dont_write_bytecode = True
ICI = os.path.dirname(os.path.abspath(__file__))
if ICI not in sys.path:
    sys.path.insert(0, ICI)
import numpy as np
try:
    sys.stdout.reconfigure(encoding='utf-8')
except Exception:
    pass


def delaunay(P, aretes):
    """Delaunay contraint : insertion (Bowyer-Watson) puis bascules"""
    P = np.asarray(P, float)
    n = len(P)
    rng = np.random.default_rng(1)
    P = P + rng.normal(size=P.shape) * 1e-9
    c, r = P.mean(0), np.ptp(P, 0).max() * 20
    Q = np.vstack([P, c + [(-r, -r), (r, -r), (0, r)]])
    T = [(n, n + 1, n + 2)]

    def cer(t):
        a, b, d = Q[list(t)]
        m = 2 * np.array([b - a, d - a])
        o = np.linalg.solve(m, [(b - a) @ (b + a), (d - a) @ (d + a)])
        return (*o, (o - a) @ (o - a))
    C = np.array([cer(T[0])])
    for i in range(n):
        k = ((Q[i, 0] - C[:, 0]) ** 2 + (Q[i, 1] - C[:, 1]) ** 2) < C[:, 2]
        bord = {}
        for j in np.nonzero(k)[0]:
            a, b, d = T[j]
            for e in ((a, b), (b, d), (d, a)):
                if (e[1], e[0]) in bord:
                    del bord[(e[1], e[0])]
                else:
                    bord[e] = 1
        g = [j for j in range(len(T)) if not k[j]]
        neufs = [(a, b, i) for a, b in bord]
        T = [T[j] for j in g] + neufs
        C = np.vstack([C[g], [cer(t) for t in neufs]])
    cr = lambda a, b, d: (Q[b, 0] - Q[a, 0]) * (Q[d, 1] - Q[a, 1]) - (Q[b, 1] - Q[a, 1]) * (Q[d, 0] - Q[a, 0])
    T = [t if cr(*t) > 0 else (t[0], t[2], t[1]) for t in T]
    V = {}
    for t in T:
        for j in range(3):
            V[(t[j], t[(j + 1) % 3])] = t[(j + 2) % 3]

    def bascule(a, b):
        c_, d = V[(a, b)], V[(b, a)]
        for e in ((a, b), (b, c_), (c_, a), (b, a), (a, d), (d, b)):
            V.pop(e, None)
        for t in ((c_, d, b), (d, c_, a)):
            for j in range(3):
                V[(t[j], t[(j + 1) % 3])] = t[(j + 2) % 3]
    for (a, b) in aretes:
        for _ in range(2000):
            if (a, b) in V or (b, a) in V:
                break
            coupe = [(p, q) for (p, q) in V if p < q and len({a, b, p, q}) == 4 and cr(a, b, p) * cr(a, b, q) < 0 and cr(p, q, a) * cr(p, q, b) < 0]
            fait = False
            for (p, q) in coupe:
                c_, d = V[(p, q)], V.get((q, p))
                if d is not None and cr(c_, d, q) > 0 and cr(d, c_, p) > 0:
                    bascule(p, q)
                    fait = True
                    break
            if not fait:
                print("arête impossible", a, b)
                break
    vus, R = set(), []
    for (a, b), c_ in V.items():
        k = frozenset((a, b, c_))
        if k not in vus and max(k) < n:
            vus.add(k)
            R.append((a, b, c_))
    return R


def cdt(pts, aretes, f=None, o=0, e=1e-5):
    """même contrat que mathutils.geometry.delaunay_2d_cdt pour nos usages : points doubles fondus, arêtes coupées là où elles se croisent ou passent sur un point"""
    P = np.array([[float(p[0]), float(p[1])] for p in pts])
    Q, orig, mapp = [], [], []
    for i, p in enumerate(P):
        d = np.hypot(*(np.array(Q) - p).T) if Q else np.array([9.0])
        j = int(d.argmin())
        if d[j] < 1e-3:
            mapp.append(j)
            orig[j].append(i)
        else:
            mapp.append(len(Q))
            Q.append(p)
            orig.append([i])
    E = [(mapp[a], mapp[b]) for a, b in aretes if mapp[a] != mapp[b]]
    for _ in range(4):                                              # coupe aux croisements
        A, B = np.array([Q[a] for a, _b in E]), np.array([Q[b] for _a, b in E])
        N, fait = [], False
        for k, (a, b) in enumerate(E):
            r, s = B[k] - A[k], B - A
            den = r[0] * s[:, 1] - r[1] * s[:, 0]
            den = np.where(np.abs(den) < 1e-12, 1e-12, den)
            w = A - A[k]
            u, v = (w[:, 0] * s[:, 1] - w[:, 1] * s[:, 0]) / den, (w[:, 0] * r[1] - w[:, 1] * r[0]) / den
            c = list(u[(u > 1e-6) & (u < 1 - 1e-6) & (v > 1e-6) & (v < 1 - 1e-6)])
            q = np.array(Q) - A[k]
            l2 = r @ r
            t = q @ r / l2
            d = np.abs(q[:, 0] * r[1] - q[:, 1] * r[0]) / math.sqrt(l2)
            c += list(t[(d < 1e-3) & (t > 1e-6) & (t < 1 - 1e-6)])
            if not c:
                N.append((a, b))
                continue
            fait = True
            prec = a
            for x in sorted(c):
                p = A[k] + r * x
                dd = np.hypot(*(np.array(Q) - p).T)
                j = int(dd.argmin())
                if dd[j] > 1e-3:
                    Q.append(p)
                    orig.append([])
                    j = len(Q) - 1
                if j != prec:
                    N.append((prec, j))
                prec = j
            if prec != b:
                N.append((prec, b))
        E = N
        if not fait:
            break
    E = list({(min(a, b), max(a, b)) for a, b in E})
    return [tuple(q) for q in Q], E, delaunay(Q, E), orig, [], []


def tessellate(boucles):
    import formes_switchback as F
    B = [[(float(p[0]), float(p[1]), float(p[2]) if len(p) > 2 else 0.0) for p in b] for b in boucles]
    T = np.array([p for b in B for p in b])
    n = np.zeros(3)
    for i in range(len(B[0])):
        n += np.cross(T[i], T[(i + 1) % len(B[0])])
    k = int(np.abs(n).argmax())
    D = np.delete(T, k, 1)
    E, d, bs = [], 0, []
    for b in B:
        E += [(d + i, d + (i + 1) % len(b)) for i in range(len(b))]
        bs.append(D[d:d + len(b)])
        d += len(b)
    R = np.array(delaunay(D, E))
    c = D[R].mean(1)
    ok = np.zeros(len(R), bool)
    for b in bs:
        ok ^= F.dedans(c[:, 0], c[:, 1], b)
    return [tuple(t) for t in R[ok]]


class Vec(tuple):
    def __new__(c, p):
        return tuple.__new__(c, (float(x) for x in p))
    __add__ = lambda s, o: Vec(a + b for a, b in zip(s, o))
    __sub__ = lambda s, o: Vec(a - b for a, b in zip(s, o))
    __mul__ = lambda s, k: Vec(a * k for a in s)
    __truediv__ = lambda s, k: Vec(a / k for a in s)
    length = property(lambda s: math.sqrt(sum(a * a for a in s)))
    normalized = lambda s: s * (1 / (s.length + 1e-12))
    cross = lambda s, o: Vec(np.cross(s, o))

    def orthogonal(s):
        k = int(np.abs(s).argmin())
        return Vec(np.cross(s, np.eye(3)[k]))


class MiniBM:
    """ce qu'il faut de bmesh pour nos solides : sommets, faces"""
    def __init__(s):
        s.p, s.q, s.b, s.bande = [], [], [], 0                      # bande = numéro de la bande tournée (un îlot chacune)
        s.verts = types.SimpleNamespace(new=lambda p: (s.p.append([float(x) for x in p]), len(s.p) - 1)[1])
        s.faces = types.SimpleNamespace(new=lambda f: (s.q.append(list(f)), s.b.append(s.bande), types.SimpleNamespace())[2])


def bm_cyl(bm, r, a0, a1, c2, seg=16, axe="Y", r2=None, rot=0.0):
    r2 = r if r2 is None else r2
    an = [[], []]
    for k in range(seg):
        t = 2 * math.pi * k / seg + rot
        for i, (a, q) in enumerate(((a0, r), (a1, r2))):
            u, v = c2[0] + q * math.sin(t), c2[1] + q * math.cos(t)
            an[i].append(bm.verts.new((a, u, v) if axe == "X" else (u, a, v)))
    bm.faces.new(an[0])
    bm.faces.new(an[1])
    for k in range(seg):
        j = (k + 1) % seg
        bm.faces.new([an[0][k], an[0][j], an[1][j], an[1][k]])


def bm_revolution(bm, profil, seg, centre, axe="Y", mats=None):
    cx, cz = centre
    an = []
    for k in range(seg):
        t = 2 * math.pi * k / seg
        s, c = math.sin(t), math.cos(t)
        an.append([bm.verts.new((cx + r * s, a, cz + r * c) if axe == "Y" else (a, cx + r * s, cz + r * c)) for a, r in profil])
    for i in range(len(profil)):
        j, bm.bande = (i + 1) % len(profil), i
        for k in range(seg):
            A, B = an[k], an[(k + 1) % seg]
            bm.faces.new((A[i], A[j], B[j], B[i]))


def bm_rev_axe(bm, profil, seg, origine, axe, rot0=0.0):
    axe = Vec(axe).normalized()
    u = axe.orthogonal().normalized()
    v = axe.cross(u)
    R = []
    for a, r in profil:
        c = Vec(origine) + axe * a
        R.append([bm.verts.new(c)] if r < 1e-8 else [bm.verts.new(c + (u * math.cos(rot0 + 2 * math.pi * k / seg) + v * math.sin(rot0 + 2 * math.pi * k / seg)) * r) for k in range(seg)])
    for i, (A, B) in enumerate(zip(R, R[1:])):
        bm.bande = i
        for k in range(seg):
            j = (k + 1) % seg
            if len(A) == 1:
                bm.faces.new((A[0], B[k], B[j]))
            elif len(B) == 1:
                bm.faces.new((A[k], A[j], B[0]))
            else:
                bm.faces.new((A[k], A[j], B[j], B[k]))
    for i, r in ((100, R[0]), (101, R[-1])):
        if len(r) > 1:
            bm.bande = i
            bm.faces.new(r)


def solide(M, bm, zone, biseau=0.0, angle=32, vif=None, loc=None, recalc=True):
    M.nouvelle()
    M.__dict__.setdefault("ronds", []).append(M.coque)
    P = np.array(bm.p)
    fs, no, ba = [], [], []
    for f, bande in zip(bm.q, bm.b):
        f = [i for k, i in enumerate(f) if np.linalg.norm(P[i] - P[f[k - 1]]) > 1e-4]
        if len(f) < 3:
            continue
        p = P[f]
        fs.append(f)
        ba.append(bande)
        no.append(sum(np.cross(p[i] - p[0], p[i + 1] - p[0]) for i in range(1, len(p) - 1)) / 2)
    # sens : chaque morceau fermé regarde dehors (volume signé)
    bord = {}
    for i, f in enumerate(fs):
        for a, b in zip(f, f[1:] + f[:1]):
            bord.setdefault((min(a, b), max(a, b)), []).append((i, a < b))
    sens, vus = [1] * len(fs), set()
    for d in range(len(fs)):
        if d in vus:
            continue
        pile, lot = [d], []
        vus.add(d)
        while pile:
            i = pile.pop()
            lot.append(i)
            f = fs[i]
            for a, b in zip(f, f[1:] + f[:1]):
                for j, s in bord[(min(a, b), max(a, b))]:
                    if j not in vus:
                        sens[j] = sens[i] * (1 if s != (a < b) else -1)
                        vus.add(j)
                        pile.append(j)
        c = P[sorted({x for i in lot for x in fs[i]})].mean(0)
        if sum(sens[i] * (no[i] @ (P[fs[i]].mean(0) - c)) for i in lot) < 0:
            for i in lot:
                sens[i] = -sens[i]
    no = [n * s for n, s in zip(no, sens)]
    un = [n / (np.linalg.norm(n) + 1e-12) for n in no]
    aut = {}
    for i, f in enumerate(fs):
        for a in f:
            aut.setdefault(a, []).append(i)
    cv = math.cos(math.radians(vif or 75))
    for i, f in enumerate(fs):
        co = []
        for a in f:
            n = sum(no[j] for j in aut[a] if un[j] @ un[i] > cv)
            co.append((P[a], n / (np.linalg.norm(n) + 1e-12), loc(P[a]) if loc else (0, 0, 0), None))
        for k in range(1, len(co) - 1):
            M.face([co[0], co[k], co[k + 1]], zone, ba[i])


def preparer():
    for n in ("bpy", "bmesh", "mathutils", "mathutils.geometry"):
        sys.modules[n] = types.ModuleType(n)
    sys.modules["bmesh"].new = MiniBM
    sys.modules["mathutils"].Vector, sys.modules["mathutils"].Matrix = Vec, None
    sys.modules["mathutils.geometry"].tessellate_polygon, sys.modules["mathutils.geometry"].delaunay_2d_cdt = tessellate, cdt
    import outils_switchback as O
    O.bm_cyl, O.bm_revolution, O.bm_rev_axe = bm_cyl, bm_revolution, bm_rev_axe
    O.Maille.solide = solide
    return O


def ecrire(M, O, f="libre.npz"):
    D = {k: [] for k in ("pos", "nor", "loc", "zone", "piece", "coque", "bande")}
    noms = list(M)
    for i, n in enumerate(noms):
        for c, z, ile, coque in M[n].f:
            for k in range(1, len(c) - 1):
                t = (c[0], c[k], c[k + 1])
                D["pos"].append([x[0] for x in t]); D["nor"].append([x[1] for x in t]); D["loc"].append([x[2] for x in t]); D["zone"].append(z); D["piece"].append(i); D["coque"].append(coque); D["bande"].append(-1 if ile is None else ile)
    os.makedirs(os.path.join(ICI, "_cache"), exist_ok=True)
    np.savez_compressed(os.path.join(ICI, "_cache", f), pieces=np.array(noms), zones=np.array(O.ZONES), ronds=np.array([(i, c) for i, n in enumerate(noms) for c in getattr(M[n], "ronds", [])]), **{k: np.array(v, np.float32 if k in ("pos", "nor", "loc") else np.int32) for k, v in D.items()})


def ouvertes(M):
    """arêtes qui ne servent pas exactement deux fois, par pièce (coque par coque)"""
    r = {}
    for n, m in M.items():
        a = {}
        for c, z, ile, coque in m.f:
            p = [(coque, *(round(float(t), 3) for t in x[0])) for x in c]
            for i in range(len(p)):
                e = tuple(sorted((p[i - 1], p[i])))
                a[e] = a.get(e, 0) + 1
        q = [e for e, k in a.items() if k != 2]
        if q:
            r[n] = (len(q), {c: [e for e in q if e[0][0] == c][:3] for c in sorted({e[0][0] for e in q})})
    return r


if __name__ == "__main__":
    O = preparer()
    import pieces_switchback as P
    M = P.construire()
    print({n: m.triangles() for n, m in M.items() if not n.startswith("Barillet_")}, "TOTAL", sum(m.triangles() for m in M.values()))
    print("arêtes ouvertes :", ouvertes(M) or "aucune")
    ecrire(M, O)
    import deplier_numpy as De
    D = dict(np.load(os.path.join(ICI, "_cache", "libre.npz")))
    D["uv"], D["dens"] = De.deplier(D)
    np.savez_compressed(os.path.join(ICI, "_cache", "geo.npz"), **D)
    # les bras : rien d'autre dans leurs deux tranches, aussi loin qu'ils balaient (même preuve que les contrôles de Blender, sur les sommets)
    F, pire = P.F, (9e9, "")
    for n, m in M.items():
        q = np.array([x[0] for f in m.f for x in f[0]])
        if n.startswith("Manche_"):
            print("  %s : |X| de %.2f à %.2f ; rayon balayé %.2f" % (n, np.abs(q[:, 0]).min(), np.abs(q[:, 0]).max(), np.hypot(q[:, 1] - F.PIV[0], q[:, 2] - F.PIV[1]).max()))
            continue
        d = np.hypot(q[:, 1] - F.PIV[0], q[:, 2] - F.PIV[1])
        k = d < F.R_TOUR + 1
        if k.any() and F.X_BR0 - np.abs(q[k, 0]).max() < pire[0]:
            pire = (float(F.X_BR0 - np.abs(q[k, 0]).max()), n)
        k = ~k & (np.abs(q[:, 0]) > F.X_BR0)
        if k.any() and d[k].min() - F.R_TOUR < pire[0]:
            pire = (float(d[k].min() - F.R_TOUR), n)
    print("  jeu le plus petit autour des bras, tour complet : %.2f mm (%s)" % pire)
    if "fiche" in sys.argv:
        import build_switchback as B
        B.fiche()
        print("fiche.json écrite")
