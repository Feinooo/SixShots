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
local GLISSE = { Waist = -.35, Neck = .3, RightShoulder = .9, LeftShoulder = -.4, RightElbow = .8, LeftElbow = .5, RightHip = 1.75, LeftHip = 1.3, RightKnee = -.35, LeftKnee = -1.5 }
local COURSE = { RightShoulder = -.5, LeftShoulder = .5, RightElbow = .6, LeftElbow = .7, RightHip = .35, LeftHip = -.25, RightKnee = -.35, LeftKnee = -.3 }
local function victime(opt)
	local m = Instance.new("Model") m.Name = "Cible"
	local p0 = opt.pos or Vector3.zero -- (le point sous ses pieds)
	local poseDepart = opt.glisse and GLISSE or COURSE
	local racine = CFrame.new(p0 + Vector3.new(0, opt.glisse and .95 or 2.72, 0)) * CFrame.Angles(0, opt.lacet or 0, 0) * CFrame.Angles(opt.glisse and .35 or 0, 0, 0)
	local P = { LowerTorso = piece(m, "LowerTorso", Vector3.new(2, .4, 1), racine, BASC) }
	piece(m, "HumanoidRootPart", Vector3.new(2, 2, 1), racine * CFrame.new(0, 1, 0), PEAU).Transparency = 1
	for _, r in ipairs(RIG) do
		local a, b = CFrame.new(unpack(r[5])), CFrame.new(unpack(r[6]))
		local par = P[r[2]]
		local cf = par.CFrame * a * CFrame.Angles(poseDepart[r[3]] or 0, 0, 0) * b:Inverse()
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

---------------------------------------------------------------- particules, simulées comme le moteur (à peu près)
local PART = {}
local alea = 7
local function rnd() alea = (alea * 16807) % 2147483647 return alea / 2147483647 end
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
			planche = type(e.FlipbookLayout) == "string", local_ = e.LockedToPart and H:Inverse() * p or nil }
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
			if q.local_ then local h = q.e.Parent q.p = (h:IsA('Attachment') and h.Parent.CFrame * h.CFrame or h.CFrame) * q.local_ else
				q.v = q.v * 2 ^ (-q.e.Drag * dt) + q.e.Acceleration * dt
				q.p = q.p + q.v * dt
			end
			q.rot = q.rot + q.vr * dt
		end
	end
end

---------------------------------------------------------------- le contrôle « rien derrière un mur » : un point visible n'est jamais dans une boîte, à plus de `tol`
local function dedans(p, tol, seul)
	for _, b in ipairs(BOITES) do if not seul or b[3]:find(seul) then
		local fond = math.min(p.X - b[1].X, b[2].X - p.X, p.Y - b[1].Y, b[2].Y - p.Y, p.Z - b[1].Z, b[2].Z - p.Z)
		if fond > tol then return b[3], fond end
	end end
	return nil
