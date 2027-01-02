"""Le calcul du suivi en LuaJIT (lua51.dll d'OBS, simplement chargée ; FFI sur la mémoire de numpy) : même résultat que suivi.py, environ 50 fois plus vite."""
import os, sys
os.environ["OPENBLAS_NUM_THREADS"] = "1"
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), *[".."] * 4, "couteaux", "monarch", "gestes")))
from suivi import *
import suivi as Q
from verif_moteur import Lua
CODE = r"""
local ffi = require("ffi")
local floor, ceil, abs, sqrt, sin, cos, exp, min, max = math.floor, math.ceil, math.abs, math.sqrt, math.sin, math.cos, math.exp, math.min, math.max
local D = function(a) return ffi.cast("double*", a) end
-- CONF : adresses et tailles, remplies par python
local acc, cov, uni, ora, tmp, cum = nil
local NMAX = 320 * 180
acc = ffi.new("double[?]", 400 * 400); cov = {}; for i = 1, 4 do cov[i] = ffi.new("double[?]", NMAX) end
tmp = ffi.new("double[?]", NMAX); cum = ffi.new("double[?]", 1024)
local PX, PY = ffi.new("double[512]"), ffi.new("double[512]")
-- polygone (n points dans PX, PY, repère de la fenêtre) -> max avec dest (h x w), 2 lignes par pixel
local function remplir(n, h, w, dest)
	local H2, W2 = h * 2, w + 2
	local ylo, yhi = 1e9, -1e9
	for i = 0, n - 1 do local y = PY[i] * 2; if y < ylo then ylo = y end; if y > yhi then yhi = y end end
	local r0, r1 = max(0, floor(ylo / 2) * 2), min(H2, (floor(yhi / 2) + 1) * 2)
	if r1 <= r0 then return end
	ffi.fill(acc + r0 * W2, (r1 - r0) * W2 * 8)
	for i = 0, n - 1 do
		local j = i + 1; if j == n then j = 0 end
		local x0, y0, x1, y1 = PX[i], PY[i] * 2, PX[j], PY[j] * 2
		local s = y1 > y0 and 1 or -1
		local a, b = max(r0, ceil(min(y0, y1) - 0.5)), min(r1, ceil(max(y0, y1) - 0.5))
		if b > a then
			local k = (x1 - x0) / (y1 - y0)
			for r = a, b - 1 do
				local x = x0 + (r + 0.5 - y0) * k
				if x < 0 then x = 0 elseif x > w then x = w end
				local c = floor(x); local f = x - c; local q = r * W2 + c
				acc[q] = acc[q] + s * (1 - f); acc[q + 1] = acc[q + 1] + s * f
			end
		end
	end
	for r = r0, r1 - 1, 2 do
		local a, b, q, d = 0, 0, r * W2, (r / 2) * w
		for x = 0, w - 1 do
			a = a + acc[q + x]; b = b + acc[q + W2 + x]
			local v = (min(abs(a), 1) + min(abs(b), 1)) * 0.5
			if v > dest[d + x] then dest[d + x] = v end
		end
	end
end
local function boite(a, h, w, r)
	local k = 1 / (2 * r + 1)
	for y = 0, h - 1 do
		local o = y * w; local s = 0
		for i = -r, r do s = s + a[o + max(0, min(w - 1, i))] end
		for x = 0, w - 1 do tmp[o + x] = s * k; s = s + a[o + min(w - 1, x + r + 1)] - a[o + max(0, x - r)] end
	end
	for x = 0, w - 1 do
		local s = 0
		for i = -r, r do s = s + tmp[max(0, min(h - 1, i)) * w + x] end
		for y = 0, h - 1 do a[y * w + x] = s * k; s = s + tmp[min(h - 1, y + r + 1) * w + x] - tmp[max(0, y - r) * w + x] end
	end
end
local R = ffi.new("double[9]")
local function rotation(q, B)
	local x, y, z = q[3], q[4], q[5]; local t = sqrt(x * x + y * y + z * z)
	local c, s = cos(t), sin(t); if t > 1e-12 then x, y, z = x / t, y / t, z / t end; local C = 1 - c
	local m = { c + x*x*C, x*y*C - z*s, x*z*C + y*s, y*x*C + z*s, c + y*y*C, y*z*C - x*s, z*x*C - y*s, z*y*C + x*s, c + z*z*C }
	for i = 0, 2 do for j = 0, 2 do R[i * 3 + j] = m[i * 3 + 1] * B[j] + m[i * 3 + 2] * B[3 + j] + m[i * 3 + 3] * B[6 + j] end end
end
local G = {}
function CHARGE(nom, adr, n) G[nom] = { p = D(adr), n = n } end
function REGLE(t) for k, v in pairs(t) do G[k] = v end end
local function piece(c, ca, sa, ox, oy, e, q, h, w, dest, x0, y0)
	-- contour local -> repère de la lame (rotation ca, sa ; origine ox, oy) -> caméra -> fenêtre
	local z = G.FOC / exp(q[2]); local Tx, Ty, Tz = (q[0] - 640) / G.FOC * z, (360 - q[1]) / G.FOC * z, -z
	local p = c.p
	for i = 0, c.n - 1 do
		local a, b = p[2 * i], p[2 * i + 1]; local u, v = ca * a - sa * b + ox, sa * a + ca * b + oy
		local X, Y, Z = R[0] * u + R[1] * v + R[2] * e + Tx, R[3] * u + R[4] * v + R[5] * e + Ty, R[6] * u + R[7] * v + R[8] * e + Tz
		local d = max(-Z, 0.05)
		PX[i] = (640 + X / d * G.FOC) * 0.25 - x0; PY[i] = (360 - Y / d * G.FOC) * 0.25 - y0
	end
	remplir(c.n, h, w, dest)
end
local function rendre(q)
	local x0, y0, h, w = G.x0, G.y0, G.h, G.w; rotation(q, D(G.BASE))
	local rad = math.pi / 180; local a, b = (G.OUV_A + q[6]) * rad, (G.OUV_B - q[7]) * rad; local ca, sa, cb, sb = cos(a), sin(a), cos(b), sin(b)
	for i = 1, 4 do ffi.fill(cov[i], h * w * 8) end
	piece(G.LAME, 1, 0, 0, 0, G.EP_L, q, h, w, cov[1], x0, y0); piece(G.LAME, 1, 0, 0, 0, -G.EP_L, q, h, w, cov[1], x0, y0)
	for k = -1, 1 do
		piece(G.MA, ca, sa, G.ax, G.ay, k * G.EP_A, q, h, w, cov[2], x0, y0)
		piece(G.MB, cb, sb, G.bx, G.by, k * G.EP_A, q, h, w, cov[3], x0, y0)
	end
	local z = G.FOC / exp(q[2]); local e = (R[2] * -(q[0] - 640) / G.FOC * z + R[5] * -(360 - q[1]) / G.FOC * z + R[8] * z) > 0 and G.EP_A or -G.EP_A
	piece(G.OA, ca, sa, G.ax, G.ay, e, q, h, w, cov[4], x0, y0); piece(G.OB, cb, sb, G.bx, G.by, e, q, h, w, cov[4], x0, y0); piece(G.OB2, cb, sb, G.bx, G.by, e, q, h, w, cov[4], x0, y0)
end
function UNION(qa, oa)
	local q, o = D(qa), D(oa); rendre(q)
	for i = 0, G.h * G.w - 1 do o[i] = max(cov[1][i], cov[2][i], cov[3][i]) end
end
-- résidu : q (adresse), r = flou ; sortie : 2 h w nombres (silhouette, puis orange)
function RESIDU(qa, oa, r)
	local q, o = D(qa), D(oa); rendre(q); local n = G.h * G.w; local C, P, O, den = D(G.C), D(G.P), D(G.O), D(G.DEN)
	local o2 = o + n
	for i = 0, n - 1 do
		o[i] = (max(cov[1][i], cov[2][i], cov[3][i]) - C[i]) * P[i]
		o2[i] = O[i] * (1 - max(cov[1][i], cov[4][i])) * 1.5
	end
	boite(o, G.h, G.w, r); boite(o, G.h, G.w, r); boite(o2, G.h, G.w, r); boite(o2, G.h, G.w, r)
	for i = 0, n - 1 do o[i] = o[i] * den[i] end
end
"""
_L = None
def adr(a): return "0x%xULL" % a.ctypes.data
def moteur():
    global _L, GARDE
    if _L: return _L
    _L = Lua(); _L(CODE, "suivi"); GARDE = {}
    for n in ("LAME", "MA", "MB", "OA", "OB", "OB2"): a = np.ascontiguousarray(getattr(K, n), float); GARDE[n] = a; _L("CHARGE('%s', %s, %d)" % (n, adr(a), len(a)))
    _L("REGLE{ FOC = %r, EP_A = %r, EP_L = %r, OUV_A = %r, OUV_B = %r, ax = %r, ay = %r, bx = %r, by = %r }" % tuple(float(x) for x in (Q.FOC, Q.EP_A, Q.EP_L, Q.OUV_A, Q.OUV_B, *K.PA2, *K.PB2))); return _L
