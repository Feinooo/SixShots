-- LA VUE FPS DU JEU, hors de Studio : mêmes calculs qu'ArenaJeu.client.lua (les fonctions poseCles, majRessort, cadreBras, impulsion sont LUES dans ce
-- fichier par banc.py). La caméra est à l'origine ; une pièce est placée à CFrame.new(place * 0,25) * rotation, comme en jeu.
local RS = game:GetService("ReplicatedStorage")
local A = require(RS:FindFirstChild("AnimsSheriffWingbeat"))
local O = require(RS:FindFirstChild("OutilsPremium"))
ANIMS = A
local V3 = Vector3.new
local function vec(t) return V3(t[1], t[2], t[3]) end
local ECH = 0.25
local HANCHE = CFrame.new(1.05, -1.25, -2.6) * CFrame.Angles(0.12, 0.24, 0.16)
local DOIGT = V3(0, 0.24, -0.33)
local cam = workspace.CurrentCamera
EFFETS = Instance.new("Folder") EFFETS.Name = "effetsLocaux" EFFETS.Parent = workspace
local doux = O.doux

---------------------------------------------------------------- particules (comme le moteur, à peu près)
PART = {}
local alea = 7
local function rnd() alea = (alea * 16807) % 2147483647 return alea / 2147483647 end
function GRAINE(n) alea = n end
math.random = function(a, b) if a then return math.floor(a + (b + .999 - a) * rnd()) end return rnd() end
local function lerp(a, b, t) return a + (b - a) * t end
local DIRS = { Front = V3(0, 0, -1), Back = V3(0, 0, 1), Top = Vector3.yAxis, Bottom = V3(0, -1, 0), Right = Vector3.xAxis, Left = V3(-1, 0, 0) }
local function cadreDe(h) return h._c == "Attachment" and h.Parent.CFrame * h.CFrame or h.CFrame end
function EMETTRE(e, n)
	local h = e.Parent
	local c = cadreDe(h)
	for _ = 1, n do
		local d = DIRS[e.EmissionDirection:match("(%w+)$")]
		local ax, ay = lerp(-1, 1, rnd()) * math.rad(e.SpreadAngle.X), lerp(-1, 1, rnd()) * math.rad(e.SpreadAngle.Y)
		local o = math.abs(d.Y) > .5 and { Vector3.xAxis, Vector3.zAxis } or { Vector3.yAxis, Vector3.xAxis }
		d = (CFrame.fromAxisAngle(o[1], ax) * CFrame.fromAxisAngle(o[2], ay)):VectorToWorldSpace(d)
		PART[#PART + 1] = { e = e, p = c.Position, v = c:VectorToWorldSpace(d) * lerp(e.Speed.Min, e.Speed.Max, rnd()), t = 0, vie = lerp(e.Lifetime.Min, e.Lifetime.Max, rnd()),
			rot = lerp(e.Rotation.Min, e.Rotation.Max, rnd()), vr = lerp(e.RotSpeed.Min, e.RotSpeed.Max, rnd()), im = math.floor(rnd() * 16), ips = lerp(e.FlipbookFramerate.Min, e.FlipbookFramerate.Max, rnd()), t0 = HORLOGE }
	end
