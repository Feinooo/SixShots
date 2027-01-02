# -*- coding: utf-8 -*-
"""Joue les scènes dans le faux moteur et rend, image par image, tout ce qui se voit : pièces, bras, faisceaux, particules rejouées.
Repère : caméra, AVANT l'échelle de la vue (0,25)."""
import json, math, os, random, sys
sys.dont_write_bytecode = True
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np
from lua import Lua
ATA, ATB = "attenteSheriffBlackthornA", "attenteSheriffBlackthornB"
# nom : (options, actions, durée, cadre (px du 1080p), instants montrés)
LARGE, PRES = (700, 300, 1660, 1080), (880, 400, 1480, 860)
SCENES = {
    "sortie": ({}, [(0, "sortie")], .75, LARGE, [.05, .10, .13, .15, .17, .20, .23, .27, .31, .35, .40, .43, .45, .47, .50, .53, .57, .65]),
    "tir_hanche": ({"serie": 2}, [(0, "tir")], .6, PRES, [-.02, 0, .017, .033, .05, .067, .083, .10, .15, .30]),
    "tir_visee": ({"serie": 4, "ads": True}, [(0, "tir")], .6, (660, 400, 1260, 860), [-.05, 0, .017, .033, .05, .067, .083, .10, .15, .40]),
    "recharge": ({"balles": 0, "serie": 2}, [(0, "recharge")], 2.1, (560, 180, 1660, 1080), [.08, .13, .17, .22, .30, .37, .47, .60, .80, .90, 1.10, 1.30, 1.37, 1.42, 1.45, 1.48, 1.50, 1.55, 1.60, 1.64, 1.67, 1.70, 1.75, 1.81]),
    "inspection": ({"serie": 1}, [(0, "inspect")], 2.9, (480, 160, 1560, 1080), [.10, .20, .28, .33, .36, .39, .42, .45, .55, .65, .75, .85, .92, 1.0, 1.1, 1.2, 1.3, 1.4, 1.5, 1.6, 1.7, 1.8, 1.9, 2.0, 2.07, 2.12, 2.17, 2.22, 2.26, 2.32, 2.4, 2.5, 2.6, 2.75]),
    "attente_a": ({"serie": 1}, [(0, "attente", ATA)], 1.3, (700, 300, 1660, 1080), [.10, .20, .28, .34, .38, .42, .46, .50, .54, .58, .62, .66, .70, .74, .78, .82, .9, 1.1]),
    "attente_b": ({"serie": 1}, [(0, "attente", ATB)], 1.3, (700, 300, 1660, 1080), [.10, .20, .25, .30, .35, .40, .45, .50, .56, .64, .72, .80, .84, .88, .92, .96, 1.0, 1.1]),
    "coupe": ({}, [(0, "inspect"), (.55, "tir")], .9, (560, 240, 1560, 1080), [.50, .53, .55, .567, .583, .60, .617, .633, .65, .70]),
}
for k in range(5):
    SCENES["kill_%d" % (k + 1)] = ({"serie": k}, [(0, "tir"), (0, "kill")], 1.3, (800, 340, 1500, 980), [0, .033, .067, .10, .133, .167, .20, .25, .30, .35, .42, .50])
for k in (0, 5): SCENES["repos_%d" % k] = ({"serie": k}, [], 3.2, LARGE, [1.0])

