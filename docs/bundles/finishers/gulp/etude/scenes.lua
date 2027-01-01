-- Le banc d'essai de GULP : un R15 en blocs, des murs, le module joué image par image. Contrôle à CHAQUE image que rien de visible ne passe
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
	local eL, eH = (opt.echelle or { 1, 1 })[1], (opt.echelle or { 1, 1 })[2]
	local function ech(v) return { v[1] * eL, v[2] * eH, v[3] * eL } end
	if opt.echelle then racine = racine + Vector3.new(0, 2.72 * (eH - 1), 0) end
	local P = { LowerTorso = piece(m, "LowerTorso", Vector3.new(2 * eL, .4 * eH, eL), racine, BASC) }
	piece(m, "HumanoidRootPart", Vector3.new(2, 2, 1), racine * CFrame.new(0, 1, 0), PEAU).Transparency = 1
	for _, r in ipairs(RIG) do
		local a, b = CFrame.new(unpack(ech(r[5]))), CFrame.new(unpack(ech(r[6])))
		local par = P[r[2]]
		local cf = par.CFrame * a * CFrame.Angles(depart[r[3]] or 0, 0, 0) * b:Inverse()
		P[r[1]] = piece(m, r[1], Vector3.new(unpack(ech(r[4]))), cf, r[7])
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
---------------------------------------------------------------- les images d'étude
local NOMS_IMAGES = nil
local function nomImage(id)
	if not NOMS_IMAGES then
		NOMS_IMAGES = {}
		for k, v in pairs(require(game:GetService("ReplicatedStorage").FinisherSheriffBigCatch).IMAGES) do NOMS_IMAGES[v] = k end
	end
	return NOMS_IMAGES[id] or "cercle"
