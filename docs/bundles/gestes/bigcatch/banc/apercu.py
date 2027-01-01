# -*- coding: utf-8 -*-
"""SIX SHOTS, Sheriff BIG CATCH : les planches SANS Blender (numpy seul), pour travailler vite quand la file d'attente est longue. Même caméra, même bras, mêmes
particules que planches.py ; éclairage simple. Les planches livrées viennent de planches.py.
    "C:/Program Files/Blender Foundation/Blender 5.3/5.3/python/bin/python.exe" -I -B apercu.py <dossier (modele/)> <sortie> [scènes] [ech=2 ; 1.5 = la vraie taille sur un écran de 1280] [col=6] [t=.1,.2] [fond=sombre] [cadre=x0,y0,x1,y1]"""
import math, os, struct, sys, zlib
ICI = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, ICI)
import numpy as np
import OpenImageIO as oiio
from maths import S, outil
RAC = os.path.normpath(os.path.join(ICI, "..", "..", "..", "..", ".."))
G = os.path.join(RAC, "docs", "bundles", "finishers", "gulp")
TEX = {"SB_Gerbe": os.path.join(ICI, "..", "SB_Gerbe.png"), **{n: os.path.join(G, n + ".png") for n in ("SB_Goutte", "SB_Bulle", "SB_Cercle")},
       "113374688455200": os.path.join(RAC, "blender/dawnlotus/textures/DL_Lueur.png"), "80535389390886": os.path.join(RAC, "blender/dawnlotus/textures/DL_Onde.png")}
def lire(f): return oiio.ImageBuf(f).get_pixels(oiio.FLOAT)
def ecrire(a, f):
    o = oiio.ImageOutput.create(f); o.open(f, oiio.ImageSpec(a.shape[1], a.shape[0], 3, "uint8")); o.write_image(np.ascontiguousarray(np.clip(a[..., :3], 0, 1), np.float32)); o.close(); print("IMAGE", f, flush=True)
IMG = {}
def texture(t):
    k = t.split("//")[-1]
    if k not in IMG: a = lire(TEX[k]); IMG[k] = a if a.shape[2] == 4 else np.dstack([a, np.ones(a.shape[:2])])
    return IMG[k]

# ------------------------------------------------------------------ Bras.fbx : les sommets, sans Blender
def fbx(f):
    d = open(f, "rb").read(); v = struct.unpack_from("<I", d, 23)[0]; g = v >= 7500; out = []
    def noeud(p, chemin):
        fin, n, lp = struct.unpack_from("<QQQ" if g else "<III", d, p); p += 24 if g else 12; ln = d[p]; nom = d[p + 1:p + 1 + ln].decode("latin1"); p += 1 + ln
        if fin == 0: return None
        q, props = p, []
        for _ in range(n):
            t = chr(d[q]); q += 1
            if t in "YCIFDL": k = {"Y": "<h", "C": "<?", "I": "<i", "F": "<f", "D": "<d", "L": "<q"}[t]; props.append(struct.unpack_from(k, d, q)[0]); q += struct.calcsize(k)
            elif t in "SR": l = struct.unpack_from("<I", d, q)[0]; props.append(d[q + 4:q + 4 + l]); q += 4 + l
            else:
                l, enc, c = struct.unpack_from("<III", d, q); b = d[q + 12:q + 12 + (c if enc else l * {"f": 4, "d": 8, "l": 8, "i": 4, "b": 1}[t])]; props.append(np.frombuffer(zlib.decompress(b) if enc else b, {"f": "<f4", "d": "<f8", "l": "<i8", "i": "<i4", "b": "i1"}[t])); q += 12 + len(b)
        e = []; p = p + lp
        while p < fin:
            x = noeud(p, chemin + [nom])
            if x is None: break
            e.append(x); p = x[3]
        return nom, props, e, fin
    p = 27; top = []
    while p < len(d) - 200:
        x = noeud(p, [])
        if x is None: break
        top.append(x); p = x[3]
    return {n[0]: n for n in top}
