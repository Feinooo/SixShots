# -*- coding: utf-8 -*-
"""
ANDROMEDA SANS BLENDER (la file d'attente de Blender est longue) : la même maille que build_andromeda.py, montée avec numpy seul.
  python.exe -I -B sans_blender.py maille   arêtes ouvertes, triangles, place de l'orbite et de la planète ; remet les repères de fiche.json à jour
  python.exe -I -B sans_blender.py cuire    ombres et arêtes vers _cache/ (même sortie que cuire_andromeda.py)
  python.exe -I -B sans_blender.py vue <sortie.png> [soleil|ombre|gridlock] [cartes=<préfixe>]   la vue du jeu, rendu approché, pour régler la peinture
Le FBX, les contrôles de collision et les images livrées viennent toujours de Blender.
"""
import sys, os, types, math, time, json
sys.dont_write_bytecode = True
import numpy as np
ICI = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, ICI)


# ------------------------------------------------------------------ de quoi importer build_andromeda.py
class Faux(types.ModuleType):
    def __getattr__(s, n):
        if n.startswith("__"):
            raise AttributeError(n)
        return lambda *a, **k: None


class V3(tuple):
    def __new__(s, v):
        return tuple.__new__(s, [float(x) for x in v])


def oreilles(L):
    """un contour fermé -> triangles (coupe des oreilles)"""
    assert len(L) == 1
    Q = np.array([tuple(p)[:2] for p in L[0]], float)
    s = np.sign(np.sum(Q[:, 0] * np.roll(Q[:, 1], -1) - np.roll(Q[:, 0], -1) * Q[:, 1]))
    c = lambda a, b, d: s * ((Q[b] - Q[a])[0] * (Q[d] - Q[a])[1] - (Q[b] - Q[a])[1] * (Q[d] - Q[a])[0])
    idx, T = list(range(len(Q))), []
    while len(idx) > 3:
        bon = 0
        for i in range(len(idx)):
            a, b, d = idx[i - 1], idx[i], idx[(i + 1) % len(idx)]
            if c(a, b, d) > 1e-12 and not any(c(a, b, j) >= -1e-12 and c(b, d, j) >= -1e-12 and c(d, a, j) >= -1e-12 for j in idx if j not in (a, b, d)):
                bon = i
                break
        T.append((idx[bon - 1], idx[bon], idx[(bon + 1) % len(idx)]))
        idx.pop(bon)
    return T + [tuple(idx)]


class Sommet:
    def __init__(s, p):
        s.co, s.index = np.array(p, float), -1


class Face:
    def __init__(s, v):
        s.verts = v


class Liste(list):
    def __init__(s, f):
        s.f = f

    def new(s, *a):
        s.append(s.f(*a))
        return s[-1]

    def index_update(s):
        for i, v in enumerate(s):
            v.index = i


class BM:
    def __init__(s):
        s.verts, s.faces = Liste(Sommet), Liste(Face)

    def free(s):
        pass


def orienter(bm, faces):
    """toutes les faces d'un volume dans le même sens, vers l'extérieur"""
    bm.verts.index_update()
    F = [[v.index for v in f.verts] for f in faces]
    ar = {}
    for i, f in enumerate(F):
        for a, b in zip(f, f[1:] + f[:1]):
            ar.setdefault((min(a, b), max(a, b)), []).append((i, a < b))
    sens, pos = [0] * len(F), np.array([v.co for v in bm.verts])
    for d in range(len(F)):
        if sens[d]:
            continue
        sens[d], pile, comp = 1, [d], []
        while pile:
            i = pile.pop()
            comp.append(i)
            for a, b in zip(F[i], F[i][1:] + F[i][:1]):
                for j, k in ar[(min(a, b), max(a, b))]:
                    if j != i and not sens[j]:
                        sens[j] = sens[i] if k != (a < b) else -sens[i]
                        pile.append(j)
        t = pos[np.array([F[i] for i in comp])]
        if (np.einsum("ij,ij->i", t[:, 0], np.cross(t[:, 1], t[:, 2])) * np.array([sens[i] for i in comp])).sum() < 0:
            for i in comp:
                sens[i] = -sens[i]
    for f, s in zip(faces, sens):
        if s < 0:
            f.verts = f.verts[::-1]


