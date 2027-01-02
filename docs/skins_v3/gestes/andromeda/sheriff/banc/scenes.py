# -*- coding: utf-8 -*-
"""Joue les scènes dans le faux moteur et rend, image par image, tout ce qui se voit : pièces, cartes émissives, bras, lumières, particules rejouées.
Repère : caméra, AVANT l'échelle de la vue (0,25). D'après celui du Sheriff LAST TRAIN."""
import json, math, os, random, re, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); sys.dont_write_bytecode = True
import numpy as np
from lua import Lua, lire, MODULE
TOUR, GRIFFE = "attenteSheriffAndromedaTour", "attenteSheriffAndromedaGriffe"
FX, PI = "docs/skins_v2/finishers/", "blender/pirate/textures/PI_"
# les images, par identifiant (SANS_ETOILE=1 : remet l'étoile à 0, pour voir son remplaçant)
FICHIERS = {"rbxassetid://" + k: v for k, v in {"101736572569301": FX + "event_horizon/AN_Etoile.png", "131552552266718": PI + "Eclair.png", "77684785687958": PI + "Flamme.png", "116346130098554": PI + "Lueur.png", "115614252751258": PI + "Poussiere.png"}.items()}
REPOS, TOUT, PRES = (820, 420, 1480, 1080), (560, 180, 1640, 1080), (900, 440, 1400, 860)
I_T = [.06, .12, .20, .28, .34, .38, .42, .46, .50, .54, .58, .62, .72, .84, .90, .94, .98, 1.14, 1.30, 1.42, 1.52, 1.68, 1.80, 1.98, 2.03, 2.12, 2.24, 2.32, 2.38, 2.44, 2.50, 2.56, 2.62, 2.70, 2.76, 2.90]
# nom : (options, actions, durée, cadre (px du 1080p), instants montrés)
SCENES = {
    "sortie": ({}, [(0, "sortie")], .75, (560, 180, 1660, 1080), [0, .05, .08, .12, .15, .18, .22, .25, .28, .32, .36, .38, .40, .44, .48, .54]),
    "tir_hanche": ({"serie": 2}, [(0, "tir")], .7, TOUT, [0, .017, .033, .05, .067, .10, .133, .20, .31, .38, .45, .60]),
    "tir_visee": ({"serie": 5, "ads": True}, [(0, "tir")], .6, (560, 240, 1360, 1080), [-.05, 0, .017, .033, .05, .083, .117, .167, .233, .30, .40, .55]),
    "recharge": ({"balles": 0, "serie": 2}, [(0, "recharge")], 2.1, (560, 180, 1660, 1080), [.10, .22, .37, .47, .56, .64, .74, .81, .91, 1.01, 1.11, 1.31, 1.37, 1.44, 1.52, 1.62, 1.81, 1.95]),
    "inspection": ({"serie": 1}, [(0, "inspect")], 3.1, (400, 120, 1660, 1080), I_T),
    "attente_tour": ({"serie": 1}, [(0, "attente", TOUR)], 1.4, (560, 180, 1660, 1080), [0, .14, .22, .28, .33, .37, .41, .45, .50, .54, .58, .62, .70, .76, .86, 1.0]),
    "attente_griffe": ({"serie": 1}, [(0, "attente", GRIFFE)], 1.3, (560, 180, 1660, 1080), [0, .12, .24, .30, .33, .36, .40, .52, .70, .80, .84, .88, .94, 1.0, 1.08, 1.2]),
    "mort": ({"serie": 5}, [(0.1, "mort")], 1.6, PRES, [0, .2, .4, .6, .8, 1.0, 1.2, 1.4]),
}
for k in range(5):
    SCENES["kill_%d" % (k + 1)] = ({"serie": k}, [(0, "tir"), (0, "kill")], 3.0, (800, 340, 1600, 1080), [0, .033, .083, .15, .22, .30, .38, .47, .60, .80, 1.1, 1.6])
