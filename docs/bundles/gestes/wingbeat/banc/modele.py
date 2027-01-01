# -*- coding: utf-8 -*-
"""
Lit les FBX sans Blender : le Sheriff du modeleur, le bras du jeu, le petit monarque du couteau -> banc/mailles.npz (triangles, normales, UV, couleurs, dans
le repère de l'outil) et banc/pieces.json (places et repères, comme ArenaServer les range). Les fichiers du modeleur sont seulement LUS, et copiés dans banc/skin/.
    python -I -B modele.py
"""
import json, os, shutil, struct, zlib
import numpy as np
ICI = os.path.dirname(os.path.abspath(__file__))
RACINE = r"C:\Users\User\Documents\SixShots"
SKIN = os.path.join(RACINE, "blender", "bundles", "wingbeat", "sheriff")


def noeuds(b):
    v = struct.unpack_from("<I", b, 23)[0]
    F, T = ("<QQQB", 25) if v >= 7500 else ("<IIIB", 13)

    def prop(i):
        t = chr(b[i]); i += 1
        if t in "YCIFDL":
            f = {"Y": "<h", "C": "<B", "I": "<i", "F": "<f", "D": "<d", "L": "<q"}[t]
            return struct.unpack_from(f, b, i)[0], i + struct.calcsize(f)
        if t in "SR":
            n = struct.unpack_from("<I", b, i)[0]
            return b[i + 4:i + 4 + n], i + 4 + n
        n, enc, c = struct.unpack_from("<III", b, i)
        q = b[i + 12:i + 12 + c]
        return np.frombuffer(zlib.decompress(q) if enc else q, {"f": "<f4", "d": "<f8", "l": "<i8", "i": "<i4", "b": "u1"}[t])[:n], i + 12 + c

    def lire(i, fin):
        out = []
        while i < fin - T:
            e, n, _, k = struct.unpack_from(F, b, i)
            if e == 0:
                break
            nom = b[i + T:i + T + k].decode()
            j, P = i + T + k, []
            for _ in range(n):
                x, j = prop(j)
                P.append(x)
            out.append((nom, P, lire(j, e) if j < e else []))
            i = e
        return out
    return lire(27, len(b))


def fbx(chemin):
    """{ nom : (sommets par triangle [n,3,3], normales, uv, couleurs) } dans le repère du fichier"""
    R = {n: (p, e) for n, p, e in noeuds(open(chemin, "rb").read())}
    G, O, L = {}, {}, []
    for n, p, e in R["Objects"][1]:
        if n == "Geometry":
            G[p[0]] = {a: (b, c) for a, b, c in e}
        elif n == "Model":
            pr = next(c for a, b, c in e if a == "Properties70")
            O[p[0]] = (p[1].split(b"\0")[0].decode(), {q[0].decode(): q[4:] for _, q, _ in pr})
    for n, p, _ in R["Connections"][1]:
        L.append((p[1], p[2]))

    def rot(d):
        x, y, z = np.radians(d)
        c, s = np.cos, np.sin
        return np.array([[c(z), -s(z), 0], [s(z), c(z), 0], [0, 0, 1]]) @ np.array([[c(y), 0, s(y)], [0, 1, 0], [-s(y), 0, c(y)]]) @ np.array([[1, 0, 0], [0, c(x), -s(x)], [0, s(x), c(x)]])

    def monde(i):
        M = np.eye(4)
        pr = O[i][1]
        M[:3, :3] = rot(pr.get("PreRotation", (0, 0, 0))) @ rot(pr.get("Lcl Rotation", (0, 0, 0))) @ np.diag(pr.get("Lcl Scaling", (1, 1, 1)))
        M[:3, 3] = pr.get("Lcl Translation", (0, 0, 0))
        par = [b for a, b in L if a == i and b in O]
        return monde(par[0]) @ M if par else M
    out = {}
    for g, e in G.items():
        mod = [b for a, b in L if a == g and b in O]
        if not mod or "Vertices" not in e:
            continue
        nom, M = O[mod[0]][0], monde(mod[0])
        V = np.asarray(e["Vertices"][0][0], float).reshape(-1, 3) @ M[:3, :3].T + M[:3, 3]
        ix = np.asarray(e["PolygonVertexIndex"][0][0]).astype(int)
        fin = np.nonzero(ix < 0)[0]
        v = np.where(ix < 0, -ix - 1, ix)
        T, d = [], 0
        for f in fin:
            T += [(d, j, j + 1) for j in range(d + 1, f)]
            d = f + 1
        T = np.array(T, int)

        def couche(nom_c, val, idx, dim, defaut):
            if nom_c not in e:
                return np.full((len(ix), dim), defaut, float)
            c = {a: b for a, b, _ in e[nom_c][1]}
            q = np.asarray(c[val][0], float).reshape(-1, {"Colors": 4}.get(val, dim))[:, :dim]
            if c["ReferenceInformationType"][0] != b"Direct" and idx in c:
                q = q[np.asarray(c[idx][0]).astype(int)]
            return q if c["MappingInformationType"][0] == b"ByPolygonVertex" else q[v]
        N = couche("LayerElementNormal", "Normals", "NormalsIndex", 3, 0) @ np.linalg.inv(M[:3, :3])
        N /= np.linalg.norm(N, axis=1, keepdims=True) + 1e-12
        out[nom] = (V[v][T], N[T], couche("LayerElementUV", "UV", "UVIndex", 2, 0)[T], couche("LayerElementColor", "Colors", "ColorIndex", 3, 1)[T])
    return out


