"""lecture minimale d'un FBX binaire (export Blender) : {nom : dict(pos (n,3) en m, faces, uv (f,3,2), nor (f,3,3))}, repère Blender"""
import struct, zlib, numpy as np
def lire(f):
    d = open(f, "rb").read(); v = struct.unpack_from("<I", d, 23)[0]; big = v >= 7500
    def prop(o):
        t = chr(d[o]); o += 1
        if t in "YCILFD":
            fm = dict(Y="h", C="?", I="i", L="q", F="f", D="d")[t]; n = struct.calcsize(fm); return struct.unpack_from("<" + fm, d, o)[0], o + n
        if t in "fdlib":
            n, e, c = struct.unpack_from("<III", d, o); o += 12; dt = dict(f="<f4", d="<f8", l="<i8", i="<i4", b="?")[t]; b = d[o:o + c]; return np.frombuffer(zlib.decompress(b) if e else b, dt, n), o + c
        n = struct.unpack_from("<I", d, o)[0]; return d[o + 4:o + 4 + n], o + 4 + n
    def noeud(o):
        if big: fin, np_, lp = struct.unpack_from("<QQQ", d, o); q = o + 24
        else: fin, np_, lp = struct.unpack_from("<III", d, o); q = o + 12
        if fin == 0: return None, q + 1
        n = d[q]; nom = d[q + 1:q + 1 + n].decode(); q += 1 + n; P = []
        for _ in range(np_): x, q = prop(q); P.append(x)
        E = []
        while q < fin:
            e, q = noeud(q)
            if e is None: break
            E.append(e)
        return (nom, P, E), fin
    o, R = 27, []
    while o < len(d) - 200:
        e, o = noeud(o)
        if e is None: break
        R.append(e)
    R = {n[0]: n for n in R}; tr = lambda n, k: next((e for e in n[2] if e[0] == k), None)
    unit = 1.0
    for e in tr(R["GlobalSettings"], "Properties70")[2]:
        if e[1][0] == b"UnitScaleFactor": unit = e[1][4]
    G, M = {}, {}
    for e in R["Objects"][2]:
        if e[0] == "Geometry": G[e[1][0]] = e
        if e[0] == "Model": M[e[1][0]] = e
    out = {}
    for c in R["Connections"][2]:
        a, b = c[1][1], c[1][2]
        if a in G and b in M:
            g, m = G[a], M[b]; nom = m[1][1].split(b"\0")[0].decode(); T, Ro, S = np.zeros(3), np.zeros(3), np.ones(3)
            for e in tr(m, "Properties70")[2]:
                if e[1][0] == b"Lcl Translation": T = np.array(e[1][4:7], float)
                if e[1][0] == b"Lcl Rotation": Ro = np.radians(np.array(e[1][4:7], float))
                if e[1][0] == b"Lcl Scaling": S = np.array(e[1][4:7], float)
            cx, sx, cy, sy, cz, sz = *(f(Ro[0]) for f in (np.cos, np.sin)), *(f(Ro[1]) for f in (np.cos, np.sin)), *(f(Ro[2]) for f in (np.cos, np.sin))
            Q = np.array([[cz, -sz, 0], [sz, cz, 0], [0, 0, 1]]) @ np.array([[cy, 0, sy], [0, 1, 0], [-sy, 0, cy]]) @ np.array([[1, 0, 0], [0, cx, -sx], [0, sx, cx]])
            pos = tr(g, "Vertices")[1][0].reshape(-1, 3) * S @ Q.T + T; pos = np.stack([pos[:, 0], -pos[:, 2], pos[:, 1]], 1) * unit / 100      # Y en haut -> Z en haut
            ix = tr(g, "PolygonVertexIndex")[1][0]; fin = np.nonzero(ix < 0)[0]; deb = np.concatenate([[0], fin[:-1] + 1]); F, L = [], []; idx = np.where(ix < 0, -ix - 1, ix)
            for s, e in zip(deb, fin):
                for k in range(s + 1, e): F.append((idx[s], idx[k], idx[k + 1])); L.append((s, k, k + 1))
            F, L = np.array(F), np.array(L); u = tr(g, "LayerElementUV"); uv = np.zeros((len(F), 3, 2))
            if u:
                U = tr(u, "UV")[1][0].reshape(-1, 2); I = tr(u, "UVIndex"); uv = U[I[1][0]][L] if I else U[L]
            n = tr(g, "LayerElementNormal"); no = None
            if n:
                X = tr(n, "Normals")[1][0].reshape(-1, 3); I = tr(n, "NormalsIndex"); X = X[I[1][0]] if I else X
                no = (X[L] if len(X) == len(ix) else X[F]) / S @ Q.T; no = np.stack([no[..., 0], -no[..., 2], no[..., 1]], -1); no /= np.linalg.norm(no, axis=-1, keepdims=True) + 1e-12
            out[nom] = dict(pos=pos, faces=F, uv=uv, nor=no)
    return out
if __name__ == "__main__":
    import sys
    for f in sys.argv[1:]:
        o = lire(f); print(f, len(o)); [print("  ", n, len(g["faces"]), np.round(g["pos"].min(0), 4), np.round(g["pos"].max(0), 4)) for n, g in list(o.items())[:60]]