for k in range(6):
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
function COLLECTER(opt, evts, duree)
	local out, vus = {}, 0
	JOUER(opt, evts, duree, function(J, t, i)
		local o, a, w = {}, {}, J.info.premium
		for _, p in ipairs(J.vue.parts) do
			if p.repos then
				if p.nom ~= "Handle" then
					o[#o + 1] = '"' .. p.nom .. '":' .. cf(J.W * J.arme[p.nom] * p.repos:Inverse())
					a[#a + 1] = '"' .. p.nom .. '":[' .. n(p.sa.EmissiveStrength, p.sa.Color.R, p.sa.Color.G, p.sa.Color.B, p.p.Transparency) .. "]"
				end
			elseif p.p.Transparency < 0.99 then
				local s = p.p.Size
				o[#o + 1] = FMT('"+%s":{"cf":%s,"t":[%s],"c":[%s],"tr":%g,"forme":"%s"}', p.nom, cf(p.dernier), n(s.x * 4, s.y * 4, s.z * 4), n(p.p.Color.R, p.p.Color.G, p.p.Color.B), p.p.Transparency, tostring(p.p.Shape))
			end
		end
		local e, h = {}, {}
		for k = vus + 1, #EMISSIONS do e[#e + 1] = em(EMISSIONS[k], J.T0) end
		vus = #EMISSIONS
		for _, x in ipairs(w.etoiles) do h[#h + 1] = '"' .. x.v._n .. '":' .. cf(x.p.CFrame) end
		out[#out + 1] = FMT('{"t":%.6g,"fov":%.6g,"pieces":{%s},"sa":{%s},"bras":%s,"em":[%s],"hotes":{%s},"griffe":%.9g,"tour":%.9g,"ecart":%.9g,"crans":%.9g,"ciel":%g,"feu":%g,"ads":%g,"serie":%d}', t, camera.FieldOfView, table.concat(o, ","),
			table.concat(a, ","), cf(J.brasCF), table.concat(e, ","), table.concat(h, ","), w.griffe, w.tourA * (w.tourT and w.tourT.sens or 1), w.tourE, w.crans, w.ciel, w.feu, J.S.adsAlpha, J.S.serie)
	end)
	return "[" .. table.concat(out, ",") .. "]"
end'''
LUA = None
def machine(source=None):
    global LUA
    if LUA is None or source:
        source = source or lire(MODULE)
        if os.environ.get("SANS_ETOILE"): source = re.sub(r'(etoile = "rbxassetid://)\d+"', r'\g<1>0"', source, count=1)
        LUA = Lua(source=source); LUA(COLLECTE, "collecte")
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
                a, b = (math.radians(A.uniform(-e["ouv"], e["ouv"])) for _ in "ab"); u = np.array([0, 0, 1.]) if abs(d0[1]) > .5 else np.array([0, 1., 0]); v = np.cross(d0, u)
                d = d0 * math.cos(a) * math.cos(b) + u * math.sin(a) + v * math.sin(b) * math.cos(a)
                P.append(dict(id=e["id"], e=e, t=e["t"], d=M[:, :3] @ d * A.uniform(*e["vit"]), vie=A.uniform(*e["vie"]), rot=A.uniform(*e["rot"]), w=A.uniform(*e["w"]), M=M))
        P = [p for p in P if t - p["t"] < p["vie"]]; L = []
        for p in P:
            e, a = p["e"], t - p["t"]; u = a / p["vie"]; k = e["drag"] * math.log(2); s = (1 - math.exp(-k * a)) / k if k > 0 else a; s2 = (a - s) / k if k > 0 else a * a / 2
            M = np.array(im["hotes"][str(p["id"])]).reshape(3, 4) if e["bloque"] and str(p["id"]) in im["hotes"] else p["M"]; pos = M[:, 3] + p["d"] * s + np.array(e["acc"]) * s2
            if pos[1] < -50: continue                     # (hôte rangé au loin : rien à voir)
            T, V, C = np.array(e["taille"]), np.array(e["tr"]), np.array(e["coul"])
            L.append(dict(pos=(pos * 4).tolist(), taille=float(4 * np.interp(u, T[:, 0], T[:, 1])), alpha=float(1 - np.interp(u, V[:, 0], V[:, 1])), coul=[float(np.interp(u, C[:, 0], C[:, i])) for i in (1, 2, 3)],
                          rot=math.radians(p["rot"] + p["w"] * a), tex=e["tex"], le=e["le"], nom=e["nom"]))
        im["part"] = L
    return images
def jouer(nom=None, scene=None, **plus):
    o, ev, duree, *_ = scene or SCENES[nom]; o = dict(o, **plus)
    s = machine()("return COLLECTER({ %s }, { %s }, %g)" % (", ".join("%s = %s" % (k, lua_val(v)) for k, v in o.items()), ", ".join("{ %s }" % ", ".join(lua_val(x) for x in e) for e in ev), duree))
    return particules(json.loads(s))