end
local function coins(p, k)
	k = k or .8
	local r, S = {}, p.Size
	for x = -1, 1, 2 do for y = -1, 1, 2 do for z = -1, 1, 2 do r[#r + 1] = p.CFrame * Vector3.new(S.X / 2 * x * k, S.Y / 2 * y * k, S.Z / 2 * z * k) end end end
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
	local r = { t = t, pieces = {}, beams = {}, particules = {} }
	local function ajoute(p)
		if p:IsA("BasePart") and p.Transparency < .995 then r.pieces[#r.pieces + 1] = { nom = p.Name, cf = p.CFrame, taille = p.Size, tr = p.Transparency, c = p.Color, neon = p.Material == "Enum.Material.Neon" } end
	end
	if modele.Parent then for _, d in ipairs(modele:GetDescendants()) do ajoute(d) end end
	for _, d in ipairs(dossier:GetDescendants()) do
		ajoute(d)
		if d:IsA("Beam") and d.Enabled then local pts, l, tr = pointsBeam(d), {}, {}
			if #pts < 14 then pts = {} for i = 0, 24 do local b = pointsBeam(d) pts[i + 1] = b[1]:Lerp(b[#b], i / 24) end end -- (droite : redécoupée pour le fondu)
			if d.CurveSize0 > 0 then pts = pointsBeam(d) end
			for i = 1, #pts do local u = (i - 1) / (#pts - 1) l[i], tr[i] = lerp(d.Width0, d.Width1, u), suite(d.Transparency, u) end
			r.beams[#r.beams + 1] = { pts = pts, l = l, tr = tr, c = teinte(d.Color, 0), z = d.ZOffset } end
		if d:IsA("Highlight") then r.voile = { c = d.FillColor, tr = d.FillTransparency } end
	end
	for _, q in ipairs(PART) do
		local u = q.t / q.vie
		r.particules[#r.particules + 1] = { p = q.p, s = math.max(suite(q.e.Size, u, q.k), 0), tr = suite(q.e.Transparency, u), c = teinte(q.e.Color, u), rot = q.rot, im = q.planche and (q.im + math.floor(q.t * q.ips)) % 16 or -1, z = q.e.ZOffset,
			genre = q.e.Texture:find("80535389390886") and "onde" or "lueur", sens = q.e.Orientation:match("(%w+)$"), v = q.v, squash = type(q.e.Squash) == "table" and suite(q.e.Squash, u) or 0 }
	end
	return js(r)
end

---------------------------------------------------------------- une scène
-- opt : nom, boites, victime, tueur (Vector3), camera, photos = { temps }, charge, coupe (temps d'interruption), fichier, pas
function JOUER(opt)
	BOITES = opt.boites or {}
	PART = {}
	HORLOGE = 0
	MESURES.emis, MESURES.rayons, MESURES.bulk, MESURES.sons = 0, 0, 0, {}
	local tueur = opt.tueur or Vector3.new(0, 3, 5.5)
	workspace.CurrentCamera.CFrame = CFrame.lookAt(opt.camera or (tueur + Vector3.new(0, 1.6, 0)), Vector3.new(0, 3, 0))
	local arene = Instance.new("Folder") arene.Name = "ArenaFinishers" arene.Parent = workspace
	local modele = victime(opt.victime or {})
	require(game:GetService("ReplicatedStorage").FinisherBigCatch)
	local avant = {}
	for o in pairs(MESURES.vivants) do avant[o] = true end
	local fin = require(game:GetService("ReplicatedStorage").FinisherBigCatch)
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
	local fautes, mx, i, tPrec = {}, 0, 1, 0
	local marge0, margeAvant, sansTete = 99, 99, 0
	local nbBeams, marge, hautBoucle, auCou, rCou, ligneCou = {}, 99, -9, 0, 9, 9
	local C_ECLAT = fin.eclat(1)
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
		-- contrôle : rien derrière les murs
		local function voir(p, quoi, tol, nom, seul)
			local b, fond = dedans(p, 0, seul)
			if not b then return end
			nom = (nom or quoi) .. " / " .. b
			-- (au moment du kill, une main peut déjà être dans le mur : ça ne vient pas de nous ; on tolère alors 0,3 stud de plus)
			if t == 0 then dejaDedans[nom] = math.max(dejaDedans[nom] or 0, fond) end
			if fond <= tol or (dejaDedans[nom] and fond <= dejaDedans[nom] + 0.3) then return end
			local x = fautes[nom] or { t0 = t, fond = 0, n = 0 }
			x.t1, x.fond, x.n = t, math.max(x.fond, fond), x.n + 1
			fautes[nom] = x
		end
		local poitrine, tete
		for _, d in ipairs(modele:GetDescendants()) do
			if d.Name == "UpperTorso" then poitrine = d elseif d.Name == "Head" then tete = d end
			if d:IsA("BasePart") and d.Transparency < .97 then
				for _, p in ipairs(coins(d)) do voir(p, "corps", .5, d.Name) end
				for _, p in ipairs(coins(d, 1)) do -- LE PLAFOND : jamais touché pendant la remontée, même d'un cheveu ; avant, pas plus qu'au kill
					for _, b in ipairs(BOITES) do if b[3]:find("plafond") and p.X > b[1].X and p.X < b[2].X and p.Z > b[1].Z and p.Z < b[2].Z then
						local m = b[1].Y - p.Y
						if t == 0 then marge0 = math.min(marge0, m) end
						if t >= .62 then marge = math.min(marge, m) else margeAvant = math.min(margeAvant, m) end
					end end
				end
			end
		end
		for _, d in ipairs(f.dossier:GetDescendants()) do
			if d:IsA("Beam") and d.Enabled then
				nbBeams[d] = true
				for _, p in ipairs(pointsBeam(d)) do voir(p, "ligne", .30) end
			end
		end
		if tete and poitrine and t < C_ECLAT then sansTete = math.max(sansTete, tete.Transparency - poitrine.Transparency) end
		-- LE COU : la boucle serrée est toujours nettement plus bas ; grande ouverte, elle ne fait que passer autour de la tête
		if t < C_ECLAT and f.boucle[1].b.Enabled then
			local h = f.hote.CFrame
			local n, o = h * f.aNoeud.Position, h * f.aOppose.Position
			local loc = poitrine.CFrame:Inverse() * ((n + o) * .5)
			local r = (n - o).Magnitude / 2
			local cou = poitrine.Size.Y / 2 -- (le bas de la tête, dans le repère de la poitrine)
			if t >= .44 then hautBoucle = math.max(hautBoucle, loc.Y - cou) end
			if loc.Y > cou - .3 and loc.Y < cou + .3 then auCou = auCou + 1 rCou = math.min(rCou, r) end
		end
		if t < C_ECLAT and t > .5 and f.ligneBas.b.Enabled and poitrine.Transparency < .5 then -- la ligne : à quelle distance du cou passe-t-elle ?
			local cou = poitrine.CFrame * Vector3.new(0, poitrine.Size.Y / 2, 0)
			for _, p in ipairs(pointsBeam(f.ligneBas.b)) do ligneCou = math.min(ligneCou, (p - cou).Magnitude) end
		end
		local ne = 0
		for _, q in ipairs(PART) do
			local u = q.t / q.vie
			if u < .9 then
				voir(q.p, "goutte", .12)
				if q.e.Texture:find("80535389390886") then
					local R = suite(q.e.Size, u) / 2 * .88
					for a = 0, 7 do voir(q.p + Vector3.new(math.cos(a * .785) * R, 0, math.sin(a * .785) * R), "rond", .12) end
				elseif q.p.Y < f.bas + .4 then
					local x = fautes["goutte au sol"] or { t0 = t, fond = 0 } x.t1, x.fond = t, math.max(x.fond, f.bas + .4 - q.p.Y) fautes["goutte au sol"] = x
				end
			end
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
	local nb = 0
	for _ in pairs(nbBeams) do nb = nb + 1 end
	print(("%-30s surface à %.1f studs, montée %.1f, boucle %.2f, frétille %.2f, lod %.2f"):format(opt.nom, f.ySurface - f.bas, f.monte, f.rayon, f.ampleur, f.lod))
	print(("    %s ; Beam allumés %d ; particules émises %d, en vie au plus %d, à la fin %d ; rayons au départ %d ; pièces déplacées par image %d ; fuites %d ; module %.2f ms au départ, %.3f ms par image"):format(
		table.concat(c, ", "), nb, MESURES.emis, mx, reste, rayons, MESURES.bulk, fuite, msDepart, msTotal / math.max(n, 1)))
	print(("    marge sous le plafond %s (avant la remontée %s, au kill %s) ; tête et buste : écart %.2f ; boucle : au plus haut %.2f sous le cou dès 0,44 s, au niveau du cou %d image(s) (rayon %.2f) ; la ligne passe à %.2f du cou"):format(marge < 90 and ("%.2f"):format(marge) or "-", marge < 90 and ("%.2f"):format(margeAvant) or "-", marge < 90 and ("%.2f"):format(marge0) or "-", sansTete, -hautBoucle, auCou, rCou, ligneCou))
	if marge < 0 then l[#l + 1] = ("PLAFOND TOUCHÉ de %.2f"):format(-marge) end
	if margeAvant < math.min(marge0, 0) - .07 then l[#l + 1] = ("PLAFOND TOUCHÉ AVANT LA REMONTÉE de %.2f (au kill : %.2f)"):format(-margeAvant, -marge0) end
	if sansTete > .35 and not opt.victime.sansTete then l[#l + 1] = ("CORPS SANS TÊTE : écart d'opacité %.2f"):format(sansTete) end
	if hautBoucle > -.35 then l[#l + 1] = "BOUCLE PRÈS DU COU" end
	if auCou > 2 or rCou < 1 then l[#l + 1] = ("BOUCLE AU COU %d image(s), rayon %.2f"):format(auCou, rCou) end
	print("    fautes : " .. (#l == 0 and "AUCUNE" or table.concat(l, ", ")))
	if opt.fichier then
		local h = assert(io.open(opt.fichier, "w"))
		h:write('{"images":[' .. table.concat(sorties, ",\n") .. '],"boites":' .. js((function() local r = {} for _, b in ipairs(BOITES) do r[#r + 1] = { min = b[1], max = b[2], nom = b[3] } end return r end)()) .. ',"tueur":' .. js(tueur) .. "}")
		h:close()
	end
	return #l == 0 and fuite == 0
end
