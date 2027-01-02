"""aperçus sans Blender : python voir.py <vues,...> [cartes=<dossier>/<prefixe>] [ss=2] [suf=x] [ch= det= bar= ouv= gri=] [l=largeur]"""
import sys, os, math, time
sys.dont_write_bytecode = True
S = os.path.dirname(os.path.abspath(__file__)); D = os.path.dirname(S)
sys.path[:0] = [os.path.join(S, "faux"), D, S]
import numpy as np, OpenImageIO as oiio
import build_andromeda_sheriff as B
from mathutils import Matrix
B.CACHE = os.path.join(S, "cache")
A = sys.argv[1:]; opt = lambda k, d: next((a[len(k) + 1:] for a in A if a.startswith(k + "=")), d)
lin = lambda c: np.where(c <= .04045, c / 12.92, ((c + .055) / 1.055) ** 2.4); srgb = lambda c: np.where(c <= .0031308, c * 12.92, 1.055 * np.clip(c, 0, None) ** (1 / 2.4) - .055)
doux = lambda x, a, b: (lambda t: t * t * (3 - 2 * t))(np.clip((x - a) / (b - a), 0, 1))
n_ = lambda v: v / (np.linalg.norm(v, axis=-1, keepdims=True) + 1e-12)
def ecrire(a, f):
    a = np.ascontiguousarray(np.clip(a, 0, 1).astype(np.float32)); b = oiio.ImageBuf(oiio.ImageSpec(a.shape[1], a.shape[0], 3, oiio.UINT8)); b.set_pixels(oiio.ROI(), a); b.write(f); print("IMAGE", f, flush=True)
def lire(f, ch):
    b = oiio.ImageBuf(f); return b.get_pixels(oiio.FLOAT)[..., :ch]
def tampon(V, W, H, prof_seule=False):
    """V : (n,3,3) x,y pixels + profondeur (petite = près ; 1/z si perspective déjà fait) -> indice de triangle, barycentriques"""
    Z = np.full((H, W), 1e9, np.float32); I = np.full((H, W), -1, np.int32); BC = None if prof_seule else np.zeros((H, W, 3), np.float32)
    lo, hi = np.floor(V[..., :2].min(1)).astype(int), np.ceil(V[..., :2].max(1)).astype(int) + 1
    det = (V[:, 1, 0] - V[:, 0, 0]) * (V[:, 2, 1] - V[:, 0, 1]) - (V[:, 2, 0] - V[:, 0, 0]) * (V[:, 1, 1] - V[:, 0, 1])
    ok = np.nonzero((np.abs(det) > 1e-9) & (hi[:, 0] > 0) & (hi[:, 1] > 0) & (lo[:, 0] < W) & (lo[:, 1] < H))[0]
    for t in ok:
        x0, y0, x1, y1 = max(lo[t, 0], 0), max(lo[t, 1], 0), min(hi[t, 0], W), min(hi[t, 1], H)
        a, b, c = V[t]
        X, Y = np.arange(x0, x1) + .5 - a[0], (np.arange(y0, y1) + .5 - a[1])[:, None]
        v = (X * (c[1] - a[1]) - (c[0] - a[0]) * Y) / det[t]; w = ((b[0] - a[0]) * Y - X * (b[1] - a[1])) / det[t]; u = 1 - v - w
        z = u * a[2] + v * b[2] + w * c[2]; q = (slice(y0, y1), slice(x0, x1))
        k = (u >= 0) & (v >= 0) & (w >= 0) & (z < Z[q])
        if k.any():
            Z[q][k] = z[k]; I[q][k] = t
            if BC is not None: BC[q][k] = np.stack([u[k], v[k], w[k]], 1)
    return Z, I, BC
def assembler(pose):
    T = B.matrices(**pose); P, N, UV, M, Q = [], [], [], [], []
    for i, n in enumerate(B.PIECES):
        g = B.GEO[n]; m = T[n].m
        p = (g["pos"] / 1000) @ m[:3, :3].T + m[:3, 3]
        P.append(p[g["faces"]]); N.append(g["nor"] @ m[:3, :3].T); UV.append(g["uv"]); M.append(g["mat"]); Q.append(np.full(len(g["faces"]), i))
    return [np.concatenate(x) for x in (P, N, UV, M, Q)]
