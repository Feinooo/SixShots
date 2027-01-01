-- Le banc d'essai de NIGHT EXPRESS (victime, particules et contrôles repris du banc du couteau) : le module joué image par image. Contrôle à CHAQUE image
-- que rien de visible ne passe dans un mur, un sol ou un plafond, et que le train ne touche jamais la victime ; écrit les images demandées en JSON.
local C3 = function(r, g, b) local k = 1 / 255 return Color3.new(r * k, g * k, b * k) end
local function lerp(a, b, t) return a + (b - a) * t end

---------------------------------------------------------------- la victime : R15 en blocs, de face, 5 studs ; une pose de course
local function piece(m, nom, taille, cf, couleur)
	local p = Instance.new("MeshPart")
	p.Name, p.Size, p.CFrame, p.Color, p.Anchored = nom, taille, cf, couleur, true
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
	local m = Instance.new("Model") m.Name = "Cible"
	local p0 = opt.pos or Vector3.zero -- (le point sous ses pieds)
	local depart = opt.glisse and GLISSE or COURSE
	local racine = CFrame.new(p0 + Vector3.new(0, opt.glisse and .95 or 2.72, 0)) * CFrame.Angles(0, opt.lacet or 0, 0) * CFrame.Angles(opt.glisse and .35 or 0, 0, 0)
	local P = { LowerTorso = piece(m, "LowerTorso", Vector3.new(2, .4, 1), racine, BASC) }
	piece(m, "HumanoidRootPart", Vector3.new(2, 2, 1), racine * CFrame.new(0, 1, 0), PEAU).Transparency = 1
	for _, r in ipairs(RIG) do
		local a, b = CFrame.new(unpack(r[5])), CFrame.new(unpack(r[6]))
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
	if opt.echelle then -- (un avatar trapu ou très grand : tout est mis à l'échelle autour de ses pieds)
		local k, l = opt.echelle, opt.echelle * (opt.large or 1)
		for _, d in ipairs(m:GetDescendants()) do
			if d:IsA("BasePart") then
				d.Size = Vector3.new(d.Size.X * l, d.Size.Y * k, d.Size.Z * l)
				d.CFrame = CFrame.new(p0 + (d.Position - p0) * k) * d.CFrame.Rotation
			elseif d:IsA("Attachment") then d.CFrame = CFrame.new(d.CFrame.Position * k) * d.CFrame.Rotation end
		end
	end
	m.Parent = opt.parent or workspace
	return m
end

VICTIME = victime

---------------------------------------------------------------- particules et traînée, simulées comme le moteur (à peu près)
local PART = {}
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
local function avancer(dt)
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
local function dedans(p, tol)
	for _, b in ipairs(BOITES) do
		local fond = math.min(p.X - b[1].X, b[2].X - p.X, p.Y - b[1].Y, b[2].Y - p.Y, p.Z - b[1].Z, b[2].Z - p.Z)
		if fond > tol then return b[3], fond end
	end
	return nil
end
local function coins(p, k)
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
-- les traînées (Trail) : on garde le chemin de leurs deux attaches
local TRAINES = {}
local function suivreTraines(dossier, t)
	for _, d in ipairs(dossier:GetDescendants()) do
		if d:IsA("Trail") then
			local h = TRAINES[d] or {}
			TRAINES[d] = h
			if d.Enabled then
				h[#h + 1] = { t = t, a = (d.Attachment0.Parent.CFrame * d.Attachment0.CFrame).Position, b = (d.Attachment1.Parent.CFrame * d.Attachment1.CFrame).Position }
			end
			while h[1] and t - h[1].t > d.Lifetime do table.remove(h, 1) end
		end
	end
end
local function nomImage(x)
	local r = tostring(x):match("img_(%w+)")
	if r then return r end
	local I = require(game:GetService("ReplicatedStorage").FinisherSheriffLastTrainNuit).IMAGES
	for k, v in pairs(I) do if v == x then return k end end
	return "bouffee"
end
local function photo(t, dossier, modele, f)
	local r = { t = t, pieces = {}, particules = {}, lumiere = 0, traines = {} }
	local function ajoute(p)
		if p:IsA("BasePart") and p.Transparency < .995 then r.pieces[#r.pieces + 1] = { nom = p.Name, cf = p.CFrame, taille = p.Size, tr = p.Transparency, c = p.Color, neon = p.Material == "Enum.Material.Neon" } end
	end
	if modele.Parent then for _, d in ipairs(modele:GetDescendants()) do ajoute(d) end end
	for _, d in ipairs(dossier:GetDescendants()) do
		ajoute(d)
		if d:IsA("PointLight") then r.lumiere = d.Brightness r.lumPos = d.Parent.Position r.lumPortee = d.Range end
		if d:IsA("Highlight") then r.voile = { c = d.FillColor, tr = d.FillTransparency, bord = d.OutlineTransparency } end
		if d:IsA("Decal") and d.Transparency < .995 then
			r.images = r.images or {}
			table.insert(r.images, { cf = d.Parent.CFrame, face = d.Face:match("(%w+)$"), taille = d.Parent.Size, tr = d.Transparency, c = d.Color3, im = nomImage(d.Texture), z = d.ZIndex })
		end
		if d:IsA("Beam") and d.Enabled then
			r.faisceau = { a = (d.Attachment0.Parent.CFrame * d.Attachment0.CFrame).Position, b = (d.Attachment1.Parent.CFrame * d.Attachment1.CFrame).Position, la = d.Width0, lb = d.Width1, tr = suite(d.Transparency, 0), c = teinte(d.Color, 0), em = d.LightEmission }
		end
		if d:IsA("Trail") and TRAINES[d] and #TRAINES[d] > 1 then
			local h = {}
			for _, x in ipairs(TRAINES[d]) do
				local u = (t - x.t) / d.Lifetime
				h[#h + 1] = { a = x.a, b = x.b, tr = suite(d.Transparency, u), c = teinte(d.Color, u) }
			end
			table.insert(r.traines, h)
		end
	end
	for _, q in ipairs(PART) do
		local u = q.t / q.vie
		r.particules[#r.particules + 1] = { p = q.p, s = math.max(suite(q.e.Size, u, q.k), 0), tr = suite(q.e.Transparency, u), c = teinte(q.e.Color, u), rot = q.rot, z = q.e.ZOffset, im = nomImage(q.e.Texture), em = q.e.LightEmission, br = q.e.Brightness }
	end
	return js(r)
end

---------------------------------------------------------------- une scène
-- opt : nom, boites, victime, tueur (Vector3), camera, photos = { temps }, charge, coupe (temps d'interruption), fichier, pas, nul (nil attendu)
RECORDS = { pieces = {}, triangles = {}, particules = {}, bulk = {}, rayons = {}, frole = 99, modes = {} }
local function record(t, cle, v) t[cle] = math.max(t[cle] or 0, v) end
local OPAQUES = { Wagon_Corps = .36, Queue_Corps = .36, Wagon_Vitres = .60, Wagon_Traits = .55, Queue_Traits = .55, Helice_D = .85, Helice_G = .85 } -- (le plus permis près du sol)
function JOUER(opt)
	BOITES = opt.boites or {}
	PART, TRAINES = {}, {}
	HORLOGE = 0
	MESURES.emis, MESURES.rayons, MESURES.blocs, MESURES.bulk, MESURES.tailles, MESURES.sons = 0, 0, 0, 0, 0, {}
	local tueur = opt.tueur or Vector3.new(0, 3, 14)
	workspace.CurrentCamera.CFrame = CFrame.lookAt(opt.camera or (tueur + Vector3.new(0, 1.6, 0)), Vector3.new(0, 3, 0))
	local arene = Instance.new("Folder") arene.Name = "ArenaFinishers" arene.Parent = workspace
	local modele = victime(opt.victime or {})
	local avant0 = {}
	for _, d in ipairs(modele:GetDescendants()) do if d:IsA("BasePart") then avant0[d] = { d.CFrame, d.Size, d.Transparency } end end
	local fin = require(game:GetService("ReplicatedStorage").FinisherSheriffLastTrainNuit)
	local avant = {}
	for o in pairs(MESURES.vivants) do avant[o] = true end
	local C = fin.SPECIAL
	local t0 = VRAI_TEMPS()
	local f = fin.demarrer(modele, Vector3.new(0, 3.4, 0), tueur, 5, arene, opt.charge or 0)
	local msDepart = (VRAI_TEMPS() - t0) * 1000
	RECORDS.ms = math.max(RECORDS.ms or 0, msDepart)
	record(RECORDS.rayons, "depart", MESURES.rayons + MESURES.blocs)
	if not f then
		-- PAS LA PLACE : rien n'a été touché, rien ne reste
		for d, x in pairs(avant0) do assert(d.CFrame == x[1] and d.Size == x[2] and d.Transparency == x[3], "nil, mais le corps a été touché") end
		assert(#arene:GetChildren() == 0, "nil, mais un dossier reste")
		for o in pairs(MESURES.vivants) do assert(avant[o], "nil, mais un objet reste : " .. o.ClassName) end
		modele:Destroy() arene:Destroy()
		RECORDS.nuls = (RECORDS.nuls or 0) + 1
		if not opt.muet then print(("%-32s nil : ONE WAY TICKET  (%d rayons, %d blocs, %.2f ms)%s"):format(opt.nom, MESURES.rayons, MESURES.blocs, msDepart, opt.nul and "" or "   !!! on attendait le train")) end
		return opt.nul or opt.muet or false
	end
	assert(not opt.nul, "on attendait nil")
	for _, k in ipairs({ "t0", "vitesse", "maj", "fin", "dossier", "modele" }) do assert(f[k] ~= nil, "champ manquant : " .. k) end
	local mode = f.court and "court" or "ciel"
	RECORDS.modes[mode] = (RECORDS.modes[mode] or 0) + 1
	local rayons, blocs, auDepart = MESURES.rayons, MESURES.blocs, #f.dossier:GetDescendants()
	local fautes, dejaDedans, sorties = {}, {}, {}
	local mxPart, mxPieces, mxTri, tTri, i, tPrec = 0, 0, 0, 0, 1, 0
	local pas = opt.pas or 1 / 60
	local msMax, msTotal, n, frole, tFrole = 0, 0, 0, 99, 0
	local bord = { n = 0 }
	local torse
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
		local c0 = VRAI_TEMPS()
		f.maj(f, t, math.min(t - tPrec, .1))
		local ms = (VRAI_TEMPS() - c0) * 1000
		msMax, msTotal, n = math.max(msMax, ms), msTotal + ms, n + 1
		suivreTraines(f.dossier, t)
		-- 1. RIEN DANS UN MUR
		local function voir(p, quoi, tol)
			local b, fond = dedans(p, 0)
			if not b or b == "invisible" then return end
			local nom = quoi .. " / " .. b
			if t == 0 then dejaDedans[nom] = math.max(dejaDedans[nom] or 0, fond) end
			if fond <= tol or (dejaDedans[nom] and fond <= dejaDedans[nom] + 0.3) then return end
			faute(nom, t, fond)
		end
		local pieces, tri = 0, 0
		for _, d in ipairs(f.dossier:GetDescendants()) do
			if d:IsA("BasePart") then
				assert(d.Anchored and not d.CanCollide and not d.CanQuery and not d.CanTouch and not d.CastShadow, d.Name .. " : pas inerte")
				assert(d.Size.X == d.Size.X and d.CFrame.Position.X == d.CFrame.Position.X, d.Name .. " : NaN")
				pieces = pieces + 1
				if d.Transparency < .999 then
					tri = tri + TRIANGLES[d.Name]
					local max = OPAQUES[d.Name]
					if max and t < 1.90 and 1 - d.Transparency > max + .005 then faute("OPACITÉ " .. d.Name, t, 1 - d.Transparency) end
					local points
					if d.Name:find("Helice") then -- (un arc : ses vrais bords, pas les coins de sa boîte)
						points = {}
						for _, q in ipairs(f.voie) do
							if q.p == d then
								local c = d.CFrame * q.rot:Inverse() * CFrame.new(-q.x * f.k, -q.y * q.ky, -q.z * f.k)
								for a = 0, 60, 10 do for _, x in ipairs({ 7.85, 12.15 }) do
									local w = math.rad(a)
									points[#points + 1] = c * Vector3.new(f.sens * math.sin(w) * x * f.k, (11.2 * a / 360 + (x - 10) * .23 - .34) * q.ky, math.cos(w) * x * f.k)
								end end
							end
						end
					else points = coins(d, d.Name == "Loco_Roue" and .7 or 1) end
					for _, p in ipairs(points) do voir(p, d.Name, (d.Name == "Rails" or d.Name:find("Helice")) and .25 or .15) end
				end
			elseif d:IsA("Highlight") then assert(d.DepthMode == "Enum.HighlightDepthMode.Occluded")
			elseif d:IsA("ParticleEmitter") then assert(d.Enabled == false, "débit continu")
			elseif d:IsA("Decal") and d.Transparency < .999 then
				tri = tri + 1
				local q, sol = d.Parent, d.Face == "Enum.NormalId.Top"
				for i = 0, 11 do
					local a = i / 12 * 2 * math.pi
					local nom = nomImage(d.Texture) -- (la nuit : là où elle est encore opaque au tiers)
					local l = (nom == "nuit" or nom == "semis") and .36 or .46
					local x, y = l * math.cos(a), l * math.sin(a)
					voir(q.CFrame * (sol and Vector3.new(q.Size.X * x, 0, q.Size.Z * y) or Vector3.new(q.Size.X * x, q.Size.Y * y, 0)), nomImage(d.Texture), .30)
				end
			end
		end
		if tri > mxTri then tTri = t end
		mxPieces, mxTri = math.max(mxPieces, pieces), math.max(mxTri, tri)
		-- 2. LE TRAIN NE TOUCHE JAMAIS LA VICTIME : distance de chaque coin de ses membres à la boîte de chaque voiture
		local vu = false
		for _, d in ipairs(modele:GetDescendants()) do
			if d:IsA("BasePart") and d.Transparency < .97 then
				vu = true
				for _, p in ipairs(coins(d)) do
					voir(p, d.Name, .45)
					if f.cfLoco and t >= C.SORT and t < C.DEDANS - .05 then
						local cars = { { f.cfLoco, 0, 9 } }
						for _, w in ipairs(f.voitures) do if w.cf then cars[#cars + 1] = { w.cf, w.r0, w.r0 + 7 } end end
						for _, c in ipairs(cars) do
							local q = c[1]:PointToObjectSpace(p) / f.kt
							local dx, dy, dz = math.abs(q.X) - 1.94, math.max(-q.Y, q.Y - 6.1), math.max(c[2] - q.Z, q.Z - c[3])
							local m = math.max(dx, dy, dz) * f.kt
							if t < C.DEDANS - .11 and m < frole then frole, tFrole = m, t end
							-- (les derniers 0,11 s, elle s'accroche au dernier wagon : c'est elle qui y entre)
							local main = d.Name:find("Hand") or d.Name:find("LowerArm")
							local max = c[2] == cars[#cars][2] and #cars > 1 and (t >= C.DEDANS - .11 and .75 or main and t >= C.SAUT + .05 and .6) or (main or d.Name == "Handle") and .25 or .15
							if m < -max then faute("CHOC : " .. d.Name .. " dans le train " .. (c[2] == 0 and "(loco)" or "(wagon)"), t, -m) end
						end
					end
				end
				if d.Name == "LowerTorso" then
					if torse and t < C.DEDANS - .01 then record(RECORDS, "saut", (d.Position - torse).Magnitude / pas) end
					torse = d.Position
				end
			end
		end
		if t >= C.ECLAT - 1e-6 and vu then bord.n, bord.t0, bord.t1 = bord.n + 1, bord.t0 or t, t end
		-- 3. pas de bouffée dans un mur
		for _, q in ipairs(PART) do
			local u = q.t / q.vie
			local r, tr = suite(q.e.Size, u) / 2 * .75, suite(q.e.Transparency, u)
			if tr < .90 and nomImage(q.e.Texture) ~= "etoile" then for _, x in ipairs({ Vector3.xAxis, -Vector3.xAxis, Vector3.zAxis, -Vector3.zAxis, Vector3.yAxis }) do voir(q.p + x * r, "particule " .. nomImage(q.e.Texture), .45) end end
		end
		mxPart = math.max(mxPart, #PART)
		if opt.photos and opt.photos[i] and t >= opt.photos[i] - 1e-6 then
			sorties[#sorties + 1] = photo(t, f.dossier, modele, f)
			i = i + 1
		end
		if t >= f.fin then break end
		tPrec = t
		HORLOGE = t + pas
		avancer(pas)
	end
	local reste = 0
	for _, q in ipairs(PART) do if suite(q.e.Transparency, q.t / q.vie) < .95 then reste = reste + 1 end end
	if not opt.coupe then
		for _, d in ipairs(modele:GetDescendants()) do if d:IsA("BasePart") or d:IsA("Decal") then assert(d.Transparency == 1, d.Name .. " encore visible à la fin") end end
		for _, d in ipairs(f.dossier:GetDescendants()) do if d:IsA("BasePart") or d:IsA("Decal") then assert(d.Transparency >= .995, d.Name .. " (effet) encore visible à la fin") end end
		f.dossier:Destroy() modele:Destroy()
		if reste > 0 then faute("particules visibles à la fin", f.fin, reste) end
	end
	arene:Destroy()
	local fuite = 0
	for o in pairs(MESURES.vivants) do if not avant[o] and o.ClassName ~= "Sound" then fuite = fuite + 1 end end
	if mxPieces > 45 then faute("plus de 45 pièces", 0, mxPieces) end
	if mxTri > 6000 then faute("plus de 6 000 triangles", tTri, mxTri) end
	if mxPart > 60 then faute("plus de 60 particules", 0, mxPart) end
	if not opt.coupe and bord.n * pas < .35 then faute("elle se montre trop peu à la fenêtre", bord.t0 or 0, bord.n * pas) end
	local l = {}
	for k, v in pairs(fautes) do l[#l + 1] = ("%s %.2f, %.2f-%.2f s"):format(k, v.fond, v.t0, v.t1) end
	table.sort(l)
	local cle = mode .. (opt.charge or 0)
	record(RECORDS.pieces, cle, mxPieces) record(RECORDS.triangles, cle, mxTri) record(RECORDS.particules, cle, mxPart) record(RECORDS.bulk, cle, MESURES.bulk)
	RECORDS.frole = math.min(RECORDS.frole, frole)
	record(RECORDS, "moyen", msTotal / math.max(n, 1)) record(RECORDS, "pire", msMax)
	if not opt.muet or #l > 0 or fuite > 0 then
		print(("%-32s %s  k %.2f  rayon %.1f  montée %.1f par tour  écarté de %.1f  sens %+d  allure %.0f -> %.0f studs/s%s"):format(opt.nom, f.court and "COURT" or "CIEL ", f.k, f.R, f.monte, f.decale.Magnitude, f.sens, f.va, f.vb,
			f.court and "" or ("  étoile à %.0f studs, courbe de %.0f, g %.1f"):format((f.etoile - f.oeil).Magnitude, f.table.long, f.g)))
		print(("    %d pièces, %d triangles au plus (à %.2f s), %d particules au plus, %d déplacées par image, %d rayons et %d blocs, %d tailles changées ; fuites %d ; module %.2f ms au départ (%d objets), %.3f ms par image, pire %.2f")
			:format(mxPieces, mxTri, tTri, mxPart, MESURES.bulk, rayons, blocs, MESURES.tailles, fuite, msDepart, auDepart, msTotal / math.max(n, 1), msMax))
		print(("    le train la frôle au plus à %.2f stud (à %.2f s) ; visible à la fenêtre de %.2f à %.2f s"):format(frole, tFrole, bord.t0 or 0, bord.t1 or 0))
		print("    contrôles : " .. (#l == 0 and "RIEN À SIGNALER" or table.concat(l, "\n                ")))
	end
	if opt.fichier then
		local h = assert(io.open(TMP .. "/" .. opt.fichier .. ".json", "w"))
		h:write('{"images":[' .. table.concat(sorties, ",\n") .. '],"boites":' .. js((function() local r = {} for _, b in ipairs(BOITES) do r[#r + 1] = { min = b[1], max = b[2], nom = b[3] } end return r end)())
			.. ',"tueur":' .. js(tueur) .. ',"camera":' .. js(workspace.CurrentCamera.CFrame.Position) .. ',"pivot":' .. js(f.pivot) .. ',"etoile":' .. js(f.etoile) .. ',"k":' .. f.k .. "}")
		h:close()
	end
	return #l == 0 and fuite == 0
end
