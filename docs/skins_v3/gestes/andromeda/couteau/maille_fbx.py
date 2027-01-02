"""Lit un FBX binaire sans Blender : { pièce : (positions, normales, uv) } par triangle, dans le repère de Blender, à l'échelle du fichier (numpy seul)."""
import struct, zlib
import numpy as np
def charger(chemin):
    D = open(chemin, "rb").read(); G = struct.unpack("<I", D[23:27])[0] >= 7500
    def prop(i):
        t = chr(D[i]); i += 1
        if t in "CB": return D[i], i + 1
        if t == "Y": return struct.unpack_from("<h", D, i)[0], i + 2
        if t in "IF": return struct.unpack_from("<" + t.lower(), D, i)[0], i + 4
        if t in "LD": return struct.unpack_from("<" + {"L": "q", "D": "d"}[t], D, i)[0], i + 8
        if t in "SR": n = struct.unpack_from("<I", D, i)[0]; return D[i + 4:i + 4 + n], i + 4 + n
        n, c, l = struct.unpack_from("<III", D, i); b = D[i + 12:i + 12 + l]; b = zlib.decompress(b) if c else b
        return np.frombuffer(b, {"f": "<f4", "d": "<f8", "l": "<i8", "i": "<i4", "b": "u1"}[t]), i + 12 + l
    def noeud(i):
        fin, n, _ = struct.unpack_from("<QQQ" if G else "<III", D, i); i += 24 if G else 12; k = D[i]; nom = D[i + 1:i + 1 + k].decode(); i += 1 + k
        if fin == 0: return None, i
        P, E = [], []
        for _ in range(n): p, i = prop(i); P.append(p)
        while i < fin:
            e, i = noeud(i)
            if e: E.append(e)
        return (nom, P, E), fin
    i, R = 27, []
    while i < len(D) - 200:
        e, i = noeud(i)
        if not e: break
        R.append(e)
    tous = lambda E, n: [e for e in E if e[0] == n]; un = lambda E, n: tous(E, n)[0]
    p70 = lambda e: {x[1][0].decode(): x[1][4:] for x in tous(un(e, "Properties70")[2], "P")}
    def couche(e, sorte, champ, idx, n):
        """une couche (normales, UV) ramenée à un vecteur par coin de face"""
        c = tous(e, sorte)
        if not c: return None
        c = c[0][2]; v = un(c, champ)[1][0].reshape(-1, n); m = un(c, "MappingInformationType")[1][0].decode(); k = tous(c, idx); k = k[0][1][0] if k else np.arange(len(v)); return v[k], m
    geo, mod = {}, {}
    for e in un(R, "Objects")[2]:
        if e[0] == "Geometry": geo[e[1][0]] = (un(e[2], "Vertices")[1][0].reshape(-1, 3), un(e[2], "PolygonVertexIndex")[1][0], couche(e[2], "LayerElementNormal", "Normals", "NormalsIndex", 3), couche(e[2], "LayerElementUV", "UV", "UVIndex", 2))
        if e[0] == "Model": mod[e[1][0]] = (e[1][1].split(b"\0")[0].decode(), p70(e[2]))
    par = {c[1][1]: c[1][2] for c in un(R, "Connections")[2]}; reg = p70(un(R, "GlobalSettings")[2])
    def eul(r): cx, cy, cz = np.cos(np.radians(r)); sx, sy, sz = np.sin(np.radians(r)); return np.array([[cz, -sz, 0], [sz, cz, 0], [0, 0, 1]]) @ np.array([[cy, 0, sy], [0, 1, 0], [-sy, 0, cy]]) @ np.array([[1, 0, 0], [0, cx, -sx], [0, sx, cx]])
    def monde(m):
        M = np.eye(4)
        while m in mod:
            p = mod[m][1]; f = lambda n, d: np.array([float(x) for x in p.get(n, d)]); A = np.eye(4); A[:3, :3] = eul(f("PreRotation", (0, 0, 0))) @ eul(f("Lcl Rotation", (0, 0, 0))) @ np.diag(f("Lcl Scaling", (1, 1, 1))); A[:3, 3] = f("Lcl Translation", (0, 0, 0)); M = A @ M; m = par.get(m)
        return M
    ax = [int(reg[k][0]) for k in ("CoordAxis", "UpAxis", "FrontAxis")]; sg = [int(reg[k][0]) for k in ("CoordAxisSign", "UpAxisSign", "FrontAxisSign")]; ech = float(reg["UnitScaleFactor"][0]) / 100
    A = np.zeros((3, 3)); A[0, ax[0]], A[2, ax[1]], A[1, ax[2]] = sg[0], sg[1], -sg[2]; out = {}
    for g, (v, idx, nor, uv) in geo.items():
        nom = mod[par[g]][0]
        if nom.startswith("Marqueur"): continue
        M = monde(par[g]); v = (np.c_[v, np.ones(len(v))] @ M.T)[:, :3] @ A.T * ech; B = A @ M[:3, :3]; B = B / np.linalg.norm(B, axis=0); coins, f = [], []
        for q, k in enumerate(idx):
            f.append(q)
            if k < 0: coins += [(f[0], f[a], f[a + 1]) for a in range(1, len(f) - 1)]; f = []
        coins = np.array(coins); s = np.where(idx < 0, ~idx, idx); pr = lambda c: c[0][coins] if c[1] == "ByPolygonVertex" else c[0][s[coins]]
        P = v[s[coins]]; N = pr(nor) @ B.T if nor else np.repeat(np.cross(P[:, 1] - P[:, 0], P[:, 2] - P[:, 0])[:, None], 3, 1); out[nom] = (P, N, pr(uv) if uv else np.zeros(P.shape[:2] + (2,)))
    return out