def semer(P, par_mm2=5.0, g=1):
    rng = np.random.default_rng(g); ar = np.linalg.norm(np.cross(P[:, 1] - P[:, 0], P[:, 2] - P[:, 0]), axis=1) / 2
    n = int(ar.sum() * 1e6 * par_mm2); t = rng.choice(len(P), n, p=ar / ar.sum()); u, v = rng.random((2, n)); k = u + v > 1; u[k], v[k] = 1 - u[k], 1 - v[k]
    return (P[t, 0] + (P[t, 1] - P[t, 0]) * u[:, None] + (P[t, 2] - P[t, 0]) * v[:, None]).astype(np.float32)
def ao_sphere(P, pts, nor, n=48, cell=0.0009, eps=0.0011, pas=0.0009):
    """ciel vu par chaque point : cartes de profondeur parallèles, remplies par un semis serré de la surface"""
    X = semer(P); c = (X.min(0) + X.max(0)) / 2; R = np.linalg.norm(X - c, axis=1).max() * 1.02; res = int(2 * R / cell)
    s, t = np.zeros(len(pts), np.float32), np.zeros(len(pts), np.float32)
    q0 = pts + nor * pas
    for i in range(n):
        z = 1 - (2 * i + 1) / n; a = i * 2.39996; d = np.array([math.sqrt(1 - z * z) * math.cos(a), math.sqrt(1 - z * z) * math.sin(a), z])
        u = n_(np.cross(d, (0.3, 0.2, 1.0))); v = np.cross(d, u); k = res / (2 * R)
        ix = lambda p: np.clip(((p - c) @ v * k + res / 2).astype(np.int32), 0, res - 1) * res + np.clip(((p - c) @ u * k + res / 2).astype(np.int32), 0, res - 1)
        Z = np.full(res * res, -9.0, np.float32); np.maximum.at(Z, ix(X), ((X - c) @ d).astype(np.float32))
        w = np.clip(nor @ d, 0, 1); vis = (q0 - c) @ d >= Z[ix(q0)] - eps
        s += w * vis; t += w
    return s / np.maximum(t, 1e-6)
def ao_local(P, pts, nor, n=40, cell=0.0006, dist=0.011, eps=0.0007):
    """occlusion proche (11 mm) : par directions, cartes de profondeur semées"""
    X = semer(P, 9.0); c = (X.min(0) + X.max(0)) / 2; R = np.linalg.norm(X - c, axis=1).max() * 1.02; res = int(2 * R / cell) + 2
    s, t = np.zeros(len(pts), np.float32), np.zeros(len(pts), np.float32); pts, nor, X = pts.astype(np.float32), nor.astype(np.float32), X.astype(np.float32); c = c.astype(np.float32)
    for i in range(n):
        z = 1 - (2 * i + 1) / n; a = i * 2.39996; d = np.array([math.sqrt(1 - z * z) * math.cos(a), math.sqrt(1 - z * z) * math.sin(a), z], np.float32)
        u = n_(np.cross(d, (0.3, 0.2, 1.0))).astype(np.float32); v = np.cross(d, u).astype(np.float32); k = 1 / cell
        ix = lambda p: np.clip(((p - c) @ v * k + res / 2).astype(np.int32), 0, res - 1) * res + np.clip(((p - c) @ u * k + res / 2).astype(np.int32), 0, res - 1)
        w = nor @ d; j = np.nonzero(w > 0.08)[0]
        if not len(j): continue
        Z = np.full(res * res, -9.0, np.float32); np.maximum.at(Z, ix(X), (X - c) @ d)
        q0 = pts[j] + nor[j] * 0.0006; h = Z[ix(q0)] - (q0 - c) @ d; oc = (h > eps) & (h < dist * 2.2)
        s[j] += w[j] * (1 - oc * (1 - doux(h, dist, dist * 2.2))); t[j] += w[j]
    return s / np.maximum(t, 1e-6)
def ao_coins(tri=None):
    """un coefficient par coin de triangle, arme au repos, gardé tant que la géométrie ne change pas"""
    import hashlib
    P, N, *_ = tri or assembler(dict(chien=24.0)); h = hashlib.md5(np.round(P, 5).tobytes()).hexdigest()[:12]; f = os.path.join(B.CACHE, "ao_%s.npy" % h)
    if not os.path.exists(f):
        t = time.time(); m = P.mean(1, keepdims=True); pts = (P + (m - P) * 0.06).reshape(-1, 3)
        np.save(f, ao_sphere(P, pts, n_(N.reshape(-1, 3))).reshape(-1, 3)); print("  ao %.0f s" % (time.time() - t), flush=True)
    return np.load(f)
