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
	-- (2026-12-19, demande du user : « un très bon son de check, le check parfait ») : un VRAI high five, en 3 couches comme
	-- au cinéma (Pro Sound Effects « High Five Handshake », Creator Store, sous licence ; mesurés à l'AudioAnalyzer, une seule
	-- tape au début de chaque enregistrement, pics alignés à 5 ms près) :
	--   FIN_Clap      = n° 3  : la plus forte, pleine de corps (bas-médium + médium)
	--   FIN_ClapCrack = n° 9  : le claquement sec (médium + aigu)
	--   FIN_ClapCoup  = n° 20 : le petit coup sourd (graves)
	-- + FIN_Eclat (fait maison : l'éclat brillant du check, sans tape)
	FIN_Clap = 9114796961,
	FIN_ClapCrack = 9114797359,
	FIN_ClapCoup = 9114798157,
	FIN_Eclat = 106711211958623,
	-- (2026-12-19, « une musique à la fin, genre de fond aura ») « +100k AURA PHONK » (DistroKid officiel, Creator Store,
	-- sous licence) : la basse se coupe à 14,0 s, DROP à 15,02 s (mesuré) -> lancée pour que le drop tombe sur le check
	FIN_Musique = 99979837873059,
}
-- sons déjà dans le jeu (ArenaJeu, table SONS : niveauWhoosh, niveauImpact, niveauFanfare, niveauPop)
local SECOURS = {
	FIN_Elan = { 80984744279155, 0.30 },  -- (ID, sommet en s)
	FIN_Check = { 9126229267, 0 },
	FIN_Cartes = { 89481514209130, 0 },
	FIN_Pop = { 106984966606682, 0 },
	FIN_Clap = { 128774279654680, 0 }, -- (secours : notre ancien check, avec sa tape synthétique)
}
local SOMMET = { FIN_Elan = 0.376 }
local VOLUME = { FIN_Elan = 0.8, FIN_Clap = 1.1, FIN_ClapCrack = 0.6, FIN_ClapCoup = 0.45, FIN_Eclat = 0.45, FIN_Cartes = 0.7, FIN_Pop = 0.35 }
-- musique de fin : DROP = instant du drop dans le morceau (s) ; VOLUME_MUSIQUE x volume musique des réglages (0,4 par
-- défaut -> 0,48 ; jamais plus de 0,8 : au-dessus, elle sature avec la tape). (2026-12-24, le user : « je n'entends pas les musiques lors du check parfait ») avant : 0,55 -> 0,22, et
-- 89 % du son du drop est sous 250 Hz (mesuré) : inaudible sur un téléphone ou un portable. Plus fort, et les médiums et
-- les aigus remontés (EGALISEUR, en dB).
local DROP_MUSIQUE = 15.02
local VOLUME_MUSIQUE = 1.2
local EGALISEUR = { LowGain = -3, MidGain = 5, HighGain = 3, MidRange = NumberRange.new(250, 4000) }

local dossierSons, sortie
local voix = {} -- [nom] = { AudioPlayer, ... }
local musique = nil -- AudioPlayer de la musique de fin
local tweenMusique = nil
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
	-- la musique de fin (une seule voix)
	pcall(function()
		local id = Effets.IDS.FIN_Musique
		if not (dossierSons and sortie and type(id) == "number" and id > 0) then return end
		local p = Instance.new("AudioPlayer")
		p.Name = "FIN_Musique"
		p.Asset = "rbxassetid://" .. tostring(id)
		pcall(function() p.AutoLoad = true end)
		p.Volume = 0
		p.Parent = dossierSons
		local eq = Instance.new("AudioEqualizer")
		for prop, valeur in pairs(EGALISEUR) do eq[prop] = valeur end
		eq.Parent = p
		for _, lien in ipairs({ { p, eq }, { eq, sortie } }) do
			local w = Instance.new("Wire")
			w.SourceInstance, w.TargetInstance = lien[1], lien[2]
			w.Parent = p
		end
		musique = p
		table.insert(aCharger, p)
	end)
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
-- MUSIQUE DE FIN
---------------------------------------------------------------------------
local function volumeMusique()
	local actif, v = true, 0.4
	local brut = joueur:GetAttribute("ReglagesActifs")
	if type(brut) == "string" and brut ~= "" then
		local ok, t = pcall(function() return HttpService:JSONDecode(brut) end)
		if ok and type(t) == "table" then
			if t.musique == false then actif = false end
			if tonumber(t.volMusique) then v = tonumber(t.volMusique) end
		end
	end
	return actif and math.min(0.8, math.clamp(v, 0, 1) * VOLUME_MUSIQUE) or 0
end

local function fondreMusique(cible, duree, puisArreter)
	if not musique then return end
	if tweenMusique then pcall(function() tweenMusique:Cancel() end) end
	local tw = TweenService:Create(musique, TweenInfo.new(duree, Enum.EasingStyle.Quad, Enum.EasingDirection.Out), { Volume = cible })
	tweenMusique = tw
	if puisArreter then
		tw.Completed:Connect(function(etat)
			if etat == Enum.PlaybackState.Completed and tweenMusique == tw then pcall(function() musique:Stop() end) end
		end)
	end
	tw:Play()
end

-- impact = secondes réelles entre le début de la scène et le check ; r = secondes déjà passées depuis le début
function Effets.musique(impact, r)
	if not musique then return end
	local v = volumeMusique()
	if v <= 0.001 then return end
	pcall(function()
		musique:Stop()
		musique.TimePosition = math.max(0, DROP_MUSIQUE - impact + (r or 0))
		musique.Volume = 0
		musique:Play()
	end)
	fondreMusique(v, 0.4, false)
end

function Effets.couperMusique(duree)
	if musique and musique.IsPlaying then fondreMusique(0, duree or 1, true) end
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
	-- la musique ne s'arrête pas net au retour au lobby : elle finit de s'éteindre
	if musique and musique.IsPlaying then fondreMusique(0, 0.6, true) end
end

return Effets
