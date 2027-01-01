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
	-- (2027-01-01) le long check : le coup sourd des poings et des épaules (déjà dans le jeu : ArenaJeu, niveauImpact ; choc à 0,05 s)
	FIN_Choc = 9126229267,
}
-- sons déjà dans le jeu (ArenaJeu, table SONS : niveauWhoosh, niveauImpact, niveauFanfare, niveauPop)
local SECOURS = {
	FIN_Elan = { 80984744279155, 0.30 },  -- (ID, sommet en s)
	FIN_Check = { 9126229267, 0 },
	FIN_Cartes = { 89481514209130, 0 },
	FIN_Pop = { 106984966606682, 0 },
	FIN_Clap = { 128774279654680, 0 }, -- (secours : notre ancien check, avec sa tape synthétique)
}
local SOMMET = { FIN_Elan = 0.376, FIN_Choc = 0.05 }
local VOLUME = { FIN_Elan = 0.8, FIN_Clap = 1.1, FIN_ClapCrack = 0.6, FIN_ClapCoup = 0.45, FIN_Eclat = 0.45, FIN_Cartes = 0.7, FIN_Pop = 0.35, FIN_Choc = 0.7, FIN_Check = 0.6 }
local VOIX = 4 -- par son : le long check enchaîne deux contacts par temps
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

-- prépare les voix (VOIX par son) ; appelé une fois au chargement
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
				for k = 1, VOIX do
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