def ciel_env(d, r, mode):
    z = d[..., 2]; L = lambda *c: lin(np.array(c, np.float32) / 255)
    if mode == "studio":
        c = np.tile(L(44, 48, 60), (*z.shape, 1)) * (0.7 + 0.5 * z[..., None])
        for v, e, l in (((0.55, -0.25, 0.80), 3.2, 0.34), ((0.75, 0.75, 0.25), 1.3, 0.30), ((-0.7, -0.5, 0.4), 1.5, 0.35), ((0.5, -0.85, -0.05), 0.9, 0.25), ((0.9, 0.0, -0.45), 0.35, 0.5)):
            a = np.arccos(np.clip(d @ n_(np.array(v)), -1, 1)); c = c + e * (1 - doux(a, l - 0.10 - 0.5 * r, l + 0.10 + 0.9 * r))[..., None] * np.array((1.0, 0.98, 0.95))
        return c
    haut, hor, sol = dict(jeu=((0.42, 0.55, 0.78),) * 3, clair=((0.35, 0.80, 0.90), (0.95, 1.0, 1.05), (0.72, 0.80, 0.92)), sombre=((0.10, 0.13, 0.20), (0.22, 0.26, 0.34), (0.05, 0.06, 0.09)))[mode]
    b = 0.12 + 0.6 * r
    c = np.array(hor) + (np.array(haut) - np.array(hor)) * doux(z, 0, 0.7)[..., None]
    return c + (np.array(sol) - c) * doux(-z, -b, b)[..., None]
UNI = {k: (lin(np.array(c, np.float32) / 255), m, r) for k, (c, m, r) in B.UNIES.items()}
SOL = n_(np.array([math.sin(math.radians(-20)) * 1.0, 0, 0]) + 0)   # remplacé plus bas
def soleil_dir():
    Rx, Ry, Rz = (Matrix.Rotation(math.radians(a), 4, x).m[:3, :3] for a, x in ((50, "X"), (-20, "Y"), (35, "Z")))
    return (Rz @ Ry @ Rx) @ np.array([0, 0, 1.0])
CARTES = opt("cartes", "")
_C = {}
SECOURS = os.path.join(D, "Andromeda")                                                # une couleur n'a ni métal, ni rugosité, ni relief : ceux de la base
def cartes():
    if not _C:
        for k, ch in (("Couleur", 3), ("Metal", 1), ("Rugosite", 1), ("Normale", 3), ("Emissif", 3)):
            f = "%s_%s.png" % (CARTES, k); f = f if os.path.exists(f) else "%s_%s.png" % (SECOURS, k); _C[k] = lire(f, ch)[::-1]
    return _C
