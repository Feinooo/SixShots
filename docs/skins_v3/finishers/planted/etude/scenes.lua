-- Le banc des finishers du BLACKTHORN (la victime, les particules et le contrôle des murs viennent du banc de ONE WAY TICKET) : un R15 en blocs, des murs,
-- le module joué image par image. Contrôle à CHAQUE image : rien de visible derrière un mur, sous le sol, au-dessus du plafond ; le budget ; combien de temps
-- un adversaire reste caché. Écrit les images demandées en JSON (pour planches.py et etude.py). BANC (posé par banc.py) dit de quel finisher il s'agit.
local C3 = function(r, g, b) local k = 1 / 255 return Color3.new(r * k, g * k, b * k) end
local function lerp(a, b, t) return a + (b - a) * t end

-- y a-t-il un étage vide sous le plancher (rien ne doit alors s'y voir) ? Sous le sol de la carte il n'y a que le vide : personne ne le voit
function CREUX_DESSOUS()
	for _, b in ipairs(BOITES) do if b[3] == "plancher" then return true end end
	return false
end

---------------------------------------------------------------- la victime : R15 en blocs, de face, 5 studs ; une pose de course
local function piece(m, nom, taille, cf, couleur)
	local p = Instance.new("MeshPart")
	p.Name, p.Size, p.CFrame, p.Color, p.Anchored = nom, taille * (GABARIT or Vector3.one), cf, couleur, true
	p.Parent = m
	return p
end
local PEAU, HAUTC, BASC = C3(234, 184, 146), C3(60, 96, 168), C3(66, 70, 82)
local RIG = { -- nom, parent, joint, taille, attache dans le parent, attache dans l'enfant, couleur
	{ "UpperTorso", "LowerTorso", "Waist", { 2, 1.6, 1 }, { 0, .2, 0 }, { 0, -.8, 0 }, HAUTC },
	{ "Head", "UpperTorso", "Neck", { 1.2, 1.2, 1.2 }, { 0, .8, 0 }, { 0, -.6, 0 }, PEAU },
	{ "RightUpperArm", "UpperTorso", "RightShoulder", { 1, 1.17, 1 }, { 1, .56, 0 }, { -.5, .39, 0 }, HAUTC },
	{ "RightLowerArm", "RightUpperArm", "RightElbow", { 1, 1.05, 1 }, { 0, -.33, 0 }, { 0, .26, 0 }, PEAU },
	{ "RightHand", "RightLowerArm", "RightWrist", { 1, .3, 1 }, { 0, -.5, 0 }, { 0, .12, 0 }, PEAU },
	{ "LeftUpperArm", "UpperTorso", "LeftShoulder", { 1, 1.17, 1 }, { -1, .56, 0 }, { .5, .39, 0 }, HAUTC },
	{ "LeftLowerArm", "LeftUpperArm", "LeftElbow", { 1, 1.05, 1 }, { 0, -.33, 0 }, { 0, .26, 0 }, PEAU },
	{ "LeftHand", "LeftLowerArm", "LeftWrist", { 1, .3, 1 }, { 0, -.5, 0 }, { 0, .12, 0 }, PEAU },
	{ "RightUpperLeg", "LowerTorso", "RightHip", { 1, 1.22, 1 }, { .5, -.2, 0 }, { 0, .42, 0 }, BASC },
	{ "RightLowerLeg", "RightUpperLeg", "RightKnee", { 1, 1.19, 1 }, { 0, -.40, 0 }, { 0, .38, 0 }, BASC },
	{ "RightFoot", "RightLowerLeg", "RightAnkle", { 1, .3, 1 }, { 0, -.55, 0 }, { 0, .1, 0 }, C3(40, 40, 46) },
	{ "LeftUpperLeg", "LowerTorso", "LeftHip", { 1, 1.22, 1 }, { -.5, -.2, 0 }, { 0, .42, 0 }, BASC },
	{ "LeftLowerLeg", "LeftUpperLeg", "LeftKnee", { 1, 1.19, 1 }, { 0, -.40, 0 }, { 0, .38, 0 }, BASC },
	{ "LeftFoot", "LeftLowerLeg", "LeftAnkle", { 1, .3, 1 }, { 0, -.55, 0 }, { 0, .1, 0 }, C3(40, 40, 46) },
}
local COURSE = { RightShoulder = -.5, LeftShoulder = .5, RightElbow = .6, LeftElbow = .7, RightHip = .35, LeftHip = -.25, RightKnee = -.35, LeftKnee = -.3 }
local GLISSE = { Waist = -.35, Neck = .3, RightShoulder = .9, LeftShoulder = -.4, RightElbow = .8, LeftElbow = .5, RightHip = 1.75, LeftHip = 1.3, RightKnee = -.35, LeftKnee = -1.5 }
local function victime(opt)
	local G = opt.gabarit or Vector3.one -- (trapu, très grand)
	GABARIT = G
	local m = Instance.new("Model") m.Name = "Cible"
	local p0 = opt.pos or Vector3.zero -- (le point sous ses pieds)
	local depart = opt.glisse and GLISSE or COURSE
	local racine = CFrame.new(p0 + Vector3.new(0, (opt.glisse and .95 or 2.72) * G.Y, 0)) * CFrame.Angles(0, opt.lacet or 0, 0) * CFrame.Angles(opt.glisse and .35 or 0, 0, 0)
	local P = { LowerTorso = piece(m, "LowerTorso", Vector3.new(2, .4, 1), racine, BASC) }
	piece(m, "HumanoidRootPart", Vector3.new(2, 2, 1), racine * CFrame.new(0, 1, 0), PEAU).Transparency = 1
	for _, r in ipairs(RIG) do
		local a, b = CFrame.new(Vector3.new(unpack(r[5])) * G), CFrame.new(Vector3.new(unpack(r[6])) * G)
		local par = P[r[2]]
		local cf = par.CFrame * a * CFrame.Angles(depart[r[3]] or 0, 0, 0) * b:Inverse()
		P[r[1]] = piece(m, r[1], Vector3.new(unpack(r[4])), cf, r[7])
		if not opt.sansReperes then
			for q, c in pairs({ [par] = a, [P[r[1]]] = b }) do
				local at = Instance.new("Attachment")
				at.Name, at.CFrame, at.Parent = r[3] .. "RigAttachment", c, q
			end
		end
	end
	local t = Instance.new("Decal") t.Name = "face" t.Parent = P.Head
	if not opt.sansCheveux then
		local acc = Instance.new("Accessory") acc.Parent = m
		local h = Instance.new("MeshPart")
		h.Name, h.Size, h.CFrame, h.Color, h.Anchored = "Handle", opt.chapeau and Vector3.new(2.6, 1.5, 2.6) or Vector3.new(1.34, .62, 1.34), P.Head.CFrame * CFrame.new(0, opt.chapeau and 1.0 or .42, .05), C3(70, 44, 30), true
		h.Parent = acc
		if not opt.sansSoudure then
			local w = Instance.new("Weld") w.Name, w.Part0, w.Part1, w.Parent = "AccessoryWeld", h, P.Head, h
		end
		-- piège : un vêtement 3D avec un repère du même nom qu'une articulation
		local at = Instance.new("Attachment") at.Name, at.Parent = "NeckRigAttachment", h
	end
	if opt.sansTete then P.Head.Transparency = 1 end
	if opt.ailes then -- (un grand accessoire dans le dos, de travers : il ne tient pas sur le billet)
		local acc = Instance.new("Accessory") acc.Parent = m
		local h = Instance.new("MeshPart")
		h.Name, h.Size, h.CFrame, h.Anchored, h.Parent = "Handle", Vector3.new(6, 4, .6), P.UpperTorso.CFrame * CFrame.new(0, .5, .8) * CFrame.Angles(.2, .3, 0), true, acc
		local w = Instance.new("Weld") w.Part0, w.Part1, w.Parent = h, P.UpperTorso, h
	end
	if opt.ancien then -- (un chapeau d'avant : une Part et son SpecialMesh ; et un blouson en couches)
		for i, c in ipairs({ "SpecialMesh", "WrapLayer" }) do
			local acc = Instance.new("Accessory") acc.Parent = m
			local h = Instance.new(i == 1 and "Part" or "MeshPart")
			h.Name, h.Size, h.CFrame, h.Anchored, h.Parent = "Handle", Vector3.new(1.6, .8, 1.6), (i == 1 and P.Head or P.UpperTorso).CFrame * CFrame.new(0, i == 1 and .9 or 0, 0), true, acc
			local w = Instance.new("Weld") w.Part0, w.Part1, w.Parent = h, i == 1 and P.Head or P.UpperTorso, h
			Instance.new(c).Parent = h
		end
	end
	if opt.habits then Instance.new("Shirt").Parent = m Instance.new("Pants").Parent = m end
	GABARIT = nil
	m.Parent = opt.parent or workspace
	return m
end

VICTIME = victime

---------------------------------------------------------------- particules et traînée, simulées comme le moteur (à peu près)
PART = {}
local alea = 7
local function rnd() alea = (alea * 16807) % 2147483647 return alea / 2147483647 end
function GRAINE(i) alea = (i * 7919 + 12345) % 2147483647 for _ = 1, 5 do rnd() end end -- (les murs d'un tirage ne dépendent que de son numéro)
math.random = function(a, b) if a then return math.floor(lerp(a, b + .999, rnd())) end return rnd() end
local DIRS = { Front = Vector3.new(0, 0, -1), Back = Vector3.new(0, 0, 1), Top = Vector3.yAxis, Bottom = Vector3.new(0, -1, 0), Right = Vector3.xAxis, Left = Vector3.new(-1, 0, 0) }
function EMETTRE(e, n)
	local h, S = e.Parent, Vector3.zero
	local H = h.CFrame
	if h:IsA("Attachment") then H = h.Parent.CFrame * h.CFrame else S = h.Size end
	for _ = 1, n do
		local d = DIRS[e.EmissionDirection:match("(%w+)$")]
		local ax, ay = lerp(-1, 1, rnd()) * math.rad(e.SpreadAngle.X), lerp(-1, 1, rnd()) * math.rad(e.SpreadAngle.Y)
		local o = math.abs(d.Y) > .5 and { Vector3.xAxis, Vector3.zAxis } or { Vector3.yAxis, Vector3.xAxis }
		d = (CFrame.fromAxisAngle(o[1], ax) * CFrame.fromAxisAngle(o[2], ay)):VectorToWorldSpace(d)
		local p = H * (e.Speed.Max > 0 and Vector3.new(S.X * (rnd() - .5), S.Y * (rnd() - .5), S.Z * (rnd() - .5)) or Vector3.zero)
		PART[#PART + 1] = { e = e, p = p, v = H:VectorToWorldSpace(d) * lerp(e.Speed.Min, e.Speed.Max, rnd()), t = 0, vie = lerp(e.Lifetime.Min, e.Lifetime.Max, rnd()), k = rnd() * 2 - 1,
			rot = lerp(e.Rotation.Min, e.Rotation.Max, rnd()), vr = lerp(e.RotSpeed.Min, e.RotSpeed.Max, rnd()), im = math.floor(rnd() * 16), ips = lerp(e.FlipbookFramerate.Min, e.FlipbookFramerate.Max, rnd()),
			planche = type(e.FlipbookLayout) == "string", local_ = nil }
	end
end
local function suite(s, u, k)
	local l = s.Keypoints
	for i = 2, #l do
		if u <= l[i].Time then
			local x = (u - l[i - 1].Time) / math.max(l[i].Time - l[i - 1].Time, 1e-6)
			return lerp(l[i - 1].Value, l[i].Value, x) + (k or 0) * lerp(l[i - 1].Envelope, l[i].Envelope, x)
		end
	end
	return l[#l].Value
end
local function teinte(s, u) return s.Keypoints[1].Value:Lerp(s.Keypoints[2].Value, u) end
function AVANCER(dt)
	for i = #PART, 1, -1 do
		local q = PART[i]
		q.t = q.t + dt
		if q.t >= q.vie or rawget(q.e, '_mort') then
			table.remove(PART, i)
		else
			do
				q.v = q.v * 2 ^ (-q.e.Drag * dt) + q.e.Acceleration * dt
				q.p = q.p + q.v * dt
			end
			q.rot = q.rot + q.vr * dt
		end
	end
end

---------------------------------------------------------------- le contrôle « rien derrière un mur » : un point visible n'est jamais dans une boîte, à plus de `tol`
function DEDANS(p, tol)
	for _, b in ipairs(BOITES) do
		local fond = math.min(p.X - b[1].X, b[2].X - p.X, p.Y - b[1].Y, b[2].Y - p.Y, p.Z - b[1].Z, b[2].Z - p.Z)
		if fond > tol then return b[3], fond end
	end
	return nil
end
function COINS(p, k)
	k = k or .8
	local r, S = {}, p.Size
	for x = -1, 1, 2 do for y = -1, 1, 2 do for z = -1, 1, 2 do r[#r + 1] = p.CFrame * Vector3.new(S.X / 2 * x * k, S.Y / 2 * y * k, S.Z / 2 * z * k) end end end
	return r
end
---------------------------------------------------------------- JSON
local function js(v)
	local t = typeof(v)
	if t == "number" then return ("%.5g"):format(v) elseif t == "string" then return '"' .. v:gsub("\\", "/") .. '"' elseif t == "boolean" then return tostring(v)
	elseif t == "Vector3" then return ("[%.4f,%.4f,%.4f]"):format(v.X, v.Y, v.Z) elseif t == "Color3" then return ("[%.4f,%.4f,%.4f]"):format(v.R, v.G, v.B)
	elseif t == "CFrame" then local m, p = v.m, v.p return ("[%.4f,%.4f,%.4f,%s]"):format(p.x, p.y, p.z, table.concat({ ("%.5f"):format(m[1]), ("%.5f"):format(m[2]), ("%.5f"):format(m[3]), ("%.5f"):format(m[4]), ("%.5f"):format(m[5]), ("%.5f"):format(m[6]), ("%.5f"):format(m[7]), ("%.5f"):format(m[8]), ("%.5f"):format(m[9]) }, ","))
	end
	local r = {}
	if #v > 0 or next(v) == nil then for i, x in ipairs(v) do r[i] = js(x) end return "[" .. table.concat(r, ",") .. "]" end
	for k, x in pairs(v) do r[#r + 1] = '"' .. k .. '":' .. js(x) end
	return "{" .. table.concat(r, ",") .. "}"
end

---------------------------------------------------------------- les rubans (Beam) : la même courbe de Bézier que le moteur
local function pointsBeam(b, n)
	local h = b.Attachment0.Parent.CFrame
	local a, z = h * b.Attachment0.CFrame, h * b.Attachment1.CFrame
	local p0, p3 = a.Position, z.Position
	local p1, p2 = p0 + a.RightVector * b.CurveSize0, p3 - z.RightVector * b.CurveSize1
	local r = {}
	for i = 0, n do
		local u = i / n
		r[#r + 1] = p0 * ((1 - u) ^ 3) + p1 * (3 * u * (1 - u) ^ 2) + p2 * (3 * u * u * (1 - u)) + p3 * (u ^ 3)
	end
	return r
end
local function nomImage(t) return t:match("sb_(%w+)") or (t == "" and "plein") or "lueur" end
local function photo(t, dossier, modele, f)
	local r = { t = t, pieces = {}, particules = {}, beams = {}, lumiere = 0 }
	local function ajoute(p, corps)
		if p:IsA("BasePart") and p.Transparency < .995 then
			r.pieces[#r.pieces + 1] = { nom = p.Name, cf = p.CFrame, taille = p.Size, tr = p.Transparency, c = p.Color, mat = p.Material:match("(%w+)$"), corps = corps }
		end
	end
	if modele.Parent then for _, d in ipairs(modele:GetDescendants()) do ajoute(d, true) end end
	for _, d in ipairs(dossier:GetDescendants()) do
		ajoute(d, false)
		if d:IsA("PointLight") then r.lumiere = d.Brightness r.lumPos = d.Parent.Position end
		if d:IsA("Highlight") then r.voile = { tr = d.FillTransparency, c = d.FillColor, bord = d.OutlineTransparency } end
		if d:IsA("Beam") and d.Enabled then
			local k = d.Transparency.Keypoints
			r.beams[#r.beams + 1] = { pts = pointsBeam(d, 12), l0 = d.Width0, l1 = d.Width1, a0 = 1 - k[1].Value, a1 = 1 - k[#k].Value, am = 1 - suite(d.Transparency, .5), c = teinte(d.Color, 0), im = nomImage(d.Texture), e = d.LightEmission, inf = d.LightInfluence, z = d.ZOffset }
		end
	end
	for _, q in ipairs(PART) do
		local u = q.t / q.vie
		r.particules[#r.particules + 1] = { p = q.p, v = q.v, s = math.max(suite(q.e.Size, u, q.k), 0), tr = suite(q.e.Transparency, u), c = teinte(q.e.Color, u), rot = q.rot, z = q.e.ZOffset, im = nomImage(q.e.Texture), e = q.e.LightEmission }
	end
	return js(r)
end

---------------------------------------------------------------- une scène
-- opt : nom, serie, boites, victime, tueur, camera, photos = { temps }, charge, coupe (temps d'interruption), fichier, pas, adversaire (t -> position)
RECORDS = { cache = 0 }
local function record(cle, v) RECORDS[cle] = math.max(RECORDS[cle] or 0, v) end
-- l'opacité de ce que l'effet met entre l'oeil et ce point : la plus opaque des boîtes de pièces traversées (à 80 % de leur taille : elles ont des trous et des bouts ronds)
-- (les nuages comptent, ensemble ; une boucle de corde est creuse : seul son bord cache ; les quarts de tour ne cachent que ce que le corps, encore là, cachait déjà)
local function segmentCache(dossier, oeil, p)
	local m, clair = 0, 1
	local L = (p - oeil).Magnitude
	for _, q in ipairs(PART) do
		local u = q.t / q.vie
		local r = suite(q.e.Size, u) / 2 * .75
		local x = (q.p - oeil):Dot((p - oeil) / L)
		if r > .3 and x > 0 and x < L and (oeil + (p - oeil) * (x / L) - q.p).Magnitude < r then clair = clair * suite(q.e.Transparency, u) end
	end
	m = 1 - clair
	for _, d in ipairs(dossier:GetDescendants()) do
		if d:IsA("BasePart") and d.Transparency < .999 then
			local a, b, S = d.CFrame:PointToObjectSpace(oeil), d.CFrame:PointToObjectSpace(p), d.Size * .4
			local t0, t1 = 0, 1
			for _, k in ipairs({ "X", "Y", "Z" }) do
				local v = b[k] - a[k]
				if math.abs(v) < 1e-9 then if math.abs(a[k]) > S[k] then t1 = -1 end
				else
					local u, w = (-S[k] - a[k]) / v, (S[k] - a[k]) / v
					if u > w then u, w = w, u end
					t0, t1 = math.max(t0, u), math.min(t1, w)
				end
			end
			local touche = t0 <= t1 and d.Name ~= "Quart"
			if touche and d.Name == "Boucle" then
				touche = false
				for i = 0, 16 do
					local c = a + (b - a) * (t0 + (t1 - t0) * i / 16)
					local k = math.sqrt((c.X / (d.Size.X / 2)) ^ 2 + (c.Z / (d.Size.Z / 2)) ^ 2)
					touche = touche or k > .80 and k < 1
				end
			end
			if touche then m = math.max(m, 1 - d.Transparency) end
		end
	end
	return m
end
function JOUER(opt)
	BOITES = opt.boites or {}
	PART = {}
	HORLOGE = opt.depart or 0
	MESURES.emis, MESURES.rayons, MESURES.blocs, MESURES.bulk, MESURES.tailles, MESURES.sons = 0, 0, 0, 0, 0, {}
	local tueur = opt.tueur or Vector3.new(0, 3, 14)
	workspace.CurrentCamera.CFrame = CFrame.lookAt(opt.camera or (tueur + Vector3.new(0, 1.6, 0)), Vector3.new(0, 3, 0))
	local arene = Instance.new("Folder") arene.Name = "ArenaFinishers" arene.Parent = workspace
	local modele = VICTIME(opt.victime or {})
	local bots, autre
	if opt.adversaire then
		bots = Instance.new("Folder") bots.Name = "ArenaBots" bots.Parent = workspace
		autre = Instance.new("Model") autre.Parent = bots
		local r = Instance.new("Part") r.Name = "HumanoidRootPart" r.Parent = autre
		local u = Instance.new("Part") u.Name = "UpperTorso" u.Transparency = opt.invisible and 1 or 0 u.Parent = autre -- (invisible : la victime d'une mort prédite)
		Instance.new("Humanoid").Parent = autre
	end
	local mod = require(game:GetService("ReplicatedStorage")[BANC.module])
	local avant = {}
	for o in pairs(MESURES.vivants) do avant[o] = true end
	local C = mod.NORMAL
	local c0 = VRAI_TEMPS()
	local f = mod.demarrer(modele, Vector3.new(0, 3.4, 0) + ((opt.victime or {}).pos or Vector3.zero), tueur, opt.serie or 1, arene, opt.charge or 0)
	local msDepart = (VRAI_TEMPS() - c0) * 1000
	assert(f, "demarrer a rendu nil")
	for _, k in ipairs({ "t0", "vitesse", "maj", "fin", "dossier", "modele" }) do assert(f[k] ~= nil, "champ manquant : " .. k) end
	local rayons, blocs, auDepart = MESURES.rayons, MESURES.blocs, #f.dossier:GetDescendants()
	local fautes, dejaDedans, sorties = {}, {}, {}
	local mxPart, mxPieces, mxTri, mxBeam, i, tPrec = 0, 0, 0, 0, 1, 0
	local pas = opt.pas or 1 / 60
	local msMax, msTotal, n = 0, 0, 0
	local cacheDepuis, cacheMax = nil, 0
	local function faute(nom, t, fond)
		local x = fautes[nom] or { t0 = t, fond = 0, n = 0 }
		x.t1, x.fond, x.n = t, math.max(x.fond, fond or 0), x.n + 1
		fautes[nom] = x
	end
	while true do
		local t = HORLOGE
		if opt.coupe and t >= opt.coupe then
			f.dossier:Destroy() modele:Destroy()
			break
		end
		if autre then autre.HumanoidRootPart.CFrame = CFrame.new(opt.adversaire(t)) end
		local c1 = VRAI_TEMPS()
		f.maj(f, t, math.min(t - tPrec, .1))
		local ms = (VRAI_TEMPS() - c1) * 1000
		if t <= .11 then rayons, blocs, auDepart = MESURES.rayons, MESURES.blocs, math.max(auDepart, #f.dossier:GetDescendants()) end
		msMax, msTotal, n = math.max(msMax, ms), msTotal + ms, n + 1
		-- 1. RIEN DERRIÈRE UN MUR
		local function voir(p, quoi, tol)
			local b, fond = DEDANS(p, 0)
			if not b then return end
			local nom = quoi .. " / " .. b
			if t == 0 then dejaDedans[nom] = math.max(dejaDedans[nom] or 0, fond) end
			if BANC.enterre[quoi] and (b == "sol" or b == "plancher") then return end -- (il est planté dans le sol : voulu)
			if fond <= tol or (dejaDedans[nom] and fond <= dejaDedans[nom] + 0.3) then return end
			faute(nom, t, fond)
		end
		local pieces, tri, lumieres, beams = 0, 0, 0, 0
		for _, d in ipairs(f.dossier:GetDescendants()) do
			if d:IsA("BasePart") then
				assert(d.Anchored and not d.CanCollide and not d.CanQuery and not d.CanTouch and not d.CastShadow, d.Name .. " : pas inerte")
				pieces = pieces + 1
				if d.Transparency < .999 then
					local famille = d.Name:match("^(%a+)")
					tri = tri + assert(TRIANGLES[d.Name], d.Name)
					for _, p in ipairs(COINS(d, BANC.coins[famille] or .9)) do
						voir(p, famille, .10)
						if p.Y < -.12 and CREUX_DESSOUS() and not DEDANS(p, 0) then faute(famille .. " SOUS LE PLANCHER", t, -p.Y) end
					end -- (les coins d'une boîte sont vides : manches courbes, lames pointues)
				end
			elseif d:IsA("Highlight") then assert(d.DepthMode == "Enum.HighlightDepthMode.Occluded")
			elseif d:IsA("PointLight") then lumieres = lumieres + 1 assert(not d.Shadows)
			elseif d:IsA("Beam") then
				if d.Enabled then
					beams = beams + 1
					for _, p in ipairs(pointsBeam(d, 8)) do voir(p, "ruban", .35) end
				end
			elseif d:IsA("ParticleEmitter") then assert(d.Enabled == false, "débit continu") end
		end
		assert(lumieres <= 1, "deux lumières")
		mxPieces, mxTri, mxBeam = math.max(mxPieces, pieces), math.max(mxTri, tri), math.max(mxBeam, beams)
		for _, d in ipairs(modele:GetDescendants()) do
			if d:IsA("BasePart") and d.Transparency < .97 then
				for _, p in ipairs(COINS(d)) do voir(p, "elle:" .. d.Name, t < .12 and 1.5 or .45) end
			end
		end
		for _, q in ipairs(PART) do
			local u = q.t / q.vie
			local r, tr = suite(q.e.Size, u) / 2 * .6, suite(q.e.Transparency, u)
			if tr < .93 then
				for _, x in ipairs({ Vector3.xAxis, -Vector3.xAxis, Vector3.zAxis, -Vector3.zAxis, Vector3.yAxis }) do voir(q.p + x * r, "étincelle", .40) end
			end
		end
		-- 2. ÉQUITÉ : combien de temps un adversaire est-il caché à plus de la moitié (tête et torse) ?
		if autre and not f.bouche then
			local oeil, p = workspace.CurrentCamera.CFrame.Position, autre.HumanoidRootPart.Position
			local op, vus = 1, 0
			for _, q in ipairs({ p + Vector3.yAxis * 1.5, p }) do
				if not workspace:Raycast(oeil, q - oeil, {}) then vus = vus + 1 op = math.min(op, segmentCache(f.dossier, oeil, q)) end -- (celui qu'un mur cache ne compte pas)
			end
			if vus == 0 then op = 0 end
			if op > .5 then cacheDepuis = cacheDepuis or t cacheMax = math.max(cacheMax, t - cacheDepuis + pas) else cacheDepuis = nil end
			if opt.trahit then assert(f.fantome == 0, "l'effet trahit un adversaire caché par un mur") end
			if opt.invisible then assert(f.fantome == 0, "l'effet s'efface devant la victime elle-même (mort prédite)") cacheDepuis, cacheMax = nil, 0 end
		end
		mxPart = math.max(mxPart, #PART)
		if opt.photos and opt.photos[i] and t >= opt.photos[i] - 1e-6 then
			sorties[#sorties + 1] = photo(t, f.dossier, modele, f)
			i = i + 1
		end
		if t >= f.fin then break end
		tPrec = t
		HORLOGE = t + pas
		AVANCER(pas)
	end
	local reste = #PART
	if not opt.coupe then
		for _, d in ipairs(modele:GetDescendants()) do if d:IsA("BasePart") or d:IsA("Decal") then assert(d.Transparency == 1, d.Name .. " encore visible à la fin") end end
		for _, d in ipairs(f.dossier:GetDescendants()) do
			if d:IsA("BasePart") then assert(d.Transparency == 1, d.Name .. " (effet) encore visible à la fin") end
			if d:IsA("Beam") then assert(not d.Enabled, "ruban encore visible à la fin") end
		end
		f.dossier:Destroy() modele:Destroy()
	end
	arene:Destroy()
	if bots then bots:Destroy() end
	local fuite = 0
	for o in pairs(MESURES.vivants) do if not avant[o] and o.ClassName ~= "Sound" then fuite = fuite + 1 end end
	if mxPieces > 30 then faute("BUDGET pièces", 0, mxPieces) end
	if mxTri > 6000 then faute("BUDGET triangles", 0, mxTri) end
	if mxPart > 60 then faute("BUDGET particules", 0, mxPart) end
	if cacheMax > .25 then faute("ADVERSAIRE CACHÉ", 0, cacheMax) end
	if reste > 0 and not opt.coupe then faute("étincelles à la fin", 0, reste) end
	local l = {}
	for k, v in pairs(fautes) do l[#l + 1] = ("%s %.2f, %.2f-%.2f s"):format(k, v.fond, v.t0, v.t1) end
	table.sort(l)
	local cle = "charge" .. math.min(opt.charge or 0, 3)
	record("pieces" .. cle, mxPieces) record("triangles" .. cle, mxTri) record("particules" .. cle, mxPart) record("rubans" .. cle, mxBeam) record("bulk" .. cle, MESURES.bulk) record("rayons" .. cle, rayons + blocs)
	record("cache", cacheMax) record("tailles", MESURES.tailles)
	if f.bouche then RECORDS.bouches = (RECORDS.bouches or 0) + 1 else RECORDS.kMin = math.min(RECORDS.kMin or 9, f.k) end
	if not opt.muet or #l > 0 or fuite > 0 then
		print(("%-34s %s"):format(opt.nom, f.bouche and "PAS LA PLACE (une étincelle)" or BANC.dire(f)))
		print(("    %d pièces, %d triangles, %d rubans, %d étincelles (%d à la fin), %d déplacées par image, %d rayons et %d blocs au départ, %d tailles changées ; fuites %d ; %.2f ms au départ (%d objets), %.3f ms par image, pire %.2f%s")
			:format(mxPieces, mxTri, mxBeam, mxPart, reste, MESURES.bulk, rayons, blocs, MESURES.tailles, fuite, msDepart, auDepart, msTotal / math.max(n, 1), msMax, autre and (" ; adversaire caché %.3f s"):format(cacheMax) or ""))
		print("    contrôles : " .. (#l == 0 and "RIEN À SIGNALER" or table.concat(l, "\n                ")))
	end
	if opt.fichier then
		local h = assert(io.open(opt.fichier, "w"))
		h:write('{"images":[' .. table.concat(sorties, ",\n") .. '],"boites":' .. js((function() local r = {} for _, b in ipairs(BOITES) do r[#r + 1] = { min = b[1], max = b[2], nom = b[3] } end return r end)()) .. ',"tueur":' .. js(tueur) .. ',"camera":' .. js(opt.camera or (tueur + Vector3.new(0, 1.6, 0))) .. "}")
		h:close()
	end
	return #l == 0 and fuite == 0
end

-- QUATRE KILLS EN DEUX SECONDES : tous à la fois, comme Finishers les lance (charge = combien sont déjà en cours)
function RAFALE()
	BOITES, PART, HORLOGE = { { Vector3.new(-60, -4, -60), Vector3.new(60, 0, 60), "sol" } }, {}, 0
	workspace.CurrentCamera.CFrame = CFrame.lookAt(Vector3.new(0, 4.6, 14), Vector3.new(0, 3, 0))
	local mod = require(game:GetService("ReplicatedStorage")[BANC.module])
	local arene = Instance.new("Folder") arene.Parent = workspace
	local actifs, n, mx = {}, 0, { pieces = 0, tri = 0, part = 0, ms = 0, ensemble = 0 }
	while HORLOGE < 4.2 do
		if n < 4 and HORLOGE >= n * .5 then
			local m = VICTIME({ lacet = math.pi, pos = Vector3.new(n * 7 - 10, 0, -2 * n) })
			table.insert(actifs, { t0 = HORLOGE, m = m, f = assert(mod.demarrer(m, Vector3.new(0, 3, 0), Vector3.new(0, 3, 14), n + 1, arene, #actifs)) })
			n = n + 1
		end
		local c0, pieces, tri = VRAI_TEMPS(), 0, 0
		for i = #actifs, 1, -1 do
			local a = actifs[i]
			a.f.maj(a.f, HORLOGE - a.t0, 1 / 60)
			if HORLOGE - a.t0 >= a.f.fin then a.f.dossier:Destroy() a.m:Destroy() table.remove(actifs, i) end
		end
		mx.ms = math.max(mx.ms, (VRAI_TEMPS() - c0) * 1000)
		for _, d in ipairs(arene:GetDescendants()) do
			if d:IsA("BasePart") then pieces = pieces + 1 if d.Transparency < .999 then tri = tri + TRIANGLES[d.Name] end end
		end
		mx.pieces, mx.tri, mx.part, mx.ensemble = math.max(mx.pieces, pieces), math.max(mx.tri, tri), math.max(mx.part, #PART), math.max(mx.ensemble, #actifs)
		HORLOGE = HORLOGE + 1 / 60
		AVANCER(1 / 60)
	end
	assert(#arene:GetChildren() == 0, "il reste quelque chose")
	arene:Destroy()
	print(("quatre kills en deux secondes : %d à la fois ; en tout %d pièces, %d triangles, %d étincelles, %.1f ms par image au pire (LuaJIT)"):format(mx.ensemble, mx.pieces, mx.tri, mx.part, mx.ms))
end
