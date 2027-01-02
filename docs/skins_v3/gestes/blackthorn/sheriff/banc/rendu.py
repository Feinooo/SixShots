# -*- coding: utf-8 -*-
"""LE RENDU DU BANC, sans Blender : les vrais triangles du modèle (blender/skins_v3/blackthorn/sheriff/_cache/libre.npz) et sa vraie peinture, vus par la caméra du jeu.
Trace les triangles dans la LuaJIT (ffi), éclaire avec un petit ciel (soleil ou ombre), puis pose le contour noir du jeu, les faisceaux, les particules, le réticule.
    python -I -B rendu.py <dossier de sortie> nom [nom...] [de=0 a=9 pas=0.1 | t=0.5,0.7] [cadre=x0,y0,x1,y1] [ech=2] [col=6] [serie=n] [fond=clair|ombre|sombre] [couleur=Base] [suf=_x] [nu=1]"""
import math, os, sys
sys.dont_write_bytecode = True
ICI = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, ICI)
import numpy as np
from maths import S
RAC = os.path.normpath(os.path.join(ICI, "..", "..", "..", "..", "..", ".."))
SHERIFF = os.path.join(RAC, "blender", "skins_v3", "blackthorn", "sheriff"); sys.path.append(SHERIFF)
import apercu_numpy as A                                   # (lu seulement : la mise en lumière et la peinture de l'agent du modèle)
import peindre_blackthorn as Pe
import palettes
from calques import TEX, dilater, ecrit, mosaique

# ------------------------------------------------------------------ le ciel du jeu : soleil (clair) ou ombre
def ciel(nom):
    H, L = A.H, A.L; el, az = (np.arange(H) + .5) / H * math.pi - math.pi / 2, (np.arange(L) + .5) / L * 2 * math.pi
    a, e = np.meshgrid(az, el); D = np.stack([np.cos(e) * np.cos(a), np.cos(e) * np.sin(a), np.sin(e)], -1).reshape(-1, 3); z = D[:, 2:]
    haut, hor, sol, soleil = {"clair": ((.34, .52, .86), (.92, .95, 1.0), (.42, .38, .31), 9.), "ombre": ((.20, .27, .38), (.42, .46, .52), (.13, .12, .11), 0.), "sombre": ((.04, .05, .08), (.16, .17, .22), (.06, .06, .07), 0.)}[nom]
    c = np.where(z > 0, np.array(hor) + (np.array(haut) - hor) * np.clip(z, 0, 1) ** .55, np.array(sol) + (np.array(hor) - sol) * np.clip(1 + z * 9, 0, 1) ** 2)
    s = np.array((-.45, -.35, .82)); s /= np.linalg.norm(s)          # (derrière l'épaule gauche, en haut)
    c = c + (soleil * np.exp(60 * (D @ s - 1)))[:, None] * np.array((1, .96, .88))
    w = np.cos(e).ravel(); cos = np.clip(D @ D.T, -1, 1); o = {"D": D}
    for r in (.15, .3, .4, .5, .65, 1.):
        a2 = r ** 4; h = (1 + cos) / 2; K = np.where(cos > 0, a2 / (h * (a2 - 1) + 1) ** 2, 0) * np.clip(cos, 0, 1) * w; o[r] = (K @ c / K.sum(1, keepdims=True)).reshape(H, L, 3)
    K = np.clip(cos, 0, 1) * w; o["dif"] = (K @ c / K.sum(1, keepdims=True)).reshape(H, L, 3); return o