def lua_val(v): return "true" if v is True else "false" if v is False else '"%s"' % v if isinstance(v, str) else repr(v)
COLLECTE = r'''
FMT = string.format
local function n(...) local o = {} for i, x in ipairs({ ... }) do o[i] = FMT("%.9g", x) end return table.concat(o, ",") end
local function cf(c) local m, p = c.m, c.p return "[" .. n(m[1], m[2], m[3], p.x, m[4], m[5], m[6], p.y, m[7], m[8], m[9], p.z) .. "]" end
local function seqn(s) local o = {} if s.Keypoints then for i, k in ipairs(s.Keypoints) do o[i] = "[" .. n(k.Time, k.Value) .. "]" end end return "[" .. table.concat(o, ",") .. "]" end
local function seqc(s) local o = {} for i, k in ipairs(s.Keypoints) do o[i] = "[" .. n(k.Time, k.Value.R, k.Value.G, k.Value.B) .. "]" end return "[" .. table.concat(o, ",") .. "]" end
local function v(x) return "[" .. n(x.x, x.y, x.z) .. "]" end
local function em(x, T0)
	local e = x.e
	if x.n < 0 then return FMT('{"id":%d,"n":-1,"t":%.6g}', e._n, x.t - T0) end
	local p = e.Parent
	return FMT('{"id":%d,"n":%d,"t":%.6g,"cf":%s,"bloque":%s,"tex":"%s","vie":[%s],"vit":[%s],"ouv":%g,"drag":%g,"acc":[%s],"dir":"%s","rot":[%s],"w":[%s],"taille":%s,"tr":%s,"coul":%s,"le":%g,"ori":"%s","nom":"%s"}',
		e._n, x.n, x.t - T0, cf(x.cf), tostring(x.bloque), e.Texture, n(e.Lifetime.Min, e.Lifetime.Max), n(e.Speed.Min, e.Speed.Max), e.SpreadAngle.X, e.Drag, n(e.Acceleration.x, e.Acceleration.y, e.Acceleration.z),
		e.EmissionDirection, n(e.Rotation.Min, e.Rotation.Max), n(e.RotSpeed.Min, e.RotSpeed.Max), seqn(e.Size), seqn(e.Transparency), seqc(e.Color), e.LightEmission, e.Orientation, p.Name)
end
function COLLECTER(opt, evts, duree)
	local out, vus = {}, 0
	local J
	J = JOUER(opt, evts, duree, function(J, t, i)
		local o, w = {}, J.info.premium
		for _, p in ipairs(J.vue.parts) do
			if p.repos and p.nom ~= "Handle" then o[#o + 1] = '"' .. p.nom .. '":' .. cf(J.W * J.arme[p.nom] * p.repos:Inverse()) end
		end
		local e = {}
		for k = vus + 1, #EMISSIONS do e[#e + 1] = em(EMISSIONS[k], J.T0) end
		vus = #EMISSIONS
		local c = {}
		for k = 1, 6 do c[k] = FMT("%.3g", J.info.pieces["Barillet_Cartouche_" .. k].p.Transparency) end
		-- les faisceaux allumés, en vrai : points d'attache dans le monde, / 0,25
		local b = {}
		for k, x in ipairs(w.faisceaux) do
			local f = x.f
			if f.Enabled then
				local A, Z = f.Attachment0.Parent.CFrame * f.Attachment0.CFrame, f.Attachment1.Parent.CFrame * f.Attachment1.CFrame
				b[#b + 1] = FMT('{"i":%d,"p0":%s,"x0":%s,"c0":%.9g,"p1":%s,"x1":%s,"c1":%.9g,"w0":%g,"w1":%g,"tr":%s,"coul":%s,"le":%g}', k, v(A.p * 4), v(A:VectorToWorldSpace(Vector3.xAxis)), f.CurveSize0 * 4, v(Z.p * 4),
					v(Z:VectorToWorldSpace(Vector3.xAxis)), f.CurveSize1 * 4, f.Width0 * 4, f.Width1 * 4, seqn(f.Transparency), seqc(f.Color), f.LightEmission)
			end
		end
		-- les petites pièces qui brillent (meule), et la force de la carte qui rougit
		local z = {}
		for _, p in ipairs(J.vue.modele:GetChildren()) do
			if p.Name:sub(1, 3) == "ST_" and p.Transparency < 1 then
				local q, c = p.CFrame, p.Color
				z[#z + 1] = FMT('{"p":%s,"z":%s,"l":%.6g,"e":%.6g,"tr":%.4g,"c":[%.4g,%.4g,%.4g],"point":%s}', v(q.p * 4), v(q:VectorToWorldSpace(Vector3.zAxis)), p.Size.z * 4, p.Size.x * 4, p.Transparency, c.R, c.G, c.B, tostring(p.Name == "ST_Point"))
			end
		end
		out[#out + 1] = FMT('{"t":%.6g,"fov":%.6g,"pieces":{%s},"bras":%s,"em":[%s],"cart":[%s],"faisceaux":[%s],"a":%.9g,"neon":[%s],"forge":%g,"ads":%g,"sombre":%g,"serie":%d}', t, camera.FieldOfView, table.concat(o, ","),
			cf(J.brasCF), table.concat(e, ","), table.concat(c, ","), table.concat(b, ","), w.lame.a, table.concat(z, ","), w.lue, J.S.adsAlpha, J.info.pieces.Corps_Canon.p:FindFirstChildOfClass("SurfaceAppearance").Color.R, J.S.serie)
	end)
	return "[" .. table.concat(out, ",") .. "]"
end'''
LUA = None
def machine(source=None):
    global LUA
    if LUA is None or source: LUA = Lua(source=source); LUA(COLLECTE, "collecte")
    return LUA
