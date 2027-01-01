-- Le banc d'essai de ONE WAY TICKET (la victime, les particules et le contrôle des murs viennent du banc du LAST TRAIN du couteau) : un R15 en blocs,
-- des murs, le module joué image par image. Contrôle à CHAQUE image : rien de visible derrière un mur, sous le sol, au-dessus du plafond ; le budget ;
-- et combien de temps un adversaire reste caché. Écrit les images demandées en JSON (pour etude.py).
local C3 = function(r, g, b) local k = 1 / 255 return Color3.new(r * k, g * k, b * k) end
local function lerp(a, b, t) return a + (b - a) * t end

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
local function photo(t, dossier, modele, f)
	local r = { t = t, pieces = {}, particules = {}, images = {}, lumiere = 0 }
	local function ajoute(p, corps)
		if p:IsA("BasePart") and p.Transparency < .995 then
			r.pieces[#r.pieces + 1] = { nom = p.Name, cf = p.CFrame, taille = p.Size, tr = p.Transparency, c = p.Color, neon = false, corps = corps, tex = p:IsA("MeshPart") and p.TextureID ~= "" }
		end
	end
	if modele.Parent then for _, d in ipairs(modele:GetDescendants()) do ajoute(d, true) end end
	for _, d in ipairs(dossier:GetDescendants()) do
		ajoute(d, false)
		if d:IsA("PointLight") then r.lumiere = d.Brightness r.lumPos = d.Parent.Position end
		if d:IsA("Highlight") then r.contour = d.OutlineTransparency end
		if d:IsA("Decal") and d.Transparency < .995 then table.insert(r.images, { cf = d.Parent.CFrame, taille = d.Parent.Size, tr = d.Transparency, c = d.Color3, im = "visage" }) end
	end
	r.visage = #r.images > 0
	for _, q in ipairs(PART) do
		local u = q.t / q.vie
		r.particules[#r.particules + 1] = { p = q.p, v = q.v, s = math.max(suite(q.e.Size, u, q.k), 0), tr = suite(q.e.Transparency, u), c = teinte(q.e.Color, u), rot = q.rot, z = q.e.ZOffset, im = q.e.Texture:find("souffle") and "souffle" or "bouffee" }
	end
	return js(r)
end

---------------------------------------------------------------- une scène
-- opt : nom, serie, boites, victime, tueur, camera, photos = { temps }, charge, coupe (temps d'interruption), fichier, pas, adversaire (t -> position)
RECORDS = { cache = 0 }
local function record(cle, v) RECORDS[cle] = math.max(RECORDS[cle] or 0, v) end
local function segmentCache(f, oeil, p) -- (l'opacité de ce que le billet met entre l'oeil et ce point)
	for i = 1, 9 do
		local e = f.bandes[i]
		if e.p.Transparency < .999 then
			local c, s = e.p.CFrame, e.p.Size
			local a, b = c:PointToObjectSpace(oeil), c:PointToObjectSpace(p)
			local S = e.g.rel.Rotation -- (ses axes à lui : on cherche le plus mince)
			local axe = s.X <= s.Y and s.X <= s.Z and "X" or s.Y <= s.Z and "Y" or "Z"
			if a[axe] * b[axe] < 0 then
				local q = a:Lerp(b, a[axe] / (a[axe] - b[axe]))
				if (axe == "X" or math.abs(q.X) < s.X / 2) and (axe == "Y" or math.abs(q.Y) < s.Y / 2) and (axe == "Z" or math.abs(q.Z) < s.Z / 2) then return 1 - e.p.Transparency end
			end
		end
	end
	return 0
end
function JOUER(opt)
	BOITES = opt.boites or {}
	PART = {}
	HORLOGE = opt.depart or 0
	MESURES.emis, MESURES.rayons, MESURES.blocs, MESURES.bulk, MESURES.tailles, MESURES.sons = 0, 0, 0, 0, 0, {}
	local tueur = opt.tueur or Vector3.new(0, 3, 14)
	workspace.CurrentCamera.CFrame = CFrame.lookAt(opt.camera or (tueur + Vector3.new(0, 1.6, 0)), Vector3.new(0, 3, 0))
	local arene = Instance.new("Folder") arene.Name = "ArenaFinishers" arene.Parent = workspace
	local modele = victime(opt.victime or {})
	local bots, autre
	if opt.adversaire then
		bots = Instance.new("Folder") bots.Name = "ArenaBots" bots.Parent = workspace
		autre = Instance.new("Model") autre.Parent = bots
		local r = Instance.new("Part") r.Name = "HumanoidRootPart" r.Parent = autre
		local u = Instance.new("Part") u.Name = "UpperTorso" u.Transparency = opt.invisible and 1 or 0 u.Parent = autre -- (invisible : la victime d'une mort prédite)
		Instance.new("Humanoid").Parent = autre
	end
	local mod = require(game:GetService("ReplicatedStorage").FinisherSheriffLastTrain)
	local avant = {}
	for o in pairs(MESURES.vivants) do avant[o] = true end
	local C = mod.NORMAL
	local c0 = VRAI_TEMPS()
	local f = mod.demarrer(modele, Vector3.new(0, 3.4, 0), tueur, opt.serie or 1, arene, opt.charge or 0)
	local msDepart = (VRAI_TEMPS() - c0) * 1000
	assert(f, "demarrer a rendu nil")
	for _, k in ipairs({ "t0", "vitesse", "maj", "fin", "dossier", "modele" }) do assert(f[k] ~= nil, "champ manquant : " .. k) end
	local rayons, blocs, auDepart = MESURES.rayons, MESURES.blocs, #f.dossier:GetDescendants()
	local fautes, dejaDedans, sorties = {}, {}, {}
	local mxPart, mxPieces, mxTri, i, tPrec = 0, 0, 0, 1, 0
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
		if t <= .11 then rayons, blocs, auDepart = MESURES.rayons, MESURES.blocs, math.max(auDepart, #f.dossier:GetDescendants()) end -- (le départ est étalé)
		msMax, msTotal, n = math.max(msMax, ms), msTotal + ms, n + 1
		-- 1. RIEN DERRIÈRE UN MUR
		local function voir(p, quoi, tol)
			local b, fond = dedans(p, 0)
			if not b then return end
			local nom = quoi .. " / " .. b
			if t == 0 then dejaDedans[nom] = math.max(dejaDedans[nom] or 0, fond) end
			if fond <= tol or (dejaDedans[nom] and fond <= dejaDedans[nom] + 0.3) then return end
			faute(nom, t, fond)
		end
		local pieces, tri, lumieres = 0, 0, 0
		for _, d in ipairs(f.dossier:GetDescendants()) do
			if d:IsA("BasePart") then
				assert(d.Anchored and not d.CanCollide and not d.CanQuery and not d.CanTouch and not d.CastShadow, d.Name .. " : pas inerte")
				pieces = pieces + 1
				if d.Transparency < .999 then
					tri = tri + assert(TRIANGLES[d.Name], d.Name)
					for _, p in ipairs(coins(d, d.Name:find("Pince") and .85 or 1)) do voir(p, d.Name, d.Name:find("Pince") and .22 or d.Name:find("Confetti") and .10 or .06) end -- (la pince : les coins de sa boîte sont vides, il n’y a pas de métal là)
				end
			elseif d:IsA("Highlight") then assert(d.DepthMode == "Enum.HighlightDepthMode.Occluded" and d.FillTransparency == 1)
			elseif d:IsA("PointLight") then lumieres = lumieres + 1 assert(not d.Shadows)
			elseif d:IsA("ParticleEmitter") then assert(d.Enabled == false, "débit continu") end
		end
		assert(lumieres <= 1, "deux lumières")
		mxPieces, mxTri = math.max(mxPieces, pieces), math.max(mxTri, tri)
		for _, d in ipairs(modele:GetDescendants()) do
			if d:IsA("BasePart") and d.Transparency < .97 then
				for _, p in ipairs(coins(d)) do voir(p, d.Name, t < C.ECLAT and .45 or .06) end
			end
		end
		for _, q in ipairs(PART) do
			local u = q.t / q.vie
			local r, tr = suite(q.e.Size, u) / 2 * .8, suite(q.e.Transparency, u)
			if tr < .93 then
				if q.e.Texture:find("souffle") then r = .05 end
				for _, x in ipairs({ Vector3.xAxis, -Vector3.xAxis, Vector3.zAxis, -Vector3.zAxis, Vector3.yAxis }) do voir(q.p + x * r, "bouffée", .35) end
			end
		end
		-- 2. ÉQUITÉ : combien de temps un adversaire est-il caché à plus de la moitié (tête ou torse) ?
		if autre and not f.bouche then
			local oeil, p = workspace.CurrentCamera.CFrame.Position, autre.HumanoidRootPart.Position
			local op = 1
			for _, q in ipairs({ p + Vector3.yAxis * 1.5, p }) do
				if not workspace:Raycast(oeil, q - oeil, {}) then op = math.min(op, segmentCache(f, oeil, q)) end -- (celui qu'un mur cache ne compte pas)
			end
			if workspace:Raycast(oeil, p + Vector3.yAxis * 1.5 - oeil, {}) and workspace:Raycast(oeil, p - oeil, {}) then op = 0 end
			if op > .5 then cacheDepuis = cacheDepuis or t cacheMax = math.max(cacheMax, t - cacheDepuis + pas) else cacheDepuis = nil end
			if opt.trahit then assert(f.fantome == 0, "le billet trahit un adversaire caché par un mur") end
			if opt.invisible then assert(f.fantome == 0, "le billet s'efface devant la victime elle-même (mort prédite)") cacheDepuis, cacheMax = nil, 0 end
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
	local reste = #PART
	if not opt.coupe then
		for _, d in ipairs(modele:GetDescendants()) do if d:IsA("BasePart") or d:IsA("Decal") then assert(d.Transparency == 1, d.Name .. " encore visible à la fin") end end
		for _, d in ipairs(f.dossier:GetDescendants()) do if d:IsA("BasePart") or d:IsA("Decal") then assert(d.Transparency == 1, d.Name .. " (effet) encore visible à la fin") end end
		f.dossier:Destroy() modele:Destroy()
	end
	arene:Destroy()
	if bots then bots:Destroy() end
	local fuite = 0
	for o in pairs(MESURES.vivants) do if not avant[o] and o.ClassName ~= "Sound" then fuite = fuite + 1 end end
	if mxPieces > 45 then faute("BUDGET pièces", 0, mxPieces) end
	if mxTri > 6000 then faute("BUDGET triangles", 0, mxTri) end
	if mxPart > 60 then faute("BUDGET particules", 0, mxPart) end
	if cacheMax > .25 then faute("ADVERSAIRE CACHÉ", 0, cacheMax) end
	if reste > 0 and not opt.coupe then faute("bouffées à la fin", 0, reste) end
	local l = {}
	for k, v in pairs(fautes) do l[#l + 1] = ("%s %.2f, %.2f-%.2f s"):format(k, v.fond, v.t0, v.t1) end
	table.sort(l)
	local cle = "charge" .. math.min(opt.charge or 0, 3)
	record("pieces" .. cle, mxPieces) record("triangles" .. cle, mxTri) record("particules" .. cle, mxPart) record("bulk" .. cle, MESURES.bulk) record("rayons" .. cle, rayons + blocs)
	record("cache", cacheMax) record("tailles", MESURES.tailles)
	if f.bouche then RECORDS.bouches = (RECORDS.bouches or 0) + 1 elseif not f.pince then RECORDS.sansPince = (RECORDS.sansPince or 0) + 1 end
	if not f.bouche then RECORDS.kMin = math.min(RECORDS.kMin or 9, f.k) end
	if not opt.muet or #l > 0 or fuite > 0 then
		if f.bouche then print(("%-32s PAS DE BILLET (une bouffée)"):format(opt.nom))
		else print(("%-32s billet x %.2f, à %.2f derrière elle, fond %.2f, gravure x %.2f, pince %s, envol %.1f / %.1f / %.1f réduit à %.2f"):format(opt.nom, f.k, f.recul, f.fond, f.echelle, f.pince and ("x %.2f %s"):format(f.pince.k, f.sens > 0 and "à droite" or "à gauche") or "AUCUNE", f.vol.X, f.vol.Y, f.vol.Z, f.petit)) end
		print(("    %d pièces, %d triangles, %d bouffées (%d à la fin), %d déplacées par image, %d rayons et %d blocs au départ, %d tailles changées ; fuites %d ; %.2f ms au départ (%d objets), %.3f ms par image, pire %.2f%s")
			:format(mxPieces, mxTri, mxPart, reste, MESURES.bulk, rayons, blocs, MESURES.tailles, fuite, msDepart, auDepart, msTotal / math.max(n, 1), msMax, autre and (" ; adversaire caché %.3f s"):format(cacheMax) or ""))
		print("    contrôles : " .. (#l == 0 and "RIEN À SIGNALER" or table.concat(l, "\n                ")))
	end
	if opt.fichier then
		local h = assert(io.open(opt.fichier, "w"))
		h:write('{"images":[' .. table.concat(sorties, ",\n") .. '],"boites":' .. js((function() local r = {} for _, b in ipairs(BOITES) do r[#r + 1] = { min = b[1], max = b[2], nom = b[3] } end return r end)()) .. ',"tueur":' .. js(tueur) .. "}")
		h:close()
	end
	return #l == 0 and fuite == 0
end

-- QUATRE KILLS EN DEUX SECONDES : tous à la fois, comme Finishers les lance (charge = combien sont déjà en cours)
function RAFALE()
	BOITES, PART, HORLOGE = { { Vector3.new(-60, -4, -60), Vector3.new(60, 0, 60), "sol" } }, {}, 0
	workspace.CurrentCamera.CFrame = CFrame.lookAt(Vector3.new(0, 4.6, 14), Vector3.new(0, 3, 0))
	local mod = require(game:GetService("ReplicatedStorage").FinisherSheriffLastTrain)
	local arene = Instance.new("Folder") arene.Parent = workspace
	local actifs, n, mx = {}, 0, { pieces = 0, tri = 0, part = 0, ms = 0, ensemble = 0 }
	while HORLOGE < 4.2 do
		if n < 4 and HORLOGE >= n * .6 then
			local m = victime({ lacet = math.pi, pos = Vector3.new(n * 7 - 10, 0, -2 * n) })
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
		avancer(1 / 60)
	end
	assert(#arene:GetChildren() == 0, "il reste quelque chose")
	arene:Destroy()
	print(("quatre kills en deux secondes : %d à la fois ; en tout %d pièces, %d triangles, %d bouffées, %.1f ms par image au pire (LuaJIT)"):format(mx.ensemble, mx.pieces, mx.tri, mx.part, mx.ms))
end
