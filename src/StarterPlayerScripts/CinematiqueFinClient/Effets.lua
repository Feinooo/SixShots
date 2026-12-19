--[[
	SIXSHOT REVOLVERS — CINÉMATIQUE DE FIN : EFFETS ET SONS (ModuleScript « Effets », enfant du LocalScript
	StarterPlayerScripts.CinematiqueFinClient). 2026-12-18, mission FIN DE PARTIE (docs/fin_de_partie/cinematique/).

	- Effet du check (local, dans le dossier de la scène) : boule de lumière qui gonfle, anneau doré dans le plan des
	  deux mains, gerbe d'étincelles (texture d'étincelle intégrée au moteur), éclair de lumière.
	- Sons faits maison (docs/fin_de_partie/cinematique/sons/, cinematique_sons.py) joués par
	  AudioPlayer -> Wire -> AudioDeviceOutput. Tant que leur ID vaut 0 (pas encore envoyés), un son DÉJÀ dans le jeu
	  (Creator Store, sous licence) les remplace (table SECOURS) : rien ne casse.
	- Volume : volume des effets des Réglages (attribut joueur « ReglagesActifs », champ volEffets), comme le lobby.
]]

local Players = game:GetService("Players")
local TweenService = game:GetService("TweenService")
local ContentProvider = game:GetService("ContentProvider")
local SoundService = game:GetService("SoundService")
local HttpService = game:GetService("HttpService")

local joueur = Players.LocalPlayer

local Effets = {}

-- IDs des sons neufs (0 = pas encore envoyé : le son de secours joue à la place). Envoyés et approuvés le 2026-12-19.
Effets.IDS = {
	FIN_Elan = 84626492394945,    -- souffle du bras qui part ; SOMMET à 0,376 s (lancé 0,376 s avant le contact)
	FIN_Check = 128774279654680,  -- la tape dans la main ; choc à 0,000 s
	FIN_Cartes = 89742748115269,  -- arpège des cartes de stats
	FIN_Pop = 128415683179007,    -- une ligne du classement
}
-- sons déjà dans le jeu (ArenaJeu, table SONS : niveauWhoosh, niveauImpact, niveauFanfare, niveauPop)
local SECOURS = {
	FIN_Elan = { 80984744279155, 0.30 },  -- (ID, sommet en s)
	FIN_Check = { 9126229267, 0 },
	FIN_Cartes = { 89481514209130, 0 },
	FIN_Pop = { 106984966606682, 0 },
}
local SOMMET = { FIN_Elan = 0.376 }
local VOLUME = { FIN_Elan = 0.8, FIN_Check = 1.0, FIN_Cartes = 0.7, FIN_Pop = 0.35 }

local dossierSons, sortie
local voix = {} -- [nom] = { AudioPlayer, ... }
local tour = {}

local function volumeEffets()
	local brut = joueur:GetAttribute("ReglagesActifs")
	if type(brut) == "string" and brut ~= "" then
		local ok, t = pcall(function() return HttpService:JSONDecode(brut) end)
		if ok and type(t) == "table" and tonumber(t.volEffets) then return tonumber(t.volEffets) end
	end
	return 0.8
end

local function idDe(nom)
	local id = Effets.IDS[nom]
	if type(id) == "number" and id > 0 then return id, SOMMET[nom] or 0 end
	local s = SECOURS[nom]
	return s and s[1], s and s[2] or 0
end

-- prépare les voix (2 par son) ; appelé une fois au chargement
function Effets.init()
	if dossierSons then return end
	local aCharger = {}
	local ok = pcall(function()
		dossierSons = Instance.new("Folder")
		dossierSons.Name = "SonsCinematiqueFin"
		dossierSons.Parent = SoundService
		sortie = Instance.new("AudioDeviceOutput")
		sortie.Name = "Sortie"
		sortie.Parent = dossierSons
		pcall(function() sortie.Player = joueur end)
		for nom in pairs(VOLUME) do
			local id = idDe(nom)
			if id then
				voix[nom] = {}
				for k = 1, 2 do
					local p = Instance.new("AudioPlayer")
					p.Name = nom .. "_" .. k
					p.Asset = "rbxassetid://" .. tostring(id)
					pcall(function() p.AutoLoad = true end)
					p.Parent = dossierSons
					local w = Instance.new("Wire")
					w.SourceInstance = p
					w.TargetInstance = sortie
					w.Parent = p
					table.insert(voix[nom], p)
					table.insert(aCharger, p)
				end
			end
		end
	end)
	if not ok then voix = {} end
	if #aCharger > 0 then
		task.spawn(function() pcall(function() ContentProvider:PreloadAsync(aCharger) end) end)
	end