end
function EFFACER(e) for i = #PART, 1, -1 do if PART[i].e == e then table.remove(PART, i) end end end
local function suite(s, u)
	local l = s.Keypoints
	for i = 2, #l do
		if u <= l[i].Time then return lerp(l[i - 1].Value, l[i].Value, (u - l[i - 1].Time) / math.max(l[i].Time - l[i - 1].Time, 1e-6)) end
	end
	return l[#l].Value
end
local function vieillir(dt)
	for i = #PART, 1, -1 do
		local q = PART[i]
		q.t = q.t + dt
		if q.t >= q.vie or rawget(q.e, "_mort") then table.remove(PART, i) else
			q.v = q.v * 2 ^ (-q.e.Drag * dt) + q.e.Acceleration * dt
			q.p = q.p + q.v * dt
			q.rot = q.rot + q.vr * dt
		end
	end
end

---------------------------------------------------------------- une vue
local GESTES = A.GESTES
function VUE(opt)
	opt = opt or {}
	local P = PIECES
	local S = { ads = 0, adsBut = 0, balles = 6, serie = opt.serie or 0, dernierTir = nil, opt = opt }
	local vue = { parts = {}, attributs = {}, modele = Instance.new("Model"), type = "Sheriff", ressortD = { p = Vector3.zero, v = Vector3.zero, a = Vector3.zero, w = Vector3.zero } }
	vue.modele.Name = "Vue" vue.modele.Parent = cam
	local info = { pieces = {} }
	local function piece(nom, o, taille)
		local p = Instance.new("MeshPart")
		p.Name, p.Size, p.Anchored, p.Parent = nom, taille, true, vue.modele
		if not opt.sansCarte and not nom:find("Point") and nom ~= "Handle" then local s = Instance.new("SurfaceAppearance") s.Parent = p end
		local x = { p = p, o = o, nom = nom, role = "arme" }
		table.insert(vue.parts, x)
		info.pieces[nom] = x
	end
	piece("Handle", CFrame.new(), Vector3.one * 0.25 * ECH)
	for nom, c in pairs(P.pieces) do piece(nom, CFrame.new(vec(c)), Vector3.one * 0.1) end
	if not opt.sansReperes then
		vue.attributs.AxeVoilure_G, vue.attributs.AxeVoilure_D = vec(P.reperes.AxeVoilure_G), vec(P.reperes.AxeVoilure_D)
	end
	vue.axeChien, vue.axeDetente, vue.axeGrue = vec(P.reperes.AxeChien), vec(P.reperes.AxeDetente), vec(P.reperes.AxeGrue)
	vue.chien = 0.42
	S.centre, S.visee, S.bout = vec(P.reperes.Centre), vec(P.reperes.Visee).Y, vec(P.reperes.Bout)
	S.vue, S.info = vue, info
	local grip = HANCHE * V3(0, -0.12, 0.14)
	local e = V3(0.9, -1.05, 1.5).Unit
	S.bras = { bras = { grip = HANCHE:Inverse() * grip, coude = grip + e * 3.5, versCoude = e * 3.5, refRot = HANCHE.Rotation, longueur = 4.9 }, loc = CFrame.new(),
		o = HANCHE:Inverse() * CFrame.lookAt(grip, grip - e, Vector3.yAxis) }
	camera = { FieldOfView = 80, ViewportSize = Vector2.new(1280, 720) }

	local function couperGeste(t) if S.geste and S.geste.def.annulable then S.geste.annuleA = S.geste.annuleA or t end end
	function S.sortir() S.debut = HORLOGE S.geste = { nom = A.SORTIE, def = GESTES[A.SORTIE], debut = HORLOGE } end
	function S.viser(b) S.adsBut = b and 1 or 0 S.inspectDebut = nil couperGeste(HORLOGE) end
	function S.tirer()
		if S.balles <= 0 then A.son("vide", 0.8) vue.chien = 0 return end
		couperGeste(HORLOGE)
		S.inspectDebut = nil
		S.dernierTir = HORLOGE
		S.balles = S.balles - 1
		vue.chien = 0
		S.impulsion = true
		local h = info.pieces.Handle.p
		A.tir(h.CFrame * (S.bout * ECH), V3(0, 0, -1), ECH, EFFETS)
	end
	function S.tuer(rang) S.serie = rang A.kill(info, rang) A.sonKill(rang, 0.8) end
	function S.recharger() S.inspectDebut = nil couperGeste(HORLOGE) S.recharge = HORLOGE end
	function S.inspecter()
		couperGeste(HORLOGE)
		if S.inspectDebut and S.pose then S.fondu = { debut = HORLOGE, special = S.pose.special, tour = S.pose.tour, extras = S.pose.extras, bras = S.pose.bras } end
		S.inspectDebut = HORLOGE
	end
	function S.attendre(i) S.geste = { nom = A.ATTENTES[i], def = GESTES[A.ATTENTES[i]], debut = HORLOGE } end

	function S.image(dt)
		AVANCER(dt)
		vieillir(dt)
		local t = HORLOGE
		if S.ads ~= S.adsBut then S.ads = S.adsBut > S.ads and math.min(1, S.ads + dt / 0.12) or math.max(0, S.ads - dt / 0.12) end
		local ads = doux(S.ads)
		-- gestes
		local pisteD, tour, special, bras, bascule = CFrame.new(), nil, CFrame.new(), 0, 0
		local g = S.geste
		if g then
			local pG = (t - g.debut) / g.def.duree
			if pG >= 1 or (g.annuleA and t - g.annuleA > 0.15) then S.geste = nil g = nil else
				pisteD = poseCles(g.def.droite, pG)
				if g.annuleA then pisteD = pisteD:Lerp(CFrame.new(), doux(math.clamp((t - g.annuleA) / 0.15, 0, 1))) end
			end
		end
		if S.recharge then
			local p = (t - S.recharge) / 2
			if p >= 1 then S.recharge = nil S.balles = 6 else special, bascule = A.recharge(p) end
		elseif S.inspectDebut then
			local def = GESTES[A.INSPECT]
			local p = (t - S.inspectDebut) / def.duree
			if p >= 1 then S.inspectDebut = nil else
				local m = math.sin(p * math.pi)
				special = poseCles(def.droite, p) * CFrame.Angles(math.sin(t * 7.3) * 0.012 * m, math.sin(t * 5.1) * 0.015 * m, math.sin(t * 6.2) * 0.01 * m)
				bras = math.clamp(p / 0.08, 0, 1) * (1 - doux(O.seg(p, 0.84, 0.97)))
				local tr = def.tour
				if p > tr.debut and p < tr.fin then
					local u = (p - tr.debut) / (tr.fin - tr.debut)
					tour = CFrame.new(DOIGT) * CFrame.Angles(-math.pi * 2 * (1 - u * u * (3 - 2 * u)), 0, 0) * CFrame.new(-DOIGT)
				end
			end
		end
		local f = S.fondu
		local a = f and (t - f.debut) / 0.08 or 1
		if a >= 1 then S.fondu = nil else
			a = doux(a)
			special = f.special:Lerp(special, a)
			if f.tour or tour then tour = (f.tour or CFrame.new()):Lerp(tour or CFrame.new(), a) end
			bras = f.bras + (bras - f.bras) * a
		end
		if S.impulsion then
			S.impulsion = false
			local k = 1 - 0.52 * ads
			impulsion(vue.ressortD, V3(0, 0.5, 3.2) * k, V3(2.6 * k, 0, (math.random() - 0.5) * 0.5), 1)
		end
		local impD = majRessort(vue.ressortD, 115, 13, dt)
		local respi = CFrame.new(math.sin(t * 0.9) * 0.008 * (1 - ads), math.sin(t * 1.8) * 0.013 * (1 - ads), 0)
		local base = HANCHE:Lerp(CFrame.new(0, -S.visee, -2.7), ads)
		local R = base * respi * impD * pisteD * special
		local W = tour and R * tour or R
		vue.chien = vue.chien + (0.42 - vue.chien) * math.min(1, dt * 9)
		vue.bascule = nil
		if bascule > 0 then vue.bascule = CFrame.new(vue.axeGrue) * CFrame.Angles(0, 0, bascule * math.rad(80)) * CFrame.new(-vue.axeGrue) end
		local ex = A.offsets(info, vue, {
			centre = S.centre, tir = S.dernierTir, sortie = S.debut, volume = 0.8, ads = ads, glisse = S.glisse or 0, vitesseH = 0, enAir = S.enAir or 0, atterrissage = S.att or 0,
			balles = S.balles, vitrine = false, recharge = S.recharge, rechargeDuree = 2, inspect = S.inspectDebut, inspectDuree = 4.6, serie = S.serie,
			geste = S.geste and S.geste.nom, gesteDebut = S.geste and S.geste.debut, gesteRef = S.geste }, t)
		if f and S.fondu and f.extras then
			local mel = table.clone(ex)
			for nom, c in pairs(f.extras) do mel[nom] = c:Lerp(ex[nom] or CFrame.new(), a) end
			for nom, c in pairs(ex) do if f.extras[nom] == nil then mel[nom] = CFrame.new():Lerp(c, a) end end
			ex = mel
		end
		S.pose = { special = special, tour = tour, extras = ex, bras = bras }
		S.W, S.ex, S.R, S.adsVu, S.t = W, ex, R, ads, t
		for _, x in ipairs(vue.parts) do
			local c = W
			if x.nom:find("Chien") then c = c * CFrame.new(vue.axeChien) * CFrame.Angles(vue.chien, 0, 0) * CFrame.new(-vue.axeChien) end
			if x.nom:sub(1, 8) == "Barillet" and vue.bascule then c = c * vue.bascule end
			if x.nom:sub(1, 4) == "Grue" and vue.bascule then c = c * vue.bascule end
			if ex[x.nom] then c = c * ex[x.nom] end
			x.cadre = c
			local rel = c * x.o
			x.p.CFrame = CFrame.new(rel.Position * ECH) * rel.Rotation
		end
		S.cadreBras = cadreBras(R, S.bras, nil, bras > 0 and bras or nil)
		S.fov = 80 * (1 - 0.28 * ads)
		if S.surImage then S.surImage(S) end
		return S
	end
	return S
end

---------------------------------------------------------------- écriture d'une image (JSON) pour planches.py
local function n(x) return string.format("%.5f", x) end
local function mat(c)
	local m, p = c.m, c.p
	return "[" .. table.concat({ n(m[1]), n(m[2]), n(m[3]), n(p.x), n(m[4]), n(m[5]), n(m[6]), n(p.y), n(m[7]), n(m[8]), n(m[9]), n(p.z) }, ",") .. "]"
end
function IMAGE_JSON(S, nom)
	local r = {}
	local function mettre(k, v) r[#r + 1] = '"' .. k .. '":' .. v end
	mettre("nom", '"' .. nom .. '"') mettre("t", n(S.t)) mettre("fov", n(S.fov)) mettre("ads", n(S.adsVu))
	local pc, mo = {}, {}
	for _, x in ipairs(S.vue.parts) do
		if x.nom:sub(1, 3) == "SW_" then
			if x.p.Transparency < 0.99 then
				local g = A.gabarits()[x.nom:sub(4)]
				mo[#mo + 1] = '"' .. x.nom:sub(4) .. '":{"m":' .. mat(x.cadre * x.o) .. ',"s":' .. n(x.p.Size.X / g.taille.X / ECH) .. ',"a":' .. n(1 - x.p.Transparency) .. "}"
			end
		elseif x.nom ~= "Handle" then
			pc[#pc + 1] = '"' .. x.nom .. '":{"m":' .. mat(x.cadre) .. ',"a":' .. n(1 - x.p.Transparency) .. (x.nom:find("Point") and (',"c":[' .. n(x.p.Color.R) .. "," .. n(x.p.Color.G) .. "," .. n(x.p.Color.B) .. "]") or "") .. "}"
		end
	end
	mettre("pieces", "{" .. table.concat(pc, ",") .. "}") mettre("monarque", "{" .. table.concat(mo, ",") .. "}")
	mettre("bras", mat(S.cadreBras))
	local w = S.info.premium
	mettre("lueur", n(w.emissifs[1] and w.emissifs[1].v or 0)) mettre("a1", n(w.angles[1])) mettre("a2", n(w.angles[2]))
	local ps = {}
	for _, q in ipairs(PART) do
		local u = q.t / q.vie
		local e = q.e
		local c = e.Color.Keypoints[1].Value:Lerp(e.Color.Keypoints[#e.Color.Keypoints].Value, u)
		local im = -1
		if type(e.FlipbookLayout) == "string" then
			if e.FlipbookLayout:find("2x2") then im = math.min(3, math.floor(u * 4)) else im = math.floor(q.im + q.t * q.ips) % 16 end
		end
		ps[#ps + 1] = "[" .. table.concat({ n(q.p.x * 4), n(q.p.y * 4), n(q.p.z * 4), n(suite(e.Size, u) * 4), n(q.rot), n(1 - suite(e.Transparency, u)), n(c.R), n(c.G), n(c.B), n(e.LightEmission), im, '"' .. e.Texture:match("(%d+)$") .. '"' }, ",") .. "]"
	end
	mettre("particules", "[" .. table.concat(ps, ",") .. "]")
	return "{" .. table.concat(r, ",") .. "}"
end
