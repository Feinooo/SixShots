-- Les situations du banc d'essai : un R15 en blocs, des murs, le module joué image par image. Contrôle à CHAQUE image que rien de visible ne passe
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
local function victime(opt)
	local m = Instance.new("Model") m.Name = "Cible"
	local p0 = opt.pos or Vector3.zero -- (le point sous ses pieds)
	local racine = CFrame.new(p0 + Vector3.new(0, 2.72, 0)) * CFrame.Angles(0, opt.lacet or 0, 0)
	local P = { LowerTorso = piece(m, "LowerTorso", Vector3.new(2, .4, 1), racine, BASC) }
	piece(m, "HumanoidRootPart", Vector3.new(2, 2, 1), racine * CFrame.new(0, 1, 0), PEAU).Transparency = 1
	for _, r in ipairs(RIG) do
		local a, b = CFrame.new(unpack(r[5])), CFrame.new(unpack(r[6]))
		local par = P[r[2]]
		local cf = par.CFrame * a * CFrame.Angles(COURSE[r[3]] or 0, 0, 0) * b:Inverse()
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
		h.Name, h.Size, h.CFrame, h.Color, h.Anchored = "Handle", Vector3.new(1.34, .62, 1.34), P.Head.CFrame * CFrame.new(0, .42, .05), C3(70, 44, 30), true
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
local PART, TRACE = {}, {}
local alea = 7
local function rnd() alea = (alea * 16807) % 2147483647 return alea / 2147483647 end
math.random = function(a, b) if a then return math.floor(lerp(a, b + .999, rnd())) end return rnd() end
local DIRS = { Front = Vector3.new(0, 0, -1), Back = Vector3.new(0, 0, 1), Top = Vector3.yAxis, Bottom = Vector3.new(0, -1, 0), Right = Vector3.xAxis, Left = Vector3.new(-1, 0, 0) }
function EMETTRE(e, n)
	local h = e.Parent
	for _ = 1, n do
		local d = DIRS[e.EmissionDirection:match("(%w+)$")]
		local ax, ay = lerp(-1, 1, rnd()) * math.rad(e.SpreadAngle.X), lerp(-1, 1, rnd()) * math.rad(e.SpreadAngle.Y)
		local o = math.abs(d.Y) > .5 and { Vector3.xAxis, Vector3.zAxis } or { Vector3.yAxis, Vector3.xAxis }
		d = (CFrame.fromAxisAngle(o[1], ax) * CFrame.fromAxisAngle(o[2], ay)):VectorToWorldSpace(d)
		local S = h.Size
		local p = h.CFrame * (e.Speed.Max > 0 and Vector3.new(S.X * (rnd() - .5), S.Y * (rnd() - .5), S.Z * (rnd() - .5)) or Vector3.zero)
		PART[#PART + 1] = { e = e, p = p, v = h.CFrame:VectorToWorldSpace(d) * lerp(e.Speed.Min, e.Speed.Max, rnd()), t = 0, vie = lerp(e.Lifetime.Min, e.Lifetime.Max, rnd()), k = rnd() * 2 - 1,
			rot = lerp(e.Rotation.Min, e.Rotation.Max, rnd()), vr = lerp(e.RotSpeed.Min, e.RotSpeed.Max, rnd()), im = math.floor(rnd() * 16), ips = lerp(e.FlipbookFramerate.Min, e.FlipbookFramerate.Max, rnd()),
			planche = type(e.FlipbookLayout) == "string", local_ = e.LockedToPart and h.CFrame:Inverse() * p or nil }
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
			if q.local_ then q.p = q.e.Parent.CFrame * q.local_ else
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
local function coins(p)
	local r, S = {}, p.Size
	for x = -1, 1, 2 do for y = -1, 1, 2 do for z = -1, 1, 2 do r[#r + 1] = p.CFrame * Vector3.new(S.X / 2 * x * .8, S.Y / 2 * y * .8, S.Z / 2 * z * .8) end end end
	return r
end
local function pointsBeam(b)
	local A, B = b.Attachment0, b.Attachment1
	local a, c = A.Parent.CFrame * A.CFrame, B.Parent.CFrame * B.CFrame
	local p0, p3 = a.Position, c.Position
	local p1, p2 = p0 + a.RightVector * b.CurveSize0, p3 - c.RightVector * b.CurveSize1
	local r = {}
	for i = 0, b.Segments do
		local u = i / b.Segments
		r[#r + 1] = p0 * (1 - u) ^ 3 + p1 * (3 * u * (1 - u) ^ 2) + p2 * (3 * u * u * (1 - u)) + p3 * u ^ 3
	end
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
	local r = { t = t, pieces = {}, beams = {}, particules = {}, trainee = {}, lumiere = 0 }
	local function ajoute(p)
		if p:IsA("BasePart") and p.Transparency < .995 then r.pieces[#r.pieces + 1] = { nom = p.Name, cf = p.CFrame, taille = p.Size, tr = p.Transparency, c = p.Color, neon = p.Material == "Enum.Material.Neon" } end
	end
	if modele.Parent then for _, d in ipairs(modele:GetDescendants()) do ajoute(d) end end
	for _, d in ipairs(dossier:GetDescendants()) do
		ajoute(d)
		if d:IsA("Beam") and d.Enabled then r.beams[#r.beams + 1] = { pts = pointsBeam(d), l = d.Width0, tr = d.Transparency.Keypoints[1].Value, c = teinte(d.Color, 0) } end
		if d:IsA("PointLight") then r.lumiere = d.Brightness r.lumPos = d.Parent.Position r.lumPortee = d.Range end
		if d:IsA("Highlight") then r.voile = { c = d.FillColor, tr = d.FillTransparency } end
	end
	for _, q in ipairs(PART) do
		local u = q.t / q.vie
		r.particules[#r.particules + 1] = { p = q.p, s = math.max(suite(q.e.Size, u, q.k), 0), tr = suite(q.e.Transparency, u), c = teinte(q.e.Color, u), rot = q.rot, im = q.planche and (q.im + math.floor(q.t * q.ips)) % 16 or -1, em = q.e.LightEmission, z = q.e.ZOffset }
	end
	for _, q in ipairs(TRACE) do r.trainee[#r.trainee + 1] = { p = q.p, u = q.age } end
	return js(r)
end

---------------------------------------------------------------- une scène
-- opt : nom, boites, victime, tueur (Vector3), camera, photos = { temps }, charge, coupe (temps d'interruption), fichier, pas
function JOUER(opt)
	BOITES = opt.boites or {}
	PART, TRACE = {}, {}
	HORLOGE = 0
	MESURES.emis, MESURES.rayons, MESURES.bulk, MESURES.sons = 0, 0, 0, {}
	local tueur = opt.tueur or Vector3.new(0, 3, 5.5)
	workspace.CurrentCamera.CFrame = CFrame.lookAt(opt.camera or (tueur + Vector3.new(0, 1.6, 0)), Vector3.new(0, 3, 0))
	local arene = Instance.new("Folder") arene.Name = "ArenaFinishers" arene.Parent = workspace
	local modele = victime(opt.victime or {})
	require(game:GetService("ReplicatedStorage").FinisherMonarch)
	local avant = {}
	for o in pairs(MESURES.vivants) do avant[o] = true end
	local fin = require(game:GetService("ReplicatedStorage").FinisherMonarch)
	local t0 = VRAI_TEMPS()
	local f = fin.demarrer(modele, Vector3.new(0, 3.4, 0), tueur, 3, arene, opt.charge or 0)
	local msDepart = (VRAI_TEMPS() - t0) * 1000
	assert(f, "demarrer a rendu nil")
	for _, k in ipairs({ "t0", "vitesse", "maj", "fin", "dossier", "modele" }) do assert(f[k] ~= nil, "champ manquant : " .. k) end
	local compte = {}
	for _, d in ipairs(f.dossier:GetDescendants()) do
		compte[d.ClassName] = (compte[d.ClassName] or 0) + 1
		if d:IsA("BasePart") then assert(d.Anchored and not d.CanCollide and not d.CanQuery and not d.CanTouch and not d.CastShadow, d.Name .. " : pas inerte") end
		if d:IsA("Highlight") then assert(d.DepthMode == "Enum.HighlightDepthMode.Occluded") end
	end
	local rayons = MESURES.rayons
	local dejaDedans = {}
	local fautes, mx, visibles, i, tPrec, maxAlpha = {}, 0, 0, 1, 0, 0
	local pas = opt.pas or 1 / 60
	local sorties = {}
	local msMax, msTotal, n = 0, 0, 0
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
		-- traînée
		for _, d in ipairs(f.dossier:GetDescendants()) do
			if d:IsA("Trail") and d.Enabled then table.insert(TRACE, { p = d.Parent.Position, n = t }) end
		end
		for k = #TRACE, 1, -1 do TRACE[k].age = (t - TRACE[k].n) / .20 if TRACE[k].age > 1 then table.remove(TRACE, k) end end
		-- contrôle : rien derrière les murs
		local function voir(p, quoi, tol, nom)
			local b, fond = dedans(p, 0)
			if not b then return end
			nom = (nom or quoi) .. " / " .. b
			-- (au moment du kill, une main peut déjà être dans le mur : ça ne vient pas de nous ; on tolère alors 0,3 stud de plus)
			if t == 0 then dejaDedans[nom] = math.max(dejaDedans[nom] or 0, fond) end
			if fond <= tol or (dejaDedans[nom] and fond <= dejaDedans[nom] + 0.3) then return end
			local x = fautes[nom] or { t0 = t, fond = 0, n = 0 }
			x.t1, x.fond, x.n = t, math.max(x.fond, fond), x.n + 1
			fautes[nom] = x
		end
		local liste = f.dossier:GetDescendants()
		for _, d in ipairs(modele:GetDescendants()) do liste[#liste + 1] = d end
		for _, d in ipairs(liste) do
			if d:IsA("BasePart") and d.Transparency < .97 then
				local quoi = d.Name:find("Monarque") and "papillon" or "corps"
				for _, p in ipairs(coins(d)) do voir(p, quoi, .45, quoi == "corps" and d.Name or nil) end
			elseif d:IsA("Beam") and d.Enabled and d.Transparency.Keypoints[1].Value < .98 then
				maxAlpha = math.max(maxAlpha, 1 - d.Transparency.Keypoints[1].Value)
				local bp = pointsBeam(d)
				for q, p in ipairs(bp) do -- (l'image est un losange : épais au milieu, rien aux pointes)
					local h = d.Width0 / 2 * (1 - math.abs((q - 1) / (#bp - 1) * 2 - 1)) * .9
					voir(p, "souffle", .15) voir(p + Vector3.new(0, h, 0), "souffle", .15) voir(p - Vector3.new(0, h, 0), "souffle", .15)
				end
			end
		end
		local ne = 0
		for _, q in ipairs(PART) do
			if q.t / q.vie < .9 then voir(q.p, q.e.LightEmission > .5 and "lueur" or "ecaille", .25) end
			ne = ne + 1
		end
		mx = math.max(mx, ne)
		if opt.photos and opt.photos[i] and t >= opt.photos[i] - 1e-6 then
			sorties[#sorties + 1] = photo(t, f.dossier, modele)
			i = i + 1
		end
		if t >= f.fin then break end
		tPrec = t
		HORLOGE = t + pas
		avancer(pas)
	end
	local reste = #PART -- (particules encore en vie quand le dossier est détruit : coupées net)
	if not opt.coupe then
		for _, d in ipairs(modele:GetDescendants()) do if d:IsA("BasePart") or d:IsA("Decal") then assert(d.Transparency == 1, d.Name .. " encore visible à la fin") end end
		f.dossier:Destroy() modele:Destroy()
	end
	arene:Destroy()
	local fuite = 0
	for o in pairs(MESURES.vivants) do if not avant[o] and o.ClassName ~= "Sound" then fuite = fuite + 1 end end
	local l = {}
	for k, v in pairs(fautes) do l[#l + 1] = ("%s %.2f stud, %.2f-%.2f s"):format(k, v.fond, v.t0, v.t1) end
	table.sort(l)
	local c = {}
	for k, v in pairs(compte) do c[#c + 1] = k .. " " .. v end
	table.sort(c)
	print(("%-28s vent %4.0f°  trajet %.1f  montée %.1f  %s  épaule %s"):format(opt.nom, math.deg(math.atan2(f.vent:Dot(f.cote), f.vent:Dot(f.away))), f.trajet, f.montee, f.culbute and "culbute " or "toupie  ", f.surEpaule and "OUI" or "non"))
	print(("    %s ; écailles émises %d, en vie au plus %d, à la fin %d ; croissants : opacité max %.2f ; rayons au départ %d ; pièces déplacées par image %d ; fuites %d ; module %.2f ms au départ, %.3f ms par image"):format(
		table.concat(c, ", "), MESURES.emis, mx, reste, maxAlpha, rayons, MESURES.bulk, fuite, msDepart, msTotal / math.max(n, 1)))
	print("    derrière un mur : " .. (#l == 0 and "RIEN" or table.concat(l, ", ")))
	if opt.fichier then
		local h = assert(io.open(opt.fichier, "w"))
		h:write('{"images":[' .. table.concat(sorties, ",\n") .. '],"boites":' .. js((function() local r = {} for _, b in ipairs(BOITES) do r[#r + 1] = { min = b[1], max = b[2], nom = b[3] } end return r end)()) .. ',"tueur":' .. js(tueur) .. "}")
		h:close()
	end
	return #l == 0 and fuite == 0
end