-- gain et vitesse (hauteur) : 1 par défaut
function Effets.son(nom, gain, vitesse)
	local liste = voix[nom]
	if not liste or #liste == 0 then return end
	tour[nom] = ((tour[nom] or 0) % #liste) + 1
	local p = liste[tour[nom]]
	pcall(function()
		p:Stop()
		p.TimePosition = 0
		p.PlaybackSpeed = vitesse or 1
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
-- serre = vu de très près (2027-01-01, après le long check) : petite boule brève et pas de disques pleins, pour
-- voir les deux paumes collées (les anneaux creux : Effets.final)
function Effets.check(dossier, point, normale, lent, serre)
	lent = lent or 1
	normale = (normale and normale.Magnitude > 1e-3) and normale.Unit or Vector3.xAxis
	local haut = math.abs(normale.Y) < 0.95 and Vector3.yAxis or Vector3.zAxis
	local orient = CFrame.fromMatrix(point, normale, haut) -- X = normale (axe du cylindre)
	-- boule de lumière
	local boule = piece(dossier, { Name = "CheckBoule", Shape = Enum.PartType.Ball, Size = Vector3.one * 0.5,
		CFrame = CFrame.new(point), Color = Color3.fromRGB(255, 240, 190), Transparency = 0.05 })
	tw(boule, serre and 0.16 or 0.32 * lent, { Size = Vector3.one * (serre and 1.5 or 3.2), Transparency = 1 })
	-- anneau doré (dans le plan des mains)
	local anneau = piece(dossier, { Name = "CheckAnneau", Shape = Enum.PartType.Cylinder, Size = Vector3.new(0.08, 0.8, 0.8),
		CFrame = orient, Color = Color3.fromRGB(255, 202, 24), Transparency = 0.1 })
	if not serre then tw(anneau, 0.6 * lent, { Size = Vector3.new(0.04, 7.5, 7.5), Transparency = 1 }, Enum.EasingStyle.Quart) end
	-- deuxième anneau, plus fin et plus tardif
	local anneau2 = piece(dossier, { Name = "CheckAnneau2", Shape = Enum.PartType.Cylinder, Size = Vector3.new(0.05, 0.4, 0.4),
		CFrame = orient, Color = Color3.fromRGB(255, 255, 255), Transparency = 0.3 })
	task.delay(0.06 * lent, function()
		if anneau2.Parent and not serre then tw(anneau2, 0.55 * lent, { Size = Vector3.new(0.03, 5, 5), Transparency = 1 }, Enum.EasingStyle.Quart) end
	end)
	if serre then anneau.Transparency, anneau2.Transparency = 1, 1 end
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
	etincelles:Emit(serre and 14 or 30)
	bleues:Emit(serre and 8 or 14)
	local lumiere = Instance.new("PointLight")
	lumiere.Color = Color3.fromRGB(255, 226, 150)
	lumiere.Range = 16
	lumiere.Brightness = serre and 1.6 or 6
	lumiere.Shadows = false
	lumiere.Parent = support
	tw(lumiere, 0.5 * lent, { Brightness = 0 })
	task.delay(2.5 * lent, function()
		for _, o in ipairs({ boule, anneau, anneau2, support }) do
			if o.Parent then o:Destroy() end
		end
	end)
end

---------------------------------------------------------------------------
-- LE LONG CHECK (2027-01-01) : un son et un éclat par contact, qui montent jusqu'au check parfait
---------------------------------------------------------------------------
-- couches de chaque sorte de contact : { son, gain, vitesse }
local COUCHES = {
	claque = { { "FIN_Clap", 0.60, 1.08 }, { "FIN_ClapCrack", 0.80, 1.05 } },
	revers = { { "FIN_ClapCrack", 1.00, 1.22 }, { "FIN_ClapCoup", 0.70, 1.15 } },
	double = { { "FIN_Clap", 0.75, 1.0 }, { "FIN_ClapCrack", 0.90, 0.95 }, { "FIN_ClapCoup", 0.80, 1.0 } },
	prise = { { "FIN_Clap", 0.80, 0.92 }, { "FIN_ClapCoup", 1.10, 0.85 }, { "FIN_ClapCrack", 0.80, 0.90 } },
	epaule = { { "FIN_Choc", 0.90, 0.80 }, { "FIN_ClapCoup", 1.60, 0.72 } },
	tape = { { "FIN_ClapCoup", 1.30, 1.0 } },
	glisse = { { "FIN_ClapCrack", 0.50, 1.55 } },
	poing = { { "FIN_ClapCoup", 1.60, 0.90 }, { "FIN_Choc", 0.55, 1.25 } },
	explosion = { { "FIN_Choc", 1.35, 0.72 }, { "FIN_Check", 1.0, 0.75 }, { "FIN_ClapCoup", 2.0, 0.65 }, { "FIN_Eclat", 0.80, 0.85 } },
	bras = { { "FIN_Choc", 0.80, 1.0 }, { "FIN_ClapCoup", 1.50, 0.80 } },
}
-- une petite note par contact, qui monte (gamme pentatonique mineure) : on sent le combo grimper
local GAMME = { 0, 3, 5, 7, 10 }
local function note(k)
	local i = k - 1
	return 2 ^ ((GAMME[i % 5 + 1] + 12 * (i // 5) - 14) / 12)
end

-- k = rang du contact (1, 2, 3...)
-- (gains mesurés sur une vidéo : plus fort, la prise et le double saturent)
function Effets.sonCoup(sorte, force, k)
	for _, c in ipairs(COUCHES[sorte] or COUCHES.claque) do Effets.son(c[1], c[2] * (0.62 + 0.28 * force), c[3]) end
	if sorte ~= "tape" and sorte ~= "glisse" then Effets.son("FIN_Pop", 0.75, note(k)) end
end

-- le souffle du bras qui part ; son sommet tombe sur le contact s'il est lancé avanceSouffle(vitesse) avant
function Effets.souffle(gain, vitesse) Effets.son("FIN_Elan", gain, vitesse) end
function Effets.avanceSouffle(vitesse) return Effets.avance("FIN_Elan") / vitesse end

-- couleur du combo : bleu clair -> doré -> orange (u = 0..1)
local function couleurCombo(u)
	local a, b, c = Color3.fromRGB(150, 230, 255), Color3.fromRGB(255, 216, 90), Color3.fromRGB(255, 130, 50)
	return u < 0.5 and a:Lerp(b, u * 2) or b:Lerp(c, u * 2 - 1)
end

-- l'axe d'un anneau : surtout vers la caméra (sinon on ne voit qu'un trait), un peu dans le sens du choc
local function versCamera(point, normale)
	local cam = workspace.CurrentCamera
	local v = cam and cam.CFrame.Position - point or Vector3.zAxis
	v = v.Magnitude > 1e-3 and v.Unit or Vector3.zAxis
	return (v + normale * (normale:Dot(v) < 0 and -0.45 or 0.45)).Unit
end

-- anneau fin (creux : il ne cache pas les mains), dans le plan perpendiculaire à « normale »
local function anneauFin(support, point, normale, couleur, rayon, duree, epaisseur, retard)
	local haut = math.abs(normale.Y) < 0.95 and Vector3.yAxis or Vector3.zAxis
	local a = Instance.new("CylinderHandleAdornment")
	a.Adornee = support
	a.CFrame = support.CFrame:ToObjectSpace(CFrame.lookAt(point, point + normale, haut))
	a.Height = 0.02
	a.Radius, a.InnerRadius = 0.2, 0.1
	a.Color3, a.Transparency = couleur, 1
	a.Parent = support
	task.delay(retard or 0, function()
		if not a.Parent then return end
		a.Transparency = 0.05
		tw(a, duree, { Radius = rayon, InnerRadius = rayon - epaisseur * 0.25, Transparency = 1 }, Enum.EasingStyle.Quart)
	end)
end

local function gerbe(att, couleur, nombre, vitesse, taille, duree)
	local e = Instance.new("ParticleEmitter")
	e.Texture = "rbxasset://textures/particles/sparkles_main.dds"
	e.LightEmission, e.LightInfluence, e.Rate = 1, 0, 0
	e.Speed = NumberRange.new(vitesse * 0.45, vitesse)
	e.Lifetime = NumberRange.new(duree * 0.5, duree)
	e.SpreadAngle = Vector2.new(180, 180)
	e.Drag = 6
	e.Acceleration = Vector3.new(0, -9, 0)
	e.Rotation, e.RotSpeed = NumberRange.new(0, 360), NumberRange.new(-240, 240)
	e.Size = NumberSequence.new({ NumberSequenceKeypoint.new(0, taille), NumberSequenceKeypoint.new(1, 0) })
	e.Color = ColorSequence.new(Color3.new(1, 1, 1), couleur)
	e.Parent = att
	e:Emit(nombre)
	return e
end

-- éclat d'un contact : u = avancée du combo (0..1)
function Effets.coup(dossier, sorte, point, normale, force, u)
	local couleur = couleurCombo(u)
	local support = piece(dossier, { Name = "CheckCoup", Size = Vector3.one * 0.2, CFrame = CFrame.new(point), Transparency = 1 })
	local att = Instance.new("Attachment")
	att.Parent = support
	local gros = sorte == "explosion"
	normale = versCamera(point, normale)
	if sorte ~= "tape" then
		anneauFin(support, point, normale, couleur, 0.9 + 1.5 * force + (gros and 3.5 or 0), gros and 0.65 or 0.32, 0.30 + 0.35 * force)
		if force >= 0.7 then anneauFin(support, point, normale, Color3.new(1, 1, 1), 0.7 + 1.1 * force + (gros and 1.8 or 0), 0.42, 0.22, 0.06) end
	end
	gerbe(att, couleur, math.floor(5 + 16 * force) + (gros and 26 or 0), gros and 19 or 7 + 7 * force, 0.16 + 0.14 * force, gros and 0.8 or 0.42)
	local boule = piece(dossier, { Name = "CheckEclat", Shape = Enum.PartType.Ball, Size = Vector3.one * 0.15, CFrame = CFrame.new(point),
		Color = couleur:Lerp(Color3.new(1, 1, 1), 0.6), Transparency = 0.15 })
	tw(boule, gros and 0.20 or 0.12, { Size = Vector3.one * (gros and 1.5 or 0.45 + 0.55 * force), Transparency = 1 })
	local lumiere = Instance.new("PointLight")
	lumiere.Color, lumiere.Range, lumiere.Brightness, lumiere.Shadows = couleur, 7 + 4 * force, 0.4 + 1.1 * force, false
	lumiere.Parent = support
	tw(lumiere, 0.18 + 0.25 * force, { Brightness = 0 })
	if gros or sorte == "epaule" then
		-- un souffle de poussière claire
		local f = Instance.new("ParticleEmitter")
		f.Texture = "rbxasset://textures/particles/smoke_main.dds"
		f.Rate, f.LightEmission, f.LightInfluence = 0, 0.25, 0.7
		f.Speed, f.Lifetime, f.Drag = NumberRange.new(5, gros and 13 or 8), NumberRange.new(0.35, 0.75), 5
		f.SpreadAngle = Vector2.new(180, 180)
		f.Rotation, f.RotSpeed = NumberRange.new(0, 360), NumberRange.new(-60, 60)
		f.Size = NumberSequence.new({ NumberSequenceKeypoint.new(0, 0.3), NumberSequenceKeypoint.new(1, gros and 1.7 or 1.1) })
		f.Transparency = NumberSequence.new({ NumberSequenceKeypoint.new(0, 0.55), NumberSequenceKeypoint.new(1, 1) })
		f.Color = ColorSequence.new(gros and Color3.fromRGB(255, 214, 170) or Color3.fromRGB(235, 235, 240))
		f.Parent = att
		f:Emit(gros and 14 or 7)
	end
	task.delay(1.4, function()
		support:Destroy()
		boule:Destroy()
	end)
end

-- traînées lumineuses derrière les mains (dorée pour le 1er, bleue pour le 2e) ; renvoie regler(allume)
local COULEUR_ROLE = { Color3.fromRGB(255, 208, 60), Color3.fromRGB(90, 210, 255) }
function Effets.trainees(main, role)
	if not main then return function() end end
	local a0, a1 = Instance.new("Attachment"), Instance.new("Attachment")
	a0.Name, a1.Name = "TraineeA", "TraineeB"
	a0.Position, a1.Position = Vector3.new(0, 0.13, 0), Vector3.new(0, -0.13, 0) -- fin : une large traînée ressemble à une 2e main
	a0.Parent, a1.Parent = main, main
	local t = Instance.new("Trail")
	t.Attachment0, t.Attachment1 = a0, a1
	t.FaceCamera = true
	t.Lifetime = 0.16
	t.MinLength = 0.04
	t.LightEmission, t.LightInfluence = 1, 0
	t.Color = ColorSequence.new(Color3.new(1, 1, 1):Lerp(COULEUR_ROLE[role], 0.6), COULEUR_ROLE[role])
	t.Transparency = NumberSequence.new({ NumberSequenceKeypoint.new(0, 0.35), NumberSequenceKeypoint.new(1, 1) })
	t.WidthScale = NumberSequence.new({ NumberSequenceKeypoint.new(0, 1), NumberSequenceKeypoint.new(1, 0.15) })
	t.Enabled = false
	t.Parent = main
	return function(allume) if t.Enabled ~= allume then t.Enabled = allume end end
end

-- la charge, avant le check parfait : la main droite s'allume de plus en plus (regler(0..1))
function Effets.charge(main, role)
	if not main then return function() end end
	local att = Instance.new("Attachment")
	att.Name = "Charge"
	att.Parent = main
	local e = Instance.new("ParticleEmitter")
	e.Texture = "rbxasset://textures/particles/sparkles_main.dds"
	e.LightEmission, e.LightInfluence, e.Rate = 1, 0, 0
	e.Speed, e.Lifetime = NumberRange.new(0.6, 2.4), NumberRange.new(0.18, 0.4)
	e.SpreadAngle = Vector2.new(180, 180)
	e.Rotation, e.RotSpeed = NumberRange.new(0, 360), NumberRange.new(-300, 300)
	e.Size = NumberSequence.new({ NumberSequenceKeypoint.new(0, 0.34), NumberSequenceKeypoint.new(1, 0) })
	e.Color = ColorSequence.new(Color3.new(1, 1, 1), COULEUR_ROLE[role])
	e.Parent = att
	local l = Instance.new("PointLight")
	l.Color, l.Range, l.Brightness, l.Shadows = COULEUR_ROLE[role], 7, 0, false
	l.Parent = main
	return function(u)
		e.Rate = 70 * u
		l.Brightness = 1.6 * u
	end
end

-- l'onde au sol et le grand éclat du check parfait, sur le drop
function Effets.final(dossier, point, sol)
	local support = piece(dossier, { Name = "CheckFinal", Size = Vector3.one * 0.2, CFrame = CFrame.new(point), Transparency = 1 })
	local or1, blanc = Color3.fromRGB(255, 202, 24), Color3.new(1, 1, 1)
	local bas = Vector3.new(point.X, sol.Y + 0.08, point.Z)
	anneauFin(support, bas, Vector3.yAxis, or1, 11, 0.95, 1.6)
	anneauFin(support, bas, Vector3.yAxis, blanc, 7.5, 0.75, 0.8, 0.09)
	local att = Instance.new("Attachment")
	att.Parent = support
	local face = versCamera(point, Vector3.xAxis)
	anneauFin(support, point, face, or1, 5.5, 0.8, 0.9)
	anneauFin(support, point, face, blanc, 3.4, 0.6, 0.4, 0.07)
	anneauFin(support, point, face, or1, 8.5, 1.1, 0.5, 0.16)
	gerbe(att, or1, 46, 30, 0.5, 1.3)
	gerbe(att, Color3.fromRGB(90, 210, 255), 24, 22, 0.4, 1.1)
	task.delay(2.6, function() support:Destroy() end)
end

-- la lumière de cinéma : douce, du côté de la caméra, pour que les visages et les mains ne soient jamais dans le noir
-- (à contre-jour sur beaucoup de maps) ; renvoie regler(position de la caméra, point regardé, force)
function Effets.eclairage(dossier)
	local p = piece(dossier, { Name = "Eclairage", Size = Vector3.one * 0.2, CFrame = CFrame.new(0, 0, 0), Transparency = 1 })
	local l = Instance.new("PointLight")
	l.Color, l.Range, l.Brightness, l.Shadows = Color3.fromRGB(255, 244, 228), 15, 0, false
	l.Parent = p
	return function(camera, vise, force)
		local d = camera - vise
		p.CFrame = CFrame.new(vise + (d.Magnitude > 1e-3 and d.Unit or Vector3.zAxis) * math.min(d.Magnitude, 5.5) + Vector3.new(0, 1.3, 0))
		l.Brightness = force
	end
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