BRAS = 'bras' in A
def rendre(pose, cam, W, H, fov=None, ortho=None, ss=2, mode="jeu", fond=None, ao=True, noir=False, tri=None, masque=False):
    """cam : 4x4, regarde vers -Z ; fov vertical en degrés ou ortho = hauteur en m"""
    P, N, UV, M, Q = tri or assembler(pose)
    if BRAS and mode != 'studio' and not noir:                     # le bras du jeu, uni ; UV négatifs = sa marque
        import bras; A_ = bras.pose_bras(); 
        for _ in range(4):                                           # découpé fin : seuls les morceaux derrière l'oeil disparaissent
            g_ = np.linalg.norm(A_ - np.roll(A_, 1, 1), axis=2).max(1) > .012; G_ = A_[g_]; x_, y_, z_ = G_[:, 0], G_[:, 1], G_[:, 2]; xy, yz, zx = (x_ + y_) / 2, (y_ + z_) / 2, (z_ + x_) / 2
            A_ = np.concatenate([A_[~g_]] + [np.stack(t_, 1) for t_ in ((x_, xy, zx), (xy, y_, yz), (zx, yz, z_), (xy, yz, zx))])
        g_ = np.cross(A_[:, 1] - A_[:, 0], A_[:, 2] - A_[:, 0]); tri = P, N, UV, M, Q = (np.concatenate([P, A_]), np.concatenate([N, np.repeat(n_(g_)[:, None], 3, 1)]), np.concatenate([UV, np.full((len(A_), 3, 2), -1.0)]), np.concatenate([M, np.zeros(len(A_), int)]), np.concatenate([Q, np.full(len(A_), 99)]))
    AO = ao_coins(tri) if ao and not noir else np.ones((len(P), 3)); w, h = W * ss, H * ss
    I4 = np.linalg.inv(cam); p = P @ I4[:3, :3].T + I4[:3, 3]; z = -p[..., 2]
    if fov:
        f = h / 2 / math.tan(math.radians(fov) / 2); ok = z.min(1) > 0.01; P, N, UV, M, Q, p, z, AO = (x[ok] for x in (P, N, UV, M, Q, p, z, AO))
        V = np.stack([w / 2 + p[..., 0] / z * f, h / 2 - p[..., 1] / z * f, -1 / z], -1)
    else:
        f = h / ortho; V = np.stack([w / 2 + p[..., 0] * f, h / 2 - p[..., 1] * f, z], -1)
    Z, I, b = tampon(V, w, h); k = I >= 0; i = I[k]; b = b[k]
    if noir:
        im = np.full((h, w, 3), .93); im[k] = .03
        return im.reshape(H, ss, W, ss, 3).mean((1, 3))
    if fov: b = b / z[i]; b /= b.sum(1, keepdims=True)
    mix = lambda X: np.einsum("nk,nk...->n...", b, X[i])
    pt, nn = mix(P), n_(mix(N)); o = cam[:3, 3]; v = n_(o - pt) if fov else np.tile(n_(cam[:3, 2]), (len(pt), 1))
    e = np.zeros((len(pt), 3))
    if CARTES or "peint" in A:
        C = cartes(); R_ = C['Couleur'].shape[0]; uv = mix(UV) * R_ - .5; x0, y0 = np.floor(uv).astype(int).T; fx, fy = (uv - np.floor(uv)).T
        def t(K):
            q = lambda a, b_: K[np.clip(b_, 0, R_ - 1), np.clip(a, 0, R_ - 1)]; X, Y = fx[:, None], fy[:, None]
            return (q(x0, y0) * (1 - X) + q(x0 + 1, y0) * X) * (1 - Y) + (q(x0, y0 + 1) * (1 - X) + q(x0 + 1, y0 + 1) * X) * Y
        c, m, r, e = lin(t(C["Couleur"])), t(C["Metal"])[:, 0], t(C["Rugosite"])[:, 0], lin(t(C["Emissif"]))
        nm = t(C["Normale"]) * 2 - 1
        E1, E2 = P[:, 1] - P[:, 0], P[:, 2] - P[:, 0]; d1, d2 = UV[:, 1] - UV[:, 0], UV[:, 2] - UV[:, 0]; de = d1[:, 0] * d2[:, 1] - d1[:, 1] * d2[:, 0]; de = np.where(np.abs(de) < 1e-12, 1e-12, de)
        tg = (E1 * d2[:, 1:] - E2 * d1[:, 1:]) / de[:, None]; tg = n_(tg[i] - nn * np.sum(tg[i] * nn, 1, keepdims=True)); bt = np.cross(nn, tg) * np.sign(de[i])[:, None]
        nn = n_(tg * nm[:, :1] - bt * nm[:, 1:2] + nn * nm[:, 2:3]) if SIGNE > 0 else n_(tg * nm[:, :1] + bt * nm[:, 1:2] + nn * nm[:, 2:3])
    else:
        mi = M[i]; c = np.stack([UNI[x][0] for x in range(10)])[mi]; m, r = np.array([UNI[x][1] for x in range(10)])[mi], np.array([UNI[x][2] for x in range(10)])[mi]
    oc = mix(AO)
    if BRAS: j_ = UV[i][:, 0, 0] < -.5; c[j_], m[j_], r[j_], e[j_], nn[j_] = (.42, .24, .15), 0, .6, 0, n_(mix(N))[j_]
    R = 2 * np.sum(nn * v, 1, keepdims=True) * nn - v; nv = np.clip(np.sum(nn * v, 1), 0.02, 1)
    F0 = .04 + (c - .04) * m[:, None]; Fr = F0 + (np.maximum(1 - r[:, None], F0) - F0) * (1 - nv)[:, None] ** 5
    dif = c * (1 - m[:, None]) * ciel_env(nn, np.ones(1) * .9, mode) * (oc[:, None])
    spe = Fr * ciel_env(R, r, mode) * (0.25 + 0.75 * oc)[:, None]
    im0 = dif + spe
    if mode != "studio":
        s = soleil_dir(); en = dict(jeu=3.2, clair=4.6, sombre=1.6)[mode]; hh = n_(s + v); nl, nh = np.clip(nn @ s, 0, 1), np.clip(np.sum(nn * hh, 1), 0, 1); a2 = np.maximum(r, .2) ** 4
        Dg = a2 / (math.pi * ((nh ** 2) * (a2 - 1) + 1) ** 2); im0 += (en * nl * doux(oc, .25, .55))[:, None] * (c * (1 - m[:, None]) / math.pi + Fr * (Dg / (4 * np.maximum(nv, .15) * np.maximum(.2, 1)))[:, None])
    im0 += e * c * float(opt("lueur", "1.0"))
    fd = lin(np.array(fond or dict(studio=(58, 62, 72), jeu=(150, 172, 205), clair=(206, 226, 238), sombre=(60, 66, 82))[mode], np.float32) / 255)
    im = np.tile(fd, (h, w, 1)); im[k] = im0
    r_ = np.clip(srgb(im.reshape(H, ss, W, ss, 3).mean((1, 3))), 0, 1)
    return (r_, k.reshape(H, ss, W, ss).mean((1, 3))[..., None]) if masque else r_
