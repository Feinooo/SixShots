# -*- coding: utf-8 -*-
"""Joue les scènes dans le faux moteur et rend, image par image, tout ce qui se voit : pièces, bras, lumières, particules rejouées.
Repère : caméra, AVANT l'échelle de la vue (0,25)."""
import json, math, os, random, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np
from lua import Lua
BULLE, SURSAUT = "attenteSheriffBigCatchBulle", "attenteSheriffBigCatchSursaut"
# nom : (options, actions, durée, cadre (px du 1080p), instants montrés)
REPOS, TOUT, PRES = (820, 420, 1480, 1080), (560, 180, 1640, 1080), (900, 440, 1400, 860)
SCENES = {
    "sortie": ({}, [(0, "sortie")], 1.0, (800, 420, 1600, 1080), [.08, .14, .19, .25, .30, .35, .385, .40, .425, .46, .49, .54, .588, .65, .75, .90]),
    "tir_hanche": ({"serie": 1}, [(0, "tir")], .6, (760, 340, 1500, 1080), [-.02, 0, .017, .033, .05, .067, .083, .10, .133, .167, .20, .25, .30, .40, .50]),
    "tir_visee": ({"serie": 1, "ads": True}, [(0, "tir")], .6, (660, 340, 1260, 1080), [-.02, 0, .017, .033, .05, .067, .083, .10, .133, .20, .30, .45]),
    "recharge": ({"balles": 0, "serie": 1}, [(0, "recharge")], 2.1, (560, 260, 1560, 1080), [.06, .12, .22, .36, .42, .50, .58, .68, .76, .80, .86, .90, 1.0, 1.1, 1.2, 1.30, 1.34, 1.36, 1.44, 1.52, 1.60, 1.70, 1.80, 1.95]),
    "inspection": ({"serie": 1}, [(0, "inspect")], 4.6, (480, 300, 1480, 1080), [.15, .30, .42, .52, .62, .73, .83, .93, 1.03, 1.13, 1.24, 1.34, 1.44, 1.56, 1.68, 1.80, 1.90, 1.95, 2.0, 2.05, 2.12, 2.20, 2.25, 2.33,
                                                                                                2.45, 2.55, 2.62, 2.70, 2.78, 2.86, 2.94, 3.02, 3.10, 3.14, 3.22, 3.30, 3.40, 3.55, 3.75, 3.92, 4.05, 4.15]),
    "attente_bulle": ({"serie": 1}, [(0, "attente", BULLE)], 2.1, (760, 240, 1560, 1080), [0, .20, .30, .36, .45, .55, .65, .75, .85, .93, .95, .98, 1.02, 1.10, 1.22, 1.30, 1.38, 1.60]),
    "attente_sursaut": ({"serie": 1}, [(0, "attente", SURSAUT)], 1.7, (800, 420, 1600, 1080), [0, .30, .55, .583, .60, .65, .70, .75, .80, .88, .96, 1.05, 1.12, 1.25, 1.45]),
}
for k in range(5):
    SCENES["kill_%d" % (k + 1)] = ({"serie": k}, [(0, "tir"), (0, "kill")], 1.6, (780, 360, 1500, 1080), [0, .033, .083, .117, .15, .20, .22, .26, .32, .35, .42, .45, .50, .58, .70, 1.0])
SCENES["kill_visee"] = ({"serie": 4, "ads": True}, [(0, "tir"), (0, "kill")], 1.6, (660, 340, 1260, 1080), [0, .033, .083, .14, .20, .26, .32, .42, .50, .70, 1.0])
for k in (0, 3):
    SCENES["repos_%d" % k] = ({"serie": k}, [], 3.2, REPOS, [1.0])