for _n in ("bpy", "bmesh", "mathutils", "mathutils.geometry", "mathutils.bvhtree"):
    if _n not in sys.modules:
        sys.modules[_n] = Faux(_n)
sys.modules["mathutils"].Vector = V3
sys.modules["mathutils.geometry"].tessellate_polygon = oreilles
sys.modules["bmesh"].new = BM
sys.modules["bmesh"].ops = types.SimpleNamespace(recalc_face_normals=orienter)
import build_andromeda as B
Fo, Om = B.Fo, B.Om


def monter():
    B.PL.d.clear()
    Om.DENS_FIXE.clear()
    Om.DENS_FIXE.update(B.DENS)
    M = B.construire()
    B.PLACE.clear()
    B.PLACE.update(Om.ranger(B.PL.d))
    for n in B.PIECES:
        B.GEO[n] = Om.souder(M[n], B.PLACE)
    return B.GEO


def aretes(f):
    e = np.sort(np.concatenate([f[:, [0, 1]], f[:, [1, 2]], f[:, [2, 0]]]), axis=1)
    _, n = np.unique(e, axis=0, return_counts=True)
    return int((n == 1).sum()), int((n > 2).sum())


def dense(v, f, pas=0.02):
    a, b, c = v[f[:, 0]], v[f[:, 1]], v[f[:, 2]]
    L, o = np.maximum.reduce([np.linalg.norm(b - a, axis=1), np.linalg.norm(c - a, axis=1), np.linalg.norm(c - b, axis=1)]), [v]
    for k in range(2, 16):
        z = np.ceil(L / pas).clip(1, 15) == k
        if z.any():
            i, j = np.meshgrid(np.arange(k + 1), np.arange(k + 1))
            i, j = i[i + j <= k] / k, j[i + j <= k] / k
            o.append((a[z][:, None] + (b - a)[z][:, None] * i[None, :, None] + (c - a)[z][:, None] * j[None, :, None]).reshape(-1, 3))
    return np.concatenate(o)


def maille():
    G = monter()
    for n in B.PIECES:
        o, t = aretes(G[n]["faces"])
        print("  %-20s %5d triangles   ouvertes %d   à plus de deux faces %d" % (n, len(G[n]["faces"]), o, t))
    print("  total", sum(len(G[n]["faces"]) for n in B.PIECES))
    # la planète (boule, puis son anneau) et le fil de l'orbite contre les pièces fixes, tous les 2 degrés
    fx = np.concatenate([dense(G[n]["pos"], G[n]["faces"]) for n in B.FIXES])
    q = np.stack([fx[:, 1], fx[:, 2], -fx[:, 0]], 1)
    e1, e2, n = Fo.repere_orbite()
    h = q @ n
    q = q[np.hypot(h, np.sqrt(np.maximum((q ** 2).sum(1) - h * h, 0)) - Fo.R_ORBITE) < 0.18]
    P0, jeu = Fo.norme(np.array([0.34, 0.66, 0.68])), [9, 9, 9]
    for d in range(0, 360, 2):
        a = math.radians(d)
        t = a - math.radians(Fo.A_PLANETE)
        p = P0 * math.cos(t) + np.cross(n, P0) * math.sin(t) + n * (P0 @ n) * (1 - math.cos(t))
        k = q - Fo.R_ORBITE * (math.cos(a) * e1 + math.sin(a) * e2)
        z = k @ p
        r = np.sqrt((k ** 2).sum(1))
        jeu = [min(jeu[0], r.min() - Fo.R_PLANETE), min(jeu[1], np.hypot(z, np.maximum(np.sqrt(np.maximum(r * r - z * z, 0)) - 1.76 * Fo.R_PLANETE, 0)).min() - 0.0075), min(jeu[2], r.min() - Fo.LARGE_ORBITE)]
    print("  tour complet, plus petit jeu (studs) : boule de la planète %.3f, son anneau %.3f, second anneau %.3f" % tuple(jeu))