def le_bras():
    F = fbx(os.path.join(RAC, "blender", "Bras.fbx")); en = lambda n, k: next(x for x in n[2] if x[0] == k)
    M, O_ = {}, {}
    for o in F["Objects"][2]:
        if o[0] == "Model":
            T = np.eye(4); P = {p[1][0].decode(): p[1][4:] for p in en(o, "Properties70")[2]}
            r = [math.radians(float(a)) for a in P.get("Lcl Rotation", (0, 0, 0))]; c = lambda a, i, j: (lambda m: (m.__setitem__((i, i), math.cos(a)), m.__setitem__((j, j), math.cos(a)), m.__setitem__((i, j), -math.sin(a)), m.__setitem__((j, i), math.sin(a)), m)[-1])(np.eye(4))
            T = c(r[2], 0, 1) @ c(r[1], 2, 0) @ c(r[0], 1, 2) @ np.diag([*(float(x) for x in P.get("Lcl Scaling", (1, 1, 1))), 1]); T[:3, 3] = [float(x) for x in P.get("Lcl Translation", (0, 0, 0))]
            M[o[1][0]] = (o[1][1].split(b"\0")[0].decode(), T)
        elif o[0] == "Geometry": O_[o[1][0]] = (en(o, "Vertices")[1][0].reshape(-1, 3), en(o, "PolygonVertexIndex")[1][0])
    lien = {c[1][1]: c[1][2] for c in F["Connections"][2]}; N = {n: T for n, T in M.values()}
    k = next(g for g in O_ if M[lien[g]][0].startswith("Peau")); v, f = O_[k]; T = M[lien[k]][1]; v = v @ T[:3, :3].T + T[:3, 3]
    p = lambda a: next(T[:3, 3] for n, T in N.items() if n.startswith(a)); m, c, h = p("Marqueur_Main"), p("Marqueur_Coude"), p("Marqueur_Haut")
    z = c - m; L = np.linalg.norm(z); z = z / L; y = h - m; y = y - z * (y @ z); y /= np.linalg.norm(y); R = np.stack([np.cross(y, z), y, z]); e = 4.8 / L
    v = (v - m) @ R.T * (e * .6, e * .6, e); t, q = [], []
    for i in f:
        q.append(i if i >= 0 else ~i)
        if i < 0: t += [(q[0], q[j], q[j + 1]) for j in range(1, len(q) - 1)]; q = []
    return v[np.array(t)]
def couper(T, n=3):                                   # en plus petits triangles (ceux qui passent derrière l'oeil disparaissent)
    for _ in range(n): a, b, c = T[:, 0], T[:, 1], T[:, 2]; d, e, f = (a + b) / 2, (b + c) / 2, (c + a) / 2; T = np.concatenate([np.stack(q, 1) for q in ((a, d, f), (d, b, e), (f, e, c), (d, e, f))])
    return T
BRAS = couper(le_bras())

class Modele:
    def __init__(s, dossier):
        g = np.load(os.path.join(dossier, "modele", "geo.npz")); s.noms = [str(n) for n in g["pieces"]]; s.t = lire(os.path.join(dossier, "modele", "BigCatch_Couleur.png"))[..., :3]; s.m = lire(os.path.join(dossier, "modele", "BigCatch_Metal.png"))[..., 0]
        s.P = outil(g["P"].reshape(-1, 3).astype(float) / 1000).reshape(-1, 3, 3); n = g["N"].astype(float); s.N = np.stack([-n[..., 0], n[..., 2], n[..., 1]], -1); s.UV = g["UV"].astype(float); s.q = g["piece"]