def lua_val(v): return "true" if v is True else "false" if v is False else '"%s"' % v if isinstance(v, str) else repr(v)
COLLECTE = r'''
FMT = string.format
local function n(...) local o = {} for i, x in ipairs({ ... }) do o[i] = FMT("%.9g", x) end return table.concat(o, ",") end
local function cf(c) local m, p = c.m, c.p return "[" .. n(m[1], m[2], m[3], p.x, m[4], m[5], m[6], p.y, m[7], m[8], m[9], p.z) .. "]" end
local function seqn(s) local o = {} if s.Keypoints then for i, k in ipairs(s.Keypoints) do o[i] = "[" .. n(k.Time, k.Value) .. "]" end end return "[" .. table.concat(o, ",") .. "]" end
local function seqc(s) local o = {} for i, k in ipairs(s.Keypoints) do o[i] = "[" .. n(k.Time, k.Value.R, k.Value.G, k.Value.B) .. "]" end return "[" .. table.concat(o, ",") .. "]" end
local function em(x, T0)
	local e = x.e
	if x.n < 0 then return FMT('{"id":%d,"n":-1,"t":%.6g}', e._n, x.t - T0) end
	return FMT('{"id":%d,"n":%d,"t":%.6g,"cf":%s,"bloque":%s,"tex":"%s","vie":[%s],"vit":[%s],"ouv":%g,"drag":%g,"acc":[%s],"dir":"%s","rot":[%s],"w":[%s],"taille":%s,"tr":%s,"coul":%s,"le":%g,"ori":"%s","nom":"%s"}',
		e._n, x.n, x.t - T0, cf(x.cf), tostring(x.bloque), e.Texture, n(e.Lifetime.Min, e.Lifetime.Max), n(e.Speed.Min, e.Speed.Max), e.SpreadAngle.X, e.Drag, n(e.Acceleration.x, e.Acceleration.y, e.Acceleration.z),
		e.EmissionDirection, n(e.Rotation.Min, e.Rotation.Max), n(e.RotSpeed.Min, e.RotSpeed.Max), seqn(e.Size), seqn(e.Transparency), seqc(e.Color), e.LightEmission, e.Orientation, e.Parent.Name)
end
-- l'angle affiché d'une pièce sur l'arme, lu sur la pièce elle-même (degrés), sans le mouvement de toute l'arme
function ANGLE(J, nom)
	local q = J.arme.Corps_Poisson * J.info.pieces.Corps_Poisson.o:Inverse()
	local m = (q:Inverse() * (J.arme[nom] * J.info.pieces[nom].o:Inverse())).m
	return math.deg(math.acos(math.clamp((m[1] + m[5] + m[9] - 1) / 2, -1, 1)))
end
function COLLECTER(opt, evts, duree)
	local out, vus = {}, 0
	local J
	J = JOUER(opt, evts, duree, function(J, t, i)
		local o, w = {}, J.info.premium
		for _, p in ipairs(J.vue.parts) do
			if p.repos then
				if p.nom ~= "Handle" then o[#o + 1] = '"' .. p.nom .. '":' .. cf(J.W * J.arme[p.nom] * p.repos:Inverse()) end
			elseif p.p.Transparency < 0.99 then
				local s = p.p.Size
				o[#o + 1] = '"+' .. p.nom .. '":[' .. cf(p.dernier) .. "," .. n(s.x * 4, s.y * 4, s.z * 4, p.p.Color.R, p.p.Color.G, p.p.Color.B, p.p.Transparency) .. "]"
			end
		end
		local e = {}
		for k = vus + 1, #EMISSIONS do e[#e + 1] = em(EMISSIONS[k], J.T0) end
		vus = #EMISSIONS
		local h = {} -- (les particules attachées suivent leur repère)
		for _, x in ipairs(EMISSIONS) do if x.bloque and not h[x.e._n] then h[x.e._n] = true h[#h + 1] = '"' .. x.e._n .. '":' .. cf(x.e.Parent.Parent._c:sub(-4) == "Part" and x.e.Parent.Parent.CFrame * x.e.Parent.CFrame or x.e.Parent.CFrame) end end
		local c = {}
		for k = 1, 6 do c[k] = FMT("%.3g", J.info.pieces["Barillet_Cartouche_" .. k].p.Transparency) end
		out[#out + 1] = FMT('{"t":%.6g,"fov":%.6g,"pieces":{%s},"bras":%s,"em":[%s],"hotes":{%s},"cart":[%s],"mach":%.5g,"nag":[%.5g,%.5g],"serie":%d}', t, camera.FieldOfView, table.concat(o, ","),
			cf(J.brasCF), table.concat(e, ","), table.concat(h, ","), table.concat(c, ","), ANGLE(J, "Machoire"), ANGLE(J, "Nageoire_G"), ANGLE(J, "Nageoire_D"), J.S.serie)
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
            M = np.array(im["hotes"][str(p["id"])]).reshape(3, 4) if e["bloque"] and str(p["id"]) in im["hotes"] else p["M"]
            pos = M[:, 3] + (p["d"] if not e["bloque"] else p["d"]) * s + np.array(e["acc"]) * s2
            T, V, C = np.array(e["taille"]), np.array(e["tr"]), np.array(e["coul"])
            L.append(dict(pos=(pos * 4).tolist(), taille=float(4 * np.interp(u, T[:, 0], T[:, 1])), alpha=float(1 - np.interp(u, V[:, 0], V[:, 1])), coul=[float(np.interp(u, C[:, 0], C[:, i])) for i in (1, 2, 3)],
                          rot=math.radians(p["rot"] + p["w"] * a), tex=e["tex"], le=e["le"], perp=(p["d"] / (np.linalg.norm(p["d"]) + 1e-9)).tolist() if "Perpendicular" in e["ori"] else None, nom=e["nom"]))
        im["part"] = L
    return images
def jouer(nom=None, scene=None, **plus):
    o, ev, duree, *_ = scene or SCENES[nom]
    o = dict(o, **plus)
    s = machine()("return COLLECTER({ %s }, { %s }, %g)" % (", ".join("%s = %s" % (k, lua_val(v)) for k, v in o.items()), ", ".join("{ %s }" % ", ".join(lua_val(x) for x in e) for e in ev), duree))
    return particules(json.loads(s))
if __name__ == "__main__":
    import sys
    dos, noms = sys.argv[1], sys.argv[2:] or list(SCENES)
    for n in noms:
        im = jouer(n); q = [min(im, key=lambda i: abs(i["t"] - t)) for t in SCENES[n][4]]
        json.dump(dict(cadre=SCENES[n][3], images=q), open("%s/%s.json" % (dos, n), "w"))
        print(n, len(im), "images,", max(len(i["part"]) for i in im), "particules au plus")
