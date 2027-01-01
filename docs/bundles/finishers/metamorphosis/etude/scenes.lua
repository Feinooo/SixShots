-- Le banc d'essai de METAMORPHOSIS : un R15 en blocs, des murs, le module joué image par image. Contrôle à CHAQUE image que rien de visible ne passe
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
-- opt.avatar = { largeur, hauteur, épaisseur, tête } : trapu, très grand...
local function victime(opt)
	local m = Instance.new("Model") m.Name = "Cible"
	local p0 = opt.pos or Vector3.zero -- (le point sous ses pieds)
	local A = opt.avatar or { 1, 1, 1, 1 }
	local function k(v, tete) local q = tete and A[4] or 1 return Vector3.new(v[1] * (tete and q or A[1]), v[2] * (tete and q or A[2]), v[3] * (tete and q or A[3])) end
	local depart = opt.glisse and GLISSE or COURSE
	local racine = CFrame.new(p0 + Vector3.new(0, (opt.glisse and .95 or 2.72) * A[2], 0)) * CFrame.Angles(0, opt.lacet or 0, 0) * CFrame.Angles(opt.glisse and .35 or 0, 0, 0)
	local P = { LowerTorso = piece(m, "LowerTorso", k({ 2, .4, 1 }), racine, BASC) }
	piece(m, "HumanoidRootPart", k({ 2, 2, 1 }), racine * CFrame.new(0, 1, 0), PEAU).Transparency = 1
	for _, r in ipairs(RIG) do
		local tete = r[1] == "Head"
		local a, b = CFrame.new(k(r[5])), CFrame.new(k(r[6], tete))
		local par = P[r[2]]
		local cf = par.CFrame * a * CFrame.Angles(depart[r[3]] or 0, 0, 0) * b:Inverse()
		P[r[1]] = piece(m, r[1], k(r[4], tete), cf, r[7])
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
		h.Name, h.Size, h.CFrame, h.Color, h.Anchored = "Handle", (opt.chapeau and Vector3.new(2.6, 1.5, 2.6) or Vector3.new(1.34, .62, 1.34)) * A[4], P.Head.CFrame * CFrame.new(0, (opt.chapeau and 1.0 or .42) * A[4], .05), C3(70, 44, 30), true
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
local function bout(a) return (a.Parent.CFrame * a.CFrame).Position end
local function photo(t, dossier, modele, traces)
	local r = { t = t, pieces = {}, particules = {}, trainees = {}, lumiere = 0 }
	local function ajoute(p)
		if p:IsA("BasePart") and p.Transparency < .995 then r.pieces[#r.pieces + 1] = { nom = p.Name, cf = p.CFrame, taille = p.Size, tr = p.Transparency, c = p.Color, neon = p.Material == "Enum.Material.Neon", brillant = p.Reflectance } end
	end
	if modele.Parent then for _, d in ipairs(modele:GetDescendants()) do ajoute(d) end end
	for _, d in ipairs(dossier:GetDescendants()) do
		ajoute(d)
		if d:IsA("PointLight") then r.lumiere = d.Brightness r.lumPos = d.Parent.Position r.lumPortee = d.Range end
		if d:IsA("Highlight") then r.voile = { c = d.FillColor, tr = d.FillTransparency, co = d.OutlineColor, tro = d.OutlineTransparency } end
	end
	for _, q in ipairs(PART) do
		local u = q.t / q.vie
		r.particules[#r.particules + 1] = { p = q.p, s = math.max(suite(q.e.Size, u, q.k), 0), tr = suite(q.e.Transparency, u), c = teinte(q.e.Color, u), rot = q.rot, z = q.e.ZOffset,
			em = q.e.LightEmission, inf = q.e.LightInfluence, im = IMAGE_DE(q.e.Texture), n = q.planche and (q.im + math.floor(q.t * q.ips)) % 16 or -1 }
	end
	for _, tr in pairs(traces) do
		local l = {}
		for _, x in ipairs(tr.l) do local u = math.min((t - x.t) / tr.e.Lifetime, 1) l[#l + 1] = { a = x.a, b = x.b, tr = suite(tr.e.Transparency, u), c = teinte(tr.e.Color, u), w = suite(tr.e.WidthScale, u) } end
		if #l > 1 then r.trainees[#r.trainees + 1] = l end
	end
	return js(r)
end

---------------------------------------------------------------- une scène
-- opt : nom, boites, victime, tueur (Vector3), camera, photos = { temps }, charge, coupe (temps d'interruption), fichier, pas, muet
RECORDS = { pieces = {}, triangles = {}, particules = {}, bulk = {}, rayons = {} }
local function record(t, cle, v) t[cle] = math.max(t[cle] or 0, v) end
local EFFET = { Aile = true, Vitrail = true, Coque = true, Or = true, Soie = true, Attache = true, Antennes = true }
-- les vrais points d'une pièce (fiche.json), là où elle est
local function points(d)
	local g = POINTS[d.Name]
	if not g then return coins(d, 1) end
	local r, S = {}, d.Size
	for i, u in ipairs(g) do r[i] = d.CFrame * Vector3.new(u.X * S.X, u.Y * S.Y, u.Z * S.Z) end
	return r
end
function JOUER(opt)
	BOITES = opt.boites or {}
	PART = {}
	HORLOGE = 0
	MESURES.emis, MESURES.rayons, MESURES.blocs, MESURES.bulk, MESURES.tailles, MESURES.sons = 0, 0, 0, 0, 0, {}
	local tueur = opt.tueur or Vector3.new(0, 3, 14)
	workspace.CurrentCamera.CFrame = CFrame.lookAt(opt.camera or (tueur + Vector3.new(0, 1.6, 0)), Vector3.new(0, 3, 0))
	local arene = Instance.new("Folder") arene.Name = "ArenaFinishers" arene.Parent = workspace
	local modele = victime(opt.victime or {})
	local bots, autre
	if opt.adversaire then -- (t -> sa place ; invisible : la victime d'une mort prédite ; trahit : un mur le cache)
		bots = Instance.new("Folder") bots.Name = "ArenaBots" bots.Parent = workspace
		autre = Instance.new("Model") autre.Parent = bots
		local r = Instance.new("Part") r.Name = "HumanoidRootPart" r.Parent = autre
		local u = Instance.new("Part") u.Name = "UpperTorso" u.Transparency = opt.invisible and 1 or 0 u.Parent = autre
		Instance.new("Humanoid").Parent = autre
	end
	local cacheDepuis, cacheMax = nil, 0
	local fin = require(game:GetService("ReplicatedStorage").FinisherSheriffWingbeat)
	local avant = {}
	for o in pairs(MESURES.vivants) do avant[o] = true end
	local C = fin.NORMAL
	local t0 = VRAI_TEMPS()
	local f = fin.demarrer(modele, modele.UpperTorso.Position, tueur, opt.serie or 1, arene, opt.charge or 0)
	local msDepart = (VRAI_TEMPS() - t0) * 1000
	assert(f, "demarrer a rendu nil")
	for _, k in ipairs({ "t0", "vitesse", "maj", "fin", "dossier", "modele" }) do assert(f[k] ~= nil, "champ manquant : " .. k) end
	local rayons, auDepart = MESURES.rayons, #f.dossier:GetDescendants()
	local fautes, dejaDedans, sorties, traces = {}, {}, {}, {}
	local mxPart, mxPieces, mxTri, i, tPrec = 0, 0, 0, 1, 0
	local pas = opt.pas or 1 / 60
	local msMax, msTotal, n = 0, 0, 0
	-- (un passage plus étroit que ses épaules : ses mains y étaient déjà)
	local trop = math.max(.45, 2.1 * ((opt.victime or {}).avatar or { 1 })[1] - math.min(f.libreD, f.libreG) + .35)
	local hautMax, envergure, sauts, prec = -99, 0, 0, {}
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
		local c0 = VRAI_TEMPS()
		f.maj(f, t, math.min(t - tPrec, .1))
		local ms = (VRAI_TEMPS() - c0) * 1000
		-- 0. ÉQUITÉ : combien de temps un adversaire visible est-il caché en entier par la coquille (plus de la moitié de la lumière arrêtée) ?
		if autre then
			if opt.trahit or opt.invisible then assert(f.fantome == 0, "la chrysalide s'efface sans raison") end
			local oeil, p, plat = workspace.CurrentCamera.CFrame.Position, autre.HumanoidRootPart.Position, Vector3.new(1, 0, 1)
			local tous = t < C.POUSSIERE and not opt.invisible
			for _, q in ipairs({ p + Vector3.yAxis * 1.5, p }) do
				local d = (q - oeil) * plat
				local s = ((f.pied - oeil) * plat):Dot(d) / math.max(d:Dot(d), .01)
				local m = oeil + (q - oeil) * s
				tous = tous and s > 0 and s < 1 and ((m - f.pied) * plat).Magnitude < f.rC * .95 and m.Y < f.y0 + 6 * f.kC and not workspace:Raycast(oeil, q - oeil, {})
			end
			local tr = 1
			for _, c in ipairs(f.coques) do for _, e in ipairs({ c.b, c.h }) do tr = math.min(tr, e.p.Transparency) end end
			if tous and tr * tr < .5 then cacheDepuis = cacheDepuis or t cacheMax = math.max(cacheMax, t - cacheDepuis + pas) else cacheDepuis = nil end
		end
		msMax, msTotal, n = math.max(msMax, ms), msTotal + ms, n + 1
		-- 1. RIEN DERRIÈRE UN MUR
		local function voir(p, quoi, tol)
			local b, fond = dedans(p, 0)
			if not b then return end
			local nom = quoi .. " / " .. b
			-- (au moment du kill, une main peut déjà être dans le mur : ça ne vient pas de nous ; on tolère alors 0,3 stud de plus)
			if t == 0 then dejaDedans[nom] = math.max(dejaDedans[nom] or 0, fond) end
			if b == "caisse" and fond <= .65 then RECORDS.caisse = math.max(RECORDS.caisse or 0, fond) return end
			if fond <= tol or (dejaDedans[nom] and fond <= dejaDedans[nom] + 0.3) then return end
			faute(nom, t, fond)
		end
		local pieces, tri = 0, 0
		local bouts = {}
		for _, d in ipairs(f.dossier:GetDescendants()) do
			if d:IsA("BasePart") then
				assert(d.Anchored and not d.CanCollide and not d.CanQuery and not d.CanTouch and not d.CastShadow, d.Name .. " : pas inerte")
				pieces = pieces + 1
				if d.Transparency < .97 then
					assert(d.CFrame.Position.Y > -1000, d.Name .. " visible mais jamais posée")
					tri = tri + (TRIANGLES[d.Name] or 12)
					if EFFET[d.Name:match("^%a+")] then
						for _, p in ipairs(points(d)) do voir(p, d.Name, .17) end
					end
					if d.Name:find("Aile_Av") then
						local m = Vector3.zero
						for _, p in ipairs(points(d)) do if (p - f.pied).Magnitude > 0 and math.abs((p - f.pied):Dot(f.V.RightVector)) > math.abs(m:Dot(f.V.RightVector)) then m = p - f.pied end end
						bouts[#bouts + 1] = m
					end
				end
			elseif d:IsA("Highlight") then assert(d.DepthMode == "Enum.HighlightDepthMode.Occluded")
				for _, c in ipairs({ d.FillColor, d.OutlineColor }) do assert(c.G > .45 * c.R, "voile rouge sur la victime") end
			elseif d:IsA("ParticleEmitter") then assert(d.Enabled == false, "débit continu")
			elseif d:IsA("Trail") then
				local x = traces[d] or { e = d, l = {} }
				traces[d] = x
				if d.Enabled and d.Parent.Transparency < .9 then table.insert(x.l, { t = t, a = bout(d.Attachment0), b = bout(d.Attachment1) }) end
				while x.l[1] and t - x.l[1].t > d.Lifetime do table.remove(x.l, 1) end
				for _, q in ipairs(x.l) do voir(q.a, "traînée", .30) end
			end
		end
		if #bouts == 2 and t < 1.8 then envergure = math.max(envergure, (bouts[1] - bouts[2]).Magnitude) end
		mxPieces, mxTri = math.max(mxPieces, pieces), math.max(mxTri, tri)
		for _, d in ipairs(modele:GetDescendants()) do
			if d:IsA("BasePart") and d.Transparency < .97 then
				for _, p in ipairs(coins(d)) do voir(p, d.Name, trop) hautMax = math.max(hautMax, p.Y) end
				-- 2. PAS DE SAUT D'UNE IMAGE À L'AUTRE (sauf cachée, dans la chrysalide)
				local q = prec[d]
				if q and tPrec > 0 and t < 2.1 then sauts = math.max(sauts, (q - d.Position).Magnitude / (t - tPrec)) end
				prec[d] = d.Position
			else
				prec[d] = nil
			end
		end
		for _, q in ipairs(PART) do
			local u = q.t / q.vie
			if suite(q.e.Transparency, u) < .9 then voir(q.p, "particule " .. IMAGE_DE(q.e.Texture), q.p.Y < .1 and .8 or .40) end
		end
		mxPart = math.max(mxPart, #PART)
		if opt.photos and opt.photos[i] and t >= opt.photos[i] - 1e-6 then
			sorties[#sorties + 1] = photo(t, f.dossier, modele, traces)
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
		for _, d in ipairs(f.dossier:GetDescendants()) do if d:IsA("BasePart") and d.Transparency < .999 then faute("encore visible à la fin : " .. d.Name, HORLOGE, 1 - d.Transparency) end end
		f.dossier:Destroy() modele:Destroy()
	end
	arene:Destroy()
	if bots then bots:Destroy() end
	local fuite = 0
	for o in pairs(MESURES.vivants) do if not avant[o] and o.ClassName ~= "Sound" then fuite = fuite + 1 end end
	RECORDS.cache = math.max(RECORDS.cache or 0, cacheMax)
	if cacheMax > .25 then faute("ADVERSAIRE CACHÉ", 0, cacheMax) end
	if sauts > 95 then faute("SAUT du corps (studs/s)", 0, sauts) end
	local l = {}
	for k, v in pairs(fautes) do l[#l + 1] = ("%s %.2f, %.2f-%.2f s"):format(k, v.fond, v.t0, v.t1) end
	table.sort(l)
	local cle = opt.charge or 0
	record(RECORDS.pieces, cle, mxPieces) record(RECORDS.triangles, cle, mxTri) record(RECORDS.particules, cle, mxPart)
	record(RECORDS.bulk, cle, MESURES.bulk) record(RECORDS.rayons, cle, rayons)
	RECORDS.taille = math.max(RECORDS.taille or 0, MESURES.tailles)
	if mxPieces > 45 or mxTri > 6000 or mxPart > 60 then l[#l + 1] = ("BUDGET : %d pièces, %d triangles, %d particules"):format(mxPieces, mxTri, mxPart) end
	if not opt.muet or #l > 0 or fuite > 0 then
		print(("%-32s coquille %.2f  ailes %.2f (%.1f studs%s)  monte de %.1f  décalée de %.1f%s"):format(opt.nom, f.kC, f.kA, envergure, f.serree and ", serrées" or "", f.montee, ((f.pied - f.pied0) * Vector3.new(1, 0, 1)).Magnitude, f.enLair and "  (en l'air)" or ""))
		print(("    %d pièces, %d triangles affichés au plus, %d particules au plus (%d à la fin), %d déplacées au plus, %d rayons, %d tailles changées ; corps %.0f studs/s au plus ; fuites %d ; %.2f ms au départ (%d objets), %.3f ms par image, pire %.2f")
			:format(mxPieces, mxTri, mxPart, reste, MESURES.bulk, rayons, MESURES.tailles, sauts, fuite, msDepart, auDepart, msTotal / math.max(n, 1), msMax))
		print("    contrôles : " .. (#l == 0 and "RIEN À SIGNALER" or table.concat(l, "\n                ")))
	end
	if opt.fichier then
		local h = assert(io.open(opt.fichier, "w"))
		h:write('{"images":[' .. table.concat(sorties, ",\n") .. '],"boites":' .. js((function() local r = {} for _, b in ipairs(BOITES) do r[#r + 1] = { min = b[1], max = b[2], nom = b[3] } end return r end)()) .. ',"tueur":' .. js(tueur) .. ',"camera":' .. js(workspace.CurrentCamera.CFrame.Position) .. ',"V":' .. js(f.V) .. "}")
		h:close()
	end
	return #l == 0 and fuite == 0
end

---------------------------------------------------------------- quatre kills en deux secondes : tout ce qui vit en même temps
function QUATRE(boites)
	BOITES, PART = boites, {}
	local fin = require(game:GetService("ReplicatedStorage").FinisherSheriffWingbeat)
	local arene = Instance.new("Folder") arene.Parent = workspace
	workspace.CurrentCamera.CFrame = CFrame.lookAt(Vector3.new(0, 4.6, 16), Vector3.new(0, 3, 0))
	local avant = {}
	for o in pairs(MESURES.vivants) do avant[o] = true end
	local l, mx, mt, mp, mb, ms = {}, 0, 0, 0, 0, 0
	for i = 0, 300 do
		local t = i / 60
		HORLOGE = t
		for k = 0, 3 do
			if not l[k + 1] and t >= k * .6 then
				local m = victime({ lacet = math.pi, pos = Vector3.new(k * 9 - 13, 0, -k) })
				l[k + 1] = { f = assert(fin.demarrer(m, m.UpperTorso.Position, Vector3.new(0, 3, 14), 1, arene, k)), m = m, t = t }
			end
		end
		local p, tr = 0, 0
		MESURES.bulk = 0
		local c0, b = VRAI_TEMPS(), 0
		for _, x in ipairs(l) do
			if not x.fini then
				x.f.maj(x.f, t - x.t, 1 / 60)
				b, MESURES.bulk = b + MESURES.bulk, 0
				if t - x.t >= x.f.fin then x.fini = true x.f.dossier:Destroy() x.m:Destroy() end
			end
		end
		ms = math.max(ms, (VRAI_TEMPS() - c0) * 1000)
		for _, d in ipairs(arene:GetDescendants()) do if d:IsA("BasePart") then p = p + 1 if d.Transparency < .97 then tr = tr + (TRIANGLES[d.Name] or 12) end end end
		mx, mt, mp, mb = math.max(mx, p), math.max(mt, tr), math.max(mp, #PART), math.max(mb, b)
		avancer(1 / 60)
	end
	arene:Destroy()
	local fuite = 0
	for o in pairs(MESURES.vivants) do if not avant[o] and o.ClassName ~= "Sound" then fuite = fuite + 1 end end
	print(("quatre kills en 1,8 s : ensemble %d pièces, %d triangles affichés, %d particules, %d pièces déplacées par image au plus ; pire image %.2f ms ; fuites %d"):format(mx, mt, mp, mb, ms, fuite))
	return fuite == 0
end
