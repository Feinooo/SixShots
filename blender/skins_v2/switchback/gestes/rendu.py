"""Aperçu rapide sans Blender : les vraies mailles du couteau (../couteau/_cache/mailles.npz, avec sa peinture) et les bras du jeu, par un petit rasteriseur LuaJIT (2 ms l'image).
Repère : caméra du jeu avant ECHELLE_VUE (X droite, Y haut, -Z devant). R = Rendu(640, 360) ; R.image(im) -> (360, 640, 3) uint8, im = une image de simuler.Vue."""
import os, sys
import numpy as np
sys.dont_write_bytecode = True
ICI = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [ICI, os.path.join(ICI, "releve"), os.path.abspath(os.path.join(ICI, "..", "..", "..", "couteaux", "monarch", "gestes"))]
COUTEAU = os.path.join(ICI, "..", "couteau")
CODE = r"""
local ffi = require("ffi"); local floor, ceil, max, min = math.floor, math.ceil, math.max, math.min
local P = function(a) return ffi.cast("float*", a) end
local zb, rgb, W, H, F
function IMAGE(z, c, w, h, f) zb, rgb, W, H, F = P(z), P(c), w, h, f end
local X, Y, Q, A = ffi.new("double[8]"), ffi.new("double[8]"), ffi.new("double[8]"), ffi.new("double[8][6]")
local cx, cz = ffi.new("double[8][9]"), nil
local function tri(i, j, k, tex, tw, th)
	local x0, y0, x1, y1, x2, y2 = X[i], Y[i], X[j], Y[j], X[k], Y[k]
	local d = (x1 - x0) * (y2 - y0) - (x2 - x0) * (y1 - y0); if d > -1e-9 and d < 1e-9 then return end
	local xa, xb = max(0, floor(min(x0, x1, x2))), min(W - 1, ceil(max(x0, x1, x2))); local ya, yb = max(0, floor(min(y0, y1, y2))), min(H - 1, ceil(max(y0, y1, y2)))
	local id = 1 / d
	for y = ya, yb do
		for x = xa, xb do
			local px, py = x + 0.5, y + 0.5
			local b = ((px - x0) * (y2 - y0) - (x2 - x0) * (py - y0)) * id; local c = ((x1 - x0) * (py - y0) - (px - x0) * (y1 - y0)) * id; local a = 1 - b - c
			if a >= 0 and b >= 0 and c >= 0 then
				local q = a * Q[i] + b * Q[j] + c * Q[k]; local o = y * W + x
				if q > zb[o] then
					zb[o] = q; local s = (a * A[i][0] + b * A[j][0] + c * A[k][0]) / q; o = o * 3
					if tex ~= nil then
						local u, v = (a * A[i][1] + b * A[j][1] + c * A[k][1]) / q, (a * A[i][2] + b * A[j][2] + c * A[k][2]) / q
						local t = (max(0, min(th - 1, floor((1 - v) * th))) * tw + max(0, min(tw - 1, floor(u * tw)))) * 3
						rgb[o], rgb[o + 1], rgb[o + 2] = tex[t] * s, tex[t + 1] * s, tex[t + 2] * s
					else
						rgb[o], rgb[o + 1], rgb[o + 2] = A[i][3] * s, A[i][4] * s, A[i][5] * s
					end
				end
			end
		end
	end
end
-- pos (n, 3, 3), lumière (n, 3), uv (n, 3, 2), couleur unie ou texture ; coupe au plan proche
function TRACE(pos, lum, uv, n, r, g, b, tex, tw, th)
	pos, lum, uv = P(pos), P(lum), P(uv); tex = tex and P(tex) or nil; local pr = 0.4
	for t = 0, n - 1 do
		local m = 0
		for e = 0, 2 do
			local f = (e + 1) % 3; local ia, ib = (t * 3 + e), (t * 3 + f); local za, zb_ = -pos[ia * 3 + 2], -pos[ib * 3 + 2]
			local function ajoute(k)
				local x, y, z = pos[ia*3] + (pos[ib*3] - pos[ia*3]) * k, pos[ia*3+1] + (pos[ib*3+1] - pos[ia*3+1]) * k, za + (zb_ - za) * k; local q = 1 / z
				X[m], Y[m], Q[m] = W / 2 + x * q * F, H / 2 - y * q * F, q; A[m][0] = (lum[ia] + (lum[ib] - lum[ia]) * k) * q
				if tex ~= nil then A[m][1], A[m][2] = (uv[ia*2] + (uv[ib*2] - uv[ia*2]) * k) * q, (uv[ia*2+1] + (uv[ib*2+1] - uv[ia*2+1]) * k) * q end
				A[m][3], A[m][4], A[m][5] = r, g, b; m = m + 1
			end
			if za >= pr then ajoute(0) end
			if (za >= pr) ~= (zb_ >= pr) then ajoute((pr - za) / (zb_ - za)) end
		end
		for j = 1, m - 2 do tri(0, j, j + 1, tex, tw, th) end
	end
end
"""
PIECES = ("Corps_MancheA", "Corps_VisA", "Teinte_Lame", "Corps_Goujon", "Corps_MancheB", "Corps_VisB")
B2T = np.array([[-1.0, 0, 0, 0], [0, 0, 1, 0], [0, 1, 0, 0], [0, 0, 0, 1]])
LUM = np.array([-.35, .75, .55]); LUM /= np.linalg.norm(LUM)
def boite(L):
    """le bras du jeu (Bras.fbx : 0,96 x 0,93, coins coupés), étiré à L"""
    k = L / 4.8; s = []
    for z, w, h in ((-.2 * k, .96, .93), (4.8 * k, 1.0, .97)):
        c = .045; x, y = w / 2, h / 2; s += [(px, py, z) for px, py in ((x-c, y), (x, y-c), (x, -y+c), (x-c, -y), (-x+c, -y), (-x, -y+c), (-x, y-c), (-x+c, y))]
    s = np.array(s); T = [(0, i, i + 1) for i in range(1, 7)] + [(8, 8 + i + 1, 8 + i) for i in range(1, 7)] + [x for i in range(8) for x in ((i, 8 + i, 8 + (i + 1) % 8), (i, 8 + (i + 1) % 8, (i + 1) % 8))]
    T = s[np.array(T)]; n = np.cross(T[:, 1] - T[:, 0], T[:, 2] - T[:, 0]); n /= np.linalg.norm(n, axis=1, keepdims=True); c = T.mean(1) - np.array([0, 0, 2.3 * k]); n *= np.sign((n * c).sum(1, keepdims=True) + 1e-9); return T, np.repeat(n[:, None], 3, 1)