SOLEIL = np.array((.45, .95, .35)) / np.linalg.norm((.45, .95, .35))
def splat(P, attr, foc, c, ss, CX=960, CY=540):                       # des points serrés sur chaque triangle, le plus proche gagne
    x0, y0, x1, y1 = c; w, h = (x1 - x0) * ss, (y1 - y0) * ss
    Z = -P[..., 2]; ok = (Z > .2).all(1); P, Z = P[ok], Z[ok]; attr = [a[ok] for a in attr]
    X, Y = (CX + P[..., 0] / Z * foc - x0) * ss, (CY - P[..., 1] / Z * foc - y0) * ss
    aire = (X[:, 1] - X[:, 0]) * (Y[:, 2] - Y[:, 0]) - (X[:, 2] - X[:, 0]) * (Y[:, 1] - Y[:, 0])
    ok = (X.max(1) > 0) & (X.min(1) < w) & (Y.max(1) > 0) & (Y.min(1) < h) & (aire < 0); P, Z, X, Y = P[ok], Z[ok], X[ok], Y[ok]; attr = [a[ok] for a in attr]
    l = np.max(np.stack([np.hypot(X[:, i] - X[:, j], Y[:, i] - Y[:, j]) for i, j in ((0, 1), (1, 2), (2, 0))]), 0); n = np.ceil(l * 1.25 + .5).astype(int); n = np.where(n > 8, (np.ceil(n / 4) * 4).astype(int), n); n[l > 50] = 0
    I, D, U = [], [], []
    for i in np.nonzero(n == 0)[0]:                   # les grands triangles, pixel par pixel
        a0, a1, b0, b1 = max(0, int(X[i].min())), min(w, int(X[i].max()) + 1), max(0, int(Y[i].min())), min(h, int(Y[i].max()) + 1)
        if a1 <= a0 or b1 <= b0: continue
        x, y = np.meshgrid(np.arange(a0, a1) + .5, np.arange(b0, b1) + .5); A = np.array([X[i], Y[i], [1, 1, 1]])
        if abs(np.linalg.det(A)) < 1e-6: continue
        u = np.stack([x.ravel(), y.ravel(), np.ones(x.size)], 1) @ np.linalg.inv(A).T; m = (u >= 0).all(1); u = u[m]; I.append((y.ravel()[m].astype(int) * w + x.ravel()[m].astype(int))); iz = u @ (1 / Z[i]); D.append(iz); ub = u / Z[i]; U.append((np.full(len(u), i), ub / ub.sum(1, keepdims=True)))
    for k in np.unique(n[n > 0]):
        i = np.nonzero(n == k)[0]; a, b = np.meshgrid((np.arange(k) + .35) / k, (np.arange(k) + .35) / k); m = a + b < 1; u = np.stack([1 - a[m] - b[m], a[m], b[m]], -1) if m.any() else np.array([[1 / 3] * 3])
        iz = (1 / Z[i]) @ u.T; x, y = (X[i] @ u.T), (Y[i] @ u.T); ok = (x >= 0) & (x < w) & (y >= 0) & (y < h); r, q = np.nonzero(ok)
        I.append(y[ok].astype(int) * w + x[ok].astype(int)); D.append(iz[ok]); ub = u[q] / Z[i][r]; U.append((i[r], ub / ub.sum(1, keepdims=True)))
    if not I: return None
    I, D = np.concatenate(I), np.concatenate(D); tri = np.concatenate([u[0] for u in U]); ba = np.concatenate([u[1] for u in U]); o = np.argsort(D, kind="stable"); buf = np.full(w * h, -1); buf[I[o]] = o
    v = buf >= 0; s = buf[v]; zb = np.zeros(w * h); zb[v] = D[s]; return v.reshape(h, w), zb.reshape(h, w), [np.einsum("ij,ij...->i...", ba[s], a[tri[s]]) if a.ndim > 1 else a[tri[s]] for a in attr]
def dilater(a, r):
    o = a.copy()
    for dy in range(-r, r + 1):
        for dx in range(-r, r + 1):
            if dx * dx + dy * dy <= r * r + 1: o = np.maximum(o, np.roll(np.roll(a, dy, 0), dx, 1))
    return o