CIELS = {}
# ------------------------------------------------------------------ le modèle, en studs de l'outil
G = A.charger(libre=True)
PIECES = [str(x) for x in G["pieces"]]; ZONES = [str(x) for x in G["zones"]]
def outil_mm(p): q = p / 1000. - np.array([0, .028, -.014]); return np.stack([-q[..., 0], q[..., 2], q[..., 1]], -1) * S
T_POS = outil_mm(G["pos"].astype(float)); T_NOR = np.stack([-G["nor"][..., 0], G["nor"][..., 2], G["nor"][..., 1]], -1).astype(float)
def boite():
    """le bras du jeu : un bloc arrondi de 4,8 studs, à partir du poing"""
    lx, ly, lz, r = .96 * .6, .93 * .6, 4.8, .10; n = 5; T, N = [], []
    ang = [(i + .5 * 0) / n * math.pi / 2 for i in range(n + 1)]; P = []
    for k, (sx, sy) in enumerate(((1, 1), (-1, 1), (-1, -1), (1, -1))):
        for a in ang: q = a + k * math.pi / 2; P.append((sx * (lx / 2 - r) + r * math.cos(q), sy * (ly / 2 - r) + r * math.sin(q), math.cos(q), math.sin(q)))
    m = len(P); Zs = np.concatenate([np.linspace(0, 1.2, 7), np.linspace(1.2, lz, 19)[1:]])
    for i in range(m):
        a, b = P[i], P[(i + 1) % m]; na, nb = (a[2], a[3], 0), (b[2], b[3], 0); T.append(((0, 0, 0), (b[0], b[1], 0), (a[0], a[1], 0))); N.append(((0, 0, -1),) * 3)
        for z0, z1 in zip(Zs[:-1], Zs[1:]): A_, B_, C_, D_ = (a[0], a[1], z0), (b[0], b[1], z0), (b[0], b[1], z1), (a[0], a[1], z1); T += [(A_, B_, C_), (A_, C_, D_)]; N += [(na, nb, nb), (na, nb, na)]
    return np.array(T, float), np.array(N, float)
B_POS, B_NOR = boite()
NB = len(T_POS); PAL = {}
LUAR = r'''
local ffi = require("ffi")
function TRACER(aS, aZ, aI, aB, n, w, h)
	local S, Z, I, B = ffi.cast("double*", aS), ffi.cast("float*", aZ), ffi.cast("int32_t*", aI), ffi.cast("float*", aB)
	local floor, ceil, min, max = math.floor, math.ceil, math.min, math.max
	for t = 0, n - 1 do
		local o = t * 9
		local ax, ay, az, bx, by, bz, cx, cy, cz = S[o], S[o + 1], S[o + 2], S[o + 3], S[o + 4], S[o + 5], S[o + 6], S[o + 7], S[o + 8]
		local ar = (bx - ax) * (cy - ay) - (cx - ax) * (by - ay)
		if az > 0 and bz > 0 and cz > 0 and ar < -1e-7 then
			local x0, x1 = max(0, floor(min(ax, bx, cx))), min(w - 1, ceil(max(ax, bx, cx)))
			local y0, y1 = max(0, floor(min(ay, by, cy))), min(h - 1, ceil(max(ay, by, cy)))
			for y = y0, y1 do
				local Y = y + 0.5 - ay
				for x = x0, x1 do
					local X = x + 0.5 - ax
					local u = (X * (cy - ay) - (cx - ax) * Y) / ar
					local v = ((bx - ax) * Y - X * (by - ay)) / ar
					if u >= -1e-6 and v >= -1e-6 and u + v <= 1.000001 then
						local z = az + u * (bz - az) + v * (cz - az)
						local i = y * w + x
						if z > Z[i] then Z[i] = z I[i] = t B[2 * i] = u * bz / z B[2 * i + 1] = v * cz / z end
					end
				end
			end
		end
	end
end'''
_L = []
def traceur():
    if not _L:
        from lua import Lua
        _L.append(Lua(prepare=False)); _L[0](LUAR, "tracer")
    return _L[0]
SS = 2
FONDS = {"clair": ((.55, .68, .84), (.72, .68, .60)), "ombre": ((.42, .50, .60), (.40, .38, .36)), "sombre": ((.10, .12, .17), (.20, .20, .24))}
def fond(c, nom, ech):
    x0, y0, x1, y1 = c; h, w = (y1 - y0) // ech, (x1 - x0) // ech; yy = (np.arange(h) * ech + y0) / 1080; hau, bas = FONDS[nom]; u = np.clip((yy - .45) / .12, 0, 1)[:, None]
    F = np.empty((h, w, 3), np.float32); F[:] = (np.array(hau) * (1 - u) + np.array(bas) * u)[:, None, :]; return F
