--[[
	SIX SHOTS — FINISHER « RAGDOLL » (skins simples) : un VRAI ragdoll physique, sobre.
	ModuleScript « FinisherRagdoll » dans ReplicatedStorage, appelé par StarterPlayerScripts/Finishers (nom "Ragdoll") :
	M.demarrer(...) renvoie un effet { t0, vitesse, maj, fin, dossier, modele } que la boucle de Finishers fait avancer
	chaque image, puis détruit (dossier compris : nettoyage garanti, même en cas d'erreur). Tout est LOCAL et purement
	visuel : le vrai corps (figé, ancré et fantôme côté serveur) est caché tout de suite et remplacé par une COPIE non
	ancrée que la physique du client fait tomber.

	Le skin choisit ce finisher par son champ `finisher = "Ragdoll"` (ArenaServer, table SKINS -> attribut « Finisher »
	de l'outil Sheriff). Voir docs/skins_simples/AJOUTER_UN_SKIN.md.

	DÉROULÉ (~2,4 s) :
	  0.00  le corps part dans le SENS DU TIR (du tueur vers le point d'impact) : le haut plus vite que les jambes, il
	        bascule en arrière. HEADSHOT : poussée plus forte, la tête part en arrière. BARIL : poussée RADIALE (depuis le
	        baril) plus forte et vers le haut.
	  ~0.3  il touche le sol : SON de chute (fait maison, audio/ragdoll_sons.py) + petit nuage de poussière teinté par la
	        couleur d'accent du skin (la seule touche « skin » : discrète)
	  ~1.0  dès qu'il ne bouge presque plus, il est figé (plus aucune vibration au sol)
	  1.85-2.35  il s'efface (contour fin couleur d'accent, quelques grains qui montent), fin à 2,4 s
	Articulations : les BallSocketConstraint du personnage (persos « sans Motor6D » : AnimationConstraint + BallSocket)
	sont gardées avec NOS limites par jointure (table LIMITES) ; les AnimationConstraint / Motor6D sont retirés. Corps
	sans BallSocket (vieux rig à Motor6D) : on les crée à partir des Motor6D.
	Collisions : groupe « ArenaRagdoll » (créé par le serveur) : touche le décor (Default, grillages), pas les joueurs,
	ni les rayons des tirs, ni lui-même (pas de membres qui s'accrochent entre eux -> pas de tremblement).
	Garde-fous : vitesse plafonnée (il ne s'envole pas), copie soulevée de 0,08 stud au départ (les pieds ne démarrent
	pas DANS le sol), Finishers limite à 6 effets en même temps.
	Son : 2D (pas spatialisé) avec une baisse manuelle selon la distance, comme FinisherEau (les sons 3D de Roblox sont
	étouffés d'environ 30 dB à 17 studs) ; le tueur l'entend toujours (confirmation du kill).
]]
local M = {}

local Players = game:GetService("Players")
local SoundService = game:GetService("SoundService")
local ContentProvider = game:GetService("ContentProvider")
local Debris = game:GetService("Debris")
local HttpService = game:GetService("HttpService")
local PhysicsService = game:GetService("PhysicsService")

local joueur = Players.LocalPlayer

local C = {
	FIN = 2.4,
	FONDU = { 1.85, 2.35 },   -- s : il s'efface
	CALME = 0.9,              -- s : à partir de là, figé dès qu'il ne bouge presque plus
	SEUIL_CALME = 1.6,        -- studs/s
	-- poussées (studs/s) : haut du corps / jambes, + un peu vers le haut (que les pieds décollent du sol)
	TIR = { haut = 16, bas = 5, monte = 3 },
	TETE = { haut = 19, bas = 4.5, monte = 4, tete = 27 },  -- headshot : la tête part en arrière
	BARIL = { haut = 27, bas = 21, monte = 17, tourne = 6 },
	-- (2026-12-10, vu en jeu : avec la gravité du jeu, 196 = 5 fois la vraie à l'échelle d'un perso, il était à plat en
	-- 0,2 s, la chute ne se lisait pas) : pendant la chute on compense une partie de la gravité (force vers le haut sur
	-- chaque pièce), coupée dès que le torse touche le sol (il retombe « lourd » et ne glisse pas)
	ALLEGE = 0.6,
	VMAX = 62,                -- studs/s : plafond (il ne s'envole pas)
	SOULEVE = 0.08,           -- studs
	GROUPE = "ArenaRagdoll",
	SON = "rbxassetid://83556972324149",
	POUSSIERE = Color3.fromRGB(196, 190, 180),
}
M.C = C
M.CACHE = 0.1 -- (Finishers : si l'effet n'est pas joué, le corps figé disparaît à ce moment)

-- limites par jointure (degrés) : cône (UpperAngle) et torsion (TwistLower/Upper), autour de l'axe X de l'attache 0.
-- Base : les valeurs que Roblox met sur ses propres BallSocket R15 (même repère), un peu resserrées au cou, aux
-- épaules et aux hanches : un corps qui tombe « lourd » et naturel, pas une poupée de chiffon qui se désarticule.
local LIMITES = {
	Neck = { 32, -35, 35 },
	Waist = { 18, -35, 15 },
	Shoulder = { 95, -70, 70 },
	Elbow = { 15, 5, 115 },
	Wrist = { 25, -10, 10 },
	Hip = { 35, -5, 75 },
	Knee = { 5, -115, -5 },
	Ankle = { 10, -10, 10 },
}
local function limitesDe(nom)
	nom = string.gsub(nom, "BallSocket", "")
	nom = string.gsub(nom, "RigAttachment", "")
	nom = string.gsub(nom, "^Left", "")
	nom = string.gsub(nom, "^Right", "")
	nom = string.gsub(nom, "^ ", "")
	if nom == "" then return nil end
	for cle, l in pairs(LIMITES) do
		if string.find(nom, cle, 1, true) then return l end
	end
	return nil
end

---------------------------------------------------------------------------
-- OUTILS
---------------------------------------------------------------------------
local function seg(x, a, b)
	if x <= a then return 0 elseif x >= b then return 1 end
	return (x - a) / (b - a)
end

local dossierSons = Instance.new("Folder")
dossierSons.Name = "FinisherRagdollSons"
dossierSons.Parent = SoundService
local modeleSon = Instance.new("Sound")
modeleSon.SoundId = C.SON
modeleSon.Volume = 0
modeleSon.Parent = dossierSons
task.spawn(function()
	pcall(function() ContentProvider:PreloadAsync({ modeleSon }) end)
end)

local function volumeEffets()
	local brut = joueur:GetAttribute("ReglagesActifs")
	if type(brut) == "string" then
		local ok, t = pcall(function() return HttpService:JSONDecode(brut) end)
		if ok and type(t) == "table" and type(t.volEffets) == "number" then return t.volEffets end
	end
	return 0.8
end

local function groupeOk()
	local ok, existe = pcall(function() return PhysicsService:IsCollisionGroupRegistered(C.GROUPE) end)
	return ok and existe
end

local function cacherCorps(modele)
	if not modele then return end
	for _, d in ipairs(modele:GetDescendants()) do
		if d:IsA("BasePart") or d:IsA("Decal") then
			d.Transparency = 1
			if d:IsA("BasePart") then d.CanCollide = false; d.CanQuery = false; d.CanTouch = false end
		elseif d:IsA("BillboardGui") then
			d.Enabled = false
		end
	end
end

-- copie du corps, prête pour la physique : pas de scripts, d'animations, de sons, de nom au-dessus de la tête, d'arme
local A_RETIRER = {
	"LuaSourceContainer", "Animator", "AnimationController", "Sound", "BillboardGui", "Highlight", "ParticleEmitter",
	"Trail", "Beam", "Tool", "ForceField", "BodyMover", "Light", "Fire", "Smoke", "Sparkles",
	-- (2026-12-12) valeurs (OriginalSize...) et description d'avatar : inutiles au corps qui tombe, moins d'objets à mettre
	-- dans le jeu au moment du kill
	"ValueBase", "HumanoidDescription",
}
local RETIRER_CLASSE = {} -- ClassName -> vrai si la classe est dans A_RETIRER (ou en hérite)
-- paires (facultatif) : reçoit { pièce de la copie, pièce d'origine } pour chaque BasePart (copie préparée, voir plus bas)
local function copieCorps(modele, paires)
	local avant = modele.Archivable
	modele.Archivable = true
	local ok, copie = pcall(function() return modele:Clone() end)
	modele.Archivable = avant
	if not ok or not copie then return nil end
	if paires then
		-- (les objets non copiables, comme le « Status » des Humanoid, et ce qu'ils contiennent, ne sont pas dans la copie :
		-- on les saute pour que les deux listes se correspondent une à une)
		local a, saute = {}, {}
		for _, o in ipairs(modele:GetDescendants()) do
			if not o.Archivable or saute[o.Parent] then saute[o] = true else table.insert(a, o) end
		end
		local b = copie:GetDescendants()
		if #a ~= #b then copie:Destroy() return nil end
		for i, d in ipairs(b) do
			if d:IsA("BasePart") then
				local o = a[i]
				if o.Name ~= d.Name or o.ClassName ~= d.ClassName then copie:Destroy() return nil end
				table.insert(paires, { d, o })
			end
		end
	end
	-- (2026-12-12, saccade au kill) la réponse « à retirer ? » est gardée par classe (RETIRER_CLASSE) : avant, chaque
	-- objet du corps passait 16 IsA, à chaque kill
	for _, d in ipairs(copie:GetDescendants()) do
		if d.Parent then
			local retirer = RETIRER_CLASSE[d.ClassName]
			if retirer == nil then
				retirer = false
				for _, classe in ipairs(A_RETIRER) do
					if d:IsA(classe) then retirer = true break end
				end
				RETIRER_CLASSE[d.ClassName] = retirer
			end
			-- articulations : on garde les BallSocket du corps et ce qui tient les accessoires ; le reste part
			-- (AnimationConstraint = la pose animée, Motor6D, AlignOrientation des bots...)
			if not retirer and (d:IsA("Constraint") or d:IsA("JointInstance")) and not d:IsA("BallSocketConstraint")
				and not d:FindFirstAncestorOfClass("Accessory") then
				retirer = not d:IsA("Motor6D") -- (Motor6D : lus plus bas pour créer les BallSocket, puis retirés)
			end
			if retirer then d:Destroy() end
		end
	end
	local hum = copie:FindFirstChildOfClass("Humanoid")
	if hum then
		-- (gardé pour les vêtements ; machine d'états coupée : il ne cherche ni à se relever ni à « mourir »)
		hum.DisplayDistanceType = Enum.HumanoidDisplayDistanceType.None
		hum.HealthDisplayType = Enum.HumanoidHealthDisplayType.AlwaysOff
		hum.BreakJointsOnDeath = false
		hum.RequiresNeck = false
		pcall(function() hum.EvaluateStateMachine = false end)
	end
	copie.Name = "CorpsFinisherRagdoll"
	return copie
end

---------------------------------------------------------------------------
-- COPIE PRÉPARÉE (2026-12-12, le user : « de la latence quand je tue quelqu'un ») : copier le corps au moment du kill
-- (Clone + tri des objets) coûtait ~2 ms DANS l'image du kill (MicroProfiler). M.preparer(modele) fait la copie à
-- l'avance (Finishers l'appelle pour chaque perso vivant de la partie, une copie par image) ; au kill, la copie prête
-- est remise dans la pose du moment (chaque pièce reprend la place et la transparence de son original).
-- « Signature » = les pièces, accessoires et vêtements du perso : s'ils ont changé depuis (apparence finie de
-- charger...), la copie est refaite ; au kill, on recopie comme avant.
---------------------------------------------------------------------------
local prepares = setmetatable({}, { __mode = "k" }) -- modele -> { copie, paires, signature }
local SIGNE = { Accessory = true, Shirt = true, Pants = true, ShirtGraphic = true, BodyColors = true }
local function signature(modele)
	local l = {}
	for _, c in ipairs(modele:GetChildren()) do
		if c:IsA("BasePart") or SIGNE[c.ClassName] then table.insert(l, c.ClassName .. ":" .. c.Name) end
	end
	table.sort(l)
	return table.concat(l, "|")
end
-- renvoie vrai si une copie a été faite (Finishers attend alors l'image suivante)
function M.preparer(modele)
	if typeof(modele) ~= "Instance" or not modele.Parent then return false end
	local sig = signature(modele)
	local p = prepares[modele]
	if p and p.signature == sig then return false end
	if p and p.copie then p.copie:Destroy() end
	prepares[modele] = nil
	local paires = {}
	local copie = copieCorps(modele, paires)
	-- (raté : on le note avec la même signature, pour ne pas recommencer toutes les 0,5 s ; au kill, copie comme avant)
	prepares[modele] = { copie = copie, paires = paires, signature = sig, rate = copie == nil }
	return true
end
-- les copies des persos partis (bot mort et retiré, joueur réapparu) sont jetées
function M.nettoyer()
	for m, p in pairs(prepares) do
		if not m.Parent then
			if p.copie then p.copie:Destroy() end
			prepares[m] = nil
		end
	end
end
local function prendreCopie(modele)
	local p = prepares[modele]
	prepares[modele] = nil
	if p and p.copie and p.signature == signature(modele) then
		for _, pr in ipairs(p.paires) do
			local c, o = pr[1], pr[2]
			if c.Parent and o.Parent then
				c.CFrame = o.CFrame
				c.Transparency = o.Transparency
			end
		end
		return p.copie
	end
	if p and p.copie then p.copie:Destroy() end
	return copieCorps(modele)
end

-- (2026-12-19, MORT PRÉDITE, voir Finishers) copie du corps FIGÉE dans la pose vue à l'écran, au moment même du tir
-- qui tue : les finishers des skins s'y jouent chez le tireur sans attendre le serveur (qui fige le vrai corps un
-- aller-retour plus tard). Même copie préparée que le ragdoll (pas de copie dans l'image du kill), toutes pièces ancrées.
-- L'appelant la range dans le workspace.
function M.copieFigee(modele)
	if typeof(modele) ~= "Instance" then return nil end
	local copie = prendreCopie(modele)
	if not copie then return nil end
	for _, d in ipairs(copie:GetDescendants()) do
		if d:IsA("BasePart") then
			d.Anchored = true
			d.CanCollide = false
			d.CanQuery = false
			d.CanTouch = false
		end
	end
	copie.Name = "CorpsMortPredite"
	return copie
end

---------------------------------------------------------------------------
-- IMAGE PAR IMAGE
---------------------------------------------------------------------------
local function figer(f)
	if f.fige then return end
	f.fige = true
	for _, p in ipairs(f.pieces) do
		if p.Parent then
			p.AssemblyLinearVelocity = Vector3.zero
			p.AssemblyAngularVelocity = Vector3.zero
			p.Anchored = true
		end
	end
end

local function jouerSonChute(f, position)
	if not modeleSon.IsLoaded then return end
	local cam = workspace.CurrentCamera
	local d = cam and (cam.CFrame.Position - position).Magnitude or 0
	local v = math.clamp(1 - (d - 20) / 140, 0, 0.85)
	if f.tueurLocal then v = math.max(v, 0.6) end -- le tueur l'entend toujours (confirmation du kill)
	v *= f.volume
	if v < 0.03 then return end
	local s = modeleSon:Clone()
	s.Volume = 1.25 * v
	s.PlaybackSpeed = f.hauteurSon
	s.Parent = SoundService
	s:Play()
	Debris:AddItem(s, 2)
end

local function poussiere(f, position)
	if f.lod < 0.5 then return end
	local hote = Instance.new("Part")
	hote.Anchored = true
	hote.CanCollide = false
	hote.CanQuery = false
	hote.CanTouch = false
	hote.Transparency = 1
	hote.Size = Vector3.new(2.2, 0.1, 1.2)
	hote.CFrame = CFrame.new(position)
	hote.Parent = f.dossier
	local e = Instance.new("ParticleEmitter")
	e.Enabled = false
	e.Texture = "rbxasset://textures/particles/smoke_main.dds"
	e.Color = ColorSequence.new(f.teintePoussiere, C.POUSSIERE)
	e.LightEmission = 0.15
	e.LightInfluence = 0.8
	e.Lifetime = NumberRange.new(0.45, 0.85)
	e.Speed = NumberRange.new(2, 5)
	e.SpreadAngle = Vector2.new(80, 80)
	e.EmissionDirection = Enum.NormalId.Top
	e.Drag = 4
	e.Acceleration = Vector3.new(0, 1.5, 0)
	e.Rotation = NumberRange.new(0, 360)
	e.RotSpeed = NumberRange.new(-40, 40)
	e.Shape = Enum.ParticleEmitterShape.Box
	e.ShapeStyle = Enum.ParticleEmitterShapeStyle.Volume
	e.Size = NumberSequence.new({ NumberSequenceKeypoint.new(0, 0.5), NumberSequenceKeypoint.new(1, 1.7) })
	e.Transparency = NumberSequence.new({ NumberSequenceKeypoint.new(0, 0.55), NumberSequenceKeypoint.new(1, 1) })
	e.Parent = hote
	e:Emit(math.floor(12 * f.lod))
	-- 4-5 grains brillants couleur d'accent (la « signature » du skin, à peine visible)
	local g = Instance.new("ParticleEmitter")
	g.Enabled = false
	g.Texture = "rbxasset://textures/particles/sparkles_main.dds"
	g.Color = ColorSequence.new(f.accent)
	g.LightEmission = 1
	g.LightInfluence = 0
	g.Lifetime = NumberRange.new(0.3, 0.55)
	g.Speed = NumberRange.new(3, 6)
	g.SpreadAngle = Vector2.new(60, 60)
	g.EmissionDirection = Enum.NormalId.Top
	g.Drag = 3
	g.Acceleration = Vector3.new(0, -8, 0)
	g.Size = NumberSequence.new({ NumberSequenceKeypoint.new(0, 0.16), NumberSequenceKeypoint.new(1, 0) })
	g.Parent = hote
	g:Emit(5)
end

local function maj(f, t, dt)
	-- (tests) TestFinisherFige : la boucle de Finishers arrête le temps ; on arrête aussi la physique
	local fige = joueur:GetAttribute("TestFinisherFige")
	if type(fige) == "number" and t >= fige then figer(f) end

	if not f.fige then
		local calme = true
		for _, p in ipairs(f.pieces) do
			if p.Parent then
				local v = p.AssemblyLinearVelocity
				local n = v.Magnitude
				if n > C.VMAX then p.AssemblyLinearVelocity = v * (C.VMAX / n) end
				if n > C.SEUIL_CALME then calme = false end
			end
		end
		-- figé dès qu'il ne bouge presque plus (fini les micro-vibrations au sol), et au plus tard quand il s'efface
		if t >= C.CALME and calme then
			f.calmeDepuis = f.calmeDepuis or t
			if t - f.calmeDepuis > 0.12 then figer(f) end
		else
			f.calmeDepuis = nil
		end
		if t >= C.FONDU[1] then figer(f) end
	end

	-- contact avec le sol : son + poussière (une seule fois), en regardant sous le torse
	if not f.auSol and t > 0.04 and f.torse.Parent then
		local pos = f.torse.Position
		-- (après 0,8 s : rayon plus long, pour un corps resté à moitié assis contre un mur)
		local r = workspace:Raycast(pos, Vector3.new(0, -(f.hautTorse + (t > 0.8 and 1.6 or 0)), 0), f.params)
		if r and (f.torse.AssemblyLinearVelocity.Y < 1 or f.fige) then
			f.auSol = true
			for _, vf in ipairs(f.forces) do vf.Enabled = false end -- il retombe de tout son poids
			jouerSonChute(f, r.Position)
			poussiere(f, r.Position + Vector3.new(0, 0.15, 0))
		end
	end

	-- il s'efface : contour fin couleur d'accent, puis transparence
	if t >= C.FONDU[1] - 0.15 then
		local k = seg(t, C.FONDU[1], C.FONDU[2])
		local c = seg(t, C.FONDU[1] - 0.15, C.FONDU[1] + 0.1) * (1 - seg(t, C.FONDU[1] + 0.25, C.FONDU[2]))
		f.contour.OutlineTransparency = 1 - 0.55 * c
		f.contour.FillTransparency = 1 - 0.18 * c
		if k > 0 then
			for _, p in ipairs(f.visibles) do
				if p.Parent then p.Transparency = f.transp0[p] + (1 - f.transp0[p]) * k end
			end
			for _, d in ipairs(f.decals) do
				if d.Parent then d.Transparency = k end
			end
			if f.grains and not f.grainsPartis then
				f.grainsPartis = true
				f.grains.Enabled = true
			end
		end
		if f.grains and t >= C.FONDU[2] - 0.15 then f.grains.Enabled = false end
	end
end

---------------------------------------------------------------------------
-- DÉPART
---------------------------------------------------------------------------
-- modele = corps de la victime ; impact = point touché (pour un baril : son centre) ; posTueur = position du tueur ;
-- tete = headshot ; couleur = accent du skin ; arme = "Sheriff" ou "Baril" ; charge = finishers qui tournent déjà
function M.demarrer(modele, impact, posTueur, tete, couleur, arme, dossierParent, charge, tueur)
	if typeof(modele) ~= "Instance" then return nil end
	local torse = modele:FindFirstChild("UpperTorso") or modele:FindFirstChild("Torso")
	if not (torse and torse:IsA("BasePart")) then return nil end
	local copie = prendreCopie(modele)
	if not copie then return nil end

	local cam = workspace.CurrentCamera
	local centre = torse.Position
	local distance = cam and (cam.CFrame.Position - centre).Magnitude or 0
	local hasard = Random.new(math.floor(centre.X * 13 + centre.Z * 7 + centre.Y * 3))
	local accent = typeof(couleur) == "Color3" and couleur or Color3.fromRGB(235, 235, 240)

	-- sens de la poussée : du tueur vers l'impact (tir), depuis le baril vers le corps (explosion)
	local baril = arme == "Baril"
	local dir
	if baril and typeof(impact) == "Vector3" then
		dir = centre - impact
	elseif typeof(posTueur) == "Vector3" then
		dir = (typeof(impact) == "Vector3" and impact or centre) - posTueur
	else
		dir = -torse.CFrame.LookVector
	end
	dir = Vector3.new(dir.X, 0, dir.Z)
	dir = dir.Magnitude > 0.01 and dir.Unit or Vector3.new(0, 0, -1)

	local f = {
		t0 = os.clock(), modele = modele, maj = maj, fin = C.FIN, vitesse = 1,
		volume = volumeEffets(),
		tueurLocal = (tueur ~= nil and tueur == joueur)
			or (typeof(posTueur) == "Vector3" and cam ~= nil and (cam.CFrame.Position - posTueur).Magnitude < 8),
		lod = math.clamp(1 - 0.15 * (tonumber(charge) or 0), 0.4, 1) * ((distance > 140) and 0.5 or 1),
		accent = accent,
		teintePoussiere = C.POUSSIERE:Lerp(accent, 0.38),
		hauteurSon = 0.92 + 0.16 * hasard:NextNumber(),
		pieces = {}, visibles = {}, transp0 = {}, decals = {},
	}

	-- articulations : BallSocket gardés (limites à nous), sinon créés depuis les Motor6D (vieux rigs)
	local nb = 0
	for _, d in ipairs(copie:GetDescendants()) do
		if d:IsA("BallSocketConstraint") and not d:FindFirstAncestorOfClass("Accessory") then
			local l = limitesDe(d.Name) or limitesDe(d.Attachment0 and d.Attachment0.Name or "")
			if l then
				d.LimitsEnabled = true
				d.UpperAngle = l[1]
				d.TwistLimitsEnabled = true
				d.TwistLowerAngle = l[2]
				d.TwistUpperAngle = l[3]
			end
			d.Enabled = true
			nb += 1
		end
	end
	local function rotule(nom, a0, a1)
		local b = Instance.new("BallSocketConstraint")
		b.Name = nom .. "BallSocket"
		b.Attachment0 = a0
		b.Attachment1 = a1
		local l = limitesDe(nom) or { 45, -45, 45 }
		b.LimitsEnabled = true
		b.UpperAngle = l[1]
		b.TwistLimitsEnabled = true
		b.TwistLowerAngle = l[2]
		b.TwistUpperAngle = l[3]
		b.Parent = a1.Parent
		nb += 1
	end
	local sansRotule = nb == 0
	for _, j in ipairs(copie:GetDescendants()) do
		if j:IsA("Motor6D") then
			if sansRotule and j.Part0 and j.Part1 and j.Part0.Name ~= "HumanoidRootPart" and j.Part1.Name ~= "HumanoidRootPart" then
				local a0 = Instance.new("Attachment")
				a0.Name = "RagdollA0"
				a0.CFrame = j.C0
				a0.Parent = j.Part0
				local a1 = Instance.new("Attachment")
				a1.Name = "RagdollA1"
				a1.CFrame = j.C1
				a1.Parent = j.Part1
				rotule(j.Name, a0, a1)
			end
			j:Destroy()
		end
	end
	-- articulations déjà cassées à la mort (BreakJointsOnDeath) : on les retrouve par les points d'attache du squelette
	-- (« LeftElbowRigAttachment » dans le haut ET dans le bas du bras = le coude, etc.)
	if nb == 0 then
		local parNom = {}
		for _, a in ipairs(copie:GetDescendants()) do
			if a:IsA("Attachment") and a.Parent:IsA("BasePart") and a.Parent.Name ~= "HumanoidRootPart"
				and string.sub(a.Name, -13) == "RigAttachment" and not a:FindFirstAncestorOfClass("Accessory") then
				parNom[a.Name] = parNom[a.Name] or {}
				table.insert(parNom[a.Name], a)
			end
		end
		-- (l'attache 0 doit être sur la pièce « parent », plus près du bassin : les limites en dépendent)
		local RANG = { LowerTorso = 0, UpperTorso = 1, Head = 2, UpperArm = 2, LowerArm = 3, Hand = 4, UpperLeg = 1, LowerLeg = 2, Foot = 3 }
		local function rang(p)
			local n = string.gsub(string.gsub(p.Name, "^Left", ""), "^Right", "")
			return RANG[n] or 5
		end
		for nom, l in pairs(parNom) do
			if #l == 2 then
				local a, b = l[1], l[2]
				if rang(b.Parent) < rang(a.Parent) then a, b = b, a end
				rotule(string.sub(nom, 1, -14), a, b)
			end
		end
	end

	-- pièces : non ancrées, groupe ragdoll ; les accessoires suivent sans peser ni accrocher
	local groupe = groupeOk() and C.GROUPE or nil
	local racine = copie:FindFirstChild("HumanoidRootPart")
	if racine then racine:Destroy() end
	for _, d in ipairs(copie:GetDescendants()) do
		if d:IsA("BasePart") then
			local accessoire = d:FindFirstAncestorOfClass("Accessory") ~= nil
			d.Anchored = false
			d.CanQuery = false
			d.CanTouch = false
			d.CanCollide = (not accessoire) and groupe ~= nil
			d.Massless = accessoire
			d.LocalTransparencyModifier = 0
			if groupe then d.CollisionGroup = groupe end
			if not accessoire then
				d.CustomPhysicalProperties = PhysicalProperties.new(1, 0.7, 0, 1, 1) -- frotte, ne rebondit pas
			end
			table.insert(f.pieces, d)
			if d.Transparency < 0.95 then
				table.insert(f.visibles, d)
				f.transp0[d] = d.Transparency
			end
		elseif d:IsA("Decal") then
			table.insert(f.decals, d)
		end
	end
	f.torse = copie:FindFirstChild(torse.Name) or f.pieces[1]
	if not f.torse then copie:Destroy() return nil end
	-- (contact = le torse est COUCHÉ : son centre à une demi-épaisseur du sol, sur le dos ou sur le côté ; 2026-12-10, vu en
	-- jeu : avec la demi-hauteur, le « contact » partait 0,1 s après le tir et coupait la gravité allégée)
	f.hautTorse = math.max(f.torse.Size.X, f.torse.Size.Z) / 2 + 0.25

	f.dossier = Instance.new("Folder")
	f.dossier.Name = "FinisherRagdoll"
	f.dossier.Parent = dossierParent or workspace
	copie:PivotTo(copie:GetPivot() + Vector3.new(0, C.SOULEVE, 0))
	copie.Parent = f.dossier
	-- (2026-12-10, vu en jeu : en entrant dans le workspace, le Humanoid gardé remet bras et jambes R15 « sans collision »
	-- (réglage par défaut des persos) : ils passaient sous le sol. La collision est donc rétablie APRÈS le parentage.)
	for _, d in ipairs(f.pieces) do
		if not d:FindFirstAncestorOfClass("Accessory") then d.CanCollide = groupe ~= nil end
	end
	cacherCorps(modele)

	-- rayon « sol » : ne voit que ce que le ragdoll touche (le décor), jamais les persos ni les effets
	local params = RaycastParams.new()
	params.FilterType = Enum.RaycastFilterType.Exclude
	local exclus = { f.dossier, modele }
	for _, pl in ipairs(Players:GetPlayers()) do
		if pl.Character then table.insert(exclus, pl.Character) end
	end
	local bots = workspace:FindFirstChild("ArenaBots")
	if bots then table.insert(exclus, bots) end
	params.FilterDescendantsInstances = exclus
	params.RespectCanCollide = true
	if groupe then params.CollisionGroup = groupe end
	f.params = params

	-- LA POUSSÉE : le haut du corps plus vite que les jambes (il bascule), un peu vers le haut (les pieds décollent)
	local P = (baril and C.BARIL) or (tete and C.TETE) or C.TIR
	local yPieds, yTete = math.huge, -math.huge
	for _, p in ipairs(f.pieces) do
		yPieds = math.min(yPieds, p.Position.Y)
		yTete = math.max(yTete, p.Position.Y)
	end
	local hauteur = math.max(yTete - yPieds, 1)
	-- gravité allégée pendant la chute (voir C.ALLEGE)
	f.forces = {}
	for _, p in ipairs(f.pieces) do
		if not p.Massless then
			local a = Instance.new("Attachment")
			a.Name = "RagdollCentre"
			a.Parent = p
			local vf = Instance.new("VectorForce")
			vf.Attachment0 = a
			vf.RelativeTo = Enum.ActuatorRelativeTo.World
			vf.ApplyAtCenterOfMass = true
			vf.Force = Vector3.new(0, p.Mass * workspace.Gravity * C.ALLEGE, 0)
			vf.Parent = p
			table.insert(f.forces, vf)
		end
	end
	local varie = 0.9 + 0.2 * hasard:NextNumber()
	local cote = dir:Cross(Vector3.yAxis).Unit * (hasard:NextNumber() - 0.5) * 4
	for _, p in ipairs(f.pieces) do
		if not p.Massless then
			local h = math.clamp((p.Position.Y - yPieds) / hauteur, 0, 1) -- 0 aux pieds, 1 à la tête
			local v = dir * ((P.bas + (P.haut - P.bas) * h) * varie) + Vector3.new(0, P.monte * (0.6 + 0.4 * h), 0) + cote * h
			if tete and p.Name == "Head" then v += dir * (P.tete - P.haut) + Vector3.new(0, 2, 0) end
			p.AssemblyLinearVelocity = v
			if baril and P.tourne then
				p.AssemblyAngularVelocity = Vector3.yAxis:Cross(dir).Unit * P.tourne * varie
			end
		end
	end

	-- contour du fondu (couleur d'accent, caché derrière les murs comme le reste du jeu)
	local hl = Instance.new("Highlight")
	hl.Adornee = copie
	hl.FillColor = accent
	hl.OutlineColor = accent
	hl.FillTransparency = 1
	hl.OutlineTransparency = 1
	hl.DepthMode = Enum.HighlightDepthMode.Occluded
	hl.Parent = f.dossier
	f.contour = hl
	-- quelques grains couleur d'accent qui montent pendant qu'il s'efface
	if f.lod >= 0.5 then
		local g = Instance.new("ParticleEmitter")
		g.Enabled = false
		g.Texture = "rbxasset://textures/particles/sparkles_main.dds"
		g.Color = ColorSequence.new(accent, Color3.new(1, 1, 1))
		g.LightEmission = 1
		g.LightInfluence = 0
		g.Lifetime = NumberRange.new(0.35, 0.6)
		g.Speed = NumberRange.new(1, 2.5)
		g.SpreadAngle = Vector2.new(30, 30)
		g.EmissionDirection = Enum.NormalId.Top
		g.Acceleration = Vector3.new(0, 3, 0)
		g.Rate = math.floor(28 * f.lod)
		g.Shape = Enum.ParticleEmitterShape.Box
		g.ShapeStyle = Enum.ParticleEmitterShapeStyle.Volume
		g.Size = NumberSequence.new({ NumberSequenceKeypoint.new(0, 0.14), NumberSequenceKeypoint.new(1, 0) })
		g.Transparency = NumberSequence.new({ NumberSequenceKeypoint.new(0, 0.2), NumberSequenceKeypoint.new(1, 1) })
		g.Parent = f.torse
		f.grains = g
	end

	maj(f, 0, 0)
	return f
end

return M