CH = {"0": "757557", "1": "262227", "2": "717747", "3": "717717", "4": "557711", "5": "747717", "6": "747757", "7": "711222", "8": "757757", "9": "757717", ".": "000002", "-": "000700"}
def ecrit(a, x, y, s, coul=(0, 0, 0), k=3):
    for ch in s:
        for j, l in enumerate(CH.get(ch, "")):
            for i in range(3):
                if int(l) >> (2 - i) & 1: a[y + j * k:y + (j + 1) * k, x + i * k:x + (i + 1) * k, :3] = coul
        x += 4 * k
M34 = lambda q: np.array(q, float).reshape(3, 4)
def particules(F, im, c, foc, CX=960, CY=540):
    h_, w_ = F.shape[:2]; x0, y0 = c[:2]
    for p in im["part"]:
        X, Y, Z = p["pos"]
        if Z > -.1: continue
        cx, cy, r = CX + X / -Z * foc - x0, CY - Y / -Z * foc - y0, p["taille"] / 2 / -Z * foc; t = texture(p["tex"]); n_ = t.shape[0]; m = 1.5
        X0, X1, Y0, Y1 = max(0, int(cx - r * m)), min(w_, int(cx + r * m) + 2), max(0, int(cy - r * m)), min(h_, int(cy + r * m) + 2)
        if X1 <= X0 or Y1 <= Y0 or r < .3: continue
        q_ = max(1, int(n_ / (2 * r) / 1.5)); t = t[:n_ // q_ * q_, :n_ // q_ * q_].reshape(n_ // q_, q_, n_ // q_, q_, 4).mean((1, 3)) if q_ > 1 else t; n_ = t.shape[0]
        U, V = np.meshgrid(np.arange(X0, X1) + .5 - cx, np.arange(Y0, Y1) + .5 - cy); ca, sa = math.cos(p["rot"]), math.sin(p["rot"])
        U, V = (U * ca + V * sa) / (2 * r) + .5, (-U * sa + V * ca) / (2 * r) + .5; ok = (U >= 0) & (U < 1) & (V >= 0) & (V < 1)
        q = t[np.clip((V * n_).astype(int), 0, n_ - 1), np.clip((U * n_).astype(int), 0, n_ - 1)]; av = (q[..., 3] * ok * p["alpha"])[..., None]
        F[Y0:Y1, X0:X1] = F[Y0:Y1, X0:X1] * (1 - av * (1 - p["le"])) + q[..., :3] * np.array(p["coul"], np.float32) * av
def reticule(F, c, sombre, CX=960, CY=540):
    for dx, dy in [(i, 0) for i in range(-6, 7)] + [(0, i) for i in range(-6, 7)]:
        for _ in (0,):
            X, Y = int(CX) + dx - c[0], int(CY) + dy - c[1]
            if abs(dx) + abs(dy) > 3 and 0 <= X < F.shape[1] and 0 <= Y < F.shape[0]: F[Y, X] = (1, 1, 1) if sombre else (.95, .1, .1)
def image(mod, im, c, sombre=False, ss=1, k=1):
    c = [int(v / k) for v in c]; CX, CY = 960 / k, 540 / k; foc = 540 / k / math.tan(math.radians(im["fov"] / 2)); P, N = np.empty_like(mod.P), np.empty_like(mod.N); garde = np.ones(len(P), bool)
    for i, nom in enumerate(mod.noms):
        m = mod.q == i; M = M34(im["pieces"][nom]); P[m] = mod.P[m] @ M[:, :3].T + M[:, 3]; N[m] = mod.N[m] @ M[:, :3].T
        if nom.startswith("Barillet_Cartouche_") and im["cart"][int(nom[-1]) - 1] > .5: garde[m] = False
    M = M34(im["bras"]); B = BRAS @ M[:, :3].T + M[:, 3]; nb = np.cross(B[:, 1] - B[:, 0], B[:, 2] - B[:, 0]); nb /= np.linalg.norm(nb, axis=1, keepdims=True) + 1e-12
    P = np.concatenate([P[garde], B]); N = np.concatenate([N[garde], np.repeat(nb[:, None], 3, 1)]); UV = np.concatenate([mod.UV[garde], np.zeros((len(B), 3, 2))]); b = np.concatenate([np.zeros(garde.sum()), np.ones(len(B))])
    w_, h_ = c[2] - c[0], c[3] - c[1]; u = np.clip(((np.arange(h_) + c[1]) * k / 1080 - .45) / .12, 0, 1)[:, None]; hau, bas = ((.10, .12, .17), (.20, .20, .24)) if sombre else ((.55, .68, .84), (.72, .68, .60))
    F = np.repeat((np.array(hau) * (1 - u) + np.array(bas) * u)[:, None, :], w_, 1).astype(np.float32); r = splat(P, [N, UV, b], foc, c, ss, CX, CY)
    if r:
        v, _, (n, uv, br) = r; n /= np.linalg.norm(n, axis=1, keepdims=True) + 1e-9; n = np.where(n[:, 2:3] < -.15, -n, n); H, W = mod.t.shape[:2]
        iy, ix = np.clip(((1 - uv[:, 1]) * H).astype(int), 0, H - 1), np.clip((uv[:, 0] * W).astype(int), 0, W - 1); kd = mod.t[iy, ix] ** 2.2; me = mod.m[iy, ix][:, None]; kd = np.where(br[:, None] > .5, np.array((.42, .24, .15)), kd)
        d = np.clip(n @ SOLEIL, 0, 1)[:, None]; ciel = (.5 + .5 * n[:, 1:2]); demi = SOLEIL + (0, 0, 1); demi /= np.linalg.norm(demi); sp = np.clip(n @ demi, 0, 1)[:, None] ** 30 * np.where(br[:, None] > .5, 0, .25 + .5 * me)
        l = kd * ((.30 if sombre else .48) + (.25 if sombre else .50) * ciel + (.6 if sombre else 1.15) * d) + kd * sp * 1.5 + sp * .15; l = np.clip(l, 0, 1) ** (1 / 2.2); col = np.zeros((*v.shape, 3), np.float32); col[v] = l; al = v.astype(np.float32)[..., None]
        if ss > 1: col = (col * al).reshape(h_, ss, w_, ss, 3).mean((1, 3)); al = al.reshape(h_, ss, w_, ss, 1).mean((1, 3)); col = col / np.maximum(al, 1e-3)
        F *= 1 - np.clip(dilater(al[..., 0], 2 if k == 1 else 1) - al[..., 0], 0, 1)[..., None]; F = F * (1 - al) + col * al
    particules(F, im, c, foc, CX, CY); reticule(F, c, sombre, CX, CY); return F
def planche(L, col):
    c = min(col, len(L)); h_, w_ = L[0].shape[:2]; P = np.ones(((h_ + 4) * math.ceil(len(L) / c), (w_ + 4) * c, 3), np.float32)
    for i, F in enumerate(L): y, x = divmod(i, c); P[y * (h_ + 4):y * (h_ + 4) + h_, x * (w_ + 4):x * (w_ + 4) + w_] = F
    return P
if __name__ == "__main__":
    import scenes
    A = sys.argv[1:]; opt = dict(a.split("=") for a in A[2:] if "=" in a); mod = Modele(A[0]); k, col = float(opt.get("ech", 2)), int(opt.get("col", 6))
    for nom in [a for a in A[2:] if "=" not in a] or list(scenes.SCENES):
        s = scenes.SCENES[nom]; T = [float(x) for x in opt["t"].split(",")] if "t" in opt else s[4]; c = tuple(int(x) for x in opt["cadre"].split(",")) if "cadre" in opt else s[3]; ims = scenes.jouer(nom); L = []
        for t in T: im = min(ims, key=lambda i: abs(i["t"] - t)); F = image(mod, im, c, opt.get("fond") == "sombre", 2 if k > 1 else 1, k); ecrit(F, 6, 6, "%.2f" % im["t"]); L.append(F)
        ecrire(planche(L, col), os.path.join(A[1], nom + opt.get("suf", "") + ".png"))
