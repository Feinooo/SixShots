-- Le banc d'essai du LAST TRAIN : un R15 en blocs, des murs, le module joué image par image. Contrôle à CHAQUE image que rien de visible ne passe
-- derrière un mur, sous le sol ou au-dessus du plafond ; écrit les images demandées en JSON (pour etude.py).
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
local function photo(t, dossier, modele)
	local r = { t = t, pieces = {}, particules = {}, lumiere = 0 }
	local function ajoute(p)
		if p:IsA("BasePart") and p.Transparency < .995 then r.pieces[#r.pieces + 1] = { nom = p.Name, cf = p.CFrame, taille = p.Size, tr = p.Transparency, c = p.Color, neon = p.Material == "Enum.Material.Neon" } end
	end
	if modele.Parent then for _, d in ipairs(modele:GetDescendants()) do ajoute(d) end end
	for _, d in ipairs(dossier:GetDescendants()) do
		ajoute(d)
		if d:IsA("PointLight") then r.lumiere = d.Brightness r.lumPos = d.Parent.Position r.lumPortee = d.Range end
		if d:IsA("Highlight") then r.voile = { c = d.FillColor, tr = d.FillTransparency } end
		if d:IsA("Decal") and d.Transparency < .995 then -- (un rond de vapeur : une image sur une face d'une plaque invisible)
			r.images = r.images or {}
			table.insert(r.images, { cf = d.Parent.CFrame * (d.Face == "Enum.NormalId.Back" and CFrame.Angles(0, math.pi, 0) or CFrame.new()), taille = d.Parent.Size, tr = d.Transparency, c = d.Color3, im = "rond" })
		end
	end
	for _, q in ipairs(PART) do
		local u = q.t / q.vie
		r.particules[#r.particules + 1] = { p = q.p, s = math.max(suite(q.e.Size, u, q.k), 0), tr = suite(q.e.Transparency, u), c = teinte(q.e.Color, u), rot = q.rot, z = q.e.ZOffset, im = (q.e.Texture:find('80535389390886') or q.e.Texture == require(game:GetService('ReplicatedStorage').FinisherLastTrain).IMAGES.rond) and 'rond' or 'bouffee' }
	end
	return js(r)
end

---------------------------------------------------------------- une scène
-- opt : nom, serie, boites, victime, tueur (Vector3), camera, photos = { temps }, charge, coupe (temps d'interruption), fichier, pas, tourne
RECORDS = { pieces = {}, triangles = {}, particules = {}, bulk = {}, rayons = {}, membre = { fond = 0 }, relatif = 0, passage = 0 }
local function record(t, cle, v) t[cle] = math.max(t[cle] or 0, v) end
function JOUER(opt)
	BOITES = opt.boites or {}
	PART = {}
	HORLOGE = 0
	MESURES.emis, MESURES.rayons, MESURES.blocs, MESURES.bulk, MESURES.tailles, MESURES.sons = 0, 0, 0, 0, 0, {}
	local tueur = opt.tueur or Vector3.new(0, 3, 5.5)
	workspace.CurrentCamera.CFrame = CFrame.lookAt(opt.camera or (tueur + Vector3.new(0, 1.6, 0)), Vector3.new(0, 3, 0))
	local arene = Instance.new("Folder") arene.Name = "ArenaFinishers" arene.Parent = workspace
	local modele = victime(opt.victime or {})
	local fin = require(game:GetService("ReplicatedStorage").FinisherLastTrain)
	local avant = {}
	for o in pairs(MESURES.vivants) do avant[o] = true end
	local serie = opt.serie or 1
	local special = serie >= fin.SERIE_SPECIAL
	local C = special and fin.SPECIAL or fin.NORMAL
	local t0 = VRAI_TEMPS()
	local f = fin.demarrer(modele, Vector3.new(0, 3.4, 0), tueur, serie, arene, opt.charge or 0)
	local msDepart = (VRAI_TEMPS() - t0) * 1000
	assert(f, "demarrer a rendu nil")
	-- ÉQUITÉ : qui ne voit pas la victime n'a qu'une voie courte
	if opt.cachee then
		assert(f.portee == 4 and f.dd <= 4.001 and f.dg <= 4.001, "caméra derrière un mur, voie longue : " .. f.dg .. " / " .. f.dd)
		RECORDS.cachees = (RECORDS.cachees or 0) + 1
	elseif not f.bouche and not opt.camera and not opt.libre then assert(f.portee == C.PORTEE, "elle est en vue, voie courte") end
	for _, k in ipairs({ "t0", "vitesse", "maj", "fin", "dossier", "modele" }) do assert(f[k] ~= nil, "champ manquant : " .. k) end
	local rayons, blocs, auDepart = MESURES.rayons, MESURES.blocs, #f.dossier:GetDescendants()
	local fautes, dejaDedans, sorties = {}, {}, {}
	local mxPart, mxPieces, mxTri, i, tPrec = 0, 0, 0, 1, 0
	local pas = opt.pas or 1 / 60
	local msMax, msTotal, n = 0, 0, 0
	local sPrec, contact, relatif, dedansTrain = nil, nil, nil, 0
	local fenetre = { n = 0 }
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
		-- 1. RIEN DERRIÈRE UN MUR
		local function voir(p, quoi, tol)
			local b, fond = dedans(p, 0)
			if not b then return end
			local nom = quoi .. " / " .. b
			-- (au moment du kill, une main peut déjà être dans le mur : ça ne vient pas de nous ; on tolère alors 0,3 stud de plus)
			if t == 0 then dejaDedans[nom] = math.max(dejaDedans[nom] or 0, fond) end
			if fond <= tol or (dejaDedans[nom] and fond <= dejaDedans[nom] + 0.3) then return end
			faute(nom, t, fond)
		end
		local voie = f.voie:Inverse()
		local pieces, tri = 0, 0
		local corpsVu, sTorse = false, nil
		for _, d in ipairs(f.dossier:GetDescendants()) do
			if d:IsA("BasePart") then
				assert(d.Anchored and not d.CanCollide and not d.CanQuery and not d.CanTouch and not d.CastShadow, d.Name .. " : pas inerte")
				pieces = pieces + 1
				if d.Transparency < .999 then
					tri = tri + TRIANGLES[d.Name]
					local op = 1 - d.Transparency
					-- ÉQUITÉ : les wagons à 0,22 (leurs traits à 0,45) ; la locomotive pleine seulement si elle passe assez vite
					if (d.Name:find("Wagon_") or d.Name:find("Queue_")) and op > ((d.Name:find("Corps") or d.Name:find("Vitre")) and .2201 or d.Name:find("Traits") and .4501 or 1) then faute("OPACITÉ " .. d.Name, t, op) end
					if d.Name == "Traverse" and op > .4501 then faute("OPACITÉ " .. d.Name, t, op) end
					if d.Name:find("^Loco_") and (d.Name:find("Corps") or d.Name:find("Laiton") or d.Name:find("Vitre")) and op > .4501 then
						local passe = 8 * f.k / f.v
						RECORDS.passe = math.max(RECORDS.passe or 0, passe)
						if passe > .1202 then faute("LOCOMOTIVE PLEINE ET LENTE", t, passe) end
					end
					local volant = d.Name == "Loco_Roue"
					for _, p in ipairs(coins(d, volant and .7 or 1)) do
						voir(p, d.Name, (d.Name == "Rails" or d.Name == "Traverse") and .12 or .06)
						-- 2. RIEN HORS DES DEUX RONDS (le rond lui-même, épais, dépasse un peu de son plan)
						local s = -(voie * p).Z
						local dehors = math.max(s - f.dd, -f.dg - s)
						if dehors > (d.Name == "Traverse" and .25 or .03) then faute("HORS DES RONDS " .. d.Name, t, dehors) end
					end
				end
			elseif d:IsA("Highlight") then assert(d.DepthMode == "Enum.HighlightDepthMode.Occluded")
			elseif d:IsA("ParticleEmitter") then assert(d.Enabled == false, "débit continu")
			elseif d:IsA("Decal") then
				if d.Transparency < .999 then -- (le tour de la couronne : là où l'image s'arrête)
					tri = tri + 1
					if 1 - d.Transparency > .63 then faute("OPACITÉ rond", t, 1 - d.Transparency) end
					local q = d.Parent
					for i = 0, 11 do
						local a = i / 12 * 2 * math.pi
						voir(q.CFrame * Vector3.new(q.Size.X / 2 * .93 * math.cos(a), q.Size.Y / 2 * .93 * math.sin(a), 0), "rond", .06)
					end
				end
			end
		end
		mxPieces, mxTri = math.max(mxPieces, pieces), math.max(mxTri, tri)
		local tete = f.tete(t)
		local train = not f.bouche and tete > -f.dg and t < f.tFin
		local bas, pire = nil, 0
		for _, d in ipairs(modele:GetDescendants()) do
			if d:IsA("BasePart") and d.Transparency < .97 then
				corpsVu = true
				for _, p in ipairs(coins(d)) do
					voir(p, d.Name, .45)
					-- 3. AUCUN CHOC : tant qu'elle n'est pas à bord, rien d'elle n'est dans la section de la locomotive
					if train and not (special and t > C.TRAIN - .051) then
						local q = voie * p
						local a = (tete + q.Z) / f.k -- (distance derrière la pointe du train, en studs du modèle)
						local h, x = (q.Y - f.rail) / f.k, math.abs(q.X) / f.k / f.kw
						local toit = a < 0 and -1 or a < 1.25 and .42 + .80 * a / 1.25 or a < 2.95 and 1.50 or a < 9 and 4.2 or -1
						local large = a < 1.25 and .2 + 1.3 * a / 1.25 or a < 2.95 and 1.7 or 1.1
						if x < large and h < toit then pire = math.max(pire, math.min(toit - h, a) * f.k) end
					end
				end
				if d.Name == "LowerTorso" then sTorse = -(voie * d.Position).Z end
			end
		end
		if pire > 0 then dedansTrain = math.max(dedansTrain, pire) if pire > .42 then faute("CHOC : elle est dans la locomotive", t, pire) end end
		if not special and not f.bouche and sTorse then
			local siege = tete - f.recul
			if t > .4 and siege - sTorse > .06 then faute("le siège la dépasse", t, siege - sTorse) end
			if sPrec and not contact and sTorse - siege < .03 and t > .5 then
				contact = t
				relatif = ((siege - sPrec[2]) - (sTorse - sPrec[1])) / pas
			end
			sPrec = { sTorse, siege }
		end
		if special and not f.bouche and corpsVu and t > C.TRAIN then
			fenetre.n = fenetre.n + 1
			fenetre.t0 = fenetre.t0 or t
			fenetre.t1 = t
		end
		-- 4. pas de bouffée dans un mur (une image qui traverse un mur est coupée net, mais de l'autre côté on la verrait)
		for _, q in ipairs(PART) do
			local u = q.t / q.vie
			local r, tr = suite(q.e.Size, u) / 2 * .8, suite(q.e.Transparency, u)
			if tr < .93 then
				for _, x in ipairs({ Vector3.xAxis, -Vector3.xAxis, Vector3.zAxis, -Vector3.zAxis, Vector3.yAxis }) do voir(q.p + x * r, "bouffée", .35) end
			end
		end
		mxPart = math.max(mxPart, #PART)
		if opt.photos and opt.photos[i] and t >= opt.photos[i] - 1e-6 then
			sorties[#sorties + 1] = photo(t, f.dossier, modele)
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
	local fuite = 0
	for o in pairs(MESURES.vivants) do if not avant[o] and o.ClassName ~= "Sound" then fuite = fuite + 1 end end
	local l = {}
	for k, v in pairs(fautes) do l[#l + 1] = ("%s %.2f, %.2f-%.2f s"):format(k, v.fond, v.t0, v.t1) end
	table.sort(l)
	local cle = (special and "special" or "normal") .. (opt.charge or 0)
	record(RECORDS.pieces, cle, mxPieces) record(RECORDS.triangles, cle, mxTri) record(RECORDS.particules, cle, mxPart)
	record(RECORDS.bulk, cle, MESURES.bulk) record(RECORDS.rayons, cle, rayons + blocs)
	RECORDS.passage = math.max(RECORDS.passage, dedansTrain)
	if relatif then RECORDS.relatif = math.max(RECORDS.relatif, math.abs(relatif)) end
	if not opt.muet or #l > 0 or fuite > 0 then
		print(("%-30s %s  voie %+3d°  gauche %.1f  droite %.1f  derrière %.2f  échelle %.2f x %.2f  %.0f studs/s%s"):format(opt.nom, special and "END OF THE LINE" or "ALL ABOARD", f.angle, f.dg, f.dd, (f.origine - f.centre):Dot(f.voie.RightVector) * -1, f.k, f.kw, f.v, f.bouche and "  PAS DE TRAIN" or f.pleine and "" or "  (lente, translucide)"))
		print(("    %d pièces, %d triangles affichés au plus, %d bouffées au plus (%d à la fin), %d déplacées par image, %d rayons et %d blocs au départ, %d tailles changées ; fuites %d ; module %.2f ms au départ (%d objets), %.3f ms par image, pire %.2f")
			:format(mxPieces, mxTri, mxPart, reste, MESURES.bulk, rayons, blocs, MESURES.tailles, fuite, msDepart, auDepart, msTotal / math.max(n, 1), msMax))
		if contact then print(("    le siège la rejoint à %.3f s, à %.1f studs/s d'écart ; pénétration avant le contact %.2f stud"):format(contact, relatif, dedansTrain)) end
		if fenetre.t0 then print(("    à la fenêtre de %.3f à %.3f s (%d images) ; sortie du train %.2f s, dernier wagon rentré à %.2f s"):format(fenetre.t0, fenetre.t1, fenetre.n, f.tSort, f.tFin)) end
		print("    contrôles : " .. (#l == 0 and "RIEN À SIGNALER" or table.concat(l, "\n                ")))
	end
	if opt.fichier then
		local h = assert(io.open(opt.fichier, "w"))
		h:write('{"images":[' .. table.concat(sorties, ",\n") .. '],"boites":' .. js((function() local r = {} for _, b in ipairs(BOITES) do r[#r + 1] = { min = b[1], max = b[2], nom = b[3] } end return r end)()) .. ',"tueur":' .. js(tueur) .. ',"voie":' .. js(f.voie) .. "}")
		h:close()
	end
	return #l == 0 and fuite == 0
end