DIRS = {"Top": (0, 1, 0), "Front": (0, 0, -1), "Back": (0, 0, 1), "Right": (1, 0, 0)}
def particules(images, graine=5):
    """ajoute à chaque image la liste de ses particules (repère caméra avant l'échelle)"""
    A, P = random.Random(graine), []
    for im in images:
        t = im["t"]
        for e in im["em"]:
            if e["n"] < 0: P = [p for p in P if p["id"] != e["id"]]; continue
            M = np.array(e["cf"]).reshape(3, 4); d0 = np.array(DIRS[e["dir"].split(".")[-1]], float)
            for _ in range(e["n"]):
                a, b = (math.radians(A.uniform(-e["ouv"], e["ouv"])) for _ in "ab")
                u = np.array([0, 0, 1.]) if abs(d0[1]) > .5 else np.array([0, 1., 0]); v = np.cross(d0, u)
                d = d0 * math.cos(a) * math.cos(b) + u * math.sin(a) + v * math.sin(b) * math.cos(a)
                P.append(dict(id=e["id"], e=e, t=e["t"], d=M[:, :3] @ d * A.uniform(*e["vit"]), vie=A.uniform(*e["vie"]), rot=A.uniform(*e["rot"]), w=A.uniform(*e["w"]), M=M))
        P = [p for p in P if t - p["t"] < p["vie"]]
        L = []
        for p in P:
            e, a = p["e"], t - p["t"]; u = a / p["vie"]; k = e["drag"] * math.log(2)
            s = (1 - math.exp(-k * a)) / k if k > 0 else a
            s2 = (a - s) / k if k > 0 else a * a / 2
            pos = p["M"][:, 3] + p["d"] * s + np.array(e["acc"]) * s2
            T, V, C = np.array(e["taille"]), np.array(e["tr"]), np.array(e["coul"])
            L.append(dict(pos=(pos * 4).tolist(), taille=float(4 * np.interp(u, T[:, 0], T[:, 1])), alpha=float(1 - np.interp(u, V[:, 0], V[:, 1])), coul=[float(np.interp(u, C[:, 0], C[:, i])) for i in (1, 2, 3)],
                          rot=math.radians(p["rot"] + p["w"] * a), tex=e["tex"], le=e["le"], nom=e["nom"]))
        im["part"] = L
    return images
def jouer(nom=None, scene=None, **plus):
    o, ev, duree, *_ = scene or SCENES[nom]
    o = dict(o, **plus)
    s = machine()("return COLLECTER({ %s }, { %s }, %g)" % (", ".join("%s = %s" % (k, lua_val(v)) for k, v in o.items()), ", ".join("{ %s }" % ", ".join(lua_val(x) for x in e) for e in ev), duree))
    return particules(json.loads(s))
if __name__ == "__main__":
    for n in sys.argv[1:] or list(SCENES): im = jouer(n); print("%-12s %3d images, %2d particules, %2d faisceaux, %2d étincelles au plus, baïonnette au plus %.1f, à la fin %.3f, forge %.2f" % (n, len(im), max(len(i["part"]) for i in im), max(len(i["faisceaux"]) for i in im), max(len(i["neon"]) for i in im), max(i["a"] for i in im), im[-1]["a"], max(i["forge"] for i in im)))
