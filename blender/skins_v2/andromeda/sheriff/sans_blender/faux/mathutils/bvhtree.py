import numpy as np
def _seg(P, Q, A, B, C):
    """segments PQ contre triangles ABC, un à un"""
    d = Q - P; e1, e2 = B - A, C - A; h = np.cross(d, e2); a = np.sum(e1 * h, 1); ok = np.abs(a) > 1e-16
    a = np.where(ok, a, 1); s = P - A; u = np.sum(s * h, 1) / a; q = np.cross(s, e1); v = np.sum(d * q, 1) / a; t = np.sum(e2 * q, 1) / a
    e = 1e-6
    return ok & (u > e) & (v > e) & (u + v < 1 - e) & (t > e) & (t < 1 - e)
class BVHTree:
    @staticmethod
    def FromPolygons(v, t, epsilon=0.0):
        s = BVHTree(); s.V = np.array(v, np.float64); s.T = np.array(t); s.P = s.V[s.T]; s.lo, s.hi = s.P.min(1), s.P.max(1); return s
    def overlap(s, o):
        lo, hi = np.maximum(s.V.min(0), o.V.min(0)), np.minimum(s.V.max(0), o.V.max(0))
        i = np.nonzero(((s.lo <= hi) & (s.hi >= lo)).all(1))[0]; j = np.nonzero(((o.lo <= hi) & (o.hi >= lo)).all(1))[0]
        out = []
        for k in range(0, len(i), 400):
            a = i[k:k + 400]
            m = ((s.lo[a][:, None] <= o.hi[j][None]) & (s.hi[a][:, None] >= o.lo[j][None])).all(2); x, y = np.nonzero(m)
            if not len(x): continue
            A, C = s.P[a[x]], o.P[j[y]]; r = np.zeros(len(x), bool)
            for q in range(3):
                r |= _seg(A[:, q], A[:, (q + 1) % 3], C[:, 0], C[:, 1], C[:, 2]) | _seg(C[:, q], C[:, (q + 1) % 3], A[:, 0], A[:, 1], A[:, 2])
            out += list(zip(a[x[r]], j[y[r]]))
        return out
    def find_nearest(s, p):
        p = np.array(list(p)); A, B, C = s.P[:, 0], s.P[:, 1], s.P[:, 2]
        n = np.cross(B - A, C - A); nn = n / (np.linalg.norm(n, axis=1, keepdims=True) + 1e-18); d = np.sum((p - A) * nn, 1); q = p - nn * d[:, None]
        ins = np.ones(len(A), bool); best = np.full(len(A), 1e9)
        for a, b in ((A, B), (B, C), (C, A)):
            ins &= np.sum(np.cross(b - a, q - a) * nn, 1) >= 0
            t = np.clip(np.sum((p - a) * (b - a), 1) / (np.sum((b - a) ** 2, 1) + 1e-18), 0, 1); best = np.minimum(best, np.linalg.norm(p - a - t[:, None] * (b - a), axis=1))
        best = np.where(ins, np.abs(d), best); k = best.argmin(); return q[k], nn[k], int(k), float(best[k])
