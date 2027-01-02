--[[
	FINISHERS : effet de kill propre au skin du Sheriff, vu par TOUS les joueurs (demande du user 2026-12-06 :
	« quand je fais un kill, un finisher en rapport avec ce skin de revolver »).

	Le serveur envoie R.Finisher(nom, modele, impact, positionTueur, tete) quand un JOUEUR tue au Sheriff et que
	son arme a un finisher (Gaia : l'arme a des ailes « Wing_Left »). Le serveur fige aussi le corps (toutes ses
	pièces ancrées) : chaque client voit la même pose, puis dessine l'effet chez lui.

	« GAIA » (revolver organique-cristallin, blanc nacré + rubis) = FLORAISON DE CRISTAL :
	  0.00 s  le cristal part de l'impact et recouvre le corps (un front rouge qui laisse du blanc nacré)
	  ~0.1 s  des cristaux rubis (les vrais cristaux du revolver) jaillissent du corps, contour rouge
	  0.34 s  deux ailes de lames blanches (fil rubis) s'ouvrent dans le dos, le corps se soulève, la lumière monte
	  0.88 s  ÉCLATEMENT : éclats de verre blancs et rubis qui rebondissent au sol, flash, onde, paillettes
	  ensuite le cœur de cristal du revolver flotte, tourne, puis se dissout (tout a disparu à 3 s)
	Tout est local (rien n'est répliqué) : le vrai corps est juste rendu invisible chez chaque client.

	« EAU » (Sheriff Water Gun) = LA BOULE D'EAU QUI ÉCLATE (2,6 s) :
	  module ReplicatedStorage.FinisherEau (rework du 2026-12-09) ; l'ancienne bulle (section « EAU ») reste en secours.
	« RGX » (tous les autres Sheriff) = DÉSINTÉGRATION NUMÉRIQUE « prestige », ~2,6 s en 5 temps : voir la section « RGX ».
	« COUTEAU » (2026-12-09, TOUS les couteaux) = RAGDOLL FIGÉ PUIS COUPE HORIZONTALE (1,7 s) : module
	  ReplicatedStorage.FinisherCouteau ; chez le tueur, ArenaJeu joue la coupe (GESTES.coupFinisher).
	« RAGDOLL » (2026-12-10, skins simples : champ `finisher` de la table SKINS -> attribut « Finisher » de l'outil) =
	  vrai ragdoll physique sur une copie du corps (~2,4 s) : module ReplicatedStorage.FinisherRagdoll.
	(2026-12-09 : un finisher à CHAQUE kill d'un joueur, au Sheriff, au couteau ou au baril.)
]]

local Players = game:GetService("Players")
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local RunService = game:GetService("RunService")
local TweenService = game:GetService("TweenService")
local HttpService = game:GetService("HttpService")
local ContentProvider = game:GetService("ContentProvider")
local SoundService = game:GetService("SoundService")

local joueur = Players.LocalPlayer
local camera = workspace.CurrentCamera
local remote = ReplicatedStorage:WaitForChild("ArenaRemotes"):WaitForChild("Finisher", 30)
if not remote then
	warn("[SIX SHOTS] Finishers : remote « Finisher » introuvable, pas de finisher.")
	return
end

local DISTANCE_MAX = 400     -- plus loin : pas d'effet, le corps disparaît juste au moment de l'éclatement
local MAX_EN_MEME_TEMPS = 6  -- au-delà (kills en rafale) : pareil (6 depuis que le finisher RGX dure ~2,6 s)

local GAIA = {
	BLANC = Color3.fromRGB(244, 244, 250), -- nacre du revolver
	RUBIS = Color3.fromRGB(255, 26, 52),   -- cristaux et veines
	ROSE = Color3.fromRGB(255, 120, 140),  -- lumière de l'éclatement
	ONDE = 0.42,          -- s : le cristal a recouvert tout le corps
	AILES = { 0.34, 0.74 }, -- s : les ailes s'ouvrent entre ces deux moments
	ECLAT = 0.88,         -- s : éclatement
	COEUR = 1.45,         -- s après l'éclatement : le cœur de cristal se dissout
	FIN = 3.0,            -- s : tout a disparu
	SOULEVE = 0.35,       -- studs : le corps monte pendant la charge
	MAX_ECLATS = 70,
	GRAVITE = 70,
}
-- ailes : 3 lames de chaque côté (longueur et largeur en studs, angle au-dessus de l'horizontale une fois ouvertes, recul)
local PLUMES = {
	{ long = 3.0, large = 0.62, angle = 55, recul = 0.28 },
	{ long = 2.5, large = 0.55, angle = 30, recul = 0.38 },
	{ long = 1.9, large = 0.48, angle = 8, recul = 0.48 },
}
-- sons sous licence déjà utilisés par le skin Gaia (Pro Sound Effects + carillon cristal) + glace et verre (Pro Sound Effects)
local ID = {
	CRISTAL = "rbxassetid://9125611419", -- glace qui se forme et craque
	VERRE = "rbxassetid://9114604477",   -- verre qui éclate
	CARILLON = "rbxassetid://97831431233822",
	WHOOSH = "rbxassetid://9125517884",
	CLUNK = "rbxassetid://9125626478",
	RGX_TIC = "rbxassetid://99779642647996", -- RGX_Sheriff_KillTick (son RGX du jeu, compte du créateur)
	-- finisher « Eau » (Pro Sound Effects) : bulles sous l'eau, deux gerbes d'eau, coup de pression
	EAU_BULLES = "rbxassetid://9120310416",
	EAU_PLOUF = "rbxassetid://9125703162",
	EAU_GERBE = "rbxassetid://9125702803",
	EAU_PRESSION = "rbxassetid://9113044832",
}
-- t = secondes depuis le kill, vol, vit = hauteur, debut = secondes sautées au début, duree = coupé en douceur après
local SONS_GAIA = {
	{ t = 0.00, id = ID.CRISTAL, vol = 0.28, vit = 1.15, debut = 0.27, duree = 0.85 },  -- le cristal se forme
	{ t = 0.02, id = ID.CARILLON, vol = 0.22, vit = 1.00, duree = 0.9 },               -- note douce
	{ t = 0.36, id = ID.WHOOSH, vol = 0.22, vit = 0.80, duree = 0.7 },                 -- les ailes s'ouvrent
	{ t = 0.42, id = ID.CARILLON, vol = 0.20, vit = 1.26, duree = 0.7 },               -- 2e note (ça monte)
	{ t = 0.88, id = ID.CLUNK, vol = 0.35, vit = 0.70, duree = 1.0 },                  -- éclatement : coup sourd
	{ t = 0.88, id = ID.VERRE, vol = 0.42, vit = 1.10, debut = 0.04, duree = 0.75 },   -- le verre éclate
	{ t = 0.90, id = ID.CARILLON, vol = 0.30, vit = 1.00, duree = 1.4 },               -- accord cristal
	{ t = 0.90, id = ID.CARILLON, vol = 0.20, vit = 1.50, duree = 1.4 },
	{ t = 0.90, id = ID.CARILLON, vol = 0.24, vit = 2.00, duree = 1.4 },
	{ t = 2.30, id = ID.CARILLON, vol = 0.12, vit = 3.00, duree = 0.6 },               -- le cœur se dissout
}

-- les vrais cristaux du revolver Gaia (ReplicatedStorage.SheriffMesh_Gaia ou SheriffMesh) ; sinon des cristaux en blocs
local sourceArme = ReplicatedStorage:FindFirstChild("SheriffMesh_Gaia") or ReplicatedStorage:WaitForChild("SheriffMesh", 10)
local CRISTAL_COEUR = sourceArme and sourceArme:FindFirstChild("Barillet_Neon_CrystalCore", true)
local CRISTAL_GRAPPE = sourceArme and sourceArme:FindFirstChild("Barillet_Neon_CrystalShards", true)

-- (2026-12-23) COULEURS À 10 ROBUX : le finisher d'une couleur s'appelle « <finisher>@<id> ». lancerFinisher sépare les deux et
-- pose ici la couleur en cours ; les modules sont alors pris aux teintes de cette couleur (nil : ceux d'origine).
local COULEURS = require(ReplicatedStorage:WaitForChild("CouleursSkins"))
COULEURS.veiller()
local couleurEnCours = nil
-- les teintes du finisher de Gaia, qui n'a pas de module à lui : posées au départ et à chaque image de chaque effet
local TEINTES_GAIA = { BLANC = GAIA.BLANC, RUBIS = GAIA.RUBIS, ROSE = GAIA.ROSE }
local function teindreGaia(id)
	if GAIA.couleur == id then return end
	GAIA.couleur = id
	for cle, c in pairs(TEINTES_GAIA) do GAIA[cle] = id and COULEURS.teinte(id, c, true) or c end
end

local dossierEffets = Instance.new("Folder")
dossierEffets.Name = "ArenaFinishers"
dossierEffets.Parent = workspace

---------------------------------------------------------------------------
-- OUTILS
---------------------------------------------------------------------------
local function seg(x, a, b) return math.clamp((x - a) / (b - a), 0, 1) end
local function out3(x) return 1 - (1 - x) ^ 3 end
local function in2(x) return x * x end
local function io3(x) return x < 0.5 and 4 * x ^ 3 or 1 - (-2 * x + 2) ^ 3 / 2 end
local function outBack(x, s) s = s or 1.7 return 1 + (s + 1) * (x - 1) ^ 3 + s * (x - 1) ^ 2 end
local function hasard(a, b) return a + math.random() * (b - a) end
local function directionHasard()
	local z = hasard(-1, 1)
	local a = hasard(0, math.pi * 2)
	local r = math.sqrt(1 - z * z)
	return Vector3.new(r * math.cos(a), z, r * math.sin(a))
end

local function volumeEffets()
	local brut = joueur:GetAttribute("ReglagesActifs")
	if type(brut) == "string" then
		local ok, t = pcall(function() return HttpService:JSONDecode(brut) end)
		if ok and type(t) == "table" and type(t.volEffets) == "number" then return t.volEffets end
	end
	return 0.8
end

local function nouvellePiece(classe, taille, cf, couleur, matiere, parent)
	local p = Instance.new(classe)
	p.Anchored = true
	p.CanCollide = false
	p.CanQuery = false
	p.CanTouch = false
	p.CastShadow = false
	p.TopSurface = Enum.SurfaceType.Smooth
	p.BottomSurface = Enum.SurfaceType.Smooth
	p.Size = taille
	p.CFrame = cf
	p.Color = couleur
	p.Material = matiere
	p.Parent = parent
	return p
end

local function paramsSol(modele)
	local p = RaycastParams.new()
	local cartes = workspace:FindFirstChild("ArenaCartes")
	if cartes then
		p.FilterType = Enum.RaycastFilterType.Include
		p.FilterDescendantsInstances = { cartes }
	else
		p.FilterType = Enum.RaycastFilterType.Exclude
		p.FilterDescendantsInstances = { dossierEffets, modele }
	end
	return p
end

local function torseDe(modele)
	return modele:FindFirstChild("UpperTorso") or modele:FindFirstChild("Torso") or modele:FindFirstChild("HumanoidRootPart")
end

-- le vrai corps disparaît (chez nous seulement)
local function cacherPiece(p)
	p.Transparency = 1
	for _, d in ipairs(p:GetChildren()) do
		if d:IsA("Decal") then d.Transparency = 1 end
	end
end
-- (2026-12-19, MORT PRÉDITE) [corps] = os.clock() jusqu'où il reste visible : un kill joué d'avance que le serveur a
-- refusé (voir plus bas) ; un « cacher » prévu avant le refus ne le refait pas disparaître (la vraie mort efface la note)
local vivantJusqua = setmetatable({}, { __mode = "k" })
local function cacherCorps(modele)
	if not modele then return end
	local vivant = vivantJusqua[modele]
	if vivant and os.clock() < vivant then return end
	for _, d in ipairs(modele:GetDescendants()) do
		if d:IsA("BasePart") or d:IsA("Decal") then
			d.Transparency = 1
			if d:IsA("BasePart") then d.CanCollide = false; d.CanQuery = false; d.CanTouch = false end -- on peut traverser
		elseif d:IsA("BillboardGui") then
			d.Enabled = false
		end
	end
end

---------------------------------------------------------------------------
-- SONS (3D, à l'endroit du kill)
---------------------------------------------------------------------------
local dossierSons = Instance.new("Folder")
dossierSons.Name = "FinishersSons"
dossierSons.Parent = SoundService
local modelesSons = {}
local function modeleSon(id)
	local m = modelesSons[id]
	if not m then
		m = Instance.new("Sound")
		m.SoundId = id
		m.Parent = dossierSons
		modelesSons[id] = m
	end
	return m
end
task.spawn(function()
	local liste = {}
	for _, id in pairs(ID) do table.insert(liste, modeleSon(id)) end
	pcall(function() ContentProvider:PreloadAsync(liste) end)
end)

local function jouerSon(hote, s, volume)
	local son = modeleSon(s.id):Clone()
	son.Volume = s.vol * volume
	son.PlaybackSpeed = s.vit or 1
	son.RollOffMode = Enum.RollOffMode.InverseTapered
	son.RollOffMinDistance = 14
	son.RollOffMaxDistance = 280
	son.Parent = hote
	if s.debut then son.TimePosition = s.debut end
	son:Play()
	local duree = s.duree or 3
	task.delay(math.max(0, duree - 0.3), function()
		if son.Parent then
			TweenService:Create(son, TweenInfo.new(0.3, Enum.EasingStyle.Sine, Enum.EasingDirection.In), { Volume = 0 }):Play()
		end
	end)
	task.delay(duree + 0.05, function() son:Destroy() end)
end

---------------------------------------------------------------------------
-- MORCEAUX DE L'EFFET
---------------------------------------------------------------------------
-- copie « cristal » d'une pièce du corps : même forme, blanc nacré (d'abord rouge vif : le front de l'onde)
local function copieCristal(p, parent)
	if p:FindFirstChildOfClass("WrapLayer") then return nil end -- vêtement 3D : sa forme ne suit plus le corps, on le cache juste
	local ok, c = pcall(function()
		local avant = p.Archivable
		p.Archivable = true
		local copie = p:Clone()
		p.Archivable = avant
		return copie
	end)
	if not ok or not c then return nil end
	for _, e in ipairs(c:GetChildren()) do
		if e:IsA("DataModelMesh") then
			if e:IsA("FileMesh") then pcall(function() e.TextureId = "" end) end
		else
			e:Destroy()
		end
	end
	if c:IsA("MeshPart") then pcall(function() c.TextureID = "" end) end
	c.Anchored = true
	c.CanCollide = false
	c.CanQuery = false
	c.CanTouch = false
	c.CastShadow = true
	c.Transparency = 0
	c.Reflectance = 0.15
	c.Material = Enum.Material.Neon
	c.Color = GAIA.RUBIS
	c.Parent = parent
	return c
end

-- un cristal rubis : le vrai cristal du revolver (grappe ou cœur) agrandi, sinon un prisme carré
local function nouveauCristal(source, longueur, cf, parent)
	local c, taille
	if source then
		c = source:Clone()
		for _, e in ipairs(c:GetChildren()) do e:Destroy() end
		local s = source.Size
		taille = s * (longueur / math.max(s.X, s.Y, s.Z))
		c.Anchored = true
		c.CanCollide = false
		c.CanQuery = false
		c.CanTouch = false
		c.CastShadow = false
		c.Material = Enum.Material.Neon
		c.Color = GAIA.RUBIS
		c.Transparency = 0
		c.CFrame = cf
		c.Parent = parent
	else
		taille = Vector3.new(longueur * 0.32, longueur * 0.32, longueur)
		c = nouvellePiece("Part", taille, cf * CFrame.Angles(0, 0, math.pi / 4), GAIA.RUBIS, Enum.Material.Neon, parent)
	end
	c.Size = taille * 0.01
	return c, taille
end

local function emetteur(parent, props)
	local e = Instance.new("ParticleEmitter")
	e.Enabled = false
	e.LightInfluence = 0
	for k, v in pairs(props) do e[k] = v end
	e.Parent = parent
	return e
end

---------------------------------------------------------------------------
-- GAIA
---------------------------------------------------------------------------
local actifs = {}

local function demarrerGaia(modele, impact, posTueur, tete)
	local torse = torseDe(modele)
	if not torse then return end
	teindreGaia(couleurEnCours)
	local centre = torse.Position
	local f = {
		t0 = os.clock(), modele = modele, pieces = {}, pics = {}, plumes = {}, eclats = {}, sons = 1,
		centre = centre, cfTorse = torse.CFrame, tailleTorse = torse.Size, volume = volumeEffets(),
		params = paramsSol(modele), couleurSkin = couleurEnCours,
		-- (tests) attribut « TestFinisherVitesse » sur le joueur local : 0.1 = 10 fois plus lent, pour voir chaque étape
		vitesse = math.clamp(tonumber(joueur:GetAttribute("TestFinisherVitesse")) or 1, 0.02, 1),
	}
	f.dossier = Instance.new("Folder")
	f.dossier.Name = "FinisherGaia"
	f.dossier.Parent = dossierEffets
	f.statue = Instance.new("Model") -- le corps en cristal + cristaux + ailes (le contour rouge les entoure tous)
	f.statue.Name = "Statue"
	f.statue.Parent = f.dossier

	-- sens de la balle (les éclats partent un peu dans ce sens)
	local dir = posTueur and (centre - posTueur) or -torse.CFrame.LookVector
	dir = Vector3.new(dir.X, 0, dir.Z)
	f.dirBalle = dir.Magnitude > 0.01 and dir.Unit or Vector3.zero

	-- l'onde de cristal part de l'impact (sinon de la tête pour un headshot, sinon du torse)
	local partTete = modele:FindFirstChild("Head")
	local depart = centre
	if typeof(impact) == "Vector3" and (impact - centre).Magnitude < 5 then
		depart = impact
	elseif tete and partTete then
		depart = partTete.Position
	end
	local dmax = 0.5
	for _, d in ipairs(modele:GetDescendants()) do
		if d:IsA("BasePart") and d.Name ~= "HumanoidRootPart" and d.Transparency < 0.95 and not d:FindFirstAncestorOfClass("Tool") then
			local dist = (d.Position - depart).Magnitude
			dmax = math.max(dmax, dist)
			table.insert(f.pieces, { p = d, dist = dist, vol = d.Size.X * d.Size.Y * d.Size.Z })
		end
	end
	if #f.pieces == 0 then
		f.dossier:Destroy()
		return
	end
	for _, e in ipairs(f.pieces) do e.t = 0.02 + e.dist / dmax * GAIA.ONDE end

	-- CRISTAUX RUBIS qui jaillissent : sur les plus grosses pièces (3 sur la plus grosse = le torse)
	local tri = table.clone(f.pieces)
	table.sort(tri, function(a, b) return a.vol > b.vol end)
	for i = 1, math.min(8, #tri) do
		local e = tri[i]
		for _ = 1, (i == 1 and 3 or 1) do
			local sortie = e.p.Position - centre
			sortie = sortie.Magnitude > 0.3 and sortie.Unit or Vector3.zero
			local d = (sortie * 0.75 + directionHasard() * 0.6 + Vector3.new(0, 0.25, 0))
			d = d.Magnitude > 0.01 and d.Unit or Vector3.yAxis
			local longueur = (i == 1) and hasard(1.1, 1.5) or hasard(0.7, 1.05)
			local demiTaille = math.min(e.p.Size.X, e.p.Size.Y, e.p.Size.Z) * 0.5
			local pos = e.p.Position + d * (demiTaille + longueur * 0.2)
			table.insert(f.pics, {
				t = e.t + hasard(0.03, 0.12), longueur = longueur,
				source = (math.random() < 0.25 and CRISTAL_GRAPPE) or CRISTAL_COEUR,
				cf = CFrame.lookAt(pos, pos + d) * CFrame.Angles(0, 0, hasard(0, math.pi * 2)),
			})
		end
	end

	-- ancre invisible : lumière, particules, sons
	local ancre = nouvellePiece("Part", Vector3.new(2, 4.4, 2), CFrame.new(centre), GAIA.BLANC, Enum.Material.SmoothPlastic, f.dossier)
	ancre.Transparency = 1
	f.ancre = ancre
	f.lumiere = Instance.new("PointLight")
	f.lumiere.Color = GAIA.ROSE
	f.lumiere.Range = 12
	f.lumiere.Brightness = 0
	f.lumiere.Shadows = false
	f.lumiere.Parent = ancre
	local front = Instance.new("Attachment")
	front.Parent = ancre
	f.front = front
	f.crepite = emetteur(front, { -- petites étincelles au passage du front de cristal
		Color = ColorSequence.new(GAIA.RUBIS, GAIA.ROSE), LightEmission = 1,
		Size = NumberSequence.new({ NumberSequenceKeypoint.new(0, 0.2), NumberSequenceKeypoint.new(1, 0) }),
		Lifetime = NumberRange.new(0.25, 0.5), Speed = NumberRange.new(3, 7), SpreadAngle = Vector2.new(180, 180),
		Drag = 4, Acceleration = Vector3.new(0, -6, 0),
	})
	f.etincelles = emetteur(ancre, { -- l'éclatement : étincelles rubis
		Shape = Enum.ParticleEmitterShape.Sphere, ShapeInOut = Enum.ParticleEmitterShapeInOut.Outward,
		Color = ColorSequence.new(GAIA.RUBIS, GAIA.ROSE), LightEmission = 1,
		Size = NumberSequence.new({ NumberSequenceKeypoint.new(0, 0.38), NumberSequenceKeypoint.new(1, 0) }),
		Lifetime = NumberRange.new(0.4, 0.9), Speed = NumberRange.new(10, 22), Drag = 4,
		Acceleration = Vector3.new(0, -12, 0),
	})
	f.paillettes = emetteur(ancre, { -- paillettes blanches qui retombent doucement
		Shape = Enum.ParticleEmitterShape.Sphere, ShapeInOut = Enum.ParticleEmitterShapeInOut.Outward,
		Color = ColorSequence.new(GAIA.BLANC), LightEmission = 0.6,
		Size = NumberSequence.new({ NumberSequenceKeypoint.new(0, 0.2), NumberSequenceKeypoint.new(1, 0) }),
		Transparency = NumberSequence.new({ NumberSequenceKeypoint.new(0, 0), NumberSequenceKeypoint.new(0.7, 0.2), NumberSequenceKeypoint.new(1, 1) }),
		Lifetime = NumberRange.new(1.0, 1.8), Speed = NumberRange.new(4, 9), Drag = 2,
		Acceleration = Vector3.new(0, -4, 0), RotSpeed = NumberRange.new(-200, 200), Rotation = NumberRange.new(0, 360),
	})
	f.brume = emetteur(ancre, { -- brume rubis légère
		Texture = "rbxasset://textures/particles/smoke_main.dds",
		Shape = Enum.ParticleEmitterShape.Sphere, ShapeInOut = Enum.ParticleEmitterShapeInOut.Outward,
		Color = ColorSequence.new(GAIA.RUBIS), LightEmission = 0.5,
		Size = NumberSequence.new({ NumberSequenceKeypoint.new(0, 1.5), NumberSequenceKeypoint.new(1, 4) }),
		Transparency = NumberSequence.new({ NumberSequenceKeypoint.new(0, 0.65), NumberSequenceKeypoint.new(1, 1) }),
		Lifetime = NumberRange.new(0.6, 1.0), Speed = NumberRange.new(2, 4), Drag = 3,
	})

	-- contour rouge (comme les liserés du revolver) + remplissage rouge qui monte pendant la charge
	local contour = Instance.new("Highlight")
	contour.Adornee = f.statue
	contour.DepthMode = Enum.HighlightDepthMode.Occluded
	contour.OutlineColor = GAIA.RUBIS
	contour.FillColor = GAIA.RUBIS
	contour.OutlineTransparency = 1
	contour.FillTransparency = 1
	contour.Parent = f.statue
	f.contour = contour

	-- sol sous le corps (pour l'onde de l'éclatement)
	local sol = workspace:Raycast(centre, Vector3.new(0, -8, 0), f.params)
	f.solY = sol and sol.Position.Y + 0.08 or centre.Y - 2.6

	table.insert(actifs, f)
end

local function creerPlumes(f)
	for _, cote in ipairs({ -1, 1 }) do
		for i, def in ipairs(PLUMES) do
			local lame = nouvellePiece("WedgePart", Vector3.new(0.08, def.large, 0.1), f.cfTorse, GAIA.BLANC, Enum.Material.Glass, f.statue)
			lame.Reflectance = 0.2
			local fil = nouvellePiece("Part", Vector3.new(0.09, 0.07, 0.1), f.cfTorse, GAIA.RUBIS, Enum.Material.Neon, f.statue)
			table.insert(f.plumes, { cote = cote, def = def, lame = lame, fil = fil, decal = (i - 1) * 0.04 })
		end
	end
end

local function creerEclat(f, source, rouge)
	local S = source.Size
	local m = math.clamp(math.max(S.X, S.Y, S.Z) / 1.4, 0.55, 1.25)
	local taille = Vector3.new(hasard(0.06, 0.14), hasard(0.22, 0.5), hasard(0.28, 0.62)) * m
	local pos = source.CFrame * Vector3.new(hasard(-0.4, 0.4) * S.X, hasard(-0.4, 0.4) * S.Y, hasard(-0.4, 0.4) * S.Z)
	rouge = rouge or math.random() < 0.18 -- quelques éclats rubis dans le blanc (les veines)
	local p = nouvellePiece("WedgePart", taille, CFrame.new(pos), rouge and GAIA.RUBIS or GAIA.BLANC,
		rouge and Enum.Material.Neon or Enum.Material.Glass, f.dossier)
	p.Reflectance = rouge and 0 or 0.2
	local horiz = (pos - f.centre) * Vector3.new(1, 0, 1)
	if horiz.Magnitude < 0.05 then
		local a = hasard(0, math.pi * 2)
		horiz = Vector3.new(math.cos(a), 0, math.sin(a))
	end
	table.insert(f.eclats, {
		p = p, pos = pos, taille = taille,
		rot = CFrame.fromOrientation(hasard(0, 6.28), hasard(0, 6.28), hasard(0, 6.28)),
		v = horiz.Unit * hasard(8, 17) + Vector3.new(0, hasard(6, 15), 0) + f.dirBalle * hasard(3, 8),
		axe = directionHasard(), w = hasard(5, 14),
		fin = GAIA.ECLAT + hasard(1.1, 1.6),
	})
end

local function eclater(f)
	f.eclate = true
	local sources = {}
	for _, e in ipairs(f.pieces) do
		if e.c then table.insert(sources, { e.c, false }) end
	end
	for _, s in ipairs(f.pics) do
		if s.c then table.insert(sources, { s.c, true }) end
	end
	for _, pl in ipairs(f.plumes) do
		table.insert(sources, { pl.lame, false })
		table.insert(sources, { pl.fil, true })
	end
	local total = 0
	for _, src in ipairs(sources) do
		local S = src[1].Size
		local n = math.clamp(math.floor((S.X * S.Y * S.Z) ^ (1 / 3) * 2.4 + 0.5), 1, 4)
		if src[2] then n = math.min(n, 2) end
		for _ = 1, n do
			if total >= GAIA.MAX_ECLATS then break end
			total += 1
			creerEclat(f, src[1], src[2])
		end
	end
	f.statue:Destroy() -- corps en cristal, cristaux, ailes et contour
	cacherCorps(f.modele)

	-- flash : boule blanche qui gonfle, onde rubis au sol, lumière forte
	f.boule = nouvellePiece("Part", Vector3.new(0.6, 0.6, 0.6), CFrame.new(f.centre), GAIA.BLANC, Enum.Material.Neon, f.dossier)
	f.boule.Shape = Enum.PartType.Ball
	f.boule.Transparency = 0.45
	f.anneau = nouvellePiece("Part", Vector3.new(0.1, 1, 1), CFrame.new(f.centre.X, f.solY, f.centre.Z) * CFrame.Angles(0, 0, math.pi / 2),
		GAIA.RUBIS, Enum.Material.Neon, f.dossier)
	f.anneau.Shape = Enum.PartType.Cylinder
	f.anneau.Transparency = 0.15
	f.etincelles:Emit(45)
	f.paillettes:Emit(35)
	f.brume:Emit(7)

	-- le cœur de cristal du revolver, qui flotte puis se dissout
	local coeur, taille = nouveauCristal(CRISTAL_COEUR, 1.0, CFrame.new(f.centre), f.dossier)
	f.coeur, f.tailleCoeur = coeur, taille
	local l = Instance.new("PointLight")
	l.Color = GAIA.RUBIS
	l.Range = 7
	l.Brightness = 1.6
	l.Shadows = false
	l.Parent = coeur
end

local function majGaia(f, t, dt)
	teindreGaia(f.couleurSkin)
	-- sons
	while SONS_GAIA[f.sons] and t >= SONS_GAIA[f.sons].t do
		jouerSon(f.ancre, SONS_GAIA[f.sons], f.volume)
		f.sons += 1
	end

	if not f.eclate then
		-- 1. ONDE DE CRISTAL : chaque pièce touchée devient cristal (rouge vif puis blanc nacré)
		for _, e in ipairs(f.pieces) do
			if not e.fait and t >= e.t then
				e.fait = true
				e.p.CanCollide = false -- le corps n'a plus aucun effet physique (on le traverse)
				e.cf = e.p.CFrame
				e.c = copieCristal(e.p, f.statue)
				e.tc = t
				cacherPiece(e.p)
				f.front.WorldPosition = e.cf.Position
				f.crepite:Emit(3)
			end
			if e.c and e.tc then
				local k = seg(t, e.tc, e.tc + 0.18)
				e.c.Color = GAIA.RUBIS:Lerp(GAIA.BLANC, k)
				if k >= 0.5 and e.c.Material ~= Enum.Material.Glass then e.c.Material = Enum.Material.Glass end
				if k >= 1 then e.tc = nil end
			end
		end
		-- 2. le corps se soulève pendant la charge, et tremble juste avant d'éclater
		local monte = GAIA.SOULEVE * io3(seg(t, 0.4, GAIA.ECLAT))
		local tremble = seg(t, GAIA.ECLAT - 0.2, GAIA.ECLAT) * 0.035
		local decal = Vector3.new(hasard(-1, 1) * tremble, monte + hasard(-1, 1) * tremble, hasard(-1, 1) * tremble)
		local parts, cfs = {}, {}
		for _, e in ipairs(f.pieces) do
			if e.c then
				table.insert(parts, e.c)
				table.insert(cfs, e.cf + decal)
			end
		end
		-- 3. CRISTAUX RUBIS qui jaillissent
		for _, s in ipairs(f.pics) do
			if t >= s.t then
				if not s.c then s.c, s.taille = nouveauCristal(s.source, s.longueur, s.cf, f.statue) end
				s.c.Size = s.taille * math.max(0.01, outBack(seg(t, s.t, s.t + 0.22), 2.2))
				table.insert(parts, s.c)
				table.insert(cfs, s.cf + decal)
			end
		end
		-- 4. AILES : 3 lames blanches à fil rubis de chaque côté, qui s'ouvrent dans le dos
		if t >= GAIA.AILES[1] then
			if #f.plumes == 0 then creerPlumes(f) end
			local cfT = f.cfTorse + decal
			local charniere = cfT * Vector3.new(0, f.tailleTorse.Y * 0.3, f.tailleTorse.Z * 0.5 + 0.15)
			for _, pl in ipairs(f.plumes) do
				local a0 = GAIA.AILES[1] + pl.decal
				local ouvre = outBack(seg(t, a0, GAIA.AILES[2] + pl.decal), 1.4)
				local pousse = out3(seg(t, a0, a0 + 0.18))
				local ang = math.rad(-78 + (pl.def.angle + 78) * ouvre)
				local r = pl.def.recul
				local dl = Vector3.new(pl.cote * math.cos(ang) * math.cos(r), math.sin(ang), math.cos(ang) * math.sin(r) + 0.12)
				local d = cfT:VectorToWorldSpace(dl.Unit)
				local L = math.max(0.05, pl.def.long * pousse)
				local milieu = charniere + d * (L / 2 + 0.05)
				-- la pointe de la lame vers l'extérieur, le bord droit (avec le fil rubis) en haut
				local cfLame = CFrame.lookAt(milieu, milieu + d, cfT.UpVector) * CFrame.Angles(0, 0, math.pi)
				local largeur = pl.def.large * (0.6 + 0.4 * pousse)
				pl.lame.Size = Vector3.new(0.08, largeur, L)
				pl.fil.Size = Vector3.new(0.09, 0.07, L * 0.97)
				table.insert(parts, pl.lame)
				table.insert(cfs, cfLame)
				table.insert(parts, pl.fil)
				table.insert(cfs, cfLame * CFrame.new(0, -largeur / 2, 0))
			end
		end
		if #parts > 0 then workspace:BulkMoveTo(parts, cfs, Enum.BulkMoveMode.FireCFrameChanged) end
		-- 5. lumière et contour rouge qui montent
		f.lumiere.Brightness = 3.2 * io3(seg(t, 0.25, GAIA.ECLAT))
		f.contour.OutlineTransparency = 1 - seg(t, 0, 0.12)
		f.contour.FillTransparency = 1 - 0.35 * seg(t, GAIA.ECLAT - 0.18, GAIA.ECLAT) -- rougeoie juste avant d'éclater (avant : toute la statue rose et plate)
		if t >= GAIA.ECLAT then eclater(f) end
		return
	end

	-- 6. APRÈS L'ÉCLATEMENT
	local tc = t - GAIA.ECLAT
	f.lumiere.Brightness = 5 * (1 - out3(seg(tc, 0, 0.35)))
	f.lumiere.Range = 14
	if f.boule then
		if tc > 0.2 then
			f.boule:Destroy()
			f.boule = nil
		else
			f.boule.Size = Vector3.one * (0.6 + 3.0 * out3(seg(tc, 0, 0.16)))
			f.boule.Transparency = 0.45 + 0.55 * seg(tc, 0.02, 0.18)
		end
	end
	if f.anneau then
		if tc > 0.6 then
			f.anneau:Destroy()
			f.anneau = nil
		else
			local d = 1 + 12 * out3(seg(tc, 0, 0.55))
			f.anneau.Size = Vector3.new(0.1, d, d)
			f.anneau.Transparency = 0.15 + 0.85 * seg(tc, 0.1, 0.55)
		end
	end
	-- éclats : vraie chute, rebonds au sol, puis ils rétrécissent
	local parts, cfs = {}, {}
	for i = #f.eclats, 1, -1 do
		local e = f.eclats[i]
		if not e.repos then
			e.v = e.v * (1 - math.min(1, 0.5 * dt)) + Vector3.new(0, -GAIA.GRAVITE * dt, 0)
			local pas = e.v * dt
			local touche = workspace:Raycast(e.pos, pas, f.params)
			if touche then
				e.pos = touche.Position + touche.Normal * 0.05
				e.v = (e.v - touche.Normal * e.v:Dot(touche.Normal) * 1.45) * 0.5
				e.w *= 0.45
				if e.v.Magnitude < 3 then e.repos = true end
			else
				e.pos += pas
			end
			e.rot = CFrame.fromAxisAngle(e.axe, e.w * dt) * e.rot
		end
		local k = 1 - seg(t, e.fin, e.fin + 0.35)
		if k <= 0 then
			e.p:Destroy()
			table.remove(f.eclats, i)
		else
			if k < 1 then e.p.Size = e.taille * k end
			table.insert(parts, e.p)
			table.insert(cfs, CFrame.new(e.pos) * e.rot)
		end
	end
	-- le cœur de cristal : apparaît, monte en tournant, puis se dissout en paillettes
	if f.coeur then
		local apparait = outBack(seg(tc, 0, 0.25), 2)
		local disparait = 1 - in2(seg(tc, GAIA.COEUR, GAIA.COEUR + 0.28))
		if disparait <= 0 then
			f.coeur:Destroy()
			f.coeur = nil
		else
			if tc >= GAIA.COEUR and not f.coeurDissous then
				f.coeurDissous = true
				f.front.WorldPosition = f.coeur.Position
				f.crepite:Emit(14)
			end
			local pos = f.centre + Vector3.new(0, 0.2 + 1.5 * out3(seg(tc, 0, 1.6)) + 0.08 * math.sin(tc * 5), 0)
			f.coeur.Size = f.tailleCoeur * math.max(0.01, apparait * disparait)
			table.insert(parts, f.coeur)
			table.insert(cfs, CFrame.new(pos) * CFrame.Angles(0, tc * 3.2, 0) * CFrame.Angles(math.pi / 2, 0, 0))
		end
	end
	if #parts > 0 then workspace:BulkMoveTo(parts, cfs, Enum.BulkMoveMode.FireCFrameChanged) end
end

---------------------------------------------------------------------------
-- « RGX » = DÉSINTÉGRATION NUMÉRIQUE, à la couleur du skin du tueur (vert par défaut).
-- 2026-12-09 (soir, demande du user : « trop rapide, on a à peine le temps de voir l'animation ; je veux en profiter
-- à chaque élimination, une vraie signature du RGX, sans immobiliser le joueur ») : mise en scène en 5 temps, ~2,6 s,
-- chaque étape lisible. Pas un ralenti : chaque temps a son propre rythme (attaque nette, montée lente, tension,
-- climax sec, retombée longue) et les transitions se chevauchent.
--   0.00 s  VERROUILLAGE : flash blanc d'impact sur le corps, 4 crochets de visée qui se referment (petit rebond,
--           ils claquent à 0,22 s), losange RGX qui apparaît en tournant au-dessus de la tête, la lumière s'allume
--   0.30 s  SCAN (0,65 s) : double anneau néon qui monte lentement des pieds à la tête ; chaque pièce qu'il passe
--           devient un HOLOGRAMME qui grésille ; le corps commence à flotter ; un tic numérique à chaque tiers
--   0.95 s  SURCHARGE (0,27 s) : l'hologramme blanchit, tremble et monte ; des particules sont aspirées vers le
--           torse ; les crochets se resserrent en clignotant ; la lumière monte
--   1.22 s  DÉSINTÉGRATION (climax) : flash, le corps éclate en voxels néon (tourbillon), 2 ondes au sol, rayon
--           vertical, gerbe d'étincelles ; les crochets claquent puis s'ouvrent
--   1.22 s  RETOMBÉE (~1,3 s) : une partie des voxels file vers le tueur (la « récompense »), le reste flotte en
--           scintillant ; un cercle numérique tourne au sol puis s'efface ; le losange monte et brille une dernière fois
--   2.60 s  tout a disparu
-- Purement visuel et local : rien ne bloque les tirs ni le joueur, aucune pause, aucun ralenti du jeu. Tout est caché
-- derrière les murs (contour « Occluded », crochets et losange non prioritaires) et reste translucide.
-- Le TUEUR entend déjà le son de kill RGX de son skin (au verrouillage) : chez lui, seuls les sons du climax sont
-- joués (moins forts) ; les autres entendent toute la séquence en 3D.
---------------------------------------------------------------------------
local RGX = {
	CLAQUE = 0.22,               -- s : les crochets se referment sur la cible
	BALAYAGE = { 0.30, 0.95 },   -- s : le scan monte des pieds à la tête
	CHARGE = 0.95,               -- s : début de la surcharge
	CONFIRME = 1.22,             -- s : désintégration
	FIN = 2.6,                   -- s : tout a disparu
	SOULEVE = 0.32,              -- studs : le corps flotte pendant le scan et la surcharge
	MAX_VOXELS = 84,
	VERT = Color3.fromRGB(43, 255, 110),
	PORTEE_LUEUR = 8,            -- studs : la lueur reste autour du corps (14 = tout le décor virait à la couleur du skin)
}
-- t = secondes depuis le kill ; tous = joué aussi chez le tueur (moins fort, voir VOLUME_TUEUR)
local SONS_RGX = {
	{ t = 0.00, id = ID.RGX_TIC, vol = 0.34, vit = 0.85, duree = 0.4 },                -- verrouillage
	{ t = 0.22, id = ID.RGX_TIC, vol = 0.2, vit = 1.12, duree = 0.3 },                 -- les crochets claquent
	{ t = 0.30, id = ID.WHOOSH, vol = 0.13, vit = 1.05, duree = 0.8 },                 -- le scan démarre
	{ t = 0.52, id = ID.RGX_TIC, vol = 0.11, vit = 1.3, duree = 0.25 },                -- un tic à chaque tiers du scan
	{ t = 0.68, id = ID.RGX_TIC, vol = 0.12, vit = 1.45, duree = 0.25 },
	{ t = 0.84, id = ID.RGX_TIC, vol = 0.13, vit = 1.6, duree = 0.25 },
	{ t = 0.95, id = ID.WHOOSH, vol = 0.17, vit = 0.62, duree = 0.4 },                 -- surcharge
	{ t = 1.06, id = ID.RGX_TIC, vol = 0.14, vit = 1.8, duree = 0.2 },
	{ t = 1.14, id = ID.RGX_TIC, vol = 0.15, vit = 2.0, duree = 0.2 },
	{ t = 1.22, id = ID.CLUNK, vol = 0.3, vit = 1.1, duree = 0.6, tous = true },       -- désintégration : coup sec
	{ t = 1.22, id = ID.VERRE, vol = 0.2, vit = 1.6, debut = 0.04, duree = 0.55, tous = true }, -- éclat numérique
	{ t = 1.23, id = ID.RGX_TIC, vol = 0.2, vit = 1.45, duree = 0.35 },
	{ t = 2.02, id = ID.CARILLON, vol = 0.07, vit = 3.0, duree = 0.5 },                -- dernier éclat du losange
}
local VOLUME_TUEUR = 0.55
local VERTICAL = CFrame.Angles(0, 0, math.pi / 2) -- un cylindre Roblox est couché sur X : on le met debout sur Y
local SEGMENTS_CERCLE = 12                         -- cercle numérique au sol après le climax

-- pièce passée par le scan : HOLOGRAMME néon translucide à la couleur du skin (chez nous seulement). (Au test, la
-- matière « champ de force » laissait juste voir le décor au travers : un fantôme terne, pas un hologramme.)
local function hologramme(e, acc)
	local p = e.p
	pcall(function()
		p.Material = Enum.Material.Neon
		p.Color = acc:Lerp(Color3.new(1, 1, 1), 0.12)
		p.Transparency = e.base
		if p:IsA("MeshPart") then p.TextureID = "" end
	end)
	for _, d in ipairs(p:GetChildren()) do
		if d:IsA("Decal") then
			d.Transparency = 1
		elseif d:IsA("SurfaceAppearance") then
			d:Destroy() -- (chez nous seulement) sinon la texture de l'avatar cache la couleur de l'hologramme
		end
	end
end

local function voxelRGX(f, e, t)
	if #f.voxels >= f.maxVoxels then return end
	local p = e.p
	local h = p.Size * 0.5
	local pos = p.CFrame * Vector3.new(hasard(-h.X, h.X), hasard(-h.Y, h.Y), hasard(-h.Z, h.Z))
	local blanc = math.random() < 0.22
	local c = nouvellePiece("Part", Vector3.one * hasard(0.14, 0.34), CFrame.new(pos), blanc and Color3.new(1, 1, 1) or f.acc, Enum.Material.Neon, f.dossier)
	local plat = pos - f.centre
	plat = Vector3.new(plat.X, 0, plat.Z)
	local dir = plat.Magnitude > 0.05 and plat.Unit or directionHasard()
	local tangente = Vector3.new(-dir.Z, 0, dir.X) * f.sensTourbillon -- tourbillon autour du corps
	table.insert(f.voxels, {
		p = c, pos = pos, taille = c.Size, t0 = t, vie = hasard(0.8, 1.25), scint = hasard(0, 6.28),
		v = dir * hasard(5, 10) + tangente * hasard(4, 8) + f.dirBalle * hasard(1, 3) + Vector3.new(0, hasard(2, 6), 0),
		axe = directionHasard(), w = hasard(6, 14), rot = CFrame.Angles(hasard(0, 3), hasard(0, 3), hasard(0, 3)),
		flux = f.cible ~= nil and math.random() < 0.4, -- part ensuite vers le tueur
	})
end

local function majRGX(f, t, dt)
	while SONS_RGX[f.sons] and t >= SONS_RGX[f.sons].t do
		local s = SONS_RGX[f.sons]
		if f.entendu then
			jouerSon(f.hote, s, f.volume)
		elseif s.tous then
			jouerSon(f.hote, s, f.volume * VOLUME_TUEUR)
		end
		f.sons += 1
	end
	local BLANC = Color3.new(1, 1, 1)
	local C = RGX.CONFIRME
	local charge = seg(t, RGX.CHARGE, C) -- 0 -> 1 pendant la surcharge
	local parts, cfs = {}, {}

	if not f.confirme then
		-- CORPS : flash blanc d'impact, puis couleur du skin (le contour grésille) ; il blanchit pendant la surcharge
		local grain = (math.floor(t * 30) % 2 == 0) and 0 or 1
		local impactBlanc = 1 - seg(t, 0.05, 0.16)
		f.contour.FillColor = f.acc:Lerp(BLANC, math.max(impactBlanc, 0.6 * io3(charge)))
		f.contour.FillTransparency = math.clamp(0.05 + 0.5 * seg(t, 0.05, 0.2)
			+ 0.15 * grain * seg(t, 0.12, 0.3) * (1 - charge) - 0.35 * io3(charge), 0, 1)
		f.contour.OutlineColor = (grain == 1 and charge < 0.5) and f.acc or BLANC
		-- le corps FLOTTE (un peu pendant le scan, surtout pendant la surcharge) et TREMBLE pendant la surcharge ;
		-- de temps en temps une pièce « saute » de côté (glitch)
		f.leve = RGX.SOULEVE * (0.3 * io3(seg(t, RGX.BALAYAGE[1], RGX.CHARGE)) + 0.7 * io3(charge))
		local amp = 0.05 * charge * charge
		local tremble = Vector3.new(hasard(-amp, amp), f.leve, hasard(-amp, amp))
		local saute = (charge > 0 and math.random() < 0.35) and math.random(1, #f.pieces) or 0
		for i, e in ipairs(f.pieces) do
			if e.p:IsDescendantOf(workspace) then -- (le perso peut avoir été retiré : réapparition immédiate)
				local cf = e.cf0 + tremble
				if i == saute then cf = cf + Vector3.new(hasard(-0.14, 0.14), 0, hasard(-0.14, 0.14)) end
				table.insert(parts, e.p)
				table.insert(cfs, cf)
			end
		end
		-- SCAN : double anneau qui monte lentement ; chaque pièce passée devient un hologramme qui grésille
		local u = io3(seg(t, RGX.BALAYAGE[1], RGX.BALAYAGE[2]))
		local u2 = io3(seg(t, RGX.BALAYAGE[1] + 0.07, RGX.BALAYAGE[2] + 0.07))
		local hScan = f.bas + (f.haut - f.bas) * u
		f.scan.CFrame = CFrame.new(f.centre.X, hScan + f.leve, f.centre.Z) * VERTICAL
		f.scan2.CFrame = CFrame.new(f.centre.X, f.bas + (f.haut - f.bas) * u2 + f.leve, f.centre.Z) * VERTICAL
		local vis = seg(t, RGX.BALAYAGE[1], RGX.BALAYAGE[1] + 0.08) * (1 - seg(t, RGX.BALAYAGE[2], RGX.BALAYAGE[2] + 0.12))
		local vis2 = seg(t, RGX.BALAYAGE[1] + 0.07, RGX.BALAYAGE[1] + 0.15) * (1 - seg(t, RGX.BALAYAGE[2] + 0.07, RGX.BALAYAGE[2] + 0.19))
		f.scan.Transparency = 1 - 0.62 * vis
		f.scan2.Transparency = 1 - 0.4 * vis2
		local col = f.acc:Lerp(BLANC, 0.12 + 0.55 * io3(charge))
		for i, e in ipairs(f.pieces) do
			if not e.holo and t >= RGX.BALAYAGE[1] and hScan >= e.y then
				e.holo = true
				hologramme(e, f.acc)
			end
			if e.holo then
				local grille = (math.floor(t * 22 + i * 1.7) % 6 == 0) and 0.22 or 0
				e.p.Transparency = math.clamp(e.base + grille - 0.12 * charge, 0, 0.9)
				e.p.Color = col
			end
		end
		-- SURCHARGE : particules aspirées vers le torse
		f.aspire.Enabled = charge > 0
		f.aspire.Rate = 40 + 150 * charge
		-- lueur LOCALE (au test : portée 14 et intensité 6-7 = tout le couloir, le sol et même l'arme du tueur viraient
		-- au vert) : douce pendant le scan, monte avec la surcharge, le vrai flash est réservé au climax
		f.lumiere.Brightness = 0.8 * seg(t, 0, 0.1) + 0.4 * seg(t, RGX.BALAYAGE[1], RGX.CHARGE) + 0.9 * io3(charge)
	end

	-- crochets : se referment (rebond) et claquent à 0,22 s ; respirent pendant le scan ; se resserrent en clignotant
	-- pendant la surcharge ; claquent au climax puis s'ouvrent et s'effacent
	local ferme = outBack(seg(t, 0, RGX.CLAQUE), 1.6)
	local respire = 0.03 * math.sin(t * 9) * seg(t, RGX.CLAQUE, RGX.CHARGE)
	local ouvre = out3(seg(t, C + 0.04, C + 0.5))
	local claque = 1 - 0.1 * math.sin(math.pi * seg(t, C - 0.02, C + 0.08))
	local k = ((1.8 - 0.72 * ferme) + respire - 0.12 * io3(charge)) * claque + 0.75 * ouvre
	f.crochets.Size = UDim2.fromScale(f.tailleCrochets.X * k, f.tailleCrochets.Y * k)
	f.crochets.StudsOffsetWorldSpace = f.crochetsBase + Vector3.new(0, f.leve or 0, 0)
	local flashC = t < 0.04 or math.abs(t - RGX.CLAQUE) < 0.035 or (t >= C and t < C + 0.06)
		or (charge > 0 and charge < 1 and math.floor(t * 24) % 2 == 0)
	local cache = math.max(1 - seg(t, 0, 0.08), ouvre)
	for _, c in ipairs(f.coinsCrochets) do
		c.BackgroundColor3 = flashC and BLANC or f.acc
		c.BackgroundTransparency = cache
	end
	for _, s in ipairs(f.traitsCrochets) do s.Transparency = 0.3 + 0.7 * cache end

	-- losange RGX au-dessus de la tête : apparaît en tournant, pulse doucement pendant le scan, gros pulse au climax,
	-- puis monte, brille une dernière fois (~2 s) et s'efface
	local apparait = outBack(seg(t, 0.06, 0.3), 2.2)
	local pulse = (1 + 0.06 * math.sin(t * 8) * seg(t, RGX.BALAYAGE[1], C))
		* (1 + 0.5 * math.sin(math.pi * seg(t, C, C + 0.2)) + 0.25 * math.sin(math.pi * seg(t, 1.98, 2.14)))
	local part = seg(t, C + 0.35, RGX.FIN - 0.15)
	f.losangeEch.Scale = math.max(0.01, apparait * pulse * (1 - 0.35 * part))
	f.losangeCadre.Rotation = 45 + 180 * out3(seg(t, 0.06, 0.45)) + 90 * io3(seg(t, C, C + 0.5))
	f.losange.StudsOffsetWorldSpace = f.losangeBase + Vector3.new(0, (f.leve or 0) + 1.4 * out3(part), 0)
	f.losangeGroupe.GroupTransparency = in2(part)

	-- DÉSINTÉGRATION : tout le corps éclate d'un coup
	if t >= C and not f.confirme then
		f.confirme = true
		f.contour.Enabled = false
		f.aspire.Enabled = false
		f.scan.Transparency, f.scan2.Transparency = 1, 1
		for _, e in ipairs(f.pieces) do
			for _ = 1, e.nVox do voxelRGX(f, e, t) end
			cacherPiece(e.p)
		end
		local c0 = f.centre + Vector3.new(0, f.leve or 0, 0)
		f.boule = nouvellePiece("Part", Vector3.one * 0.6, CFrame.new(c0), BLANC, Enum.Material.Neon, f.dossier)
		f.boule.Shape = Enum.PartType.Ball
		f.anneau = nouvellePiece("Part", Vector3.new(0.06, 1, 1), CFrame.new(f.centre.X, f.ySol, f.centre.Z) * VERTICAL, f.acc, Enum.Material.Neon, f.dossier)
		f.anneau.Shape = Enum.PartType.Cylinder
		f.anneau2 = nouvellePiece("Part", Vector3.new(0.05, 1, 1), CFrame.new(f.centre.X, f.ySol + 0.02, f.centre.Z) * VERTICAL, BLANC, Enum.Material.Neon, f.dossier)
		f.anneau2.Shape = Enum.PartType.Cylinder
		f.anneau2.Transparency = 1
		f.colonne = nouvellePiece("Part", Vector3.new(9, 0.42, 0.42), CFrame.new(f.centre.X, f.ySol + 4.5, f.centre.Z) * VERTICAL, f.acc, Enum.Material.Neon, f.dossier)
		f.colonne.Shape = Enum.PartType.Cylinder
		-- cercle numérique au sol : segments qui tournent lentement (couleur du skin / blanc en alternance)
		f.cercle = {}
		for i = 1, SEGMENTS_CERCLE do
			local s = nouvellePiece("Part", Vector3.new(0.85, 0.05, 0.08), CFrame.new(f.centre), (i % 2 == 0) and BLANC or f.acc, Enum.Material.Neon, f.dossier)
			s.Transparency = 1
			table.insert(f.cercle, s)
		end
		f.etincelles:Emit(40)
	end
	if f.confirme then
		local tc = t - C
		f.lumiere.Brightness = 3 * (1 - out3(seg(tc, 0, 0.5)))
		f.lumiere.Range = RGX.PORTEE_LUEUR + 3 * (1 - seg(tc, 0, 0.4)) -- le flash porte un peu plus loin, brièvement
		f.boule.Size = Vector3.one * (0.6 + 3.4 * out3(seg(tc, 0, 0.16)))
		f.boule.Transparency = 0.15 + 0.85 * seg(tc, 0.04, 0.24)
		local d = 1 + 11 * out3(seg(tc, 0, 0.6))
		f.anneau.Size = Vector3.new(0.06, d, d)
		f.anneau.Transparency = 0.4 + 0.6 * seg(tc, 0.08, 0.6) -- onde légère (au test, un disque plein trop lourd)
		local d2 = 1 + 7 * out3(seg(tc, 0.08, 0.55))
		f.anneau2.Size = Vector3.new(0.05, d2, d2)
		f.anneau2.Transparency = (tc < 0.08) and 1 or (0.55 + 0.45 * seg(tc, 0.12, 0.55))
		local w = math.max(0.02, 0.42 * (1 - seg(tc, 0, 0.5)))
		local L = 9 + 3 * out3(seg(tc, 0, 0.3))
		f.colonne.Size = Vector3.new(L, w, w)
		f.colonne.CFrame = CFrame.new(f.centre.X, f.ySol + L / 2, f.centre.Z) * VERTICAL
		f.colonne.Transparency = 0.05 + 0.95 * seg(tc, 0.12, 0.5)
		-- cercle numérique : s'ouvre, tourne, s'efface
		local R = 1.2 + 1.3 * out3(seg(tc, 0, 0.35))
		local trans = 0.25 + 0.75 * seg(tc, 0.5, 1.25)
		local base = CFrame.new(f.centre.X, f.ySol + 0.06, f.centre.Z)
		for i, s in ipairs(f.cercle) do
			s.Transparency = (tc < 0.03) and 1 or trans
			table.insert(parts, s)
			table.insert(cfs, base * CFrame.Angles(0, (i / SEGMENTS_CERCLE) * math.pi * 2 + 0.9 * tc * f.sensTourbillon, 0) * CFrame.new(0, 0, -R))
		end
	end

	-- voxels : les « flux » filent vers le tueur (courbe, ils s'étirent et s'éteignent AVANT de l'atteindre), les autres
	-- sont freinés par l'air, flottent vers le haut en tournant, scintillent et rétrécissent
	local cible = f.cible
	if cible and f.persoTueur then
		local hrp = f.persoTueur:FindFirstChild("HumanoidRootPart")
		if hrp then cible = hrp.Position + f.decalCible end
	end
	for i = #f.voxels, 1, -1 do
		local e = f.voxels[i]
		local age = t - e.t0
		local fini, cf = false, nil
		if e.flux and cible and age >= 0.18 then
			if not e.depart then
				e.depart = e.pos
				e.ctrl = e.pos + e.v * 0.15 + Vector3.new(0, hasard(1.8, 3.4), 0)
				e.duree = hasard(0.55, 0.75)
			end
			local uf = seg(age, 0.18, 0.18 + e.duree)
			local ue = in2(uf)
			local pos = e.depart:Lerp(e.ctrl, ue):Lerp(e.ctrl:Lerp(cible, ue), ue)
			local vit = pos - e.pos
			e.pos = pos
			local s = e.taille.X * (1 - 0.8 * uf)
			e.p.Size = Vector3.new(s * 0.7, s * 0.7, s * (1 + 3.5 * uf))
			cf = (vit.Magnitude > 1e-3) and CFrame.lookAt(pos, pos + vit) or CFrame.new(pos)
			fini = uf >= 0.85
		else
			local kv = 1 - seg(age, e.vie * 0.5, e.vie)
			if kv <= 0 then
				fini = true
			else
				e.v = e.v * (1 - math.min(1, 2.4 * dt)) + Vector3.new(0, 2.8 * dt, 0)
				e.pos += e.v * dt
				e.rot = CFrame.fromAxisAngle(e.axe, e.w * dt) * e.rot
				e.p.Size = e.taille * math.max(0.05, kv) * (1 + 0.25 * math.sin(t * 14 + e.scint))
				cf = CFrame.new(e.pos) * e.rot
			end
		end
		if fini then
			e.p:Destroy()
			table.remove(f.voxels, i)
		else
			table.insert(parts, e.p)
			table.insert(cfs, cf)
		end
	end
	if #parts > 0 then workspace:BulkMoveTo(parts, cfs, Enum.BulkMoveMode.FireCFrameChanged) end
end

local function demarrerRGX(modele, impact, posTueur, tete, couleur, tueur)
	local torse = torseDe(modele)
	if not torse then return end
	local centre = torse.Position
	local f = {
		t0 = os.clock(), modele = modele, pieces = {}, voxels = {}, sons = 1, volume = volumeEffets(),
		centre = centre, acc = typeof(couleur) == "Color3" and couleur or RGX.VERT, maj = majRGX, fin = RGX.FIN,
		entendu = tueur ~= joueur, sensTourbillon = (math.random() < 0.5) and -1 or 1, leve = 0,
		vitesse = math.clamp(tonumber(joueur:GetAttribute("TestFinisherVitesse")) or 1, 0.02, 1),
		-- kills en rafale : moins de voxels par effet pour garder le jeu fluide
		maxVoxels = math.floor(RGX.MAX_VOXELS * ((#actifs >= 3 and 0.5) or (#actifs >= 1 and 0.75) or 1)),
	}
	local dir = posTueur and (centre - posTueur) or -torse.CFrame.LookVector
	dir = Vector3.new(dir.X, 0, dir.Z)
	f.dirBalle = dir.Magnitude > 0.01 and dir.Unit or Vector3.zero
	-- FLUX vers le tueur : seulement s'il n'est ni collé (les voxels lui passeraient devant les yeux) ni trop loin ;
	-- chez le tueur lui-même, ils arrivent sous le viseur (à la taille), jamais devant
	local distTueur = posTueur and (posTueur - centre).Magnitude or 0
	if posTueur and distTueur > 9 and distTueur < 150 then
		f.decalCible = (tueur == joueur) and Vector3.new(0, -0.9, 0) or Vector3.new(0, 0.4, 0)
		f.cible = posTueur + f.decalCible
		f.persoTueur = (typeof(tueur) == "Instance" and tueur:IsA("Player")) and tueur.Character or nil
	end
	local bas, haut = math.huge, -math.huge
	for _, d in ipairs(modele:GetDescendants()) do
		if d:IsA("BasePart") and d.Name ~= "HumanoidRootPart" and d.Transparency < 0.95 then
			bas = math.min(bas, d.Position.Y - d.Size.Y / 2)
			haut = math.max(haut, d.Position.Y + d.Size.Y / 2)
			table.insert(f.pieces, {
				p = d, y = d.Position.Y, cf0 = d.CFrame, base = math.max(d.Transparency, 0.22),
				nVox = math.clamp(math.floor(d.Size.Magnitude * 2), 1, 6),
			})
		end
	end
	if #f.pieces == 0 then return end
	f.bas, f.haut = bas, haut
	local sol = workspace:Raycast(centre, Vector3.new(0, -8, 0), paramsSol(modele))
	f.ySol = sol and (sol.Position.Y + 0.05) or bas
	f.dossier = Instance.new("Folder")
	f.dossier.Name = "FinisherRGX"
	f.dossier.Parent = dossierEffets
	-- contour néon (caché derrière les murs, comme le reste du jeu)
	local hl = Instance.new("Highlight")
	hl.Adornee = modele
	hl.FillColor = Color3.new(1, 1, 1)
	hl.OutlineColor = Color3.new(1, 1, 1)
	hl.FillTransparency = 0.05
	hl.OutlineTransparency = 0
	hl.DepthMode = Enum.HighlightDepthMode.Occluded
	hl.Parent = f.dossier
	f.contour = hl
	f.scan = nouvellePiece("Part", Vector3.new(0.05, 5, 5), CFrame.new(centre.X, bas, centre.Z) * VERTICAL, f.acc, Enum.Material.Neon, f.dossier)
	f.scan.Shape = Enum.PartType.Cylinder
	f.scan.Transparency = 1
	f.scan2 = nouvellePiece("Part", Vector3.new(0.04, 4.2, 4.2), CFrame.new(centre.X, bas, centre.Z) * VERTICAL, Color3.new(1, 1, 1), Enum.Material.Neon, f.dossier)
	f.scan2.Shape = Enum.PartType.Cylinder
	f.scan2.Transparency = 1
	f.hote = nouvellePiece("Part", Vector3.one * 0.2, CFrame.new(centre), f.acc, Enum.Material.Neon, f.dossier)
	f.hote.Transparency = 1
	f.lumiere = Instance.new("PointLight")
	f.lumiere.Color = f.acc
	f.lumiere.Range = RGX.PORTEE_LUEUR
	f.lumiere.Brightness = 0
	f.lumiere.Shadows = false
	f.lumiere.Parent = f.hote
	f.etincelles = emetteur(f.hote, { -- gerbe d'étincelles de la désintégration
		Shape = Enum.ParticleEmitterShape.Sphere, ShapeInOut = Enum.ParticleEmitterShapeInOut.Outward,
		Color = ColorSequence.new(Color3.new(1, 1, 1), f.acc), LightEmission = 1,
		Size = NumberSequence.new({ NumberSequenceKeypoint.new(0, 0.32), NumberSequenceKeypoint.new(1, 0) }),
		Lifetime = NumberRange.new(0.35, 0.75), Speed = NumberRange.new(12, 24), Drag = 4,
		Acceleration = Vector3.new(0, -6, 0),
	})
	-- particules aspirées vers le torse pendant la surcharge (émises sur une sphère invisible de 6 studs)
	local sphere = nouvellePiece("Part", Vector3.one * 6, CFrame.new(centre), f.acc, Enum.Material.SmoothPlastic, f.dossier)
	sphere.Transparency = 1
	f.aspire = emetteur(sphere, {
		Shape = Enum.ParticleEmitterShape.Sphere, ShapeInOut = Enum.ParticleEmitterShapeInOut.Inward,
		ShapeStyle = Enum.ParticleEmitterShapeStyle.Surface, Rate = 0,
		Color = ColorSequence.new(f.acc, Color3.new(1, 1, 1)), LightEmission = 1,
		Size = NumberSequence.new({ NumberSequenceKeypoint.new(0, 0.05), NumberSequenceKeypoint.new(0.3, 0.16), NumberSequenceKeypoint.new(1, 0.02) }),
		Lifetime = NumberRange.new(0.3, 0.38), Speed = NumberRange.new(7, 9.5),
	})
	-- CROCHETS DE VISÉE : 4 coins en L autour du corps (BillboardGui en studs, non prioritaire : caché par les murs)
	local largeur, hauteur = 3.4, (haut - bas) + 0.7
	local bb = Instance.new("BillboardGui")
	bb.Adornee = f.hote
	bb.AlwaysOnTop = false
	bb.LightInfluence = 0
	bb.MaxDistance = DISTANCE_MAX
	f.crochetsBase = Vector3.new(0, (bas + haut) / 2 - centre.Y, 0)
	bb.StudsOffsetWorldSpace = f.crochetsBase
	bb.Size = UDim2.fromScale(largeur * 1.8, hauteur * 1.8)
	bb.Parent = f.dossier
	f.crochets, f.tailleCrochets, f.coinsCrochets, f.traitsCrochets = bb, Vector2.new(largeur, hauteur), {}, {}
	for _, coin in ipairs({ { 0, 0 }, { 1, 0 }, { 0, 1 }, { 1, 1 } }) do
		for _, taille in ipairs({ UDim2.new(0.26, 0, 0, 4), UDim2.new(0, 4, 0.2, 0) }) do
			local fr = Instance.new("Frame")
			fr.AnchorPoint = Vector2.new(coin[1], coin[2])
			fr.Position = UDim2.fromScale(coin[1], coin[2])
			fr.Size = taille
			fr.BackgroundColor3 = Color3.new(1, 1, 1)
			fr.BackgroundTransparency = 1
			fr.BorderSizePixel = 0
			fr.Parent = bb
			local st = Instance.new("UIStroke")
			st.Thickness = 1
			st.Transparency = 1
			st.Parent = fr
			table.insert(f.coinsCrochets, fr)
			table.insert(f.traitsCrochets, st)
		end
	end
	-- LOSANGE RGX au-dessus de la tête (couleur du skin, contour blanc, cœur blanc)
	local lo = Instance.new("BillboardGui")
	lo.Adornee = f.hote
	lo.AlwaysOnTop = false
	lo.LightInfluence = 0
	lo.MaxDistance = DISTANCE_MAX
	lo.Size = UDim2.fromScale(0.9, 0.9)
	f.losangeBase = Vector3.new(0, haut - centre.Y + 1.0, 0)
	lo.StudsOffsetWorldSpace = f.losangeBase
	lo.Parent = f.dossier
	local groupe = Instance.new("CanvasGroup")
	groupe.Size = UDim2.fromScale(1, 1)
	groupe.BackgroundTransparency = 1
	groupe.Parent = lo
	local ech = Instance.new("UIScale")
	ech.Scale = 0.01
	ech.Parent = groupe
	local cadreL = Instance.new("Frame")
	cadreL.AnchorPoint = Vector2.new(0.5, 0.5)
	cadreL.Position = UDim2.fromScale(0.5, 0.5)
	cadreL.Size = UDim2.fromScale(0.62, 0.62)
	cadreL.Rotation = 45
	cadreL.BackgroundColor3 = f.acc
	cadreL.BorderSizePixel = 0
	cadreL.Parent = groupe
	local stL = Instance.new("UIStroke")
	stL.Thickness = 2
	stL.Color = Color3.new(1, 1, 1)
	stL.Parent = cadreL
	local coeur = Instance.new("Frame")
	coeur.AnchorPoint = Vector2.new(0.5, 0.5)
	coeur.Position = UDim2.fromScale(0.5, 0.5)
	coeur.Size = UDim2.fromScale(0.38, 0.38)
	coeur.BackgroundColor3 = Color3.new(1, 1, 1)
	coeur.BorderSizePixel = 0
	coeur.Parent = cadreL
	f.losange, f.losangeGroupe, f.losangeEch, f.losangeCadre = lo, groupe, ech, cadreL
	table.insert(actifs, f)
end

---------------------------------------------------------------------------
-- « EAU » (Sheriff Water Gun, 2026-12-09) = BULLE D'EAU QUI ÉCLATE. Court (~1 s), purement visuel et local : rien ne
-- bloque les tirs ni le joueur.
--   0.00 s  une bulle d'eau gonfle depuis l'impact et englobe le corps (corps « mouillé » : teinte bleu clair),
--           de petites bulles montent dedans
--   0.22 s  la bulle est pleine : elle tremble et se tend
--   0.40 s  PLOUF : elle éclate — flash clair, gouttes qui giclent en cloche et en couronne puis retombent, onde et
--           flaque au sol, brume ; le corps a disparu
--   1.05 s  tout a disparu
---------------------------------------------------------------------------
local EAU = {
	CLAIR = Color3.fromRGB(205, 245, 255), AQUA = Color3.fromRGB(40, 210, 255), BLEU = Color3.fromRGB(22, 118, 222),
	GONFLE = 0.22, ECLAT = 0.40, FIN = 1.05, MAX_GOUTTES = 34, GRAVITE = 62,
}
local SONS_EAU = {
	{ t = 0.00, id = ID.EAU_BULLES, vol = 0.34, vit = 0.9, duree = 0.5 },
	{ t = 0.40, id = ID.EAU_PLOUF, vol = 0.50, vit = 1.0, duree = 1.0 },
	{ t = 0.40, id = ID.EAU_PRESSION, vol = 0.28, vit = 0.8, duree = 0.4 },
	{ t = 0.46, id = ID.EAU_GERBE, vol = 0.30, vit = 1.25, duree = 0.8 },
}

-- (rework 2026-12-09) le module du finisher Eau est chargé dès le départ : ses sons sont prêts au premier kill
task.defer(function()
	local m = ReplicatedStorage:WaitForChild("FinisherEau", 15)
	local ok, r = pcall(function() return m and require(m) end)
	if EAU.module == nil and ok and r then EAU.module = r end
end)

local function majEau(f, t, dt)
	while SONS_EAU[f.sons] and t >= SONS_EAU[f.sons].t do
		jouerSon(f.hoteSon, SONS_EAU[f.sons], f.volume)
		f.sons += 1
	end
	local parts, cfs = {}, {}
	if t < EAU.ECLAT then
		-- la bulle gonfle depuis l'impact jusqu'à englober le corps, puis tremble et se tend
		local g = outBack(seg(t, 0, EAU.GONFLE), 1.4)
		local tremble = 1 + 0.035 * math.sin(t * 60) * seg(t, EAU.GONFLE, EAU.ECLAT) + 0.10 * in2(seg(t, EAU.ECLAT - 0.07, EAU.ECLAT))
		local dia = math.max(0.3, 2 * f.rayon * g * tremble)
		local pos = f.depart:Lerp(f.milieu, out3(seg(t, 0, EAU.GONFLE * 0.8)))
		f.peau.Size = Vector3.one * dia
		f.coeur.Size = Vector3.one * (dia * 0.94)
		table.insert(parts, f.peau)
		table.insert(cfs, CFrame.new(pos))
		table.insert(parts, f.coeur)
		table.insert(cfs, CFrame.new(pos))
		f.contour.FillTransparency = 1 - 0.5 * seg(t, 0, 0.12)
		f.lumiere.Brightness = 1.6 * seg(t, 0, 0.15)
		for _, b in ipairs(f.petites) do
			local tb = t - b.t0
			local y = (b.y0 + b.v * math.max(0, tb) * 0.6) * f.rayon
			local visible = tb > 0 and y < f.rayon * 0.7 and g > 0.8
			b.p.Transparency = visible and 0.1 or 1
			if visible then
				local rr = b.r * f.rayon
				table.insert(parts, b.p)
				table.insert(cfs, CFrame.new(f.milieu + Vector3.new(math.cos(b.a + tb * 3) * rr, y, math.sin(b.a + tb * 3) * rr)))
			end
		end
	elseif not f.eclate then
		f.eclate = true
		cacherCorps(f.modele)
		f.contour.Enabled = false
		f.peau:Destroy()
		f.coeur:Destroy()
		for _, b in ipairs(f.petites) do b.p:Destroy() end
		f.petites = {}
		f.flash = nouvellePiece("Part", Vector3.one * (f.rayon * 1.2), CFrame.new(f.milieu), EAU.CLAIR, Enum.Material.Neon, f.dossier)
		f.flash.Shape = Enum.PartType.Ball
		f.onde = nouvellePiece("Part", Vector3.new(0.08, 2, 2), CFrame.new(f.centre.X, f.ySol, f.centre.Z) * VERTICAL, EAU.AQUA, Enum.Material.Neon, f.dossier)
		f.onde.Shape = Enum.PartType.Cylinder
		f.flaque = nouvellePiece("Part", Vector3.new(0.05, 1.5, 1.5), CFrame.new(f.centre.X, f.ySol - 0.01, f.centre.Z) * VERTICAL, EAU.BLEU, Enum.Material.Glass, f.dossier)
		f.flaque.Shape = Enum.PartType.Cylinder
		f.flaque.Transparency = 0.35
		f.brume:Emit(16)
		-- gouttes : 2 sur 3 montent en cloche, 1 sur 3 part à plat (la couronne) ; toutes retombent
		for i = 1, EAU.MAX_GOUTTES do
			local a = (i + hasard(0, 1)) / EAU.MAX_GOUTTES * math.pi * 2
			local h = Vector3.new(math.cos(a), 0, math.sin(a))
			local v
			if i % 3 == 0 then
				v = h * hasard(13, 20) + Vector3.new(0, hasard(5, 9), 0)
			else
				v = h * hasard(4, 11) + Vector3.new(0, hasard(13, 26), 0)
			end
			v += f.dirBalle * hasard(1, 5)
			local taille = hasard(0.22, 0.5)
			local verre = i % 2 == 0
			local p = nouvellePiece("Part", Vector3.new(taille, taille, taille * 2.2), CFrame.new(f.milieu),
				(i % 4 == 2) and EAU.CLAIR or EAU.AQUA, verre and Enum.Material.Glass or Enum.Material.Neon, f.dossier)
			if verre then p.Transparency = 0.25 end
			local m = Instance.new("SpecialMesh")
			m.MeshType = Enum.MeshType.Sphere
			m.Parent = p
			table.insert(f.gouttes, {
				p = p, taille = p.Size, v = v, vie = hasard(0.42, 0.62),
				pos = f.milieu + h * hasard(0.2, f.rayon * 0.6) + Vector3.new(0, hasard(-1, 1), 0),
			})
		end
	end
	if f.eclate then
		local tc = t - EAU.ECLAT
		f.lumiere.Brightness = 5 * (1 - out3(seg(tc, 0, 0.35)))
		-- (flash court et translucide, onde légère : l'effet ne doit jamais masquer ce qu'il y a derrière)
		f.flash.Size = Vector3.one * (f.rayon * (0.9 + 1.0 * out3(seg(tc, 0, 0.10))))
		f.flash.Transparency = 0.5 + 0.5 * seg(tc, 0, 0.11)
		local dOnde = 2 + 8 * out3(seg(tc, 0, 0.4))
		f.onde.Size = Vector3.new(0.06, dOnde, dOnde)
		f.onde.Transparency = 0.55 + 0.45 * seg(tc, 0.05, 0.38)
		local dFlaque = 1.5 + 5.5 * out3(seg(tc, 0, 0.3))
		f.flaque.Size = Vector3.new(0.05, dFlaque, dFlaque)
		f.flaque.Transparency = 0.35 + 0.65 * seg(tc, 0.3, 0.62)
		for i = #f.gouttes, 1, -1 do
			local e = f.gouttes[i]
			local kv = 1 - seg(tc, e.vie * 0.55, e.vie)
			e.v += Vector3.new(0, -EAU.GRAVITE * dt, 0)
			e.pos += e.v * dt
			if kv <= 0 or e.pos.Y < f.ySol then
				e.p:Destroy()
				table.remove(f.gouttes, i)
			else
				e.p.Size = e.taille * math.max(0.08, kv)
				table.insert(parts, e.p)
				table.insert(cfs, CFrame.lookAt(e.pos, e.pos + e.v + Vector3.new(0.001, 0, 0.0013)))
			end
		end
	end
	if #parts > 0 then workspace:BulkMoveTo(parts, cfs, Enum.BulkMoveMode.FireCFrameChanged) end
end

local function demarrerEau(modele, impact, posTueur, tete, couleur, tueur, serie)
	-- 2026-12-09 (rework) : le finisher Eau vit dans ReplicatedStorage.FinisherEau (boule d'eau qui se fissure et
	-- ÉCLATE ; (2026-12-23) plus de version à 5 kills). La bulle ci-dessous ne sert plus qu'en secours.
	if EAU.module == nil then
		local m = ReplicatedStorage:FindFirstChild("FinisherEau")
		local ok, r = pcall(function() return m and require(m) end)
		EAU.module = (ok and r) or false
	end
	if EAU.module then
		local f = COULEURS.choisir(EAU.module, "FinisherEau", couleurEnCours).demarrer(modele, impact, posTueur, serie, dossierEffets, #actifs)
		if f then table.insert(actifs, f) end
		return
	end
	local torse = torseDe(modele)
	if not torse then return end
	local centre = torse.Position
	local f = {
		t0 = os.clock(), modele = modele, gouttes = {}, petites = {}, sons = 1, volume = volumeEffets(),
		centre = centre, maj = majEau, fin = EAU.FIN,
		vitesse = math.clamp(tonumber(joueur:GetAttribute("TestFinisherVitesse")) or 1, 0.02, 1),
	}
	local bas, haut = math.huge, -math.huge
	for _, d in ipairs(modele:GetDescendants()) do
		if d:IsA("BasePart") and d.Name ~= "HumanoidRootPart" and d.Transparency < 0.95 then
			bas = math.min(bas, d.Position.Y - d.Size.Y / 2)
			haut = math.max(haut, d.Position.Y + d.Size.Y / 2)
		end
	end
	if bas == math.huge then return end
	f.milieu = Vector3.new(centre.X, (bas + haut) / 2, centre.Z)
	f.rayon = math.clamp((haut - bas) / 2 + 0.5, 2.4, 4.2)
	f.depart = typeof(impact) == "Vector3" and impact or f.milieu
	local sol = workspace:Raycast(centre, Vector3.new(0, -8, 0), paramsSol(modele))
	f.ySol = sol and (sol.Position.Y + 0.05) or bas
	local dir = posTueur and (centre - posTueur) or -torse.CFrame.LookVector
	dir = Vector3.new(dir.X, 0, dir.Z)
	f.dirBalle = dir.Magnitude > 0.01 and dir.Unit or Vector3.zero
	f.dossier = Instance.new("Folder")
	f.dossier.Name = "FinisherEau"
	f.dossier.Parent = dossierEffets
	-- corps « mouillé » : teinte bleu clair (cachée derrière les murs, comme le reste du jeu)
	local hl = Instance.new("Highlight")
	hl.Adornee = modele
	hl.FillColor = EAU.AQUA
	hl.OutlineColor = EAU.CLAIR
	hl.FillTransparency = 1
	hl.OutlineTransparency = 0.2
	hl.DepthMode = Enum.HighlightDepthMode.Occluded
	hl.Parent = f.dossier
	f.contour = hl
	-- la bulle : une peau qui brille sur les bords + un cœur d'eau translucide
	f.peau = nouvellePiece("Part", Vector3.one * 0.4, CFrame.new(f.depart), EAU.AQUA, Enum.Material.ForceField, f.dossier)
	f.peau.Shape = Enum.PartType.Ball
	f.coeur = nouvellePiece("Part", Vector3.one * 0.3, CFrame.new(f.depart), EAU.CLAIR, Enum.Material.Glass, f.dossier)
	f.coeur.Shape = Enum.PartType.Ball
	f.coeur.Transparency = 0.55
	for _ = 1, 7 do
		local b = nouvellePiece("Part", Vector3.one * hasard(0.16, 0.34), CFrame.new(f.milieu), EAU.CLAIR, Enum.Material.Neon, f.dossier)
		b.Shape = Enum.PartType.Ball
		b.Transparency = 1
		table.insert(f.petites, { p = b, a = hasard(0, math.pi * 2), r = hasard(0.3, 0.75), y0 = hasard(-0.7, 0.1), v = hasard(1.6, 3.2), t0 = hasard(0, 0.12) })
	end
	f.hote = nouvellePiece("Part", Vector3.one * 0.2, CFrame.new(f.milieu), EAU.AQUA, Enum.Material.Neon, f.dossier)
	f.hote.Transparency = 1
	-- les sons ont leur propre support, hors du dossier de l'effet : la gerbe d'eau finit de sonner après la fin du visuel
	local hoteSon = nouvellePiece("Part", Vector3.one * 0.2, CFrame.new(f.milieu), EAU.AQUA, Enum.Material.Neon, dossierEffets)
	hoteSon.Transparency = 1
	f.hoteSon = hoteSon
	task.delay(EAU.FIN / f.vitesse + 1.5, function() hoteSon:Destroy() end)
	f.lumiere = Instance.new("PointLight")
	f.lumiere.Color = EAU.AQUA
	f.lumiere.Range = 14
	f.lumiere.Brightness = 0
	f.lumiere.Shadows = false
	f.lumiere.Parent = f.hote
	f.brume = emetteur(f.hote, {
		Texture = "rbxasset://textures/particles/smoke_main.dds",
		Color = ColorSequence.new(EAU.CLAIR), LightEmission = 0.6,
		Lifetime = NumberRange.new(0.35, 0.6), Speed = NumberRange.new(6, 13), SpreadAngle = Vector2.new(180, 180),
		Rate = 0, Drag = 4, Acceleration = Vector3.new(0, -8, 0), Rotation = NumberRange.new(0, 360),
		Size = NumberSequence.new({ NumberSequenceKeypoint.new(0, 0.9), NumberSequenceKeypoint.new(1, 2.6) }),
		Transparency = NumberSequence.new({ NumberSequenceKeypoint.new(0, 0.55), NumberSequenceKeypoint.new(1, 1) }),
	})
	table.insert(actifs, f)
end

---------------------------------------------------------------------------
-- « COUTEAU » (2026-12-09) : le finisher de TOUS les couteaux (ragdoll figé puis coupe horizontale), module
-- ReplicatedStorage.FinisherCouteau, chargé dès le départ (son prêt au premier kill)
---------------------------------------------------------------------------
local COUTEAU = { module = nil, CACHE = 0.5 }
task.defer(function()
	local m = ReplicatedStorage:WaitForChild("FinisherCouteau", 15)
	local ok, r = pcall(function() return m and require(m) end)
	if COUTEAU.module == nil and ok and r then COUTEAU.module = r end
end)
local function demarrerCouteau(modele, impact, posTueur)
	if COUTEAU.module == nil then
		local m = ReplicatedStorage:FindFirstChild("FinisherCouteau")
		local ok, r = pcall(function() return m and require(m) end)
		COUTEAU.module = (ok and r) or false
	end
	local f = COUTEAU.module and COUTEAU.module.demarrer(modele, impact, posTueur, dossierEffets, #actifs)
	if f then
		table.insert(actifs, f)
	else
		task.delay(COUTEAU.CACHE, function() cacherCorps(modele) end)
	end
end

---------------------------------------------------------------------------
-- « RAGDOLL » (2026-12-10) : le finisher des SKINS SIMPLES (champ `finisher = "Ragdoll"` de la table SKINS du
-- serveur) : vrai ragdoll physique sur une copie du corps, module ReplicatedStorage.FinisherRagdoll
---------------------------------------------------------------------------
local RAGDOLL = { module = nil, CACHE = 0.1 }
task.defer(function()
	local m = ReplicatedStorage:WaitForChild("FinisherRagdoll", 15)
	local ok, r = pcall(function() return m and require(m) end)
	if RAGDOLL.module == nil and ok and r then RAGDOLL.module = r end
end)
local function demarrerRagdoll(modele, impact, posTueur, tete, couleur, tueur, serie, arme)
	if RAGDOLL.module == nil then
		local m = ReplicatedStorage:FindFirstChild("FinisherRagdoll")
		local ok, r = pcall(function() return m and require(m) end)
		RAGDOLL.module = (ok and r) or false
	end
	local f = RAGDOLL.module and RAGDOLL.module.demarrer(modele, impact, posTueur, tete, couleur, arme, dossierEffets, #actifs, tueur)
	if f then
		table.insert(actifs, f)
	else
		task.delay(RAGDOLL.CACHE, function() cacherCorps(modele) end)
	end
end
-- (2026-12-12, saccade au kill) les corps des ragdolls sont copiés À L'AVANCE (FinisherRagdoll.preparer) : pendant une
-- partie, toutes les 0,5 s, chaque perso vivant (bots, joueurs) présent depuis au moins 2 s ; une copie par image
task.spawn(function()
	local vus = setmetatable({}, { __mode = "k" }) -- perso -> première fois vu
	while true do
		task.wait(0.5)
		if RAGDOLL.module == nil then
			local m = ReplicatedStorage:FindFirstChild("FinisherRagdoll")
			local ok, r = pcall(function() return m and require(m) end)
			if ok and r then RAGDOLL.module = r end
		end
		local mod = RAGDOLL.module
		-- (au calme seulement : pas pendant qu'un finisher se joue, donc jamais juste après un kill)
		if mod and mod.preparer and #actifs == 0 and ReplicatedStorage:GetAttribute("Etat") == "Match" then
			pcall(mod.nettoyer)
			local now = os.clock()
			local persos = {}
			local bots = workspace:FindFirstChild("ArenaBots")
			if bots then
				for _, m in ipairs(bots:GetChildren()) do table.insert(persos, m) end
			end
			for _, pl in ipairs(Players:GetPlayers()) do
				if pl.Character then table.insert(persos, pl.Character) end
			end
			for _, m in ipairs(persos) do
				local hum = m:FindFirstChildOfClass("Humanoid")
				if hum and hum.Health > 0 and m.Parent then
					vus[m] = vus[m] or now
					if now - vus[m] >= 2 and #actifs == 0 then
						local ok, fait = pcall(mod.preparer, m)
						if ok and fait then task.wait() end
					end
				end
			end
		end
	end
end)

---------------------------------------------------------------------------
-- « HOLLYQUILL » (2026-12-10) : le finisher du bundle de Noël (champ `finisher = "Hollyquill"` de la fiche SKINS) :
-- la boule de piquants qui éclate, et « YULE STORM » à partir de 5 kills (ReplicatedStorage.FinisherHollyquill)
---------------------------------------------------------------------------
local HOLLY = { module = nil, CACHE = 0.45 }
task.defer(function()
	local m = ReplicatedStorage:WaitForChild("FinisherHollyquill", 15)
	local ok, r = pcall(function() return m and require(m) end)
	if HOLLY.module == nil and ok and r then HOLLY.module = r end
end)
local function moduleHolly()
	if HOLLY.module == nil then
		local m = ReplicatedStorage:FindFirstChild("FinisherHollyquill")
		local ok, r = pcall(function() return m and require(m) end)
		HOLLY.module = (ok and r) or false
	end
	return COULEURS.choisir(HOLLY.module, "FinisherHollyquill", couleurEnCours)
end
local function demarrerHolly(modele, impact, posTueur, tete, couleur, tueur, serie)
	local mod = moduleHolly()
	local f = mod and mod.demarrer(modele, impact, posTueur, serie, dossierEffets, #actifs)
	if f then
		table.insert(actifs, f)
	else
		task.delay(HOLLY.CACHE, function() cacherCorps(modele) end)
	end
end
-- « COUTEAU HOLLYQUILL » (2026-12-11) : la COUPE GIVRÉE du couteau du bundle, et de lui seul
-- (FinisherHollyquill.demarrerCouteau, qui habille FinisherCouteau) ; sinon le finisher de tous les couteaux
local function demarrerCouteauHolly(modele, impact, posTueur, tete, couleur, tueur, serie)
	local mod = moduleHolly()
	local f = mod and mod.demarrerCouteau and mod.demarrerCouteau(modele, impact, posTueur, serie, dossierEffets, #actifs)
	if f then
		table.insert(actifs, f)
	else
		demarrerCouteau(modele, impact, posTueur)
	end
end

---------------------------------------------------------------------------
-- « WYRMFIRE » (2026-12-11) : le finisher du revolver dragon (champ `finisher = "Wyrmfire"` de la fiche SKINS) :
-- « INCINÉRATION » (le corps brûle, devient charbon, s'effondre en cendres), et « WYRM'S MAW » à partir de 5 kills
-- (une tête de dragon de feu jaillit du sol et avale la victime) : ReplicatedStorage.FinisherWyrmfire
---------------------------------------------------------------------------
local WYRM = { module = nil, CACHE = 1.5 }
task.defer(function()
	local m = ReplicatedStorage:WaitForChild("FinisherWyrmfire", 15)
	local ok, r = pcall(function() return m and require(m) end)
	if WYRM.module == nil and ok and r then WYRM.module = r end
end)
local function moduleWyrm()
	if WYRM.module == nil then
		local m = ReplicatedStorage:FindFirstChild("FinisherWyrmfire")
		local ok, r = pcall(function() return m and require(m) end)
		WYRM.module = (ok and r) or false
	end
	return COULEURS.choisir(WYRM.module, "FinisherWyrmfire", couleurEnCours)
end
local function demarrerWyrm(modele, impact, posTueur, tete, couleur, tueur, serie)
	local mod = moduleWyrm()
	local f = mod and mod.demarrer(modele, impact, posTueur, serie, dossierEffets, #actifs)
	if f then
		table.insert(actifs, f)
	else
		task.delay(WYRM.CACHE, function() cacherCorps(modele) end)
	end
end

---------------------------------------------------------------------------
-- « RARE » (2026-12-15) : finisher Tier 3 Bleu (champ `finisher = "Rare"` de la fiche SKINS) :
-- « IMPULSION CINÉTIQUE / ÉCLAT D'ÉNERGIE » (~1,65 s), teinté à la couleur signature de chaque arme : FinisherRare
---------------------------------------------------------------------------
local RARE_FIN = { module = nil, CACHE = 0.42 }
task.defer(function()
	local m = ReplicatedStorage:WaitForChild("FinisherRare", 15)
	local ok, r = pcall(function() return m and require(m) end)
	if RARE_FIN.module == nil and ok and r then RARE_FIN.module = r end
end)
local function moduleRare()
	if RARE_FIN.module == nil then
		local m = ReplicatedStorage:FindFirstChild("FinisherRare")
		local ok, r = pcall(function() return m and require(m) end)
		RARE_FIN.module = (ok and r) or false
	end
	return RARE_FIN.module
end
local function demarrerRare(modele, impact, posTueur, tete, couleur, tueur, serie)
	local mod = moduleRare()
	local f = mod and mod.demarrer(modele, impact, posTueur, tete, couleur, tueur, serie, dossierEffets)
	if f then
		table.insert(actifs, f)
	else
		task.delay(RARE_FIN.CACHE, function() cacherCorps(modele) end)
	end
end

---------------------------------------------------------------------------
-- « EPIC v2 » (2026-12-15) : 10 finishers uniques Tier 4 Violet (« Epic_<Id> ») :
-- Astral, Obsidian, Seraph, Specter, Plasma, Kitsune, Kraken, Titan, Nova, Frostwyrm -> FinisherEpic
---------------------------------------------------------------------------
local EPIC_FIN = { module = nil, CACHE = 0.85 }
local function estFinisherEpic(nom)
	return nom == "Epic" or (type(nom) == "string" and string.sub(nom, 1, 5) == "Epic_")
end
task.defer(function()
	local m = ReplicatedStorage:WaitForChild("FinisherEpic", 15)
	local ok, r = pcall(function() return m and require(m) end)
	if EPIC_FIN.module == nil and ok and r then EPIC_FIN.module = r end
end)
local function moduleEpic()
	if EPIC_FIN.module == nil then
		local m = ReplicatedStorage:FindFirstChild("FinisherEpic")
		local ok, r = pcall(function() return m and require(m) end)
		EPIC_FIN.module = (ok and r) or false
	end
	return COULEURS.choisir(EPIC_FIN.module, "FinisherEpic", couleurEnCours)
end
local function demarrerEpic(nom, modele, impact, posTueur, tete, couleur, tueur, serie)
	local mod = moduleEpic()
	local f = mod and mod.demarrer(nom, modele, impact, posTueur, tete, couleur, tueur, serie, dossierEffets)
	if f then
		table.insert(actifs, f)
	else
		local tC = (mod and mod.eclat and mod.eclat(nom)) or EPIC_FIN.CACHE
		task.delay(tC, function() cacherCorps(modele) end)
	end
end

---------------------------------------------------------------------------
-- « REQUIEM » (2026-12-16) : Finisher LÉGENDAIRE du Sheriff Requiem :
-- normal « VERDICT DES ÂMES » (3,10 s) & spécial 5+ « CATHÉDRALE DU REQUIEM » (3,90 s, Cloche 3D) -> FinisherRequiem
---------------------------------------------------------------------------
local REQUIEM_FIN = { module = nil, CACHE = 1.62 }
task.defer(function()
	local m = ReplicatedStorage:WaitForChild("FinisherRequiem", 15)
	local ok, r = pcall(function() return m and require(m) end)
	if REQUIEM_FIN.module == nil and ok and r then REQUIEM_FIN.module = r end
end)
local function moduleRequiem()
	if REQUIEM_FIN.module == nil then
		local m = ReplicatedStorage:FindFirstChild("FinisherRequiem")
		local ok, r = pcall(function() return m and require(m) end)
		REQUIEM_FIN.module = (ok and r) or false
	end
	return COULEURS.choisir(REQUIEM_FIN.module, "FinisherRequiem", couleurEnCours)
end
local function demarrerRequiem(modele, impact, posTueur, tete, couleur, tueur, serie)
	local mod = moduleRequiem()
	local f = mod and mod.demarrer(modele, impact, posTueur, serie, dossierEffets, #actifs)
	if f then
		table.insert(actifs, f)
	else
		task.delay(REQUIEM_FIN.CACHE, function() cacherCorps(modele) end)
	end
end

---------------------------------------------------------------------------
-- RÉCEPTION + BOUCLE
---------------------------------------------------------------------------
-- (9e valeur, 2026-12-10 : l'arme du coup, "Sheriff" / "Knife" / "Baril" : le ragdoll pousse autrement après un baril)
-- (LOBBY v4) le lancement est rangé dans lancerFinisher (mêmes lignes qu'avant) : le remote du serveur l'appelle comme
-- avant, et la vitrine d'armes du lobby aussi (ci-dessous, ReplicatedStorage.ServiceVitrine), sur son mannequin
-- (2026-12-22) skins PREMIUM (SkinsPremium : Dawnlotus, Reckoning) : même lancement pour tous. Trop loin, trop d'effets ou
-- module en erreur : le corps disparaît seulement, au même moment.
local PREMIUM
task.defer(function()
	local m = ReplicatedStorage:WaitForChild("SkinsPremium", 15)
	local ok, r = pcall(function() return m and require(m) end)
	PREMIUM = ok and r or nil
	for nom in pairs(PREMIUM and PREMIUM.FICHES or {}) do PREMIUM.finisher(nom) end
end)
-- (2026-12-31) finishers des couteaux à eux (« CouteauSwitchback »... : registre Couteaux), même interface et même lancement
local COUTEAUX
task.defer(function()
	local m = ReplicatedStorage:WaitForChild("Couteaux", 15)
	local ok, r = pcall(function() return m and require(m) end)
	COUTEAUX = ok and r or nil
end)
local function lancerPremium(nom, modele, impact, posTueur, serie, registre)
	local PREMIUM = registre or PREMIUM
	if typeof(modele) ~= "Instance" or not modele.Parent then return end
	local torse = torseDe(modele)
	if not torse then return end
	local loin = (camera.CFrame.Position - torse.Position).Magnitude > DISTANCE_MAX
	if not loin and #actifs < MAX_EN_MEME_TEMPS then
		local ok, f = pcall(function() return PREMIUM.finisher(nom).demarrer(modele, impact, posTueur, serie, dossierEffets, #actifs) end)
		if ok and f then
			table.insert(actifs, f)
			return
		end
		if not ok then warn("[SIX SHOTS] Finisher " .. nom .. " : " .. tostring(f)) end
	end
	-- (un couteau dont l'effet ne se joue pas : le corps part comme avec la coupe commune, sinon il ferait un leurre)
	task.delay(registre and COUTEAU.CACHE or PREMIUM.cache(nom, serie), function() cacherCorps(modele) end)
end

local function lancerFinisher(nom, modele, impact, posTueur, tete, couleur, tueur, serie, arme)
	if PREMIUM and PREMIUM.est(nom) then return lancerPremium(nom, modele, impact, posTueur, serie) end
	if COUTEAUX and COUTEAUX.estFinisher(nom) then return lancerPremium(nom, modele, impact, posTueur, serie, COUTEAUX) end
	-- (2026-12-31) registre des couteaux pas encore chargé (on vient d'arriver) : la coupe commune
	if not COUTEAUX and type(nom) == "string" and nom:sub(1, 7) == "Couteau" and nom:sub(1, 17) ~= "CouteauHollyquill" then nom = "Couteau" end
	nom, couleurEnCours = COULEURS.decoupe(nom) -- (2026-12-23) « Eau@WaterGun_Lava » -> « Eau », aux teintes de WaterGun_Lava
	local estEpic = estFinisherEpic(nom)
	if (nom ~= "Gaia" and nom ~= "RGX" and nom ~= "Eau" and nom ~= "Couteau" and nom ~= "Ragdoll" and nom ~= "Hollyquill"
		and nom ~= "CouteauHollyquill" and nom ~= "Wyrmfire" and nom ~= "Requiem" and nom ~= "Rare" and not estEpic)
		or typeof(modele) ~= "Instance" or not modele.Parent then return end
	local torse = torseDe(modele)
	if not torse then return end
	local tCache = (nom == "RGX" and RGX.CONFIRME) or (nom == "Eau" and ((EAU.module and EAU.module.eclat(serie)) or EAU.ECLAT))
		or ((nom == "Couteau" or nom == "CouteauHollyquill") and COUTEAU.CACHE) or (nom == "Ragdoll" and RAGDOLL.CACHE)
		or (nom == "Rare" and RARE_FIN.CACHE) or (estEpic and ((moduleEpic() and moduleEpic().eclat and moduleEpic().eclat(nom)) or EPIC_FIN.CACHE))
		or (nom == "Hollyquill" and ((moduleHolly() and moduleHolly().eclat(serie)) or HOLLY.CACHE))
		or (nom == "Wyrmfire" and ((moduleWyrm() and moduleWyrm().eclat(serie)) or WYRM.CACHE))
		or (nom == "Requiem" and ((moduleRequiem() and moduleRequiem().eclat(serie)) or REQUIEM_FIN.CACHE)) or GAIA.ECLAT
	local loin = (camera.CFrame.Position - torse.Position).Magnitude > DISTANCE_MAX
	if loin or #actifs >= MAX_EN_MEME_TEMPS then
		task.delay(tCache, function() cacherCorps(modele) end)
		return
	end
	local fn = (nom == "RGX" and demarrerRGX) or (nom == "Eau" and demarrerEau) or (nom == "Couteau" and demarrerCouteau)
		or (nom == "Ragdoll" and demarrerRagdoll) or (nom == "Rare" and demarrerRare)
		or (estEpic and function(...) return demarrerEpic(nom, ...) end)
		or (nom == "Hollyquill" and demarrerHolly) or (nom == "CouteauHollyquill" and demarrerCouteauHolly)
		or (nom == "Wyrmfire" and demarrerWyrm) or (nom == "Requiem" and demarrerRequiem) or demarrerGaia
	local ok, err = pcall(fn, modele, impact, posTueur, tete, couleur, tueur, serie, arme)
	if not ok then
		warn("[SIX SHOTS] Finisher " .. nom .. " : " .. tostring(err))
		task.delay(tCache, function() cacherCorps(modele) end)
	end
end

---------------------------------------------------------------------------
-- MORT PRÉDITE (2026-12-19, le user : « encore un décalage entre mon tir et la mort de la cible », PC et téléphone)
-- Le son, la croix et le coup d'arme du kill partaient déjà au moment du tir (2026-12-18), mais le CORPS attendait le
-- serveur : il ne mourait qu'à l'arrivée de R.Finisher, un aller-retour réseau plus tard (mesuré dans Studio sans
-- lag : corps caché 193-204 ms après le clic ; en ligne, et plus encore en 4G, davantage). Chez le TIREUR, quand son
-- écran SAIT que le coup tue (ArenaJeu : S.killProbable + S.coupSur, les mêmes conditions que le son du kill), le
-- finisher de son arme part maintenant AU MOMENT DU TIR (predire) :
--   * « Ragdoll » (skins de base) : il fait déjà tomber une copie du corps dans la pose du moment et cache le vrai ;
--   * les autres (RGX, Gaia, Eau, Hollyquill, Wyrmfire, Rare, Epic, Requiem) se jouent sur une COPIE FIGÉE du corps
--     (FinisherRagdoll.copieFigee : la pose vue à l'écran), le vrai corps est caché chez nous.
-- Quand R.Finisher arrive pour ce corps, rien n'est rejoué. Si le serveur ne confirme pas (coup refusé, la cible
-- survit, pas de réponse à temps), ArenaJeu appelle annulerPredit : l'effet s'arrête et le vrai corps réapparaît tel
-- qu'il était. Les autres joueurs voient la mort comme avant (au signal du serveur). Rien ne change au jeu.
-- (2026-12-24) le COUTEAU aussi (ArenaJeu : S.toucheCouteauLocale) : « Couteau » fait sa propre copie du corps, comme
-- « Ragdoll » ; la coupe givrée du Hollyquill se joue sur une copie figée, comme les Sheriffs.
---------------------------------------------------------------------------
local predits = setmetatable({}, { __mode = "k" }) -- [corps d'origine] = { etat, copie, confirme }

-- état du vrai corps avant qu'on le cache (rendu tel quel si le kill est refusé)
local function etatCorps(modele)
	local etat = {}
	for _, d in ipairs(modele:GetDescendants()) do
		if d:IsA("BasePart") then
			table.insert(etat, { o = d, tr = d.Transparency, col = d.CanCollide, req = d.CanQuery, tou = d.CanTouch })
		elseif d:IsA("Decal") then
			table.insert(etat, { o = d, tr = d.Transparency })
		elseif d:IsA("BillboardGui") then
			table.insert(etat, { o = d, actif = d.Enabled })
		end
	end
	return etat
end

-- kill joué d'avance que le serveur ne confirme pas : l'effet s'arrête, le corps revient comme avant
local function annulerPredit(modele)
	local p = typeof(modele) == "Instance" and predits[modele]
	if not p or p.confirme then return false end
	predits[modele] = nil
	for i = #actifs, 1, -1 do
		local f = actifs[i]
		if f.modele == modele or (p.copie ~= nil and f.modele == p.copie) then
			pcall(function() f.dossier:Destroy() end)
			table.remove(actifs, i)
		end
	end
	if p.copie then p.copie:Destroy() end
	vivantJusqua[modele] = os.clock() + 3
	for _, e in ipairs(p.etat) do
		local o = e.o
		if o.Parent then
			if e.actif ~= nil then
				o.Enabled = e.actif
			else
				o.Transparency = e.tr
				if e.col ~= nil then
					o.CanCollide, o.CanQuery, o.CanTouch = e.col, e.req, e.tou
				end
			end
		end
	end
	return true
end

-- au moment du tir qui tue (chez le tireur) : le même finisher que celui que le serveur va envoyer.
-- Rend vrai + le corps sur lequel il se joue (le vrai ou sa copie), ou faux
local function predire(nom, modele, impact, posTueur, tete, couleur, serie, arme)
	if typeof(modele) ~= "Instance" or not modele.Parent or predits[modele] then return false end
	local torse = torseDe(modele)
	if not torse then return false end
	local p = { etat = etatCorps(modele) }
	vivantJusqua[modele] = nil
	local loin = (camera.CFrame.Position - torse.Position).Magnitude > DISTANCE_MAX
	if (nom == "Ragdoll" or nom == "Couteau") and not loin and #actifs < MAX_EN_MEME_TEMPS then
		predits[modele] = p
		lancerFinisher(nom, modele, impact, posTueur, tete, couleur, joueur, serie, arme)
		return true, modele
	end
	if RAGDOLL.module == nil then
		local m = ReplicatedStorage:FindFirstChild("FinisherRagdoll")
		local ok, r = pcall(function() return m and require(m) end)
		RAGDOLL.module = (ok and r) or false
	end
	local copie = RAGDOLL.module and RAGDOLL.module.copieFigee and RAGDOLL.module.copieFigee(modele)
	if not copie then return false end -- (pas de copie : la mort arrivera avec le serveur, comme avant)
	copie.Parent = dossierEffets
	p.copie = copie
	predits[modele] = p
	cacherCorps(modele)
	lancerFinisher(nom, copie, impact, posTueur, tete, couleur, joueur, serie, arme)
	task.delay(15, function()
		if copie.Parent then copie:Destroy() end
	end)
	return true, copie
end

remote.OnClientEvent:Connect(function(nom, modele, impact, posTueur, tete, couleur, tueur, serie, arme)
	local p = typeof(modele) == "Instance" and predits[modele]
	if p then
		-- notre kill déjà joué au moment du tir : le serveur le confirme, rien à rejouer
		if tueur == joueur then
			p.confirme = true
			return
		end
		-- tué au même moment par quelqu'un d'autre : notre mort prédite s'efface, la sienne se joue
		annulerPredit(modele)
	end
	if typeof(modele) == "Instance" then vivantJusqua[modele] = nil end -- vraie mort : le corps peut disparaître
	lancerFinisher(nom, modele, impact, posTueur, tete, couleur, tueur, serie, arme)
end)

-- (LOBBY v4) VITRINE D'ARMES DU LOBBY : le MÊME lancement que le remote, sur le mannequin de la vitrine (un clone local),
-- le tueur étant le joueur local. Rien ne change pour le match.
task.spawn(function()
	local m = ReplicatedStorage:FindFirstChild("ServiceVitrine")
	local ok, service = pcall(function() return m and require(m) end)
	if not ok or type(service) ~= "table" then return end
	service.finishers = {
		-- nom = "Gaia" | "RGX" | "Eau" | "Couteau" | "Ragdoll" | "Hollyquill" | "CouteauHollyquill" | "Wyrmfire"
		lancer = function(nom, modele, impact, posTueur, tete, couleur, serie, arme)
			local avant = #actifs
			lancerFinisher(nom, modele, impact, posTueur, tete, couleur, joueur, serie, arme)
			-- tueur immobile : le flux du RGX file vers posTueur (le perso du lobby est loin de la vitrine)
			for i = avant + 1, #actifs do
				if actifs[i].modele == modele then actifs[i].persoTueur = nil end
			end
		end,
		-- arrête tout de suite les finishers joués sur ce corps (comme leur fin normale)
		arreter = function(modele)
			for i = #actifs, 1, -1 do
				local f = actifs[i]
				if f.modele == modele then
					pcall(cacherCorps, f.modele)
					pcall(function() f.dossier:Destroy() end)
					table.remove(actifs, i)
				end
			end
		end,
		actif = function(modele)
			for _, f in ipairs(actifs) do
				if f.modele == modele then return true end
			end
			return false
		end,
		nombre = function() return #actifs end,
		-- (2026-12-19, MORT PRÉDITE) appelés par ArenaJeu chez le tireur (voir plus haut)
		predire = predire,
		annulerPredit = annulerPredit,
	}
end)

RunService.RenderStepped:Connect(function(dt)
	for i = #actifs, 1, -1 do
		local f = actifs[i]
		local t = (os.clock() - f.t0) * f.vitesse
		local fige = joueur:GetAttribute("TestFinisherFige") -- (tests) fige l'effet à ce moment-là, pour les captures
		if type(fige) == "number" then t = math.min(t, fige) end
		local pas = math.clamp(t - (f.tPrec or 0), 0, 0.1)
		f.tPrec = t
		local ok, err = pcall(f.maj or majGaia, f, t, pas)
		if not ok or t >= (f.fin or GAIA.FIN) then
			if not ok then warn("[SIX SHOTS] Finisher : " .. tostring(err)) end
			pcall(cacherCorps, f.modele)
			f.dossier:Destroy()
			table.remove(actifs, i)
		end
	end
end)