end

-- avance (s) dont le son doit être lancé AVANT son moment (pour que son sommet tombe pile dessus)
function Effets.avance(nom)
	local _, sommet = idDe(nom)
	return sommet or 0
end

function Effets.son(nom, gain)
	local liste = voix[nom]
	if not liste or #liste == 0 then return end
	tour[nom] = ((tour[nom] or 0) % #liste) + 1
	local p = liste[tour[nom]]
	pcall(function()
		p:Stop()
		p.TimePosition = 0
		p.Volume = math.min(10, volumeEffets() * (VOLUME[nom] or 1) * (gain or 1))
		p:Play()
	end)
end

---------------------------------------------------------------------------
-- EFFET DU CHECK
---------------------------------------------------------------------------
local function piece(dossier, props)
	local p = Instance.new("Part")
	p.Anchored, p.CanCollide, p.CanQuery, p.CanTouch, p.CastShadow = true, false, false, false, false
	p.Material = Enum.Material.Neon
	p.TopSurface, p.BottomSurface = Enum.SurfaceType.Smooth, Enum.SurfaceType.Smooth
	for k, v in pairs(props) do p[k] = v end
	p.Parent = dossier
	return p
end

local function tw(o, t, props, style, dir)
	TweenService:Create(o, TweenInfo.new(t, style or Enum.EasingStyle.Quad, dir or Enum.EasingDirection.Out), props):Play()
end

-- point = contact des deux paumes ; normale = axe entre les deux persos ; lent = facteur de durée (ralenti)
function Effets.check(dossier, point, normale, lent)
	lent = lent or 1
	normale = (normale and normale.Magnitude > 1e-3) and normale.Unit or Vector3.xAxis
	local haut = math.abs(normale.Y) < 0.95 and Vector3.yAxis or Vector3.zAxis
	local orient = CFrame.fromMatrix(point, normale, haut) -- X = normale (axe du cylindre)
	-- boule de lumière
	local boule = piece(dossier, { Name = "CheckBoule", Shape = Enum.PartType.Ball, Size = Vector3.one * 0.5,
		CFrame = CFrame.new(point), Color = Color3.fromRGB(255, 240, 190), Transparency = 0.05 })
	tw(boule, 0.32 * lent, { Size = Vector3.one * 3.2, Transparency = 1 })
	-- anneau doré (dans le plan des mains)
	local anneau = piece(dossier, { Name = "CheckAnneau", Shape = Enum.PartType.Cylinder, Size = Vector3.new(0.08, 0.8, 0.8),
		CFrame = orient, Color = Color3.fromRGB(255, 202, 24), Transparency = 0.1 })
	tw(anneau, 0.6 * lent, { Size = Vector3.new(0.04, 7.5, 7.5), Transparency = 1 }, Enum.EasingStyle.Quart)
	-- deuxième anneau, plus fin et plus tardif
	local anneau2 = piece(dossier, { Name = "CheckAnneau2", Shape = Enum.PartType.Cylinder, Size = Vector3.new(0.05, 0.4, 0.4),
		CFrame = orient, Color = Color3.fromRGB(255, 255, 255), Transparency = 0.3 })
	task.delay(0.06 * lent, function()
		if anneau2.Parent then tw(anneau2, 0.55 * lent, { Size = Vector3.new(0.03, 5, 5), Transparency = 1 }, Enum.EasingStyle.Quart) end
	end)
	-- support invisible : étincelles + lumière
	local support = piece(dossier, { Name = "CheckSupport", Size = Vector3.one * 0.2, CFrame = CFrame.new(point), Transparency = 1 })
	local att = Instance.new("Attachment")
	att.Parent = support
	local etincelles = Instance.new("ParticleEmitter")
	etincelles.Texture = "rbxasset://textures/particles/sparkles_main.dds"
	etincelles.LightEmission = 1
	etincelles.LightInfluence = 0
	etincelles.Rate = 0
	etincelles.Speed = NumberRange.new(9, 20)
	etincelles.Lifetime = NumberRange.new(0.35 * lent, 0.8 * lent)
	etincelles.SpreadAngle = Vector2.new(180, 180)
	etincelles.Drag = 5
	etincelles.Acceleration = Vector3.new(0, -10, 0)
	etincelles.Rotation = NumberRange.new(0, 360)
	etincelles.RotSpeed = NumberRange.new(-200, 200)
	etincelles.Size = NumberSequence.new({ NumberSequenceKeypoint.new(0, 0.55), NumberSequenceKeypoint.new(0.6, 0.35), NumberSequenceKeypoint.new(1, 0) })
	etincelles.Transparency = NumberSequence.new({ NumberSequenceKeypoint.new(0, 0), NumberSequenceKeypoint.new(0.7, 0.2), NumberSequenceKeypoint.new(1, 1) })
	etincelles.Color = ColorSequence.new({
		ColorSequenceKeypoint.new(0, Color3.fromRGB(255, 255, 255)),
		ColorSequenceKeypoint.new(0.4, Color3.fromRGB(255, 222, 110)),
		ColorSequenceKeypoint.new(1, Color3.fromRGB(255, 170, 40)),
	})
	etincelles.Parent = att
	local bleues = etincelles:Clone()
	bleues.Speed = NumberRange.new(6, 13)
	bleues.Size = NumberSequence.new({ NumberSequenceKeypoint.new(0, 0.35), NumberSequenceKeypoint.new(1, 0) })
	bleues.Color = ColorSequence.new(Color3.fromRGB(150, 230, 255), Color3.fromRGB(56, 204, 255))
	bleues.Parent = att
	etincelles:Emit(30)
	bleues:Emit(14)
	local lumiere = Instance.new("PointLight")
	lumiere.Color = Color3.fromRGB(255, 226, 150)
	lumiere.Range = 16
	lumiere.Brightness = 6
	lumiere.Shadows = false
	lumiere.Parent = support
	tw(lumiere, 0.5 * lent, { Brightness = 0 })
	task.delay(2.5 * lent, function()
		for _, o in ipairs({ boule, anneau, anneau2, support }) do
			if o.Parent then o:Destroy() end
		end
	end)
end

-- petite gerbe de confettis derrière les deux premiers quand les cartes s'ouvrent
function Effets.confettis(dossier, point)
	local support = piece(dossier, { Name = "Confettis", Size = Vector3.one * 0.2, CFrame = CFrame.new(point), Transparency = 1 })
	local att = Instance.new("Attachment")
	att.Parent = support
	local e = Instance.new("ParticleEmitter")
	e.Rate = 0
	e.Speed = NumberRange.new(14, 22)
	e.Lifetime = NumberRange.new(1.6, 2.4)
	e.SpreadAngle = Vector2.new(35, 35)
	e.EmissionDirection = Enum.NormalId.Top
	e.Acceleration = Vector3.new(0, -14, 0)
	e.Drag = 1.6
	e.Rotation = NumberRange.new(0, 360)
	e.RotSpeed = NumberRange.new(-300, 300)
	e.Size = NumberSequence.new(0.16)
	e.Squash = NumberSequence.new({ NumberSequenceKeypoint.new(0, 0.6), NumberSequenceKeypoint.new(0.5, -0.6), NumberSequenceKeypoint.new(1, 0.6) })
	e.Transparency = NumberSequence.new({ NumberSequenceKeypoint.new(0, 0), NumberSequenceKeypoint.new(0.8, 0), NumberSequenceKeypoint.new(1, 1) })
	e.LightInfluence = 0.4
	e.Parent = att
	local couleurs = {
		Color3.fromRGB(255, 202, 24), Color3.fromRGB(56, 204, 255), Color3.fromRGB(255, 255, 255), Color3.fromRGB(255, 120, 160),
	}
	-- un émetteur par couleur (la couleur d'un émetteur s'applique à toutes ses particules, même déjà parties)
	for k, c in ipairs(couleurs) do
		local ek = k == 1 and e or e:Clone()
		ek.Color = ColorSequence.new(c)
		ek.Parent = att
		ek:Emit(14)
	end
	task.delay(3, function() if support.Parent then support:Destroy() end end)
end

function Effets.detruire()
	for _, liste in pairs(voix) do
		for _, p in ipairs(liste) do pcall(function() p:Stop() end) end
	end
end

return Effets