PTS = []                                                        # points relevés à l'œil sur l'image en cours : (pièce, x px, y px, poids) ; pièces : "T" pointe, "A" et "B" bout des manches, "P" milieu des pivots
def _bout(M): i = M[:, 0] > M[:, 0].max() - .05; return np.array([M[i, 0].max() - .02, M[i, 1].mean()])
def projeter_points(q):
    f = lambda o, a, v: Rz(a)[:2, :2] @ v + o; r = []
    for n, x, y, w in PTS:
        v = dict(T=lambda: K.LAME[K.LAME[:, 0].argmax()], A=lambda: f(K.PA2, Q.OUV_A + q[6], _bout(K.MA)), B=lambda: f(K.PB2, Q.OUV_B - q[7], _bout(K.MB)), P=lambda: (np.array(K.PA2) + K.PB2) / 2)[n](); X = projeter(q, np.array([v]), 0.0)[0]; r += [(X[0] - x) * w, (X[1] - y) * w]
    return np.array(r)
def ajuster(p, cible, poids, orange=None, flous=(5, 2, 1), it=8, libre=None, prior=None, k_prior=None):
    L_ = moteur(); p = p.copy(); pas = np.array([1.5, 1.5, .01, .015, .015, .015, 1.0, 1.0]); L = np.arange(8) if libre is None else np.array(libre)
    F = fenetre(p, cible); x0, y0, x1, y1 = F; h, w = y1 - y0, x1 - x0; c_ = lambda a: np.ascontiguousarray(a[y0:y1, x0:x1], float).copy()
    C, P = c_(cible), c_(poids); O = c_(orange) if orange is not None else np.zeros((h, w)); base = np.ascontiguousarray(BASE[0], float).copy(); q_ = np.zeros(8); out = np.zeros(2 * h * w)
    ray = lambda q: (k_prior * (q - prior) / pas) if prior is not None else np.zeros(8)
    for r in flous:
        den = 1 / np.sqrt(flou(P, r) + .05); den = np.ascontiguousarray(den)
        L_("REGLE{ x0 = %d, y0 = %d, h = %d, w = %d, BASE = %s, C = %s, P = %s, O = %s, DEN = %s }" % (x0, y0, h, w, adr(base), adr(C), adr(P), adr(O), adr(den)))
        appel = "RESIDU(%s, %s, %d)" % (adr(q_), adr(out), r)
        def f(q): q_[:] = q; L_(appel); return np.r_[out, projeter_points(q)] if PTS else out.copy()
        lam = 1e-2; e = f(p); c = e @ e + (ray(p) ** 2).sum()
        for _ in range(it):
            J = np.array([f(p + pas[i] * (np.arange(8) == i)) - e for i in L]); A = J @ J.T; g = J @ e
            if prior is not None: A = A + np.diag(k_prior[L] ** 2); g = g + k_prior[L] * ray(p)[L]
            ok = False
            for _ in range(5):
                d = np.clip(-np.linalg.solve(A + lam * np.diag(np.diag(A) + 1e-6), g), -12, 12); q = p.copy(); q[L] += d * pas[L]; q[6:] = np.clip(q[6:], -6, 186); e2 = f(q); c2 = e2 @ e2 + (ray(q) ** 2).sum()
                if c2 < c: ok = True; break
                lam *= 5
            if not ok: break
            fini = c - c2 < 1e-3 * c; p, e, c = q, e2, c2; lam = max(lam / 4, 1e-5)
            if fini: break
    q_[:] = p; u = np.zeros((h, w)); L_("UNION(%s, %s)" % (adr(q_), adr(u))); return p, (np.abs(u - C) * P).sum() / max(20, (C * P).sum())
LENT = Q.ajuster; Q.ajuster = ajuster
if __name__ == "__main__":
    import time
    S = "C:/Users/User/AppData/Local/Temp/claude/s/362246802065/scratchpad/v/"
    f = np.load(S + "papillon_inspection_ralenti_fond.npy"); I = images("papillon_inspection_ralenti", 380, 4); c, w, m, o = masques(I[0], f)
    z = np.load(ICI + "/brut/i2.npz"); p = z["p"][np.argmin(abs(z["n"] - 383))]
    for a in (LENT, ajuster, ajuster): Q.ajuster = a; t = time.time(); r = affiner(p, c, w, o, flous=(3, 1), it=6); print(r[0].round(3), r[1], "%.3f s" % (time.time() - t))