class Rendu:
    def __init__(self, w=640, h=360, fov=80.0, ss=2, longueurs=(4.8, 4.8), couleurs=None):
        from verif_moteur import Lua
        from video import lire
        self.L = Lua(); self.L(CODE, "rendu"); self.w, self.h, self.ss, self.f = w, h, ss, h * ss / 2 / np.tan(np.radians(fov / 2)); D = np.load(os.path.join(COUTEAU, "_cache", "mailles.npz"))
        self.m = {n: (D[n + "_pos"].astype(float), D[n + "_nor"].astype(float), np.ascontiguousarray(D[n + "_uv"], np.float32)) for n in PIECES}
        t = lire(os.path.join(COUTEAU, "Switchback_Couleur.png"))[..., :3].astype(np.float32); k = t.shape[0] // 512; self.tex = np.ascontiguousarray(t[:512 * k, :512 * k].reshape(512, k, 512, k, 3).mean((1, 3))) if k > 1 else t.copy()
        self.bras = [boite(x) for x in longueurs]; y = np.linspace(0, 1, h * ss)[:, None, None]; self.fond = (np.array([96, 158, 214]) * (1 - y) + np.array([196, 214, 232]) * y).astype(np.float32); self.unies = couleurs
    def trace(self, M, pos, nor, uv=None, rvb=(212, 168, 132), tex=False, dur=.45):
        a = lambda x: "0x%xULL" % x.ctypes.data
        p = np.ascontiguousarray(pos @ M[:3, :3].T + M[:3, 3], np.float32); n = nor @ M[:3, :3].T; l = np.ascontiguousarray(1 - dur + dur * (n @ LUM) * (1 if not tex else 1.2), np.float32)
        if tex: l = np.ascontiguousarray(np.clip(l * 1.25, .15, 1.8), np.float32)
        u = uv if uv is not None else np.zeros((1, 2), np.float32); self.L("TRACE(%s, %s, %s, %d, %r, %r, %r, %s, %d, %d)" % (a(p), a(l), a(u), len(p), *[float(x) for x in rvb], a(self.tex) if tex else "nil", self.tex.shape[1], self.tex.shape[0]))
    def image(self, im, place, gauche=True, hud=True, cadre=None, lignes=()):
        W, H = self.w * self.ss, self.h * self.ss; z = np.zeros((H, W), np.float32); c = np.ascontiguousarray(np.broadcast_to(self.fond, (H, W, 3)).copy()); self.L("IMAGE(0x%xULL, 0x%xULL, %d, %d, %r)" % (z.ctypes.data, c.ctypes.data, W, H, float(self.f)))
        for n in PIECES:
            p, q, uv = self.m[n]; rvb = self.unies and self.unies.get(n); self.trace(place(im, n), p, q, uv, rvb or (0, 0, 0), tex=not rvb)
        self.trace(im["brasD"], *self.bras[0]); 
        if gauche: self.trace(im["brasG"], *self.bras[1])
        for pts, rvb, ep in lignes: self.ligne(c, np.asarray(pts, float), rvb, ep)
        c = c.reshape(self.h, self.ss, self.w, self.ss, 3).mean((1, 3))
        if hud:
            x, y = self.w // 2, self.h // 2; k = max(1, self.h // 360); c[y - 6 * k:y + 6 * k + 1, x - k // 2:x + k // 2 + 1] = (230, 30, 30); c[y - k // 2:y + k // 2 + 1, x - 6 * k:x + 6 * k + 1] = (230, 30, 30); c[int(.9 * self.h), ::4] = (40, 60, 120)
        return np.clip(c, 0, 255).astype(np.uint8)
    def ligne(self, c, P, rvb, ep):
        """trait (points caméra) par-dessus l'image, pour montrer les arcs"""
        H, W = c.shape[:2]; Q = np.c_[W / 2 + P[:, 0] / -P[:, 2] * self.f, H / 2 - P[:, 1] / -P[:, 2] * self.f]
        for i, (a, b) in enumerate(zip(Q, Q[1:])):
            n = int(max(2, np.abs(b - a).max() * 1.5)); t = np.linspace(0, 1, n)[:, None]; q = (a + (b - a) * t); r = ep * self.ss / 2; al = (i + 1) / len(Q)
            for dx in np.arange(-r, r + .5):
                for dy in np.arange(-r, r + .5):
                    x, y = np.round(q[:, 0] + dx).astype(int), np.round(q[:, 1] + dy).astype(int); k = (x >= 0) & (x < W) & (y >= 0) & (y < H); c[y[k], x[k]] = c[y[k], x[k]] * (1 - al) + np.array(rvb) * al
