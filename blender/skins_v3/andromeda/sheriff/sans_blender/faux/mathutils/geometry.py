"""triangulation d'un polygone à trous (oreilles) : même signature que Blender"""
import numpy as np
def _croix(o, a, b): return (a[0]-o[0])*(b[1]-o[1])-(a[1]-o[1])*(b[0]-o[0])
def delaunay_2d_cdt(V, E, F, t, eps):
    P = [(float(v.x), float(v.y)) for v in V]
    n = len(P)
    # croisements -> on renvoie un point de plus, comme Blender
    A, B = np.array([P[a] for a, b in E]), np.array([P[b] for a, b in E])
    extra = 0
    for i in range(len(E)):
        a, b = A[i], B[i]; c, d = A[i+1:], B[i+1:]
        k = np.array([len({*E[i], *E[j]}) == 4 for j in range(i+1, len(E))], bool)
        if not k.any(): continue
        c, d = c[k], d[k]
        s1 = (b[0]-a[0])*(c[:,1]-a[1])-(b[1]-a[1])*(c[:,0]-a[0]); s2 = (b[0]-a[0])*(d[:,1]-a[1])-(b[1]-a[1])*(d[:,0]-a[0])
        e = d-c; s3 = e[:,0]*(a[1]-c[:,1])-e[:,1]*(a[0]-c[:,0]); s4 = e[:,0]*(b[1]-c[:,1])-e[:,1]*(b[0]-c[:,0])
        extra += int(((s1*s2 < -1e-12) & (s3*s4 < -1e-12)).sum())
    Q = np.array(P)                                          # points confondus : Blender les fond en un seul
    dd = np.hypot(Q[:, None, 0] - Q[None, :, 0], Q[:, None, 1] - Q[None, :, 1]); extra += int((np.triu(dd <= 1e-6, 1)).any(0).sum())
    if extra:
        return [Vx(p) for p in P] + [Vx(P[0])]*extra, [], [], [[i] for i in range(n)] + [[]]*extra, [], []
    # boucles
    suiv = dict(E); reste, L = set(range(n)), []
    while reste:
        s = min(reste); b = [s]; reste.discard(s); q = suiv[s]
        while q != s: b.append(q); reste.discard(q); q = suiv[q]
        L.append(b)
    aire = lambda b: sum(P[a][0]*P[c][1]-P[c][0]*P[a][1] for a, c in zip(b, b[1:]+b[:1]))/2
    L.sort(key=lambda b: -abs(aire(b)))
    def dans(p, b):
        r = False
        for a, c in zip(b, b[1:]+b[:1]):
            (x0, y0), (x1, y1) = P[a], P[c]
            if (y0 > p[1]) != (y1 > p[1]) and p[0] < (x1-x0)*(p[1]-y0)/(y1-y0)+x0: r = not r
        return r
    T = []; faits = []
    for b in L:                                            # dehors / trou selon la profondeur
        prof = [c for c in faits if dans(P[b[0]], c[0])]
        if len(prof) % 2 == 0: faits.append([b if aire(b) > 0 else b[::-1], []])
        else: prof[-1][1].append(b if aire(b) < 0 else b[::-1]); faits.append([b, None])
    for b, trous in faits:
        if trous is None: continue
        poly = list(b)
        for h in sorted(trous, key=lambda h: -max(P[i][0] for i in h)):
            k = max(range(len(h)), key=lambda i: P[h[i]][0]); m = P[h[k]]
            best = None
            tous = [(x, y) for q in [poly] + trous for x, y in zip(q, q[1:]+q[:1])]
            for j in sorted(range(len(poly)), key=lambda j: (P[poly[j]][0]-m[0])**2+(P[poly[j]][1]-m[1])**2):
                q = P[poly[j]]
                ok = True
                for x, y in tous:
                    a, c = P[x], P[y]
                    if a in (m, q) or c in (m, q): continue
                    if _croix(m, q, a)*_croix(m, q, c) < 0 and _croix(a, c, m)*_croix(a, c, q) < 0: ok = False; break
                if ok: best = j; break
            poly = poly[:best+1] + h[k:] + h[:k+1] + poly[best:]
        I = list(poly); garde = 0
        while len(I) > 3 and garde < 20000:
            garde += 1; mieux = None
            for i in range(len(I)):
                a, c, d = I[i-1], I[i], I[(i+1) % len(I)]
                pa, pc, pd = P[a], P[c], P[d]
                ar = _croix(pa, pc, pd)
                if ar <= 1e-10: continue
                if any(_croix(pa, pc, P[q]) >= -1e-12 and _croix(pc, pd, P[q]) >= -1e-12 and _croix(pd, pa, P[q]) >= -1e-12 for q in I if P[q] not in (pa, pc, pd)): continue
                l = max((pa[0]-pd[0])**2+(pa[1]-pd[1])**2, (pa[0]-pc[0])**2+(pa[1]-pc[1])**2, (pc[0]-pd[0])**2+(pc[1]-pd[1])**2)
                s = ar/l
                if mieux is None or s > mieux[0]: mieux = (s, i)
                if s > 0.6: break
            if mieux is None: break
            i = mieux[1]; T.append((I[i-1], I[i], I[(i+1) % len(I)])); I.pop(i)
        if len(I) == 3: T.append(tuple(I))
    return [Vx(p) for p in P], [], T, [[i] for i in range(n)], [], []
from mathutils import Vector
class Vx(Vector): pass
