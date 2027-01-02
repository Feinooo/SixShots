-- Le banc d'essai des finishers ANDROMEDA : une victime R15 en blocs, les particules, et le module joué image par image. À CHAQUE image on vérifie
-- que rien de visible ne passe dans un mur, un sol ou un plafond ; les images demandées sont écrites en JSON (apercu.py les dessine).
local C3 = function(r, g, b) local k = 1 / 255 return Color3.new(r * k, g * k, b * k) end
local function lerp(a, b, t) return a + (b - a) * t end

---------------------------------------------------------------- la victime
local function piece(m, nom, taille, cf, couleur)
	local p = Instance.new("MeshPart")
	p.Name, p.Size, p.CFrame, p.Color, p.Anchored = nom, taille, cf, couleur, true
	p.Parent = m
	return p
end
local PEAU, HAUTC, BASC, PIED = C3(234, 184, 146), C3(196, 70, 58), C3(52, 58, 76), C3(40, 40, 46)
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
	{ "RightFoot", "RightLowerLeg", "RightAnkle", { 1, .3, 1 }, { 0, -.55, 0 }, { 0, .1, 0 }, PIED },
	{ "LeftUpperLeg", "LowerTorso", "LeftHip", { 1, 1.22, 1 }, { -.5, -.2, 0 }, { 0, .42, 0 }, BASC },
	{ "LeftLowerLeg", "LeftUpperLeg", "LeftKnee", { 1, 1.19, 1 }, { 0, -.40, 0 }, { 0, .38, 0 }, BASC },
	{ "LeftFoot", "LeftLowerLeg", "LeftAnkle", { 1, .3, 1 }, { 0, -.55, 0 }, { 0, .1, 0 }, PIED },
}
local COURSE = { RightShoulder = -.5, LeftShoulder = .5, RightElbow = .6, LeftElbow = .7, RightHip = .35, LeftHip = -.25, RightKnee = -.35, LeftKnee = -.3 }
local GLISSE = { Waist = -.35, Neck = .3, RightShoulder = .9, LeftShoulder = -.4, RightElbow = .8, LeftElbow = .5, RightHip = 1.75, LeftHip = 1.3, RightKnee = -.35, LeftKnee = -1.5 }
function VICTIME(opt)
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
		if opt.vieux then local sm = Instance.new("SpecialMesh") sm.Parent = h end -- (un vieux chapeau : SpecialMesh)
		if opt.veste then Instance.new("WrapLayer").Parent = h end
		if not opt.sansSoudure then
			local w = Instance.new("Weld") w.Name, w.Part0, w.Part1, w.Parent = "AccessoryWeld", h, P.Head, h
		end
		local at = Instance.new("Attachment") at.Name, at.Parent = "NeckRigAttachment", h -- (piège : un repère du même nom qu'une articulation)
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

---------------------------------------------------------------- particules, simulées comme le moteur (à peu près)
local PART = {}
local alea = 7
local function rnd() alea = (alea * 16807) % 2147483647 return alea / 2147483647 end
function GRAINE(i) alea = (i * 7919 + 12345) % 2147483647 for _ = 1, 5 do rnd() end end
math.random = function(a, b) if a then return math.floor(lerp(a, b + .999, rnd())) end return rnd() end
local DIRS = { Front = Vector3.new(0, 0, -1), Back = Vector3.new(0, 0, 1), Top = Vector3.yAxis, Bottom = Vector3.new(0, -1, 0), Right = Vector3.xAxis, Left = Vector3.new(-1, 0, 0) }
function EMETTRE(e, n)
	local h, S = e.Parent, Vector3.zero
	local H = h.CFrame
	if h:IsA("Attachment") then H = h.Parent.CFrame * h.CFrame else S = h.Size end
	for _ = 1, n do
		local p, d
		if e.Shape:find("Sphere") then -- (à la surface d'une boule, vers le dedans)
			local z, a = rnd() * 2 - 1, rnd() * 2 * math.pi
			local u = Vector3.new(math.sqrt(1 - z * z) * math.cos(a), z, math.sqrt(1 - z * z) * math.sin(a))
			p, d = H * (u * (S.X / 2)), e.ShapeInOut:find("Inward") and -u or u
		else
			d = DIRS[e.EmissionDirection:match("(%w+)$")]
			local ax, ay = lerp(-1, 1, rnd()) * math.rad(e.SpreadAngle.X), lerp(-1, 1, rnd()) * math.rad(e.SpreadAngle.Y)
			local o = math.abs(d.Y) > .5 and { Vector3.xAxis, Vector3.zAxis } or { Vector3.yAxis, Vector3.xAxis }
			d = (CFrame.fromAxisAngle(o[1], ax) * CFrame.fromAxisAngle(o[2], ay)):VectorToWorldSpace(d)
			p = H * Vector3.new(S.X * (rnd() - .5), S.Y * (rnd() - .5), S.Z * (rnd() - .5))
		end
		PART[#PART + 1] = { e = e, p = p, v = H:VectorToWorldSpace(d) * lerp(e.Speed.Min, e.Speed.Max, rnd()), t = 0, vie = lerp(e.Lifetime.Min, e.Lifetime.Max, rnd()),
			rot = lerp(e.Rotation.Min, e.Rotation.Max, rnd()), vr = lerp(e.RotSpeed.Min, e.RotSpeed.Max, rnd()) }
	end
end
local function suite(s, u)
	local l = s.Keypoints
	for i = 2, #l do
		if u <= l[i].Time then return lerp(l[i - 1].Value, l[i].Value, (u - l[i - 1].Time) / math.max(l[i].Time - l[i - 1].Time, 1e-6)) end
	end
	return l[#l].Value
end
local function avancer(dt)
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

---------------------------------------------------------------- le contrôle « rien derrière un mur »
local function dedans(p)
	for _, b in ipairs(BOITES) do
		local fond = math.min(p.X - b[1].X, b[2].X - p.X, p.Y - b[1].Y, b[2].Y - p.Y, p.Z - b[1].Z, b[2].Z - p.Z)
		if fond > 0 and b[3] ~= "écran" then return b[3], fond end
	end
	return nil
end
local function js(v)
	local t = typeof(v)
	if t == "number" then return ("%.5g"):format(v) elseif t == "string" then return '"' .. v:gsub("\\", "/") .. '"' elseif t == "boolean" then return tostring(v)
	elseif t == "Vector3" then return ("[%.4f,%.4f,%.4f]"):format(v.X, v.Y, v.Z) elseif t == "Color3" then return ("[%.4f,%.4f,%.4f]"):format(v.R, v.G, v.B)
	elseif t == "CFrame" then
		local m, p, r = v.m, v.p, {}
		for i = 1, 9 do r[i] = ("%.5f"):format(m[i]) end
		return ("[%.4f,%.4f,%.4f,%s]"):format(p.x, p.y, p.z, table.concat(r, ","))
	end
	local r = {}
	if #v > 0 or next(v) == nil then for i, x in ipairs(v) do r[i] = js(x) end return "[" .. table.concat(r, ",") .. "]" end
	for k, x in pairs(v) do r[#r + 1] = '"' .. k .. '":' .. js(x) end
	return "{" .. table.concat(r, ",") .. "}"
end
local function nomImage(x) return tostring(x):match("img_(%w+)") or "?" end
-- les images posées sur une plaque : { nom, couleur, taille, transparence }, une seule face (les deux sont pareilles)
local function couches(p)
	local r, tr = {}, 1
	for _, g in ipairs(p:GetChildren()) do
		if g:IsA("SurfaceGui") and g.Face:find("Back") and g.Enabled then
			assert(g.LightInfluence == 0 and g.Active == false)
			for _, x in ipairs(g:GetChildren()) do r[#r + 1] = { im = nomImage(x.Image), c = x.ImageColor3, k = x.Size.X.Scale, tr = x.ImageTransparency } tr = math.min(tr, x.ImageTransparency) end
		elseif g:IsA("Decal") and g.Face:find("Back") and g.Transparency < .995 then
			r[#r + 1] = { im = nomImage(g.Texture), c = g.Color3, k = 1, tr = g.Transparency } tr = math.min(tr, g.Transparency)
		end
	end
	return #r > 0 and r or nil, tr
end
local function photo(t, dossier, modele, f)
	local r = { t = t, pieces = {}, particules = {}, plaques = {}, traits = {} }
	local function ajoute(p, corps)
		if p:IsA("BasePart") and p.Transparency < .995 then
			r.pieces[#r.pieces + 1] = { nom = p.Name, cf = p.CFrame, taille = p.Size, tr = p.Transparency, c = p.Color, neon = p.Material == "Enum.Material.Neon", corps = corps }
		end
	end
	if modele.Parent then for _, d in ipairs(modele:GetDescendants()) do ajoute(d, true) end end
	for _, d in ipairs(dossier:GetDescendants()) do
		ajoute(d, false)
		if d:IsA("BasePart") and couches(d) then r.plaques[#r.plaques + 1] = { cf = d.CFrame, l = d.Size.X, h = d.Size.Y, couches = couches(d) } end
		if d:IsA("PointLight") then r.lum = { b = d.Brightness, p = d.Parent.Position, r = d.Range, c = d.Color } end
		if d:IsA("Highlight") then r.voile = { c = d.FillColor, tr = d.FillTransparency, o = d.OutlineColor, otr = d.OutlineTransparency } end
		if d:IsA("Beam") and d.Enabled then
			r.traits[#r.traits + 1] = { a = (d.Attachment0.Parent.CFrame * d.Attachment0.CFrame).Position, b = (d.Attachment1.Parent.CFrame * d.Attachment1.CFrame).Position, la = d.Width0, lb = d.Width1,
				tr = suite(d.Transparency, 0), c = d.Color.Keypoints[1].Value, im = nomImage(d.Texture) }
		end
	end
	for _, q in ipairs(PART) do
		local u = q.t / q.vie
		r.particules[#r.particules + 1] = { p = q.p, s = math.max(suite(q.e.Size, u), 0), tr = suite(q.e.Transparency, u), c = q.e.Color.Keypoints[1].Value, rot = q.rot, zo = q.e.ZOffset, em = q.e.LightEmission, im = nomImage(q.e.Texture) }
	end
	return js(r)
end

---------------------------------------------------------------- une scène
-- opt : nom, boites, victime, tueur, camera, serie, charge, coupe (temps d'interruption), fichier, photos, pas
RECORDS = {}
local function record(cle, v) RECORDS[cle] = math.max(RECORDS[cle] or 0, v) end
local PLATES = { Etoiles_Bras_1 = true, Etoiles_Bras_2 = true, Etoiles_Nebuleuse = true, Etoiles_Or = true, Ceinture_1 = true, Ceinture_2 = true, Anneau = true }
function JOUER(opt)
	BOITES = opt.boites or {}
	PART = {}
	HORLOGE = 0
	MESURES.emis, MESURES.rayons, MESURES.bulk, MESURES.tailles, MESURES.sons = 0, 0, 0, 0, {}
	local serie = opt.serie or 1
	local p0 = (opt.victime or {}).pos or Vector3.zero
	local tueur = opt.tueur or Vector3.new(0, 3, 5)
	workspace.CurrentCamera.CFrame = CFrame.lookAt(opt.camera or (tueur + Vector3.new(0, 1.6, 0)), Vector3.new(0, 3.4, 0))
	local arene = Instance.new("Folder") arene.Name = "ArenaFinishers" arene.Parent = workspace
	local modele = VICTIME(opt.victime or {})
	local bots, clair = nil, nil
	if opt.bot then -- (un adversaire vivant, pour l'équité : l'effet doit s'effacer devant lui)
		bots = Instance.new("Folder") bots.Name = "ArenaBots" bots.Parent = workspace
		VICTIME({ pos = opt.bot, lacet = 0, parent = bots })
	end
	local fin = require(game:GetService("ReplicatedStorage").FinisherAndromeda)
	local avant = {}
	for o in pairs(MESURES.vivants) do avant[o] = true end
	local eclat = fin.eclat(serie)
	local c0 = VRAI_TEMPS()
	local f = fin.demarrer(modele, p0 + Vector3.new(0, 3.4, 0), tueur, serie, arene, opt.charge or 0)
	local msDepart = (VRAI_TEMPS() - c0) * 1000
	assert(f, "demarrer a rendu nil")
	for _, k in ipairs({ "t0", "vitesse", "maj", "fin", "dossier", "modele" }) do assert(f[k] ~= nil, "champ manquant : " .. k) end
	assert(typeof(modele:GetAttribute("CoupeCouteau")) == "Vector3", "CoupeCouteau manquant")
	local mode = serie >= 5 and "special" or "normal"
	local fautes, deja, sorties = {}, {}, {}
	local function faute(nom, t, fond)
		local x = fautes[nom] or { t0 = t, fond = 0 }
		x.t1, x.fond = t, math.max(x.fond, fond or 0)
		fautes[nom] = x
	end
	local pas, i, tPrec = opt.pas or 1 / 60, 1, 0
	local mxPart, mxPieces, mxTri, msMax, msTotal, n, mxTaille = 0, 0, 0, 0, 0, 0, 0
	while true do
		local t = HORLOGE
		if opt.coupe and t >= opt.coupe then f.dossier:Destroy() modele:Destroy() break end
		local tailles = MESURES.tailles
		c0 = VRAI_TEMPS()
		f.maj(f, t, math.min(t - tPrec, .1))
		local ms = (VRAI_TEMPS() - c0) * 1000
		msMax, msTotal, n = math.max(msMax, ms), msTotal + ms, n + 1
		if t > 0 then mxTaille = math.max(mxTaille, MESURES.tailles - tailles) end
		local function voir(p, quoi, tol)
			local b, fond = dedans(p)
			if not b then return end
			local nom = quoi .. " / " .. b
			if t == 0 then deja[nom] = math.max(deja[nom] or 0, fond) end
			if fond <= tol or (deja[nom] and fond <= deja[nom] + 0.05) then return end
			faute(nom, t, fond)
		end
		local pieces, tri = 0, 0
		for _, d in ipairs(f.dossier:GetDescendants()) do
			if d:IsA("BasePart") then
				assert(d.Anchored and not d.CanCollide and not d.CanQuery and not d.CanTouch and not d.CastShadow, d.Name .. " : pas inerte")
				pieces = pieces + 1
				if d.Transparency < .999 then
					tri = tri + TRIANGLES[d.Name]
					local S, N = d.Size / 2, d.Name:find("Ceinture") and 1 or 1
					-- (un disque : des points sur son ellipse ; une boule ou une colonne : ses six bouts)
					if PLATES[d.Name] then
						for a = 0, 15 do
							local w = a / 16 * 2 * math.pi
							voir(d.CFrame * (d.Size.Y <= math.min(d.Size.X, d.Size.Z) and Vector3.new(S.X * math.cos(w), 0, S.Z * math.sin(w)) or Vector3.new(S.X * math.cos(w), S.Y * math.sin(w), 0)), d.Name, .12)
						end
					else
						for _, x in ipairs({ Vector3.new(S.X, 0, 0), Vector3.new(-S.X, 0, 0), Vector3.new(0, S.Y, 0), Vector3.new(0, -S.Y, 0), Vector3.new(0, 0, S.Z), Vector3.new(0, 0, -S.Z) }) do voir(d.CFrame * x, d.Name, .12) end
					end
				end
				local c, tr = couches(d)
				if c then
					tri = tri + 4 * #c
					local k = ({ galaxie = .44, disque = .44, onde = .46, etoile = .22, lentille = .40 })[c[1].im] or .46
					if tr < .9 then for a = 0, 15 do local w = a / 16 * 2 * math.pi voir(d.CFrame * Vector3.new(d.Size.X * k * math.cos(w), d.Size.Y * k * math.sin(w), 0), "image " .. c[1].im, .10) end end
				end
			elseif d:IsA("Highlight") then assert(d.DepthMode == "Enum.HighlightDepthMode.Occluded")
			elseif d:IsA("ParticleEmitter") then assert(d.Enabled == false, "débit continu")
			elseif d:IsA("Beam") and d.Enabled then
				voir((d.Attachment0.Parent.CFrame * d.Attachment0.CFrame).Position, "trait", .05) voir((d.Attachment1.Parent.CFrame * d.Attachment1.CFrame).Position, "trait", .05)
			end
		end
		mxPieces, mxTri = math.max(mxPieces, pieces), math.max(mxTri, tri)
		if opt.bot and f.opacite < .46 then clair = clair or t end
		local vu = false
		for _, d in ipairs(modele:GetDescendants()) do
			if d:IsA("BasePart") and d.Transparency < .97 then
				vu = true
				local S = d.Size / 2
				for _, x in ipairs({ Vector3.new(0, S.Y, 0), Vector3.new(0, -S.Y, 0), Vector3.zero }) do voir(d.CFrame * x, "corps " .. d.Name, .15) end
				if t >= eclat - 1e-6 then faute("corps visible après l'éclat : " .. d.Name, t) end
			end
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
	if not opt.coupe then
		for _, d in ipairs(modele:GetDescendants()) do if d:IsA("BasePart") or d:IsA("Decal") then assert(d.Transparency == 1, d.Name .. " encore visible à la fin") end end
		for _, d in ipairs(f.dossier:GetDescendants()) do
			if d:IsA("BasePart") then assert(d.Transparency >= .995 and not couches(d), d.Name .. " encore visible à la fin") end
			if d:IsA("Beam") then assert(not d.Enabled, "trait encore visible à la fin") end
		end
		for _, q in ipairs(PART) do if suite(q.e.Transparency, q.t / q.vie) < .9 then faute("particule visible à la fin", f.fin) end end
		f.dossier:Destroy() modele:Destroy()
	end
	arene:Destroy()
	if bots then
		bots:Destroy()
		print(("  un adversaire derrière : l'effet %s"):format(clair and ("est à moitié effacé à %.2f s"):format(clair) or "ne s'efface pas"))
		if (clair ~= nil) ~= (opt.effacer ~= false) then faute("équité : mauvaise réponse", 0) end
	end
	local fuite = 0
	for o in pairs(MESURES.vivants) do if not avant[o] and o.ClassName ~= "Sound" then fuite = fuite + 1 end end
	if mxPieces > 45 then faute("plus de 45 pièces", 0, mxPieces) end
	if mxTri > 6000 then faute("plus de 6 000 triangles", 0, mxTri) end
	if mxPart > 60 then faute("plus de 60 particules", 0, mxPart) end
	local l = {}
	for k, v in pairs(fautes) do l[#l + 1] = ("%s %.2f, %.2f-%.2f s"):format(k, v.fond, v.t0, v.t1) end
	table.sort(l)
	local cle = mode .. (opt.charge or 0)
	record(cle .. " pieces", mxPieces) record(cle .. " triangles", mxTri) record(cle .. " particules", mxPart) record(cle .. " bulk", MESURES.bulk) record(cle .. " rayons", MESURES.rayons) record(cle .. " tailles", mxTaille)
	record(cle .. " ms depart", msDepart) record(cle .. " ms moyen", msTotal / math.max(n, 1)) record(cle .. " ms pire", msMax)
	if not opt.muet or #l > 0 or fuite > 0 then
		print(("%-34s %-8s %s  %d pièces, %d tri, %d part., %d déplacées, %d tailles, %d rayons, fuites %d : %s"):format(opt.nom, mode,
			serie >= 5 and ("R %.2f à %.1f de haut, penche %.0f°, lève %.1f, trait %.1f"):format(f.R, f.G.Y, math.deg(math.acos(math.min(math.abs(f.n.Y), 1))), f.leve, f.trait) or ("disque %.2f onde %.1f"):format(f.disqueR, f.ondeR),
			mxPieces, mxTri, mxPart, MESURES.bulk, mxTaille, MESURES.rayons, fuite, #l == 0 and "RIEN À SIGNALER" or table.concat(l, "\n      ")))
	end
	if opt.fichier then
		local h = assert(io.open(TMP .. "/" .. opt.fichier .. ".json", "w"))
		local b = {}
		for _, x in ipairs(BOITES) do b[#b + 1] = { min = x[1], max = x[2], nom = x[3] } end
		h:write('{"images":[' .. table.concat(sorties, ",\n") .. '],"boites":' .. js(b) .. ',"tueur":' .. js(tueur) .. ',"camera":' .. js(workspace.CurrentCamera.CFrame.Position) .. ',"serie":' .. serie
			.. (f.G and ',"G":' .. js(f.G) .. ',"R":' .. f.R or "") .. ',"vise":' .. js(opt.vise or Vector3.new(0, 3.4, 0)) .. "}")
		h:close()
	end
	return #l == 0 and fuite == 0
end