end
local function photo(t, dossier, modele)
	local r = { t = t, pieces = {}, particules = {}, images = {} }
	local function ajoute(p)
		if p:IsA("BasePart") and p.Transparency < .995 then r.pieces[#r.pieces + 1] = { nom = p.Name, cf = p.CFrame, taille = p.Size, tr = p.Transparency, c = p.Color } end
	end
	if modele.Parent then for _, d in ipairs(modele:GetDescendants()) do ajoute(d) end end
	for _, d in ipairs(dossier:GetDescendants()) do
		ajoute(d)
		if d:IsA("Decal") and d.Transparency < .995 then
			table.insert(r.images, { cf = d.Parent.CFrame, taille = d.Parent.Size, tr = d.Transparency, c = d.Color3, im = nomImage(d.Texture) })
		end
	end
	for _, q in ipairs(PART) do
		local u = q.t / q.vie
		r.particules[#r.particules + 1] = { p = q.p, v = q.v, s = math.max(suite(q.e.Size, u, q.k), 0), tr = suite(q.e.Transparency, u), c = teinte(q.e.Color, u), rot = q.rot, z = q.e.ZOffset,
			file = q.e.Orientation == "Enum.ParticleOrientation.VelocityParallel", im = nomImage(q.e.Texture) }
	end
	return js(r)
end

---------------------------------------------------------------- une scène, contrôlée à chaque image
-- opt : nom, boites, victime, tueur (Vector3), camera, photos = { temps }, charge, coupe (temps d'interruption), fichier, pas, muet
RECORDS = { pieces = {}, triangles = {}, particules = {}, bulk = {}, rayons = {}, ms = {}, modes = {} }
local function record(t, cle, v) t[cle] = math.max(t[cle] or 0, v) end
local function dedans(p)
	for _, b in ipairs(BOITES) do
		local fond = math.min(p.X - b[1].X, b[2].X - p.X, p.Y - b[1].Y, b[2].Y - p.Y, p.Z - b[1].Z, b[2].Z - p.Z)
		if fond > 0 then return b[3], fond end
	end
	return nil
end
function JOUER(opt)
	BOITES = opt.boites or {}
	PART = {}
	HORLOGE = 0
	MESURES.emis, MESURES.rayons, MESURES.blocs, MESURES.bulk, MESURES.tailles, MESURES.sons = 0, 0, 0, 0, 0, {}
	local tueur = opt.tueur or Vector3.new(0, 3, 14)
	local pv = (opt.victime or {}).pos or Vector3.zero
	workspace.CurrentCamera.CFrame = CFrame.lookAt(opt.camera or (tueur + Vector3.new(0, 1.6, 0)), pv + Vector3.new(0.01, 3, 0))
	local arene = Instance.new("Folder") arene.Name = "ArenaFinishers" arene.Parent = workspace
	local modele = VICTIME(opt.victime or {})
	local fin = require(game:GetService("ReplicatedStorage").FinisherSheriffBigCatch)
	local C = fin.NORMAL
	local avant = {}
	for o in pairs(MESURES.vivants) do avant[o] = true end
	local t0 = VRAI_TEMPS()
	local f = fin.demarrer(modele, pv + Vector3.new(0, 3.4, 0), tueur, opt.serie or 1, arene, opt.charge or 0)
	local msDepart = (VRAI_TEMPS() - t0) * 1000
	assert(f, "demarrer a rendu nil")
	for _, k in ipairs({ "t0", "vitesse", "maj", "fin", "dossier", "modele" }) do assert(f[k] ~= nil, "champ manquant : " .. k) end
	local rayons, blocs = MESURES.rayons, MESURES.blocs
	local fautes, deja, sorties = {}, {}, {}
	local mxPart, mxPieces, mxTri, i, tPrec = 0, 0, 0, 1, 0
	local pas = opt.pas or 1 / 60
	local msMax, msTotal, n = 0, 0, 0
	local plafonne = math.huge
	for _, b in ipairs(BOITES) do if b[3] == "plafond" then plafonne = b[1].Y end end
	local function faute(nom, t, fond)
		local x = fautes[nom] or { t0 = t, fond = 0 }
		x.t1, x.fond = t, math.max(x.fond, fond or 0)
		fautes[nom] = x
	end
	if opt.cachee then assert(f.vertical, "caméra derrière un mur : il devait rester sur place") end
	if opt.attendu then assert(opt.attendu == (f.vertical and "puits" or "arche"), "attendu : " .. opt.attendu) end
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
		-- 1. RIEN DANS UN MUR, AU-DESSUS DU PLAFOND, SOUS UN PLANCHER CREUX
		local function voir(p, quoi, tol, solPermis)
			local b, fond = dedans(p)
			if b and not (solPermis and (b == "sol" or b == "plancher")) then
				local nom = quoi .. " / " .. b
				if t == 0 then deja[nom] = math.max(deja[nom] or 0, fond) end -- (au moment du kill, une main peut déjà être dans le mur)
				if fond > tol and not (deja[nom] and fond <= deja[nom] + .3) then faute(nom, t, fond) end
			end
			if f.rogne and p.Y < f.ySurface - (f.flottant and 1.75 or 1.02) and solPermis then faute(quoi .. " SOUS L'EAU", t, f.ySurface - p.Y) end
		end
		local pieces, tri, leurre = 0, 0, 0
		for _, d in ipairs(f.dossier:GetDescendants()) do
			if d:IsA("BasePart") then
				assert(d.Anchored and not d.CanCollide and not d.CanQuery and not d.CanTouch and not d.CastShadow, d.Name .. " : pas inerte")
				pieces = pieces + 1
				if d.Transparency < .999 then
					tri = tri + (TRIANGLES[d.Name] or 0)
					local l = POINTS[d.Name]
					if d.Name ~= "Ombre" then leurre = leurre + 1 end
					for _, p in ipairs(l) do voir(d.CFrame * (p * d.Size), d.Name, d.Name:find("Nageoire") and .25 or .10, true) end
				end
			elseif d:IsA("ParticleEmitter") then assert(d.Enabled == false, "débit continu")
			elseif d:IsA("Decal") and d.Transparency < .999 then
				tri = tri + 2
				local q = d.Parent
				for i = 0, 11 do
					local a = i / 12 * 2 * math.pi
					local p = q.CFrame * Vector3.new(q.Size.X / 2 * .95 * math.cos(a), 0, q.Size.Z / 2 * .95 * math.sin(a))
					voir(p, "rond", .10)
					if not f.flottant and t > .1 and not (f.vertical) then -- (le rond repose sur quelque chose)
						local s = workspace:Raycast(p + Vector3.new(0, .1, 0), Vector3.new(0, -.6, 0), {})
						if not s then faute("ROND DANS LE VIDE", t, 0) end
					end
				end
			elseif d:IsA("Light") or d:IsA("Highlight") then error("ni lumière ni voile") end
		end
		mxPieces, mxTri = math.max(mxPieces, pieces), math.max(mxTri, tri)
		-- 2. LA VICTIME : pas dans un mur, entière jusqu'au CLAC, invisible après
		for _, d in ipairs(modele:GetDescendants()) do
			if d:IsA("BasePart") and d.Transparency < .97 then
				if t >= C.CLAC then faute("VICTIME ENCORE LÀ", t, 0) end
				local S = d.Size
				for x = -1, 1, 2 do for y = -1, 1, 2 do for z = -1, 1, 2 do voir(d.CFrame * Vector3.new(S.X / 2 * x * .8, S.Y / 2 * y * .8, S.Z / 2 * z * .8), d.Name, .45) end end end
			end
		end
		-- 3. les gouttes ne traversent pas un mur
		for _, q in ipairs(PART) do
			if suite(q.e.Transparency, q.t / q.vie) < .93 and q.e.Texture ~= fin.IMAGES.clac then
				local b, fond = dedans(q.p)
				if b and b ~= "sol" and b ~= "plancher" and fond > .35 then faute("goutte / " .. b, t, fond) end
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
		AVANCER(pas)
	end
	if not opt.coupe then
		for _, d in ipairs(modele:GetDescendants()) do if d:IsA("BasePart") or d:IsA("Decal") then assert(d.Transparency == 1, d.Name .. " encore visible à la fin") end end
		for _, d in ipairs(f.dossier:GetDescendants()) do if d:IsA("BasePart") or d:IsA("Decal") then assert(d.Transparency > .99, d.Name .. " (effet) encore visible à la fin") end end
		assert(#PART == 0, #PART .. " particules encore là à la fin")
		f.dossier:Destroy() modele:Destroy()
	end
	arene:Destroy()
	local fuite = 0
	for o in pairs(MESURES.vivants) do if not avant[o] and o.ClassName ~= "Sound" then fuite = fuite + 1 end end
	local l = {}
	for k, v in pairs(fautes) do l[#l + 1] = ("%s %.2f, %.2f-%.2f s"):format(k, v.fond, v.t0, v.t1) end
	table.sort(l)
	local cle = "charge" .. (opt.charge or 0)
	record(RECORDS.pieces, cle, mxPieces) record(RECORDS.triangles, cle, mxTri) record(RECORDS.particules, cle, mxPart)
	record(RECORDS.bulk, cle, MESURES.bulk) record(RECORDS.rayons, cle, rayons + blocs) record(RECORDS.ms, cle, msTotal / n)
	local mode = f.vertical and "puits" or "arche"
	RECORDS.modes[mode] = (RECORDS.modes[mode] or 0) + 1
	if not opt.muet or #l > 0 or fuite > 0 then
		local a = f.vertical and "PUITS" or ("arche %+4.0f°"):format(math.deg(math.atan2(f.sens:Dot(f.away), f.sens:Dot(f.cote))))
		print(("%-32s %s  taille %.2f (%.1f studs)  ronds %.1f  longueur %.1f  gueule %.1f  étiquettes%s%s"):format(opt.nom, a, f.k, f.k * 9, f.r, f.longueur, f.gueule, f.flottant and " FLOTTANT" or "", f.rogne and " ROGNÉ" or ""))
		print(("    %d pièces, %d triangles affichés au plus, %d particules, %d déplacées par image, %d rayons et %d blocs au départ, %d tailles changées ; fuites %d ; module %.2f ms au départ, %.3f ms par image, pire %.2f")
			:format(mxPieces, mxTri, mxPart, MESURES.bulk, rayons, blocs, MESURES.tailles, fuite, msDepart, msTotal / n, msMax))
		print("    contrôles : " .. (#l == 0 and "RIEN À SIGNALER" or table.concat(l, "\n                ")))
	end
	if opt.fichier then
		local h = assert(io.open(opt.fichier, "w"))
		h:write('{"images":[' .. table.concat(sorties, ",\n") .. '],"boites":' .. js((function() local r = {} for _, b in ipairs(BOITES) do r[#r + 1] = { min = b[1], max = b[2], nom = b[3] } end return r end)())
			.. ',"tueur":' .. js(tueur) .. ',"camera":' .. js(workspace.CurrentCamera.CFrame.Position) .. ',"victime":' .. js(pv) .. ',"k":' .. js(f.k) .. ',"sens":' .. js(f.sens) .. "}")
		h:close()
	end
	return #l == 0 and fuite == 0
end