# ------------------------------------------------------------------ LA CUISSON
def profondeur(v, f, W, pas):
    """carte de hauteur vue d'une direction : W = (droite, haut, vers la lumière) ; la surface la plus proche de la lumière"""
    p = v @ W.T
    o = p[:, :2].min(0) - 2 * pas
    q = (p[:, :2] - o) / pas
    n = np.ceil(q.max(0)).astype(int) + 3
    H = np.full((n[1], n[0]), -9.0, np.float32)
    T, Zt = q[f], p[f][:, :, 2]
    L = np.ceil(np.maximum.reduce([np.linalg.norm(T[:, 1] - T[:, 0], axis=1), np.linalg.norm(T[:, 2] - T[:, 0], axis=1), np.linalg.norm(T[:, 2] - T[:, 1], axis=1)]) * 1.25).astype(int).clip(1, 400)
    for k in np.unique(L):                          # triangles de même taille ensemble : une grille barycentrique assez serrée pour ne rien rater
        z = L == k
        i, j = np.meshgrid(np.arange(k + 1), np.arange(k + 1))
        i, j = i[i + j <= k] / k, j[i + j <= k] / k
        a = np.stack([1 - i - j, i, j], 0)
        for s in range(0, z.sum(), 4000):
            X = np.einsum("nkd,kg->ngd", T[z][s:s + 4000], a).reshape(-1, 2).astype(np.int32)
            Y = (Zt[z][s:s + 4000] @ a).ravel()
            o_ = np.argsort(Y, kind="stable")
            H[X[o_, 1], X[o_, 0]] = np.maximum(H[X[o_, 1], X[o_, 0]], Y[o_])
    return H, o