def moyenne(a): h, w = a.shape[0] // SS, a.shape[1] // SS; return a[:h * SS, :w * SS].reshape(h, SS, w, SS, -1).mean((1, 3))
def image(im, c, ech=2, lum="clair", couleur="Base", nu=False, peint=True):
    x0, y0, x1, y1 = c; w, h = (x1 - x0) * SS // ech, (y1 - y0) * SS // ech; foc = 540 / math.tan(math.radians(im["fov"] / 2)) * SS / ech; ox, oy = (960 - x0) * SS / ech, (540 - y0) * SS / ech
    P, N = np.empty_like(T_POS), np.empty_like(T_NOR); cache = np.zeros(NB, bool)
    for i, n in enumerate(PIECES):
        k = G["piece"] == i; M = np.array(im["pieces"][n]).reshape(3, 4); P[k] = T_POS[k] @ M[:, :3].T + M[:, 3]; N[k] = T_NOR[k] @ M[:, :3].T
        if n.startswith("Barillet_Cartouche") and im["cart"][int(n[-1]) - 1] > .5: cache |= k
    M = np.array(im["bras"]).reshape(3, 4); P = np.concatenate([P, B_POS @ M[:, :3].T + M[:, 3]]); N = np.concatenate([N, B_NOR @ M[:, :3].T])
    z = np.maximum(-P[..., 2], 1e-3); E = np.stack([ox + P[..., 0] / z * foc, oy - P[..., 1] / z * foc, np.where(-P[..., 2] > .12, 1 / z, -1)], -1); E[:NB][cache] = -1
    E = np.ascontiguousarray(E, np.float64); Z = np.zeros((h, w), np.float32); I = np.full((h, w), -1, np.int32); B = np.zeros((h, w, 2), np.float32)
    traceur()("TRACER(%d, %d, %d, %d, %d, %d, %d)" % (E.ctypes.data, Z.ctypes.data, I.ctypes.data, B.ctypes.data, len(E), w, h))
    k = I >= 0; t = I[k]; b = B[k]; b = np.stack([1 - b.sum(1), b[:, 0], b[:, 1]], 1)[..., None]; pos = (P[t] * b).sum(1); n = (N[t] * b).sum(1); n /= np.linalg.norm(n, axis=1, keepdims=True) + 1e-9
    C, Me, R = np.tile(A.lin(np.array((.80, .60, .47), np.float32)), (len(t), 1)).astype(np.float32), np.zeros(len(t), np.float32), np.full(len(t), .8, np.float32)
    a = t < NB; ta, ba = t[a], b[a]
    if len(ta):
        if couleur not in PAL: PAL[couleur] = palettes.palette(couleur)
        T_ = dict(pos=(G["pos"][ta] * ba).sum(1).astype(np.float32), nor=(G["nor"][ta] * ba).sum(1).astype(np.float32), loc=(G["loc"][ta] * ba).sum(1).astype(np.float32)); T_["nor"] /= np.linalg.norm(T_["nor"], axis=1, keepdims=True) + 1e-9
        T_["loc"][:, 0] = G["loc"][ta][:, 0, 0]; T_["dens"] = np.full(len(ta), foc / 2.6 * S / 1000, np.float32); T_["ao"], T_["ar"] = np.ones(len(ta), np.float32), np.zeros(len(ta), np.float32)
        ca, ma, ra = np.zeros((len(ta), 3), np.float32), np.zeros(len(ta), np.float32), np.zeros(len(ta), np.float32); zp = G["zone"][ta] * 100 + G["piece"][ta]; br = np.zeros(len(ta), np.float32)
        for q in np.unique(zp):
            m = zp == q; Tm = {k_: v[m] for k_, v in T_.items()}; x = Pe.ZONES[ZONES[q // 100]](Tm, PAL[couleur], PIECES[q % 100]); ca[m], ma[m], ra[m] = x.c, x.m, np.clip(x.r, .32, 1)
            if im.get("forge") and "braise" in Tm: f_, m_ = Tm["braise"]; br[m] = m_ * (.16 + .84 * np.clip(f_, 0, 1)) * im["forge"]
        C[a], Me[a], R[a] = A.lin(np.clip(ca, 0, 1)), ma, ra; C[a] *= np.where(np.isin(G['piece'][ta], [PIECES.index('Corps_Canon'), PIECES.index('Baionnette')]), im.get('sombre', 1), 1).astype(np.float32)[:, None]; Br = np.zeros(len(t), np.float32); Br[a] = br
    if lum not in CIELS: CIELS[lum] = ciel(lum)
    A._c.clear(); A._c.update(CIELS[lum]); vers = lambda v: np.stack([v[:, 0], -v[:, 2], v[:, 1]], 1)      # (le ciel d'A a Z en haut)
    W = -pos / np.linalg.norm(pos, axis=1, keepdims=True); col = A.srgb(np.clip(A.eclairer(C, Me, R, vers(n), vers(W), None) * (1.0 if lum == "clair" else 1.15), 0, 1))
    if im.get('forge') and len(ta): col = np.clip(A.srgb(np.clip(A.lin(col.astype(np.float32)) + Br[:, None] * A.lin(np.array((1., .376, .11), np.float32)), 0, 1)), 0, 1)
    prof = np.where(Z > 0, 1 / np.maximum(Z, 1e-6), 1e3).astype(np.float32); s = np.zeros_like(prof)                          # creux : ombre de contact à l'écran
    for r_ in (3, 7):
        for q in range(8): dx, dy = int(round(r_ * SS / ech * math.cos(q * math.pi / 4) * 1.5)), int(round(r_ * SS / ech * math.sin(q * math.pi / 4) * 1.5)); d = prof - np.roll(prof, (dy, dx), (0, 1)); s += np.clip(d - .01, 0, .2) / .2 * (d < .6)
    col = col * (1 - .5 * np.clip(s[k] / 8, 0, 1))[:, None]
    rgb = np.zeros((h, w, 3), np.float32); rgb[k] = col; al = k.astype(np.float32); alb = moyenne(al[..., None])[..., 0]; F = fond(c, lum, ech)[:alb.shape[0], :alb.shape[1]]
    ma_ = np.zeros((h, w), np.float32); ma_[k] = a; masque = moyenne(ma_[..., None])[..., 0]
    if not nu: F = F * (1 - np.clip(dilater((masque > .3).astype(np.float32), 2 if ech == 1 else 1) - masque, 0, 1)[..., None])
    F = F * (1 - alb[..., None]) + moyenne(rgb)
    # LES FAISCEAUX (Beam) : courbe de Bézier, ruban face à la caméra, derrière ce qui est devant
    for f in im.get("faisceaux", ()):
        p0, x0_, p3, x3 = [np.array(f[q]) for q in ("p0", "x0", "p1", "x1")]; p1, p2 = p0 + x0_ * f["c0"], p3 - x3 * f["c1"]; u = np.linspace(0, 1, 15)[:, None]
        Q = p0 * (1 - u) ** 3 + p1 * 3 * (1 - u) ** 2 * u + p2 * 3 * (1 - u) * u * u + p3 * u ** 3
        if (Q[:, 2] > -.1).any(): continue
        X, Y, zz = ox + Q[:, 0] / -Q[:, 2] * foc, oy - Q[:, 1] / -Q[:, 2] * foc, -Q[:, 2]; tr = np.array(f["tr"]); cl = np.array(f["coul"])
        r_ = np.maximum((f["w0"] + (f["w1"] - f["w0"]) * u[:, 0]) / 2 * foc / zz, .5); X0, X1, Y0, Y1 = max(0, int(X.min() - r_.max() - 2)), min(w, int(X.max() + r_.max() + 3)), max(0, int(Y.min() - r_.max() - 2)), min(h, int(Y.max() + r_.max() + 3))
        if X1 <= X0 or Y1 <= Y0: continue
        gx, gy = np.meshgrid(np.arange(X0, X1) + .5, np.arange(Y0, Y1) + .5); best = np.full(gx.shape, 1e9); U = np.zeros(gx.shape); D_ = np.zeros(gx.shape); ra_ = np.ones(gx.shape)
        for i in range(14):
            dx, dy = X[i + 1] - X[i], Y[i + 1] - Y[i]; l2 = dx * dx + dy * dy + 1e-9; v = np.clip(((gx - X[i]) * dx + (gy - Y[i]) * dy) / l2, 0, 1); d = np.hypot(gx - X[i] - v * dx, gy - Y[i] - v * dy); m = d < best
            best[m] = d[m]; U[m] = (i + v[m]) / 14; D_[m] = zz[i] + v[m] * (zz[i + 1] - zz[i]); ra_[m] = r_[i] + v[m] * (r_[i + 1] - r_[i])
        al_ = np.clip(ra_ + .5 - best, 0, 1) * (1 - np.interp(U, tr[:, 0], tr[:, 1])); devant = prof[Y0:Y1, X0:X1] > D_ - .02; al_ = al_ * devant
        g = np.zeros((h, w), np.float32); g[Y0:Y1, X0:X1] = al_; g = moyenne(g[..., None]); co = np.array([np.interp(.5, cl[:, 0], cl[:, i]) for i in (1, 2, 3)], np.float32); F = F * (1 - g * (1 - f["le"])) + co * g
    # LES ÉTINCELLES DE MEULE (petites pièces néon) : un trait, toujours à sa couleur pleine
    for q in im.get("neon", ()):
        c_, z_ = np.array(q["p"]), np.array(q["z"]) * q["l"] / 2; e0, e1 = c_ - z_, c_ + z_
        if e0[2] > -.1 or e1[2] > -.1: continue
        f_ = foc / SS; X0, Y0, X1, Y1 = (960 - x0) / ech + e0[0] / -e0[2] * f_, (540 - y0) / ech - e0[1] / -e0[2] * f_, (960 - x0) / ech + e1[0] / -e1[2] * f_, (540 - y0) / ech - e1[1] / -e1[2] * f_; r = max(.5, q["e"] / 2 / -c_[2] * f_)
        h_, w_ = F.shape[:2]; xa, xb, ya, yb = max(0, int(min(X0, X1) - r - 2)), min(w_, int(max(X0, X1) + r + 3)), max(0, int(min(Y0, Y1) - r - 2)), min(h_, int(max(Y0, Y1) + r + 3))
        if xb <= xa or yb <= ya: continue
        gx, gy = np.meshgrid(np.arange(xa, xb) + .5, np.arange(ya, yb) + .5); dx, dy = X1 - X0, Y1 - Y0; v = np.clip(((gx - X0) * dx + (gy - Y0) * dy) / (dx * dx + dy * dy + 1e-9), 0, 1)
        al_ = np.clip(r + .5 - np.hypot(gx - X0 - v * dx, gy - Y0 - v * dy), 0, 1) * (1 - q["tr"]); F[ya:yb, xa:xb] = F[ya:yb, xa:xb] * (1 - al_[..., None]) + np.array(q["c"], np.float32) * al_[..., None]
    # les particules
    foc1 = foc / SS
    for p in im["part"]:
        X, Y, Z_ = p["pos"]
        if Z_ > -.1: continue
        cx, cy, r = (960 - x0) / ech + X / -Z_ * foc1, (540 - y0) / ech - Y / -Z_ * foc1, p["taille"] / 2 / -Z_ * foc1; t_ = texture(p["tex"]); n_ = t_.shape[0]; h_, w_ = F.shape[:2]
        X0, X1, Y0, Y1 = max(0, int(cx - r * 1.5)), min(w_, int(cx + r * 1.5) + 2), max(0, int(cy - r * 1.5)), min(h_, int(cy + r * 1.5) + 2)
        if X1 <= X0 or Y1 <= Y0 or r < .3: continue
        U, V = np.meshgrid(np.arange(X0, X1) + .5 - cx, np.arange(Y0, Y1) + .5 - cy); ca, sa = math.cos(p["rot"]), math.sin(p["rot"]); U, V = (U * ca + V * sa) / (2 * r) + .5, (-U * sa + V * ca) / (2 * r) + .5; ok = (U >= 0) & (U < 1) & (V >= 0) & (V < 1)
        q = t_[np.clip((V * n_).astype(int), 0, n_ - 1), np.clip((U * n_).astype(int), 0, n_ - 1)]; av = (q[..., 3] * ok * p["alpha"])[..., None]; F[Y0:Y1, X0:X1] = F[Y0:Y1, X0:X1] * (1 - av * (1 - p["le"])) + q[..., :3] * np.array(p["coul"], np.float32) * av
    for dx, dy in [(i, 0) for i in range(-9, 10)] + [(0, i) for i in range(-9, 10)]:
        for q in (0, 1):
            X, Y = (960 + dx + (q if dy else 0) - x0) // ech, (540 + dy + (q if dx else 0) - y0) // ech
            if abs(dx) + abs(dy) > 3 and 0 <= X < F.shape[1] and 0 <= Y < F.shape[0]: F[Y, X] = (1, 1, 1) if lum == "sombre" else (.95, .1, .1)
    return F
IMG = {}
def eclat(n=128):
    """SB_Eclat / sparkles : une étoile à quatre branches, blanche"""
    g = (np.arange(n) + .5) / n * 2 - 1; x, y = np.meshgrid(g, g); r = np.hypot(x, y); a = np.clip(np.exp(-abs(x) * 22) * (1 - abs(y)) + np.exp(-abs(y) * 22) * (1 - abs(x)) + np.exp(-r * r * 30), 0, 1) * np.clip(1.2 - r * 1.1, 0, 1)
    o = np.ones((n, n, 4), np.float32); o[..., 3] = a; return o
def texture(t):
    k = t.split("//")[-1]
    if k not in IMG:
        if k in TEX: a = A.lire(os.path.join(RAC, TEX[k])); IMG[k] = a if a.shape[2] == 4 else np.dstack([a, np.ones(a.shape[:2], np.float32)])
        else: IMG[k] = eclat()
    return IMG[k]
if __name__ == "__main__":
    from scenes import SCENES, jouer
    dos = sys.argv[1]; opt = dict(a.split("=", 1) for a in sys.argv[2:] if "=" in a); noms = [a for a in sys.argv[2:] if "=" not in a]; ech = int(opt.get("ech", 2)); os.makedirs(dos, exist_ok=True)
    for nom in noms:
        o, ev, duree, cadre, ts = SCENES[nom]; o = dict(o)
        if "serie" in opt: o["serie"] = int(opt["serie"])
        im = jouer(scene=(o, ev, max(duree, float(opt.get("a", 0))), cadre, ts)); c = tuple(int(x) for x in opt["cadre"].split(",")) if "cadre" in opt else cadre
        if "t" in opt: ts = [float(x) for x in opt["t"].split(",")]
        elif "pas" in opt: ts = np.arange(float(opt.get("de", 0)), float(opt.get("a", duree)) + 1e-6, float(opt["pas"]))
        L = []
        for t in ts: i = min(im, key=lambda i: abs(i["t"] - t)); F = image(i, c, ech, opt.get("fond", "clair"), opt.get("couleur", "Base"), "nu" in opt); ecrit(F, 6, 6, "%.2f" % i["t"], (1, 1, 1) if opt.get("fond") == "sombre" else (0, 0, 0)); L.append(F)
        A.ecrire(os.path.join(dos, nom + opt.get("suf", "") + ".png"), mosaique(L, int(opt.get("col", 6)))); print("IMAGE", nom, flush=True)
