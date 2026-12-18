--[[
	SIX SHOTS — LOBBY v5 : LE NOËL QUI VIT (ModuleScript, enfant du LocalScript ClientLobby) — 2026-12-13, agent NOËL
	Le modèle (FBX de blender/lobby/v5_noel/) pose le sapin, les guirlandes, les rideaux lumineux, les couronnes, les
	cadeaux et la neige. ICI on le fait vivre, chez ce joueur seulement, d'après SES pièces et SES marqueurs :
	  - les ~300 petites lumières (3 MeshParts Neon Anim_Noel_Lumieres_1..3 : sapin + festons + rideaux + couronnes)
	    respirent chacune à son rythme, pétillent au hasard, et de temps en temps une CASCADE les allume l'une après
	    l'autre (1 -> 2 -> 3) avec un éclat de l'étoile ;
	  - l'étoile (Anim_Etoile_Sapin, que Monde.lua fait tourner par son Marqueur_Pivot_Etoile_Sapin) : sa lumière
	    pulse doucement, des éclats naissent autour d'elle ;
	  - des éclats fugaces sur le sapin (3 émetteurs en cône), la lumière du sapin et celle des cadeaux respirent ;
	  - un carillon doux près du sapin toutes les ~45 à 90 s, seulement si on est à moins de 60 studs (AudioPlayer ->
	    AudioEmitter, entendu par notre AudioListener sur la caméra ; secours : Sound 3D) ; il lance une cascade.
	Ce que je NE fais PAS (pas de doublon) : la neige qui tombe dehors (Lumiere.lua, agent MONDE, d'après le DÔME), la
	rotation de l'étoile (Monde.lua), le retrait du secteur Noel côté serveur (patch LobbyMonde de l'agent MONDE).
	Tout s'arrête en match (attribut joueur EnArene) et reprend au retour. Après la fin de Noël (C.noelActif() faux) :
	rien ne démarre et mes pièces sont cachées chez le joueur. Léger au doigt (moins d'éclats, moins d'images / s).
	Interface (docs/lobby_v5/INTERFACES.md §5) : M.demarrer(lobby, outils), M.arreter().
	À REMPLIR PAR LE PILOTE après envoi : IMAGES.eclat (Noel_Eclat.png) et SONS.clochettes (Noel_Clochettes.wav).
]]

local Players = game:GetService("Players")
local RunService = game:GetService("RunService")
local HttpService = game:GetService("HttpService")
local UserInputService = game:GetService("UserInputService")
local SoundService = game:GetService("SoundService")

local M = {}

-- image faite maison (blender/lobby/v5_noel/textures/Noel_Eclat.png, type Image) : « rbxassetid://<id> »
local IMAGES = { eclat = "rbxassetid://121186810971506" } -- Noel_Eclat.png (INSTALLATION 2026-12-18)
-- son fait maison (blender/lobby/v5_noel/sons/Noel_Clochettes.wav, type Audio) : « rbxassetid://<id> » ; l'attribut
-- « SonId » du marqueur Marqueur_Noel_Sapin passe devant s'il est rempli
local SONS = { clochettes = "rbxassetid://110945945161361" } -- Noel_Clochettes.wav (INSTALLATION 2026-12-18)
local ECLAT_SECOURS = "rbxasset://textures/particles/sparkles_main.dds" -- texture d'éclat fournie avec Roblox