def cuire():
    import peindre_andromeda as Pe
    t0 = time.time()
    G = monter()
    os.makedirs(B.CACHE, exist_ok=True)
    noms = sorted({p for n in B.PIECES for p in G[n]["pl"]})
    D = {k: [] for k in ("uv", "pos", "nor", "mat", "pl")}
    vif, groupe = [], []                            # arêtes vives de chaque triangle (en face du sommet k) ; groupe cuit ensemble
    for n in B.PIECES:
        g, f = G[n], G[n]["faces"]
        k = ~g["copie"]
        D["uv"].append(g["uv"][k]); D["pos"].append(g["pos"][f[k]]); D["nor"].append(g["nor"][k]); D["mat"].append(g["mat"][k])
        D["pl"].append(np.array([noms.index(p) for p, c in zip(g["pl"], g["copie"]) if not c]))
        ar = {}
        for i, t in enumerate(f):
            for a in range(3):
                ar.setdefault((min(t[a - 2], t[a - 1]), max(t[a - 2], t[a - 1])), []).append((i, a))
        v = np.zeros((len(f), 3), bool)
        ce = g["pos"][f].mean(1)
        for l in ar.values():
            if len(l) == 2:
                (i, a), (j, b) = l
                if g["nf"][i] @ g["nf"][j] < 0.86 and (ce[j] - ce[i]) @ g["nf"][i] < 0:          # plus de 30 degrés, et saillante
                    v[i, a] = v[j, b] = True
        vif.append(v[k])
        groupe.append(np.full(k.sum(), 0 if n in B.FIXES else 1 + B.PIECES.index(n)))
    np.savez_compressed(os.path.join(B.CACHE, "geo.npz"), planches=np.array(noms), place=np.array([[float(v) for v in B.PLACE[p]] for p in noms]), **{k: np.concatenate(v) for k, v in D.items()})
    D = {k: np.concatenate(v) for k, v in D.items()}
    vif, groupe = np.concatenate(vif), np.concatenate(groupe)
    # arêtes : distance au bord vif, par triangle
    R = 2048
    AR, GR = np.zeros((R, R), np.float32), np.full((R, R), -1, np.int8)
    K = np.array([[float(v) for v in B.PLACE[p]] for p in noms])[:, 2]
    for uv, q, m, g in zip(D["uv"] * R, D["pl"], vif, groupe):
        x0, y0 = np.maximum(np.floor(uv.min(0) - 1).astype(int), 0)
        x1, y1 = np.minimum(np.ceil(uv.max(0) + 1).astype(int) + 1, R)
        X, Y = np.meshgrid(np.arange(x0, x1) + 0.5, np.arange(y0, y1) + 0.5)
        a, b, c = uv
        det = (b[0] - a[0]) * (c[1] - a[1]) - (c[0] - a[0]) * (b[1] - a[1])
        if abs(det) < 1e-6:
            continue
        v = ((X - a[0]) * (c[1] - a[1]) - (c[0] - a[0]) * (Y - a[1])) / det
        w = ((b[0] - a[0]) * (Y - a[1]) - (X - a[0]) * (b[1] - a[1])) / det
        h = np.stack([(1 - v - w) * abs(det) / np.hypot(*(c - b)), v * abs(det) / np.hypot(*(c - a)), w * abs(det) / np.hypot(*(b - a))], -1)
        k = h.min(-1) > -0.9
        z = (slice(y0, y1), slice(x0, x1))
        GR[z][k] = g
        if m.any():
            e = np.clip(1 - np.maximum(h[..., m], 0).min(-1) / (0.0075 * K[q]), 0, 1)
            AR[z][k] = np.maximum(AR[z][k], e[k])
    np.save(os.path.join(B.CACHE, "arete.npy"), np.clip(AR * 255 + 0.5, 0, 255).astype(np.uint8))
    # ombres : 72 directions, occultation à moins de 0,10 stud
    P, N, M, _ = Pe.rasteriser(D)
    AO = np.ones((R, R), np.float32)
    N72 = 72
    i = np.arange(N72) + 0.5
    z_ = 1 - 2 * i / N72
    ph = i * math.pi * (3 - 5 ** 0.5)
    S = np.stack([np.sqrt(1 - z_ ** 2) * np.cos(ph), np.sqrt(1 - z_ ** 2) * np.sin(ph), z_], 1)
    for g in np.unique(groupe):
        pieces = B.FIXES if g == 0 else [B.PIECES[g - 1]]
        v, f = [], []
        for n in pieces:
            f.append(G[n]["faces"] + sum(len(x) for x in v)); v.append(G[n]["pos"])
        v, f = np.concatenate(v), np.concatenate(f)
        t = np.nonzero((M >= 0) & (GR == g))
        p, n_ = P[t].astype(np.float32), N[t].astype(np.float32)
        p = p + n_ * 0.006
        num, den = np.zeros(len(p), np.float32), np.zeros(len(p), np.float32)
        for d in S:
            r = Fo.norme(np.cross(d, (0, 0, 1.0) if abs(d[2]) < 0.9 else (1.0, 0, 0)))
            W = np.stack([r, np.cross(d, r), d])
            H, o = profondeur(v, f, W, 0.006)
            c = np.maximum(n_ @ d.astype(np.float32), 0)
            q = p @ W.T.astype(np.float32)
            x, y = ((q[:, 0] - o[0]) / 0.006).astype(int).clip(0, H.shape[1] - 1), ((q[:, 1] - o[1]) / 0.006).astype(int).clip(0, H.shape[0] - 1)
            e = H[y, x] - q[:, 2]
            den += c
            num += c * np.where((e > 0.006) & (e < 0.10), 0.0, 1.0)
        AO[t] = num / np.maximum(den, 1e-3)
    np.save(os.path.join(B.CACHE, "ombre.npy"), np.clip(AO * 255 + 0.5, 0, 255).astype(np.uint8))
    print("  cuit sans Blender en %.0f s" % (time.time() - t0))


# ------------------------------------------------------------------ UNE VUE DU JEU, APPROCHÉE
def ciels(nom):
    """la carte du ciel de rendre_andromeda.py (même fonction, sans Blender), et ses versions floues"""
    src = open(os.path.join(ICI, "rendre_andromeda.py"), encoding="utf-8").read()
    a, b = src.index("def ciel(nom):"), src.index('    im = bpy.data.images.new("Ciel_"')
    env = {"np": np, "math": math}
    exec(src[src.index("def lin(c):"):src.index("# ------------------------------------------------------------------ LES VUES")] + src[a:b] + "    return c\n", env)
    c = env["ciel"](nom).reshape(32, 8, 64, 8, 3).mean((1, 3))
    el, az = (np.arange(32) + 0.5) / 32 * math.pi - math.pi / 2, (np.arange(64) + 0.5) / 64 * 2 * math.pi
    A, E = np.meshgrid(az, el)
    d = np.stack([np.cos(E) * np.cos(A), np.cos(E) * np.sin(A), np.sin(E)], -1).reshape(-1, 3)
    w = np.cos(E).ravel()
    cs = np.clip(d @ d.T, -1, 1)
    out = {}
    for k, e in (("diff", None), (0.33, 260.0), (0.40, 130.0), (0.50, 52.0), (0.65, 18.0)):
        l = np.maximum(cs, 0) if e is None else np.exp((cs - 1) * e)
        l = l * w
        out[k] = (l / l.sum(1, keepdims=True)) @ c.reshape(-1, 3)
    return out