SIGNE = -1
def cam_jeu(mode):
    R = B.REPERES; prise, bout, haut, vis = (np.array(R[k]) / 1000 for k in ("Prise", "Bout", "Haut", "Visee")); up = n_(haut - prise); av = bout - prise; av = av - up * (av @ up); k = 2.3 / np.linalg.norm(av); lv = (vis - prise) @ up * k
    ang = lambda a, b, c: Matrix.Rotation(a, 4, "X") @ Matrix.Rotation(b, 4, "Y") @ Matrix.Rotation(c, 4, "Z")
    ha = Matrix.Translation((0, -lv, -2.7)) if mode == "ads" else Matrix.Translation((1.05, -1.25, -2.6)) @ ang(.12, .24, .16)
    rb = np.array([[-1 / k, 0, 0, prise[0]], [0, 0, 1 / k, prise[1]], [0, 1 / k, 0, prise[2]], [0, 0, 0, 1]])
    m = rb @ np.linalg.inv(ha.m); m = m.copy(); m[:3, :3] *= k                    # colonnes unitaires (échelle dans la position seulement)
    return m
def cam_vers(c, d, dist=2.0):
    d = n_(np.array(d, float)); x = n_(np.cross((0, 0, 1.0), d)); y = np.cross(d, x); m = np.eye(4); m[:3, 0], m[:3, 1], m[:3, 2], m[:3, 3] = x, y, d, np.array(c) + d * dist; return m
C0 = (0, -0.072, 0.0)
PL = dict(profil=((1, 0, .03), C0, .36, .24), hero=((1, -.62, .34), C0, .33, .24), droite=((-1, -.42, .26), C0, .34, .24), dos=((.52, .86, .40), (.004, .006, .045), .16, .13), detail=((1, -.30, .26), (.006, -.12, .03), .20, .14),
          flanc=((1, .5, .22), (.01, .02, .03), .12, .10), garde=((1, -.25, .2), (0, -.085, .035), .12, .09), crosse=((.9, .25, .05), (0, .045, -.045), .20, .16), griffe=((1, -.2, .1), (0, -.14, .03), .17, .11), culots=((.75, .9, .35), (.01, .006, .046), .09, .07), derriere=((0, 1, .16), (0, 0, .052), .15, .12), face=((.55, -1, .16), (0, -.17, .04), .15, .12), dessus=((.30, .22, 1), (0, -.07, .03), .36, .2), dessous=((.65, -.35, -.7), C0, .34, .2))
if __name__ == "__main__":
    B.geometrie("atlas" in A or "peint" in A or bool(CARTES)); ss, suf = int(opt("ss", "2")), opt("suf", "")
    pose = dict(chien=float(opt("ch", "24")), detente=float(opt("det", "0")), barillet=float(opt("bar", "0")), ouverture=float(opt("ouv", "0")), griffe=float(opt("gri", "0")))
    for v in A[0].split(","):
        t0 = time.time()
        if v in ("jeu", "clair", "sombre", "ads", "adsc", "adss"):
            im = rendre(pose, cam_jeu("ads" if v[:3] == "ads" else "h"), 1280, 720, fov=80, ss=ss, mode=dict(ads="jeu", adsc="clair", adss="sombre").get(v, v))
            ecrire(im, "%s/v_%s%s.png" % (S, v, suf)); q = im[330:490, 560:720] if v[:3] == "ads" else im[340:600, 620:900]; ecrire(np.repeat(np.repeat(q, 5, 0), 5, 1), "%s/v_%s%s_loupe.png" % (S, v, suf))
        elif v == "noir": ecrire(rendre(pose, cam_vers(C0, (1, 0, 0)), 960, 640, ortho=.24 * 1.05, ss=2, noir=True), "%s/v_noir%s.png" % (S, suf))
        else:
            d, c, lw, lh = PL[v]; W = int(opt('l', '1400')); ecrire(rendre(pose, cam_vers(c, d), W, int(W * lh / lw), ortho=lh, ss=ss, mode="studio"), "%s/v_%s%s.png" % (S, v, suf))
        print("  %.0f s" % (time.time() - t0), flush=True)