---------------------------------------------------------------------------
-- RÉGLAGES
---------------------------------------------------------------------------
local LED = Color3.fromRGB(255, 214, 170)        -- famille led_chaud (couleur posée par l'installeur)
local LED_BAS = Color3.fromRGB(150, 104, 72)     -- une ampoule « au repos » (creux d'un pétillement)
local LED_HAUT = Color3.fromRGB(255, 238, 218)   -- pic d'une cascade (blanc chaud)
local COULEUR_ECLAT = Color3.fromRGB(255, 226, 170)
local PERIODES = { 3.3, 4.1, 4.9 }               -- s : respiration de chaque groupe
local PHASES = { 0, 2.1, 4.2 }
local PETILLE = { 0.5, 1.6 }                     -- s entre deux pétillements d'un groupe
local CASCADE_ENTRE = { 24, 38 }                 -- s entre deux cascades (sans carillon)
local CASCADE_DUREE = 2.6
local CLOCHETTES_ENTRE = { 45, 90 }              -- s entre deux carillons
local DISTANCE_SON = 60                          -- studs (caméra -> sapin) pour entendre le carillon
local DISTANCE_MAX = 230                         -- au-delà (caméra -> sapin), plus rien ne bouge
local IPS_PC, IPS_DOIGT = 20, 12                 -- mises à jour par seconde
local VOLUME = 0.5                               -- multiplié par le volume des effets du joueur
local GROUPE_AUDIO = "NoelLobby"
local NOM_DOSSIER = "LobbyNoelClient"
local VERIF_FIN = 60                             -- s : on revérifie la fin de Noël

-- lumières du JSON (noel_donnees.json « lumieres ») : posées par l'installeur dans les marqueurs ; sinon les nôtres
local LUMIERES = {
	{ marqueur = "Marqueur_Noel_Sapin", couleur = Color3.fromRGB(255, 196, 140), portee = 22, luminosite = 0.9, souffle = 0.06 },
	{ marqueur = "Marqueur_Noel_Etoile", couleur = Color3.fromRGB(255, 222, 175), portee = 14, luminosite = 1.4, souffle = 0.14, etoile = true },
	{ marqueur = "Marqueur_Noel_Cadeaux", couleur = Color3.fromRGB(255, 186, 130), portee = 11, luminosite = 0.8, souffle = 0.05 },
}
-- éclats sur le sapin : bandes du cône (z bas, z haut, rayon) en studs au-dessus du sol, débit PC
local BANDES_SAPIN = { { 4.0, 8.0, 4.9, 3.0 }, { 8.0, 12.5, 3.6, 2.4 }, { 12.5, 17.0, 2.2, 1.5 } }
local Z_MARQUEUR_SAPIN = 10                      -- hauteur du marqueur Marqueur_Noel_Sapin au-dessus du sol
-- mes pièces (cachées chez le joueur après la fin de Noël)
local MES_PIECES = {
	"Noel_Sapin", "Noel_Graphite", "Noel_Champagne", "Noel_Led", "Noel_Rouge", "Noel_Or", "Noel_Verre",
	"Noel_Ivoire", "Noel_Neige", "Anim_Etoile_Sapin", "Anim_Noel_Lumieres_1", "Anim_Noel_Lumieres_2",
	"Anim_Noel_Lumieres_3",
}

local joueur = Players.LocalPlayer
local E = nil -- état du module (nil = arrêté)

---------------------------------------------------------------------------
-- OUTILS
---------------------------------------------------------------------------
local function connecter(signal, f)
	local c = signal:Connect(f)
	table.insert(E.connexions, c)
	return c
end

local function auDoigt()
	local ok, doigt = pcall(function() return UserInputService.PreferredInput == Enum.PreferredInput.Touch end)
	return ok and doigt == true
end

local function volumeEffets()
	local brut = joueur:GetAttribute("ReglagesActifs")
	if type(brut) == "string" and brut ~= "" then
		local ok, t = pcall(function() return HttpService:JSONDecode(brut) end)
		if ok and type(t) == "table" and tonumber(t.volEffets) then return tonumber(t.volEffets) end
	end
	return 0.8
end

local function hasard(a, b)
	return a + math.random() * (b - a)
end

local function noelActif(C)
	if type(C) == "table" and type(C.noelActif) == "function" then
		local ok, actif = pcall(C.noelActif)
		if ok then return actif == true end
	end
	return true
end

local function enLobby()
	return not joueur:GetAttribute("EnArene")
end

local function nouvellePart(nom, taille, cf)
	local p = Instance.new("Part")
	p.Name = nom
	p.Anchored = true
	p.CanCollide, p.CanQuery, p.CanTouch = false, false, false
	p.CastShadow = false
	p.Transparency = 1
	p.Size = taille
	p.CFrame = cf
	p.Parent = E.dossier
	return p
end

local function chercher(nom)
	local x = E and E.lobby and E.lobby:FindFirstChild(nom, true)
	return x
end

---------------------------------------------------------------------------
-- CONSTRUCTION (lumières, éclats, son)
---------------------------------------------------------------------------
local function trouverLumieres()
	-- (INSTALLATION 2026-12-18) appelée de nouveau quand un marqueur arrive ou revient (streaming) : nos anciennes
	-- lumières partent d'abord (pas de doublon)
	for _, x in ipairs(E.lumieres or {}) do
		if x.nous and x.l.Parent and x.l.Parent.Parent == E.dossier then x.l.Parent:Destroy() end
	end
	E.lumieres = {}
	for _, def in ipairs(LUMIERES) do
		local mk = chercher(def.marqueur)
		if mk and mk:IsA("BasePart") then
			local l = mk:FindFirstChildWhichIsA("Light")
			local nous = false
			if not l then
				local p = nouvellePart("Lumiere_" .. def.marqueur, Vector3.new(0.2, 0.2, 0.2), CFrame.new(mk.Position))
				local pl = Instance.new("PointLight")
				pl.Color = def.couleur
				pl.Range = def.portee
				pl.Brightness = def.luminosite
				pl.Shadows = false
				pl.Parent = p
				l, nous = pl, true
			end
			-- luminosité d'origine retenue par lumière (une lumière retrouvée en pleine respiration ne dérive pas)
			E.basesLum = E.basesLum or setmetatable({}, { __mode = "k" })
			local base = E.basesLum[l] or l.Brightness
			E.basesLum[l] = base
			table.insert(E.lumieres, { l = l, base = base, etait = l.Enabled, nous = nous, def = def })
		end
	end
end

local function emetteur(part, props)
	local pe = Instance.new("ParticleEmitter")
	pe.Name = "Noel_Eclats"
	pe.Texture = (IMAGES.eclat ~= "" and IMAGES.eclat) or ECLAT_SECOURS
	pe.Color = ColorSequence.new(COULEUR_ECLAT)
	pe.LightEmission = 1
	pe.LightInfluence = 0
	pe.Speed = NumberRange.new(0)
	pe.Rotation = NumberRange.new(0, 90)
	pe.RotSpeed = NumberRange.new(-25, 25)
	pe.Transparency = NumberSequence.new({
		NumberSequenceKeypoint.new(0, 1), NumberSequenceKeypoint.new(0.25, 0.05), NumberSequenceKeypoint.new(1, 1),
	})
	pe.Lifetime = props.vie
	pe.Size = NumberSequence.new({
		NumberSequenceKeypoint.new(0, 0), NumberSequenceKeypoint.new(0.3, props.taille), NumberSequenceKeypoint.new(1, 0),
	})
	pe.Shape = props.forme
	pe.ShapeStyle = props.style
	pe.Rate = props.debit
	pe.Enabled = false
	pe.Parent = part
	table.insert(E.emetteurs, { pe = pe, debit = props.debit })
	return pe
end

local function creerEclats()
	-- (INSTALLATION 2026-12-18) peut être rappelée quand les marqueurs arrivent après coup (streaming) : on repart à zéro
	for _, e in ipairs(E.emetteurs or {}) do
		if e.pe.Parent and e.pe.Parent.Parent == E.dossier then e.pe.Parent:Destroy() end
	end
	E.emetteurs = {}
	E.eclatsEtoile = nil
	local leger = E.leger and 0.5 or 1
	local mkE = chercher("Marqueur_Noel_Etoile")
	if mkE and mkE:IsA("BasePart") then
		local p = nouvellePart("Noel_Eclats_Etoile", Vector3.new(2.8, 2.8, 2.8), CFrame.new(mkE.Position))
		E.eclatsEtoile = emetteur(p, { vie = NumberRange.new(0.45, 0.85), taille = 1.4, forme = Enum.ParticleEmitterShape.Sphere,
			style = Enum.ParticleEmitterShapeStyle.Volume, debit = 2.4 * leger })
	end
	local mkS = chercher("Marqueur_Noel_Sapin")
	if mkS and mkS:IsA("BasePart") then
		local sol = mkS.Position - Vector3.new(0, Z_MARQUEUR_SAPIN, 0)
		for i, b in ipairs(BANDES_SAPIN) do
			local z0, z1, r, debit = b[1], b[2], b[3], b[4]
			local p = nouvellePart("Noel_Eclats_Sapin_" .. i, Vector3.new(2 * r, z1 - z0, 2 * r),
				CFrame.new(sol + Vector3.new(0, (z0 + z1) / 2, 0)))
			emetteur(p, { vie = NumberRange.new(0.3, 0.6), taille = 0.75, forme = Enum.ParticleEmitterShape.Cylinder,
				style = Enum.ParticleEmitterShapeStyle.Surface, debit = debit * leger })
		end
	end
	E.eclatsComplets = (mkE ~= nil and mkE:IsA("BasePart")) and (mkS ~= nil and mkS:IsA("BasePart"))
end

local function brancher(source, cible)
	local w = Instance.new("Wire")
	w.SourceInstance = source
	w.TargetInstance = cible
	w.Parent = source
	return w
end

local function creerSon()
	local mk = chercher("Marqueur_Noel_Sapin")
	if not (mk and mk:IsA("BasePart")) then return end
	local id = mk:GetAttribute("SonId")
	if type(id) ~= "string" or id == "" then id = SONS.clochettes end
	if type(id) ~= "string" or id == "" then return end
	local part = nouvellePart("Noel_Son", Vector3.new(0.2, 0.2, 0.2), CFrame.new(mk.Position))
	E.son = { part = part }
	local ok = pcall(function()
		local ap = Instance.new("AudioPlayer")
		ap.Name = "Noel_Clochettes"
		ap.Asset = id
		ap.Looping = false
		local em = Instance.new("AudioEmitter")
		em.AudioInteractionGroup = GROUPE_AUDIO
		em:SetDistanceAttenuation({ [0] = 1, [12] = 1, [28] = 0.55, [45] = 0.2, [60] = 0 })
		em.Parent = part
		brancher(ap, em)
		ap.Parent = part
		local dossier = Instance.new("Folder")
		dossier.Name = "SixShotsNoelLobby"
		local sortie = Instance.new("AudioDeviceOutput")
		sortie.Parent = dossier
		local ecoute = Instance.new("AudioListener")
		ecoute.Name = "SixShotsNoel_Ecoute"
		ecoute.AudioInteractionGroup = GROUPE_AUDIO
		brancher(ecoute, sortie)
		dossier.Parent = SoundService
		ecoute.Parent = workspace.CurrentCamera
		E.son.ap, E.son.dossierAudio, E.son.ecoute = ap, dossier, ecoute
	end)
	if not ok then
		-- secours : Sound 3D classique dans la Part
		local s = Instance.new("Sound")
		s.Name = "Noel_Clochettes"
		s.SoundId = id
		s.Looped = false
		s.RollOffMode = Enum.RollOffMode.InverseTapered
		s.RollOffMinDistance = 12
		s.RollOffMaxDistance = DISTANCE_SON
		s.Parent = part
		E.son.sound = s
	end
end

-- (INSTALLATION 2026-12-18, vu en Play) le jeu est en StreamingEnabled : au démarrage, Anim_Noel_Lumieres_1 peut être
-- là AVANT les marqueurs (construction sans éclats ni carillon, jamais refaite), et pendant un match le lobby part puis
-- revient (lumières des marqueurs perdues). Revérifié toutes les 5 s dans le lobby : on complète ce qui manque.
local function completer()
	local mkS = chercher("Marqueur_Noel_Sapin")
	if mkS and mkS:IsA("BasePart") then E.centre = mkS.Position end
	if not E.eclatsComplets and (mkS or chercher("Marqueur_Noel_Etoile")) then
		creerEclats()
		for _, e in ipairs(E.emetteurs) do e.pe.Enabled = E.actif == true end
	end
	if not E.son and mkS then creerSon() end
	local refaire = false
	local vus = {}
	for _, x in ipairs(E.lumieres or {}) do
		if not x.l.Parent then refaire = true end
		vus[x.def.marqueur] = true
	end
	if not refaire then
		for _, def in ipairs(LUMIERES) do
			if not vus[def.marqueur] then
				local mk = chercher(def.marqueur)
				if mk and mk:IsA("BasePart") then refaire = true break end
			end
		end
	end
	if refaire then trouverLumieres() end
end

local function jouerCarillon()
	if not E.son then return end
	local v = VOLUME * volumeEffets()
	pcall(function()
		if E.son.ap then
			E.son.ap.Volume = v
			E.son.ap.TimePosition = 0
			E.son.ap:Play()
		elseif E.son.sound then
			E.son.sound.Volume = v
			E.son.sound:Play()
		end
	end)
end

---------------------------------------------------------------------------
-- ANIMATION
---------------------------------------------------------------------------
local function trouverGroupes()
	E.groupes = {}
	for k = 1, 3 do
		local p = chercher("Anim_Noel_Lumieres_" .. k)
		if p and p:IsA("BasePart") then
			E.groupes[k] = { part = p, couleur0 = p.Color, petille = 0, prochain = os.clock() + hasard(PETILLE[1], PETILLE[2]) }
		end
	end
end

local function lancerCascade(t)
	E.cascade = t
	E.prochaineCascade = t + hasard(CASCADE_ENTRE[1], CASCADE_ENTRE[2])
end

local function couleurLed(v)
	if v <= 1 then return LED_BAS:Lerp(LED, math.clamp(v, 0, 1)) end
	return LED:Lerp(LED_HAUT, math.clamp(v - 1, 0, 1))
end

local function distanceSapin()
	local cam = workspace.CurrentCamera
	local c = E.centre
	if not (cam and c) then return 0 end
	return (cam.CFrame.Position - c).Magnitude
end

local function chaqueImage(t)
	-- intensité de la cascade pour le groupe k : une bosse qui passe de 1 à 3
	local function bosse(k)
		if not E.cascade then return 0 end
		local x = (t - E.cascade) - (k - 1) * 0.45
		if x < 0 or x > 1.1 then return 0 end
		return math.sin(math.pi * x / 1.1)
	end
	if E.cascade and t - E.cascade > CASCADE_DUREE then E.cascade = nil end
	for k, g in pairs(E.groupes) do
		if g.part.Parent then
			local v = 0.76 + 0.14 * math.sin(2 * math.pi * t / PERIODES[k] + PHASES[k])
			if t >= g.prochain then
				g.petille = t
				g.prochain = t + hasard(PETILLE[1], PETILLE[2])
			end
			local dp = t - g.petille
			if dp < 0.16 then v = v * (0.55 + 0.45 * (dp / 0.16)) end
			v = v + 0.42 * bosse(k)
			g.part.Color = couleurLed(v)
		end
	end
	for _, x in ipairs(E.lumieres) do
		if x.l.Parent then
			local def = x.def
			local s = 1 + def.souffle * math.sin(2 * math.pi * t / (def.etoile and 5.2 or 7.5))
			if def.etoile then s = s + 0.6 * bosse(3) end
			x.l.Brightness = x.base * s
		end
	end
	-- un éclat de plus autour de l'étoile au passage de la cascade
	if E.cascade and not E.eclatCascade and t - E.cascade > 0.9 then
		E.eclatCascade = true
		local pe = E.eclatsEtoile
		if pe and pe.Parent then pcall(function() pe:Emit(E.leger and 3 or 6) end) end
	elseif not E.cascade then
		E.eclatCascade = false
	end
end

local function activer(oui)
	oui = oui and E.noel
	if E.actif == oui then return end
	E.actif = oui
	for _, e in ipairs(E.emetteurs or {}) do
		if e.pe.Parent then e.pe.Enabled = oui end
	end
	if E.boucle then
		E.boucle:Disconnect()
		E.boucle = nil
	end
	if not oui then
		-- pose de repos : couleurs et lumières d'origine
		for _, g in pairs(E.groupes or {}) do
			if g.part.Parent then g.part.Color = g.couleur0 end
		end
		for _, x in ipairs(E.lumieres or {}) do
			if x.l.Parent then x.l.Brightness = x.base end
		end
		if E.son then
			pcall(function()
				if E.son.ap then E.son.ap:Stop() end
				if E.son.sound then E.son.sound:Stop() end
			end)
		end
		return
	end
	local pas = 1 / (E.leger and IPS_DOIGT or IPS_PC)
	local cumul = 0
	local t0 = os.clock()
	E.prochaineCascade = t0 + hasard(6, 12)
	E.prochainCarillon = t0 + hasard(12, 25)
	E.prochaineVerif = t0 + 5
	E.boucle = RunService.Heartbeat:Connect(function(dt)
		cumul = cumul + dt
		if cumul < pas then return end
		cumul = 0
		local t = os.clock()
		local ok, err = pcall(function()
			if t >= E.prochaineVerif then
				E.prochaineVerif = t + 5
				-- streaming : une pièce partie puis revenue -> on la retrouve
				for k = 1, 3 do
					local g = E.groupes[k]
					if not (g and g.part.Parent) then
						trouverGroupes()
						break
					end
				end
				completer()
			end
			local d = distanceSapin()
			if d > DISTANCE_MAX then return end
			if t >= E.prochainCarillon then
				E.prochainCarillon = t + hasard(CLOCHETTES_ENTRE[1], CLOCHETTES_ENTRE[2])
				if d <= DISTANCE_SON and E.son then
					jouerCarillon()
					lancerCascade(t + 0.15)
				end
			end
			if t >= E.prochaineCascade and not E.cascade then lancerCascade(t) end
			chaqueImage(t)
		end)
		if not ok and not E.erreurVue then
			E.erreurVue = true
			warn("[LOBBY] noel : " .. tostring(err))
		end
	end)
end

-- après la fin de Noël : tout s'arrête et mes pièces sont cachées chez ce joueur (le serveur les retire aussi)
local function cacherNoel()
	E.noel = false
	activer(false)
	for _, nom in ipairs(MES_PIECES) do
		local p = chercher(nom)
		if p and p:IsA("BasePart") then p.LocalTransparencyModifier = 1 end
	end
	for _, def in ipairs(LUMIERES) do
		local mk = chercher(def.marqueur)
		if mk then
			for _, l in ipairs(mk:GetDescendants()) do
				if l:IsA("Light") then l.Enabled = false end
			end
		end
	end
	for _, x in ipairs(E.lumieres or {}) do
		if x.l.Parent then x.l.Enabled = false end
	end
end

local function construire()
	local mkS = chercher("Marqueur_Noel_Sapin")
	E.centre = mkS and mkS:IsA("BasePart") and mkS.Position or nil
	trouverGroupes()
	trouverLumieres()
	creerEclats()
	creerSon()
	E.dossier.Parent = workspace
end

---------------------------------------------------------------------------
-- DÉMARRER / ARRÊTER
---------------------------------------------------------------------------
function M.arreter()
	if not E then return end
	local etat = E
	if etat.boucle then etat.boucle:Disconnect() end
	for _, c in ipairs(etat.connexions or {}) do c:Disconnect() end
	for _, g in pairs(etat.groupes or {}) do
		if g.part.Parent then g.part.Color = g.couleur0 end
	end
	for _, x in ipairs(etat.lumieres or {}) do
		if not x.nous and x.l.Parent then
			x.l.Brightness = x.base
			x.l.Enabled = x.etait
		end
	end
	if etat.son then
		pcall(function()
			if etat.son.ap then etat.son.ap:Stop() end
			if etat.son.sound then etat.son.sound:Stop() end
		end)
		if etat.son.ecoute then etat.son.ecoute:Destroy() end
		if etat.son.dossierAudio then etat.son.dossierAudio:Destroy() end
	end
	if etat.dossier then etat.dossier:Destroy() end
	E = nil
end

function M.demarrer(lobby, outils)
	M.arreter()
	if typeof(lobby) ~= "Instance" then return end
	local C = type(outils) == "table" and outils.C or nil
	E = { lobby = lobby, connexions = {}, actif = false, leger = auDoigt(), noel = noelActif(C), groupes = {},
		lumieres = {}, emetteurs = {} }
	local monE = E
	E.dossier = Instance.new("Folder")
	E.dossier.Name = NOM_DOSSIER
	local function essayer()
		if E ~= monE or monE.construit then return true end
		if not lobby:FindFirstChild("Marqueur_Noel_Sapin", true) and not lobby:FindFirstChild("Anim_Noel_Lumieres_1", true) then
			return false
		end
		monE.construit = true
		if not monE.noel then
			cacherNoel()
			return true
		end
		local ok, err = pcall(construire)
		if not ok then
			warn("[LOBBY] noel (construction) : " .. tostring(err))
			return true
		end
		activer(enLobby())
		return true
	end
	-- les pièces peuvent arriver après (streaming) : on réessaie quand une pièce du Noël arrive
	task.defer(function()
		if essayer() then return end
		local prevu = false
		connecter(lobby.DescendantAdded, function(d)
			if prevu or E ~= monE or monE.construit then return end
			local n = d.Name
			if string.sub(n, 1, 14) ~= "Marqueur_Noel_" and string.sub(n, 1, 10) ~= "Anim_Noel_" then return end
			prevu = true
			task.delay(0.5, function()
				prevu = false
				essayer()
			end)
		end)
	end)
	connecter(joueur:GetAttributeChangedSignal("EnArene"), function()
		if E == monE and monE.construit and monE.noel then activer(enLobby()) end
	end)
	-- fin de Noël pendant la session : revérifiée toutes les minutes
	task.spawn(function()
		while E == monE do
			task.wait(VERIF_FIN)
			if E ~= monE then break end
			if monE.noel and not noelActif(C) and monE.construit then
				cacherNoel()
				break
			end
		end
	end)
end

return M
