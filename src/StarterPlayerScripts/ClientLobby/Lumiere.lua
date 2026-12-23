--[[
	SIX SHOTS — LOBBY : LUMIÈRE ET CIEL (ModuleScript, enfant de ClientLobby) — 2026-12-12 (LOBBY v3, agent MONDE)
	Contrat : docs/lobby_v3/CONTRAT_MONDE_V3.md §6. Notes : docs/lobby_v3/monde/COMPTE_RENDU.md.
	v4 2026-12-12 nuit (agent MONDE, docs/lobby_v4/CONTRAT_MONDE_V4.md §3) : le rayon de soleil respire très
	doucement ; au retour d'un match, les lampes du toit se rallument l'une après l'autre (« bon retour »).
	v5 2026-12-13 (agent MONDE, docs/lobby_v5/CONTRAT_MONDE.md §3 ; notes : docs/lobby_v5/monde/COMPTE_RENDU.md) :
	  - le lobby v5 (« salon d'hiver », docs/lobby_v5/DA.md) a SON ciel : la skybox d'hiver de l'agent DÔME
	    (blender/lobby/v5_dome/ciel/ : 6 images + ciel.json) et son ambiance (heure bleue dehors, chaud dedans, un peu
	    de bloom). Jusqu'ici on voyait au lobby le ciel de la dernière map ;
	  - en match, la lumière ET le ciel de la MAP reviennent EXACTEMENT (Lighting, Atmosphere, ArenaCouleurs,
	    ArenaBloom, ArenaRayons, Sky, Clouds : chaque valeur touchée est gardée ; si le serveur la change pendant
	    qu'on est au lobby, c'est SA nouvelle valeur qui est remise) ;
	  - deux jeux de valeurs : lobby v4 (comme avant : soleil haut dans l'ouverture du toit, ciel de la map) et lobby v5
	    (hiver). Le jeu suit la version du lobby installé (attribut « VersionLobby » de workspace.Lobby, posé par le
	    serveur ; sinon devinée) : le repli sur la v4 reste propre ;
	  - les lampes Lumiere_Toit_N (marqueurs de l'agent DÔME en v5) : si l'installeur a déjà mis une lumière dans le
	    marqueur, on l'utilise (pas de lampe en double) ; sinon une lampe douce comme avant ;
	  - la NEIGE qui tombe DEHORS (au-dessus et autour du dôme, vue à travers le verre) : boîtes d'émission décrites par
	    l'agent DÔME (NEIGE_V5 plus bas, ou marqueurs « Marqueur_Neige_* » / « Marqueur_Dome_Neige_* » avec attributs),
	    seulement pendant l'événement de Noël, jamais en match.
	(La lampe de la chambre du portail PLAY, Lumiere_Portail_Jouer, est posée par Zones : elle suit l'état du portail.)

	Au lobby (chez ce joueur seulement) : la lumière du lobby ; sous Puits_Lumiere un rayon discret + de la poussière ;
	à chaque Lumiere_Toit_N une lampe douce (attributs facultatifs du marqueur : « Portee » (studs) et « Eclat »).
	En match (EnArene = true) : tout ce que ce module a changé revient à la valeur du serveur, tout de suite.
	LUMIERE_LOBBY = false : Lighting / le ciel ne sont jamais touchés (rayon, lampes et neige restent).
	Le CIEL v5 : les 6 images envoyées par le pilote vont dans CIEL_V5 (plus bas), ou en attributs du modèle du lobby
	(SkyboxBk, SkyboxDn, SkyboxFt, SkyboxLf, SkyboxRt, SkyboxUp : mêmes noms que les propriétés de Sky). Tant qu'une
	des 6 manque, les faces du ciel ne sont pas touchées (la lumière d'hiver est quand même posée).
]]

local Players = game:GetService("Players")
local Lighting = game:GetService("Lighting")
local TweenService = game:GetService("TweenService")

local joueur = Players.LocalPlayer

local M = {}

---------------------------------------------------------------------------
-- RÉGLAGES
---------------------------------------------------------------------------
local LUMIERE_LOBBY = true       -- la lumière et le ciel à part du lobby (false = ceux du serveur partout)
local PUITS = true               -- le rayon de lumière sous l'oculus / l'ouverture du toit (Puits_Lumiere)
local LAMPES_TOIT = true         -- les lampes douces sous le toit (Lumiere_Toit_N)
local PORTEE_LAMPE, ECLAT_LAMPE = 22, 0.8
local PART_LAMPES = 0.7          -- (2026-12-23, demande du user : trop de lumière, mal aux yeux) part de l'éclat prévu des lampes du toit
local RALLUMAGE = true           -- (v4) au retour d'un match, les lampes du toit se rallument en cascade
local RESPIRATION = true         -- (v4) le rayon respire (très doucement, 5 s)
local NEIGE_DEHORS = true        -- (v5) la neige qui tombe dehors (pendant l'événement de Noël)
local COULEUR_SOLEIL = Color3.fromRGB(255, 241, 206)
local COULEUR_PUITS_V5 = Color3.fromRGB(255, 226, 190) -- (v5) lumière chaude sous l'oculus (pas de soleil de midi)
local TEXTURE_ETINCELLE = "rbxasset://textures/particles/sparkles_main.dds" -- textures du moteur Roblox
local TEXTURE_DOUCE = "rbxasset://textures/particles/smoke_main.dds"

-- (v5) les 6 faces de la skybox d'hiver de l'agent DÔME (blender/lobby/v5_dome/ciel/), à remplir par le pilote après
-- l'envoi ("rbxassetid://..."). Un attribut du même nom sur workspace.Lobby passe devant.
-- (INSTALLATION 2026-12-18) envoyés par Open Cloud ; l'installeur pose aussi les mêmes en attributs de MapLobby_v5
local CIEL_V5 = {
	SkyboxBk = "rbxassetid://89182986058722", SkyboxDn = "rbxassetid://117740612226937", SkyboxFt = "rbxassetid://115029159718882",
	SkyboxLf = "rbxassetid://77952189782978", SkyboxRt = "rbxassetid://78107389681345", SkyboxUp = "rbxassetid://96013800934661",
}
local FACES = { "SkyboxBk", "SkyboxDn", "SkyboxFt", "SkyboxLf", "SkyboxRt", "SkyboxUp" }

-- (v5) la neige dehors (repère du lobby, ROBLOX, relatif à son origine = centre du dessus du sol ; studs) : chaque
-- boîte émet vers le bas ; la durée de vie arrête les flocons AVANT le verre du dôme (ou au niveau du sol dehors).
-- Valeurs de départ (le dôme de l'agent DÔME : face extérieure ~ 24 à 46 ; à régler avec son dome_donnees.json).
local NEIGE_V5 = {
	-- au-dessus du sommet : les flocons s'arrêtent sur le verre (on les voit tomber vers soi en levant les yeux)
	{ centre = Vector3.new(0, 80, 0), taille = Vector3.new(60, 1, 60), vitesse = 4.2, vie = 7.0, taux = 16 },
	-- tout autour, au-delà des murs : ils tombent jusque vers le haut des murs (vus de biais à travers le verre)
	{ centre = Vector3.new(0, 70, -78), taille = Vector3.new(170, 1, 40), vitesse = 4.6, vie = 11, taux = 12 },
	{ centre = Vector3.new(0, 70, 78), taille = Vector3.new(170, 1, 40), vitesse = 4.6, vie = 11, taux = 12 },
	{ centre = Vector3.new(-78, 70, 0), taille = Vector3.new(40, 1, 116), vitesse = 4.6, vie = 11, taux = 10 },
	{ centre = Vector3.new(78, 70, 0), taille = Vector3.new(40, 1, 116), vitesse = 4.6, vie = 11, taux = 10 },
}
-- (v5) les réglages de l'agent DÔME pour SES marqueurs (dome.py / dome_donnees.json, « effets ») : la durée de vie
-- arrête les flocons au-dessus du verre (Haut : de 80 à ~52 ; couronne : de 52 à ~14, hors des murs). Un attribut du
-- marqueur (Taux, Vie, Vitesse, Flocon) passe devant.
local NEIGE_DOME = {
	Marqueur_Dome_Neige_Haut = { taux = 55, vieMin = 5.6, vie = 6.6, vitesse = 4.0, vitesseMax = 5.0, flocon = 0.5, ecart = 6 },
	Marqueur_Dome_Neige_Nord = { taux = 26, vieMin = 8.0, vie = 9.5, vitesse = 4.0, vitesseMax = 5.0, flocon = 0.55, ecart = 8 },
	Marqueur_Dome_Neige_Sud = { taux = 26, vieMin = 8.0, vie = 9.5, vitesse = 4.0, vitesseMax = 5.0, flocon = 0.55, ecart = 8 },
	Marqueur_Dome_Neige_Est = { taux = 18, vieMin = 8.0, vie = 9.5, vitesse = 4.0, vitesseMax = 5.0, flocon = 0.55, ecart = 8 },
	Marqueur_Dome_Neige_Ouest = { taux = 18, vieMin = 8.0, vie = 9.5, vitesse = 4.0, vitesseMax = 5.0, flocon = 0.55, ecart = 8 },
}
-- budget (perfs) : débit x 0,8 sur ordinateur (~900 flocons à la fois avec les marqueurs du DÔME), x 0,4 sur
-- téléphone / tablette (PreferredInput = Touch)
local NEIGE_DEBIT = 0.8
local NEIGE_TACTILE = 0.5
-- la texture du flocon de l'agent DÔME (blender/lobby/v5_dome/textures/flocon.png) une fois envoyée par le pilote
-- (« rbxassetid://... ») ; vide = texture douce du moteur. Un attribut « TextureNeige » de workspace.Lobby passe devant.
local NEIGE_TEXTURE = "rbxassetid://106226094323017" -- flocon.png (INSTALLATION 2026-12-18)
local NEIGE_TAILLE = 0.34        -- taille d'un flocon (studs)
local NEIGE_COULEUR = Color3.fromRGB(236, 243, 255)

local c3 = Color3.fromRGB
-- Les deux jeux de valeurs. Les décimales « bizarres » sont voulues : une valeur du lobby ne doit jamais tomber pile
-- sur une valeur qu'une map peut écrire (sinon un changement du serveur VERS cette valeur passerait inaperçu, et la
-- mauvaise valeur reviendrait en match). Pas de 0 pile (les maps écrivent souvent 0), pas de booléen que le serveur
-- peut écrire (les nuages : Cover presque nul au lieu de Enabled = false).
local JEUX = {
	-- lobby v4 (Arène cartoon) : comme avant, ciel de la map
	[4] = {
		Lighting = {
			ClockTime = 12.85, GeographicLatitude = 21.7, Brightness = 2.37,
			Ambient = c3(157, 159, 181), OutdoorAmbient = c3(151, 153, 173), ColorShift_Top = c3(255, 243, 227),
			EnvironmentDiffuseScale = 0.13, EnvironmentSpecularScale = 0.07, ExposureCompensation = 0.07, ShadowSoftness = 0.43,
		},
		Atmosphere = { Density = 0.137, Offset = 0.233, Haze = 0.113, Glare = 0.031 },
		ArenaCouleurs = { Saturation = 0.29, Contrast = 0.097, Brightness = 0.017 },
		ArenaBloom = { Intensity = 0.113, Size = 18.3, Threshold = 1.87 },
		ArenaRayons = { Intensity = 0.043, Spread = 0.47 },
	},
	-- lobby v5 « salon d'hiver » : soleil bas et doré (il entre par le verre du dôme : dedans chaud et clair), ciel
	-- d'hiver à l'heure bleue (skybox), pas de disque de soleil ni d'étoiles du moteur (la skybox a les siennes),
	-- pas de nuages du moteur, un peu de bloom sur les LED. Valeurs de départ, à recaler sur
	-- blender/lobby/v5_dome/ciel/ciel.json et à l'œil en Play.
	[5] = {
		Lighting = {
			-- (2026-12-23, demande du user : « mal aux yeux ») moins d'exposition, de reflets et de halo ; les couleurs restent. Avant :
			-- Brightness 1.83, Ambient 152 146 143, spéculaire 0.43, exposition 0.17 ; bloom 0.47 / 23.7 / seuil 1.27.
			-- Les néons et les lampes du modèle MapLobby_v5 ont été baissés dans la place (attributs CouleurAvant / EclatAvant).
			ClockTime = 16.47, GeographicLatitude = 23.3, Brightness = 1.47,
			Ambient = c3(139, 133, 131), OutdoorAmbient = c3(121, 131, 157), ColorShift_Top = c3(255, 222, 183),
			ColorShift_Bottom = c3(23, 31, 47),
			EnvironmentDiffuseScale = 0.33, EnvironmentSpecularScale = 0.21, ExposureCompensation = -0.03, ShadowSoftness = 0.37,
		},
		Atmosphere = { Density = 0.213, Offset = 0.037, Haze = 0.29, Glare = 0.021, Color = c3(187, 205, 232), Decay = c3(101, 122, 171) },
		ArenaCouleurs = { Saturation = 0.073, Contrast = 0.053, Brightness = 0.013, TintColor = c3(255, 250, 243) },
		ArenaBloom = { Intensity = 0.19, Size = 17.3, Threshold = 1.83 },
		Bloom = { Intensity = 0.13, Size = 15.7, Threshold = 2.17 }, -- (celui de la place : 1 / 24 / 2, il s'ajoutait au nôtre)
		ArenaRayons = { Intensity = 0.003, Spread = 0.31 },
		Sky = { CelestialBodiesShown = false, StarCount = 0, SunAngularSize = 7.3, MoonAngularSize = 6.7 },
		Clouds = { Cover = 0.0003 },
	},
}
-- propriétés suivies par catégorie (toutes celles des deux jeux + les 6 faces du ciel)
local PROPS = {
	Lighting = {}, Atmosphere = {}, ArenaCouleurs = {}, ArenaBloom = {}, ArenaRayons = {}, Sky = {}, Clouds = {}, Bloom = {},
}

local suivis = {}      -- [objet] = { [propriété] = s }
local liste = {}       -- tous les s = { obj, cat, prop, serveur, moi }
local jeu = nil        -- le jeu de valeurs en cours (JEUX[4] ou JEUX[5], + les faces du ciel) ; nil = lobby pas encore là
local actif = false    -- la lumière du lobby est-elle posée ?
local dossier = nil    -- workspace.LobbyLumiereClient (rayon, poussière, lampes, neige)
local puits = nil
local lampes = {}      -- { lumiere, eclat, angle, creee } des lampes du toit
local souffles = {}    -- les tweens de respiration du rayon (en pause hors du lobby)
local neiges = {}      -- (v5) les émetteurs de neige
local etaitLobby = nil
local versionLobby = 4

local function nouveau(classe, props, parent)
	local o = Instance.new(classe)
	for k, v in pairs(props or {}) do o[k] = v end
	if parent then o.Parent = parent end
	return o
end

local function NSK(t, v) return NumberSequenceKeypoint.new(t, v) end

local function plaque(nom, cf, taille, parent)
	return nouveau("Part", { Name = nom, Anchored = true, CanCollide = false, CanQuery = false, CanTouch = false, CastShadow = false,
		Transparency = 1, Size = taille or Vector3.new(0.2, 0.2, 0.2), CFrame = cf }, parent)
end

---------------------------------------------------------------------------
-- LA LUMIÈRE ET LE CIEL DU LOBBY (et le retour exact de ceux de la map)
---------------------------------------------------------------------------
-- la valeur voulue au lobby pour ce suivi (nil = le jeu en cours n'y touche pas)
local function voulu(s)
	local t = jeu and jeu[s.cat]
	if t == nil then return nil end
	return t[s.prop]
end

-- « moi » = la valeur relue (arrondie par le moteur) pour reconnaître notre propre écriture.
-- (2026-12-12, pilote) une valeur que nous n'avons pas posée et pas encore vue passer (les signaux sont différés :
-- le serveur peut changer la lumière de la map dans le même paquet que EnArene) = celle du serveur
local function noterServeur(s)
	local cur = s.obj[s.prop]
	if s.moi == nil or cur ~= s.moi then s.serveur = cur end
	return cur
end

-- remet la valeur du serveur
local function retablirUn(s)
	pcall(function()
		noterServeur(s)
		s.moi = s.serveur
		if s.obj[s.prop] ~= s.serveur then s.obj[s.prop] = s.serveur end
		s.moi = s.obj[s.prop]
	end)
end

-- pose la valeur du lobby (ou celle du serveur si le jeu en cours n'y touche pas)
local function appliquerUn(s)
	local v = voulu(s)
	if v == nil then
		retablirUn(s)
		return
	end
	pcall(function()
		if noterServeur(s) ~= v then s.obj[s.prop] = v end
		s.moi = s.obj[s.prop]
	end)
end

-- la propriété a changé : si ce n'est pas nous, c'est le serveur -> on garde SA valeur (et on reste au lobby)
local function surChangement(s)
	local ok, cur = pcall(function() return s.obj[s.prop] end)
	if not ok then return end
	if s.moi ~= nil and cur == s.moi then return end
	s.serveur = cur
	-- (pilote) l'état peut changer avant que ce defer ne tourne : on revérifie (sinon la lumière du lobby restait en match)
	if actif then task.defer(function() if actif then appliquerUn(s) end end) end
end

local function suivre(obj, cat, prop)
	suivis[obj] = suivis[obj] or {}
	if suivis[obj][prop] then return end
	local ok, actuel = pcall(function() return obj[prop] end)
	if not ok then return end -- propriété inconnue : on n'y touche pas
	local s = { obj = obj, cat = cat, prop = prop, serveur = actuel, moi = nil }
	local okC = pcall(function()
		obj:GetPropertyChangedSignal(prop):Connect(function() surChangement(s) end)
	end)
	if not okC then return end
	suivis[obj][prop] = s
	table.insert(liste, s)
	if actif then appliquerUn(s) end
end

local function suivreTout(obj, cat)
	for prop in pairs(PROPS[cat]) do suivre(obj, cat, prop) end
end

-- un enfant de Lighting que le serveur règle (il peut arriver après nous)
local function brancherEnfant(o)
	if o:IsA("Atmosphere") then
		suivreTout(o, "Atmosphere")
	elseif o:IsA("Sky") then
		suivreTout(o, "Sky")
	elseif o.Name == "ArenaCouleurs" or o.Name == "ArenaBloom" or o.Name == "ArenaRayons" or (o.Name == "Bloom" and o:IsA("BloomEffect")) then
		suivreTout(o, o.Name)
	end
end

local function brancherTerrain(o)
	if o:IsA("Clouds") then suivreTout(o, "Clouds") end
end

local function dansLobby()
	return not joueur:GetAttribute("EnArene")
end

-- (v5) la version du lobby installé : attribut du serveur (LobbyMonde), sinon devinée (pièces « LV5_ » du lobby v5)
local function lireVersion(lobby)
	local v = tonumber(lobby:GetAttribute("VersionLobby"))
	if v then return v end
	local vis = lobby:FindFirstChild("Visuel")
	if vis then
		for _, d in ipairs(vis:GetChildren()) do
			if string.sub(d.Name, 1, 4) == "LV5_" or d.Name == "Dome" or d.Name == "Lobby" then return 5 end
		end
	end
	return 4
end

-- le jeu de valeurs de cette version (+ les 6 faces du ciel v5 si elles sont toutes connues)
local function construireJeu(version, lobby)
	local base = JEUX[version >= 5 and 5 or 4]
	local j = {}
	for cat, t in pairs(base) do j[cat] = table.clone(t) end
	if version >= 5 then
		local faces, n = {}, 0
		for _, f in ipairs(FACES) do
			local a = lobby and lobby:GetAttribute(f)
			local id = (type(a) == "string" and a ~= "") and a or CIEL_V5[f]
			if type(id) == "string" and id ~= "" then
				faces[f] = id
				n += 1
			end
		end
		if n == #FACES then
			j.Sky = j.Sky or {}
			for f, id in pairs(faces) do j.Sky[f] = id end
		elseif n > 0 then
			warn("[LOBBY] lumière : ciel v5 incomplet (" .. n .. " / 6 faces) : faces du ciel non touchées")
		end
	end
	return j
end

local majEtat -- (définie plus bas)

-- change de jeu de valeurs (la version du lobby est connue, ou a changé)
local function changerJeu(nouveauJeu)
	if actif then
		for _, s in ipairs(liste) do retablirUn(s) end
	end
	jeu = nouveauJeu
	if actif then
		for _, s in ipairs(liste) do appliquerUn(s) end
	end
end

---------------------------------------------------------------------------
-- LE RAYON (Puits_Lumiere), LES LAMPES DU TOIT (Lumiere_Toit_N), LA NEIGE (v5)
---------------------------------------------------------------------------
local function construirePuits(mk, sol)
	local w = math.max(2, math.min(mk.Size.X, mk.Size.Z))
	local coul = versionLobby >= 5 and COULEUR_PUITS_V5 or COULEUR_SOLEIL
	local ancre = plaque("Puits", CFrame.new(mk.Position), nil, dossier)
	local a0 = nouveau("Attachment", { Name = "Haut" }, ancre)
	local a1 = nouveau("Attachment", { Name = "Bas" }, ancre)
	-- 3 rubans (toujours face à la caméra) : très transparents, plus forts au centre, effacés aux deux bouts
	for i, r in ipairs({ { 1, 0.955 }, { 0.7, 0.94 }, { 0.42, 0.925 } }) do
		local ruban = nouveau("Beam", { Attachment0 = a0, Attachment1 = a1, FaceCamera = true, Width0 = w * r[1], Width1 = w * r[1] * 1.08, Segments = 1,
			LightEmission = 1, LightInfluence = 0, Brightness = 1, Color = ColorSequence.new(coul),
			Transparency = NumberSequence.new({ NSK(0, 1), NSK(0.12, r[2]), NSK(0.8, math.min(1, r[2] + 0.015)), NSK(1, 1) }) }, ancre)
		-- (v4) il respire : chaque ruban à son rythme (5 à 6 s), de 1 à 1,35
		if RESPIRATION then
			local tw = TweenService:Create(ruban, TweenInfo.new(5 + i * 0.4, Enum.EasingStyle.Sine, Enum.EasingDirection.InOut, -1, true), { Brightness = 1.35 })
			table.insert(souffles, tw)
			if dansLobby() then tw:Play() end
		end
	end
	-- poussière qui brille dans le rayon
	local boite = plaque("Poussiere", CFrame.new(mk.Position), Vector3.new(1, 1, 1), dossier)
	nouveau("ParticleEmitter", { Texture = TEXTURE_ETINCELLE, Rate = 6, Lifetime = NumberRange.new(7, 11), Speed = NumberRange.new(0.15, 0.45),
		SpreadAngle = Vector2.new(180, 180), Shape = Enum.ParticleEmitterShape.Box, ShapeStyle = Enum.ParticleEmitterShapeStyle.Volume,
		Acceleration = Vector3.new(0, -0.03, 0), Size = NumberSequence.new({ NSK(0, 0), NSK(0.2, 0.13), NSK(0.8, 0.1), NSK(1, 0) }),
		Transparency = NumberSequence.new({ NSK(0, 1), NSK(0.2, 0.25), NSK(0.8, 0.35), NSK(1, 1) }), Color = ColorSequence.new(c3(255, 244, 214)),
		LightEmission = 1, LightInfluence = 0, Rotation = NumberRange.new(0, 360), RotSpeed = NumberRange.new(-30, 30) }, boite)
	return { haut = mk.Position, sol = sol, w = w, a1 = a1, boite = boite }
end

-- le rayon suit le soleil (vertical si le soleil est trop bas), sans trop pencher
local function orienterPuits(p)
	local h = math.max(2, p.haut.Y - p.sol)
	local dir = Lighting:GetSunDirection() -- vers le soleil
	local horiz = Vector3.zero
	if dir.Y > 0.35 then
		local d = -dir / dir.Y * h
		horiz = Vector3.new(d.X, 0, d.Z)
		if horiz.Magnitude > h * 0.7 then horiz = horiz.Unit * h * 0.7 end
	end
	local bas = p.haut + Vector3.new(horiz.X, -h, horiz.Z)
	p.a1.WorldPosition = bas
	local milieu = (p.haut + bas) / 2
	p.boite.CFrame = CFrame.lookAt(milieu, bas)
	p.boite.Size = Vector3.new(p.w * 0.55, p.w * 0.55, (bas - p.haut).Magnitude * 0.85)
end

-- (v5) une boîte de neige : { centre, taille, vitesse, vie, taux } en repère du lobby
local function poserNeige(origine, def)
	local taille = def.taille or Vector3.new(40, 1, 40)
	local boite = plaque("Neige", CFrame.new(origine + (def.centre or Vector3.zero)), Vector3.new(taille.X, math.max(0.2, taille.Y), taille.Z), dossier)
	local vie = math.clamp(tonumber(def.vie) or 10, 1, 30)
	local vieMin = math.clamp(tonumber(def.vieMin) or vie * 0.92, 0.5, vie)
	local v = tonumber(def.vitesse) or 4.5
	local vMax = tonumber(def.vitesseMax)
	local k = NEIGE_DEBIT
	pcall(function()
		if game:GetService("UserInputService").PreferredInput == Enum.PreferredInput.Touch then k *= NEIGE_TACTILE end
	end)
	local tex = NEIGE_TEXTURE
	local lobby = workspace:FindFirstChild("Lobby")
	local ta = lobby and lobby:GetAttribute("TextureNeige")
	if type(ta) == "string" and ta ~= "" then tex = ta end
	local fl = tonumber(def.flocon) or NEIGE_TAILLE
	local ecart = tonumber(def.ecart) or 12
	local em = nouveau("ParticleEmitter", { Name = "Flocons", Texture = (tex ~= "" and tex) or TEXTURE_DOUCE, EmissionDirection = Enum.NormalId.Bottom,
		Shape = Enum.ParticleEmitterShape.Box, ShapeStyle = Enum.ParticleEmitterShapeStyle.Volume,
		Rate = math.clamp(tonumber(def.taux) or 20, 0, 80) * k, Lifetime = NumberRange.new(vieMin, vie),
		Speed = NumberRange.new(vMax and v or v * 0.85, vMax or v * 1.1),
		SpreadAngle = Vector2.new(ecart, ecart), Acceleration = Vector3.new(0.6, 0, 0.3), Drag = 0,
		Size = NumberSequence.new(fl, fl * 0.82), Color = ColorSequence.new(NEIGE_COULEUR),
		Transparency = NumberSequence.new({ NSK(0, 1), NSK(0.07, 0.1), NSK(0.85, 0.2), NSK(1, 1) }),
		LightEmission = 0.2, LightInfluence = 0.65, Rotation = NumberRange.new(0, 360), RotSpeed = NumberRange.new(-40, 40) }, boite)
	table.insert(neiges, em)
end

-- (v5) la neige : marqueurs « Marqueur_Neige_* » / « Marqueur_Dome_Neige_* » (la boîte = la Part ; attributs facultatifs
-- Vitesse, Vie, Taux, Flocon) s'il y en a, sinon NEIGE_V5 ; seulement pendant l'événement de Noël
local function installerNeige(lobby, marqueurs, noelActif)
	neiges = {}
	if not (NEIGE_DEHORS and versionLobby >= 5 and noelActif) then return end
	local origine = lobby:GetPivot().Position
	local vus = 0
	for _, mk in ipairs(marqueurs:GetChildren()) do
		if mk:IsA("BasePart") and (string.match(mk.Name, "^Marqueur_Neige") or string.match(mk.Name, "^Marqueur_Dome_Neige")) then
			vus += 1
			local d = NEIGE_DOME[mk.Name] or {}
			local vieA = mk:GetAttribute("Vie")
			poserNeige(origine, { centre = mk.Position - origine, taille = mk.Size, vitesse = mk:GetAttribute("Vitesse") or d.vitesse,
				vitesseMax = (mk:GetAttribute("Vitesse") == nil) and d.vitesseMax or nil, vie = vieA or d.vie,
				vieMin = (vieA == nil) and d.vieMin or nil, taux = mk:GetAttribute("Taux") or d.taux,
				flocon = mk:GetAttribute("Flocon") or d.flocon, ecart = d.ecart })
		end
	end
	if vus == 0 then
		for _, def in ipairs(NEIGE_V5) do poserNeige(origine, def) end
	end
end

local function installer(lobby, marqueurs)
	if dossier then dossier:ClearAllChildren() end
	-- les lampes que l'installeur avait posées dans les marqueurs reprennent leur éclat
	for _, l in ipairs(lampes) do
		if not l.creee and l.lumiere.Parent then l.lumiere.Brightness = l.eclat end
	end
	puits = nil
	for _, tw in ipairs(souffles) do tw:Cancel() end
	souffles, lampes = {}, {}
	local sol = lobby:GetPivot().Position.Y -- repère du lobby : le dessus du sol de la place
	if PUITS then
		local mk = marqueurs:FindFirstChild("Puits_Lumiere")
		if mk and mk:IsA("BasePart") then
			local ok, p = pcall(construirePuits, mk, sol)
			if ok then
				puits = p
				pcall(orienterPuits, p)
			else
				warn("[LOBBY] lumière (puits) : " .. tostring(p))
			end
		end
	end
	if LAMPES_TOIT then
		for _, mk in ipairs(marqueurs:GetChildren()) do
			if mk:IsA("BasePart") and string.match(mk.Name, "^Lumiere_Toit_") then
				local d = mk.Position - lobby:GetPivot().Position
				-- (v5) une lumière déjà posée dans le marqueur par l'installeur (format INTERFACES §5) : on s'en sert
				local deja = mk:FindFirstChildWhichIsA("Light")
				if deja then
					table.insert(lampes, { lumiere = deja, eclat = deja.Brightness, angle = math.atan2(d.X, d.Z), creee = false })
				else
					local lp = plaque(mk.Name, CFrame.new(mk.Position), nil, dossier)
					local eclat = (tonumber(mk:GetAttribute("Eclat")) or ECLAT_LAMPE) * PART_LAMPES
					local l = nouveau("PointLight", { Range = tonumber(mk:GetAttribute("Portee")) or PORTEE_LAMPE, Brightness = eclat,
						Color = c3(255, 242, 226), Shadows = false }, lp)
					table.insert(lampes, { lumiere = l, eclat = eclat, angle = math.atan2(d.X, d.Z), creee = true })
				end
			end
		end
	end
	local ok, err = pcall(installerNeige, lobby, marqueurs, M.noelActif())
	if not ok then warn("[LOBBY] lumière (neige) : " .. tostring(err)) end
end

---------------------------------------------------------------------------
-- LOBBY / MATCH
---------------------------------------------------------------------------
-- lobby -> lumière et ciel du lobby ; match -> lumière et ciel du serveur (de la map), tout de suite
majEtat = function()
	local enLobby = dansLobby()
	local veut = LUMIERE_LOBBY and enLobby and jeu ~= nil and workspace:FindFirstChild("Lobby") ~= nil
	if veut ~= actif then
		actif = veut
		for _, s in ipairs(liste) do
			if actif then appliquerUn(s) else retablirUn(s) end
		end
	end
	if dossier then
		local parent = enLobby and workspace or nil
		if dossier.Parent ~= parent then dossier.Parent = parent end
	end
	if enLobby ~= etaitLobby then
		local retour = etaitLobby == false and enLobby
		etaitLobby = enLobby
		for _, tw in ipairs(souffles) do
			if enLobby then tw:Play() else tw:Pause() end
		end
		-- les lampes de l'installeur (dans les marqueurs, pas dans notre dossier) s'éteignent aussi en match
		for _, l in ipairs(lampes) do
			if not l.creee and l.lumiere.Parent then l.lumiere.Enabled = enLobby end
		end
		-- (v4) de retour d'un match : les lampes du toit se rallument l'une après l'autre, en faisant le tour
		if retour and RALLUMAGE and #lampes > 0 then
			table.sort(lampes, function(a, b) return a.angle < b.angle end)
			for i, l in ipairs(lampes) do
				l.lumiere.Brightness = 0
				task.delay(0.25 + (i - 1) * 0.07, function()
					if l.lumiere.Parent then
						TweenService:Create(l.lumiere, TweenInfo.new(0.4, Enum.EasingStyle.Quad, Enum.EasingDirection.Out), { Brightness = l.eclat }):Play()
					end
				end)
			end
		end
	end
end

-- l'événement de Noël est-il en cours ? (état commun du lobby, sinon le catalogue)
local ctxModule = nil
function M.noelActif()
	local Et = ctxModule and ctxModule.Et
	if Et and type(Et.global) == "table" and type(Et.global.noel) == "table" then return Et.noelActif() end
	local C = ctxModule and ctxModule.C
	if C and type(C.noelActif) == "function" then
		local ok, r = pcall(C.noelActif)
		return ok and r == true
	end
	return true
end

function M.init(ctx)
	ctxModule = ctx
	-- les propriétés suivies : toutes celles des deux jeux + les 6 faces du ciel
	for _, j in pairs(JEUX) do
		for cat, t in pairs(j) do
			for prop in pairs(t) do PROPS[cat][prop] = true end
		end
	end
	for _, f in ipairs(FACES) do PROPS.Sky[f] = true end
	-- ce que le serveur règle : Lighting + Atmosphere + ArenaCouleurs / ArenaBloom / ArenaRayons + Sky + Clouds
	suivreTout(Lighting, "Lighting")
	for _, o in ipairs(Lighting:GetChildren()) do brancherEnfant(o) end
	Lighting.ChildAdded:Connect(brancherEnfant)
	local terrain = workspace:FindFirstChildOfClass("Terrain")
	if terrain then
		for _, o in ipairs(terrain:GetChildren()) do brancherTerrain(o) end
		terrain.ChildAdded:Connect(brancherTerrain)
	end
	-- match / lobby : tout de suite (avant même les autres modules)
	joueur:GetAttributeChangedSignal("EnArene"):Connect(majEtat)
	majEtat()
	task.spawn(function()
		local lobby = workspace:WaitForChild("Lobby", 60)
		if not lobby then return end
		versionLobby = lireVersion(lobby)
		changerJeu(construireJeu(versionLobby, lobby))
		majEtat()
		-- le pilote peut remplir les faces du ciel en attributs du lobby (Studio, en Play) : prises tout de suite
		lobby.AttributeChanged:Connect(function(nom)
			if nom == "VersionLobby" or table.find(FACES, nom) then
				versionLobby = lireVersion(lobby)
				changerJeu(construireJeu(versionLobby, lobby))
			end
		end)
		local marqueurs = lobby:WaitForChild("Marqueurs", 20)
		if marqueurs then
			dossier = nouveau("Folder", { Name = "LobbyLumiereClient" }, dansLobby() and workspace or nil)
			installer(lobby, marqueurs)
			-- un marqueur du toit / de la neige qui arrive (ou part) plus tard : on repose tout, une fois
			local prevu = false
			local function prevoir(c)
				local n = c.Name
				if prevu or not (n == "Puits_Lumiere" or string.match(n, "^Lumiere_Toit_") or string.match(n, "^Marqueur_Neige")
					or string.match(n, "^Marqueur_Dome_Neige")) then return end
				prevu = true
				task.delay(0.5, function()
					prevu = false
					pcall(installer, lobby, marqueurs)
				end)
			end
			marqueurs.ChildAdded:Connect(prevoir)
			marqueurs.ChildRemoved:Connect(prevoir)
			-- la fin de l'événement de Noël arrive pendant la session : la neige s'arrête
			if ctx and ctx.Et and type(ctx.Et.surChange) == "function" then
				local noelVu = M.noelActif()
				ctx.Et.surChange(function()
					local n = M.noelActif()
					if n ~= noelVu then
						noelVu = n
						pcall(installer, lobby, marqueurs)
					end
				end)
			end
		end
		-- filet de sécurité (1 s) : l'état lobby / match, et le rayon qui suit le soleil (toutes les 2 s)
		local n = 0
		while true do
			task.wait(1)
			n += 1
			majEtat()
			if puits and n % 2 == 0 and dansLobby() then pcall(orienterPuits, puits) end
		end
	end)
end

return M