def lire_ciel(c, d):
    """d : directions, repère monde de Blender"""
    az = (np.arctan2(d[..., 1], d[..., 0]) % (2 * math.pi)) / (2 * math.pi) * 64 - 0.5
    el = (np.arcsin(np.clip(d[..., 2], -1, 1)) + math.pi / 2) / math.pi * 32 - 0.5
    i, j = np.floor(az).astype(int), np.floor(el).astype(int)
    u, v = (az - i)[..., None], (el - j)[..., None]
    g = lambda a, b: c[b.clip(0, 31) * 64 + a % 64]
    return (g(i, j) * (1 - u) + g(i + 1, j) * u) * (1 - v) + (g(i, j + 1) * (1 - u) + g(i + 1, j + 1) * u) * v


def vue(sortie, lum="soleil", cartes=None, cadre=(980, 560, 1500, 860), ech=3, force=1.0, libre=None, studio=None):
    """libre = (direction de l'oeil en u, v, w ; point regardé (u, v) ; distance) : le couteau seul, hors de la main"""
    import banc_tenue as Ba, OpenImageIO as oiio
    Si, J = Ba.Si, Ba.J
    G = monter()
    lin = lambda a: np.where(a <= 0.04045, a / 12.92, ((a + 0.055) / 1.055) ** 2.4)
    T = {}
    for s in ("Couleur", "Metal", "Rugosite", "Normale", "Emissif"):
        f = (cartes or "") + "_%s.png" % s
        if not (cartes and os.path.exists(f)):
            f = os.path.join(ICI, "Andromeda_%s.png" % s)
        a = np.asarray(oiio.ImageBuf(f).get_pixels(oiio.FLOAT))[::-1, :, :3]
        a = lin(a) if s in ("Couleur", "Emissif") else a
        T[s] = a.reshape(1024, 2, 1024, 2, 3).mean((1, 3)).astype(np.float32) if ech < 5 else a
    n = T["Couleur"].shape[0]
    g0, h0, g1, h1 = cadre
    W, H = (g1 - g0) * ech, (h1 - h0) * ech
    Zb = np.full((H, W), 1e9, np.float32)
    Q = {"uv": np.zeros((H, W, 2), np.float32), "n": np.zeros((H, W, 3), np.float32), "p": np.zeros((H, W, 3), np.float32), "t": np.zeros((H, W, 3), np.float32), "k": np.zeros((H, W), np.int8)}
    base = np.stack([-J.RX, J.RZ, J.RY])            # lignes : axes du modèle, dans la caméra
    placer = Si.vers_camera
    if libre:
        d = Fo.norme(np.array(libre[0], float) @ Fo.BASE)
        x = Fo.norme(np.cross(Fo.BASE[1], d))
        x = -x if x @ Fo.BASE[0] < 0 and libre[0][2] > 0 else x
        base = np.stack([x, np.cross(d, x), d], 1)
        ci = Fo.vers_modele((*libre[1], 0))
        placer = lambda p: (p - ci) @ base + (0, 0, -libre[2])
    def tracer(C, uv, nor, k):
        e, z = Si.projeter(C)
        e = (e - (g0, h0)) * ech
        for i in range(len(C)):
            a, b, c = e[i]
            x0, y0 = np.maximum(np.floor(e[i].min(0)).astype(int), 0)
            x1, y1 = np.minimum(np.ceil(e[i].max(0)).astype(int) + 1, (W, H))
            det = (b[0] - a[0]) * (c[1] - a[1]) - (c[0] - a[0]) * (b[1] - a[1])
            if x0 >= x1 or y0 >= y1 or abs(det) < 1e-9:
                continue
            X, Y = np.meshgrid(np.arange(x0, x1) + 0.5, np.arange(y0, y1) + 0.5)
            v = ((X - a[0]) * (c[1] - a[1]) - (c[0] - a[0]) * (Y - a[1])) / det
            w = ((b[0] - a[0]) * (Y - a[1]) - (X - a[0]) * (b[1] - a[1])) / det
            s = np.stack([1 - v - w, v, w], -1) / z[i]
            zz = 1 / s.sum(-1)
            m = (v >= -1e-4) & (w >= -1e-4) & (v + w <= 1.0001) & (zz < Zb[y0:y1, x0:x1])
            if not m.any():
                continue
            sl = (slice(y0, y1), slice(x0, x1))
            s = (s * zz[..., None])[m]
            Zb[sl][m] = zz[m]
            Q["uv"][sl][m], Q["n"][sl][m], Q["p"][sl][m], Q["k"][sl][m] = s @ uv[i], s @ nor[i], s @ C[i], k
            du, dp = uv[i][1:] - uv[i][0], C[i][1:] - C[i][0]
            dd = du[0, 0] * du[1, 1] - du[1, 0] * du[0, 1]
            Q["t"][sl][m] = (dp[0] * du[1, 1] - dp[1] * du[0, 1]) / dd if abs(dd) > 1e-14 else (1, 0, 0)
    for n_ in B.PIECES:
        g = B.poser_dans_le_modele(G[n_])
        C = placer(g["pos"])[g["faces"]]
        dos = np.einsum("ij,ij->i", np.cross(C[:, 1] - C[:, 0], C[:, 2] - C[:, 0]), C[:, 0]) < 0
        tracer(C[dos], g["uv"][dos], (g["nor"] @ base)[dos], 1)
    bo = Si.boite_bras()
    no = np.cross(bo[:, 1] - bo[:, 0], bo[:, 2] - bo[:, 0])
    no *= np.sign(np.einsum("ij,ij->i", no, bo.mean(1) - bo.mean((0, 1))))[:, None] / np.linalg.norm(no, axis=1, keepdims=True)
    if not libre:
        tracer(bo, np.zeros((len(bo), 3, 2)), np.repeat(no[:, None], 3, 1), 2)
    # ombrage (caméra Roblox -> monde Blender : (x, -z, y))
    mo = lambda d: np.stack([d[..., 0], -d[..., 2], d[..., 1]], -1)
    uv = Q["uv"] * n - 0.5
    i, j = np.floor(uv[..., 0]).astype(int), np.floor(uv[..., 1]).astype(int)
    fu, fv = (uv[..., 0] - i)[..., None], (uv[..., 1] - j)[..., None]
    def tex(a):
        g = lambda x, y: a[y.clip(0, n - 1), x.clip(0, n - 1)]
        return (g(i, j) * (1 - fu) + g(i + 1, j) * fu) * (1 - fv) + (g(i, j + 1) * (1 - fu) + g(i + 1, j + 1) * fu) * fv
    nz = lambda a: a / (np.linalg.norm(a, axis=-1, keepdims=True) + 1e-9)
    c, m, r, e, nm = tex(T["Couleur"]), tex(T["Metal"])[..., :1], tex(T["Rugosite"])[..., 0], tex(T["Emissif"]), tex(T["Normale"]) * 2 - 1
    N = nz(Q["n"])
    t = nz(Q["t"] - N * (Q["t"] * N).sum(-1, keepdims=True))
    bi = np.cross(N, t)
    N = np.where((Q["k"] == 1)[..., None], nz(t * nm[..., :1] + bi * nm[..., 1:2] + N * nm[..., 2:]), N)
    bras = (Q["k"] == 2)[..., None]
    c, m, r, e = np.where(bras, lin(np.array((204, 142, 105)) / 255), c), np.where(bras, 0, m), np.where(bras[..., 0], 0.65, r), np.where(bras, 0, e)
    V = nz(-Q["p"])
    Re_ = 2 * (N * V).sum(-1, keepdims=True) * N - V
    forces = studio or {"soleil": (0.80, 0.6), "ombre": (2.1, 0), "gridlock": (1.65, 0.6)}[lum]          # studio = (force, rotation) : la lumière de l'icône
    cl = ciels("studio" if studio else lum)
    rot = lambda d: np.stack([d[..., 0] * math.cos(forces[1]) - d[..., 1] * math.sin(forces[1]), d[..., 0] * math.sin(forces[1]) + d[..., 1] * math.cos(forces[1]), d[..., 2]], -1)     # comme le noeud Mapping de Blender
    sp, ks = 0, (0.33, 0.40, 0.50, 0.65)
    q = np.interp(r, ks, range(4))
    for a, k in enumerate(ks):
        sp = sp + np.clip(1 - np.abs(q - a), 0, 1)[..., None] * lire_ciel(cl[k], rot(mo(Re_)))
    di = lire_ciel(cl["diff"], rot(mo(N)))
    f0 = 0.04 * (1 - m) + c * m
    nv = np.clip((N * V).sum(-1, keepdims=True), 0, 1)
    F = f0 + (np.maximum(1 - r[..., None], f0) - f0) * (1 - nv) ** 5
    im = (c * (1 - m) * di + F * sp * 0.92) * forces[0]
    if lum != "ombre" and not studio:
        x, y = math.radians(50), math.radians(-20)
        z = math.radians(35)
        L = np.array([0, 0, 1.0])
        L = np.array([[1, 0, 0], [0, math.cos(x), -math.sin(x)], [0, math.sin(x), math.cos(x)]]) @ L
        L = np.array([[math.cos(y), 0, math.sin(y)], [0, 1, 0], [-math.sin(y), 0, math.cos(y)]]) @ L
        L = np.array([[math.cos(z), -math.sin(z), 0], [math.sin(z), math.cos(z), 0], [0, 0, 1]]) @ L
        nw, vw = mo(N), mo(V)
        nl = np.clip(nw @ L, 0, 1)[..., None]
        h_ = nz(vw + L)
        a2 = np.maximum(r, 0.2)[..., None] ** 4
        d_ = a2 / (math.pi * ((nw * h_).sum(-1, keepdims=True).clip(0, 1) ** 2 * (a2 - 1) + 1) ** 2)
        im = im + np.array((1, 0.96, 0.89)) * (3.6 if lum == "gridlock" else 2.6) * nl * (c * (1 - m) / math.pi + np.minimum(d_, 12) * F * 0.25 / np.maximum(nl * 0.5 + nv * 0.5, 0.15))
    im = im + e * c * force
    im = np.clip(im, 0, 1)
    im = np.where(im <= 0.0031308, im * 12.92, 1.055 * im ** (1 / 2.4) - 0.055)
    fond = np.array({"soleil": (196, 180, 148), "ombre": (62, 66, 76), "gridlock": (204, 224, 248)}[lum]) / 255 * (0.6 if studio else 1)
    k = Q["k"]
    im = np.where((k > 0)[..., None], im, fond)
    bord = np.zeros((H, W), bool)                    # le contour noir du jeu
    for a in range(-int(1.6 * ech), int(1.6 * ech) + 1):
        for b in range(-int(1.6 * ech), int(1.6 * ech) + 1):
            if a * a + b * b <= (1.6 * ech) ** 2:
                bord |= np.roll(k, (a, b), (0, 1)) > 0
    im[bord & (k == 0)] = 0
    d = (k == 1) & ((np.roll(k, 1, 0) == 2) | (np.roll(k, -1, 0) == 2) | (np.roll(k, 1, 1) == 2) | (np.roll(k, -1, 1) == 2))
    for a in range(-1, 2):
        for b in range(-1, 2):
            im[np.roll(d, (a, b), (0, 1))] = 0
    Ba.ecrire(im, sortie)
    return im


if __name__ == "__main__":
    a = sys.argv[1:] or ["maille"]
    if a[0] == "maille":
        maille()
    elif a[0] == "cuire":
        cuire()
    elif a[0] == "vue":
        vue(a[1], next((x for x in a[2:] if x in ("soleil", "ombre", "gridlock")), "soleil"), next((x[7:] for x in a[2:] if x.startswith("cartes=")), None))