milieu = lambda X: (X[0].reshape(-1, 3).min(0) + X[0].reshape(-1, 3).max(0)) / 2


def cadre(F, o, h, a):
    """repère du code : origine, haut, avant = -Z ; renvoie f(points), f(directions), longueur de l'avant"""
    o, h, a = (milieu(F["Marqueur_" + n]) for n in (o, h, a))
    y = (h - o) / np.linalg.norm(h - o)
    z = o - a
    z = z - y * (z @ y)
    lon = np.linalg.norm(z)
    z /= lon
    R = np.array([np.cross(y, z), y, z])
    return (lambda p: (p - o) @ R.T), (lambda n: n @ R.T), lon, np.linalg.norm(h - o)


def maillages():
    os.makedirs(os.path.join(ICI, "skin"), exist_ok=True)
    for n in ["Sheriff_Wingbeat.fbx"] + ["Wingbeat_%s.png" % t for t in ("Couleur", "Metal", "Rugosite", "Emissif", "Normale")]:
        shutil.copy2(os.path.join(SKIN, n), os.path.join(ICI, "skin", n))
    S, P = {}, {"pieces": {}, "reperes": {}}
    F = fbx(os.path.join(ICI, "skin", "Sheriff_Wingbeat.fbx"))
    f, d, lon, _ = cadre(F, "Prise", "Haut", "Bout")
    k = 2.3 / lon
    for n, (p, no, uv, c) in F.items():
        if n.startswith("Marqueur_"):
            P["reperes"][n[9:]] = (f(milieu(F[n])[None])[0] * k).tolist()
        else:
            q = f(p.reshape(-1, 3)).reshape(-1, 3, 3) * k
            S[n] = (q, d(no.reshape(-1, 3)).reshape(-1, 3, 3), uv, c)
            P["pieces"][n] = ((q.reshape(-1, 3).min(0) + q.reshape(-1, 3).max(0)) / 2).tolist()
    P["k"] = k
    P["triangles"] = {n: len(x[0]) for n, x in S.items()}
    # le petit monarque (1 = 1 stud), centré comme ses MeshParts
    F = fbx(os.path.join(RACINE, "docs", "couteaux", "finishers", "monarch", "Monarch_Effets.fbx"))
    f, d, _, un = cadre(F, "Origine", "Haut", "Avant")
    for n in ("Monarque_Corps", "Monarque_Cadre_D", "Monarque_Cadre_G", "Monarque_Vitrail_D", "Monarque_Vitrail_G"):
        p, no, uv, c = F[n]
        q = f(p.reshape(-1, 3)).reshape(-1, 3, 3) / un
        m = (q.reshape(-1, 3).min(0) + q.reshape(-1, 3).max(0)) / 2
        P.setdefault("monarque", {})[n] = [m.tolist(), (q.reshape(-1, 3).max(0) - q.reshape(-1, 3).min(0)).tolist()]
        S["SW_" + n] = (q - m, d(no.reshape(-1, 3)).reshape(-1, 3, 3), uv, c)
    # le bras : main à l'origine, coude vers +z, épaisseur 0,6 (brasAccroche)
    F = fbx(os.path.join(RACINE, "blender", "Bras.fbx"))
    a, b = milieu(F["Marqueur_Main"]), milieu(F["Marqueur_Coude"])
    h = next(milieu(x) for n, x in F.items() if n.startswith("Marqueur_Haut"))
    z = (b - a) / np.linalg.norm(b - a)
    y = h - a
    y = y - z * (y @ z)
    y /= np.linalg.norm(y)
    R = np.array([np.cross(y, z), y, z])
    p, no, uv, c = F["Peau_Bras"]
    e = 4.8 / np.linalg.norm(b - a) * np.array([0.6, 0.6, 1.0])
    S["Bras"] = (((p.reshape(-1, 3) - a) @ R.T * e).reshape(-1, 3, 3), (no.reshape(-1, 3) @ R.T).reshape(-1, 3, 3), uv, c)
    np.savez_compressed(os.path.join(ICI, "mailles.npz"), **{n + "/" + t: x.astype(np.float32) for n, X in S.items() for t, x in zip("pnuc", X)})
    json.dump(P, open(os.path.join(ICI, "pieces.json"), "w"), indent=1)
    return S, P


if __name__ == "__main__":
    S, P = maillages()
    print("k = %.3f" % P["k"], len(S), "pièces,", sum(P["triangles"].values()), "triangles")
    for n, x in S.items():
        q = x[0].reshape(-1, 3)
        print("  %-24s %5d  %s  %s" % (n, len(x[0]), np.round(q.min(0), 3), np.round(q.max(0), 3)))
    for n, x in P["reperes"].items():
        print("  repère", n, np.round(x, 3))
