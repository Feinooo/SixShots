--[[
	SIX SHOTS — LOBBY : LUMIÈRE (ModuleScript, enfant de ClientLobby) — 2026-12-12 (LOBBY v3, agent MONDE)
	Contrat : docs/lobby_v3/CONTRAT_MONDE_V3.md §6. Notes : docs/lobby_v3/monde/COMPTE_RENDU.md.
	v4 2026-12-12 nuit (agent MONDE, docs/lobby_v4/CONTRAT_MONDE_V4.md §3) : le rayon de soleil respire très
	doucement ; au retour d'un match, les lampes du toit se rallument l'une après l'autre (« bon retour »).
	(La lampe de la chambre du portail PLAY, Lumiere_Portail_Jouer, est posée par Zones : elle suit l'état du portail.)

	Au lobby (chez ce joueur seulement) :
	  - une lumière plus claire et plus joyeuse, soleil haut pour qu'il passe par l'ouverture du toit (Lighting,
	    Atmosphere et les effets ArenaCouleurs / ArenaBloom / ArenaRayons posés par le serveur) ;
	  - sous Puits_Lumiere : un rayon de soleil discret (3 rubans très transparents, dans l'axe du soleil) + de la
	    poussière qui brille doucement dedans ;
	  - à chaque Lumiere_Toit_N : une lampe douce (PointLight sans ombre ; attributs facultatifs du marqueur :
	    « Portee » (studs) et « Eclat »).
	En match (EnArene = true) : la lumière de la MAP revient EXACTEMENT. Chaque valeur touchée est gardée ; si le
	serveur la change pendant qu'on est au lobby (début de match, admin), c'est SA nouvelle valeur qui est remise.
	LUMIERE_LOBBY = false : Lighting n'est jamais touché (le rayon et les lampes restent, PUITS / LAMPES_TOIT à part).
]]

local Players = game:GetService("Players")
local Lighting = game:GetService("Lighting")
local TweenService = game:GetService("TweenService")

local joueur = Players.LocalPlayer

local M = {}

---------------------------------------------------------------------------
-- RÉGLAGES
---------------------------------------------------------------------------
local LUMIERE_LOBBY = true       -- la lumière à part du lobby (false = celle du serveur partout)
local PUITS = true               -- le rayon de soleil sous l'ouverture du toit (Puits_Lumiere)
local LAMPES_TOIT = true         -- les lampes douces sous le toit (Lumiere_Toit_N)
local PORTEE_LAMPE, ECLAT_LAMPE = 22, 0.8
local RALLUMAGE = true           -- (v4) au retour d'un match, les lampes du toit se rallument en cascade
local RESPIRATION = true         -- (v4) le rayon de soleil respire (très doucement, 5 s)
local COULEUR_SOLEIL = Color3.fromRGB(255, 241, 206)
local TEXTURE_ETINCELLE = "rbxasset://textures/particles/sparkles_main.dds" -- texture du moteur Roblox

local c3 = Color3.fromRGB
-- Valeurs du lobby (à régler à l'œil en Play). Les décimales « bizarres » sont voulues : une valeur du lobby ne doit
-- jamais tomber pile sur une valeur d'une map (sinon un changement du serveur vers cette valeur passerait inaperçu).
local VALEURS = {
	Lighting = {
		ClockTime = 12.85, GeographicLatitude = 21.7, Brightness = 2.37,
		Ambient = c3(157, 159, 181), OutdoorAmbient = c3(151, 153, 173), ColorShift_Top = c3(255, 243, 227),
		EnvironmentDiffuseScale = 0.13, EnvironmentSpecularScale = 0.07, ExposureCompensation = 0.07, ShadowSoftness = 0.43,
	},
	Atmosphere = { Density = 0.137, Offset = 0.233, Haze = 0.113, Glare = 0.031 },
	ArenaCouleurs = { Saturation = 0.29, Contrast = 0.097, Brightness = 0.017 },
	ArenaBloom = { Intensity = 0.113, Size = 18.3, Threshold = 1.87 },
	ArenaRayons = { Intensity = 0.043, Spread = 0.47 },
}

local suivis = {}      -- [objet] = { [propriété] = s }
local liste = {}       -- tous les s = { obj, prop, lobby, serveur, moi }
local actif = false    -- la lumière du lobby est-elle posée ?
local dossier = nil    -- workspace.LobbyLumiereClient (rayon, poussière, lampes)
local puits = nil
local lampes = {}      -- (v4) { lumiere, eclat, angle } des lampes du toit
local souffles = {}    -- (v4) les tweens de respiration du rayon (en pause hors du lobby)
local etaitLobby = nil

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
-- LA LUMIÈRE DU LOBBY (et le retour exact de celle de la map)
---------------------------------------------------------------------------
-- pose la valeur du lobby ; « moi » = la valeur relue (arrondie par le moteur) pour reconnaître notre propre écriture
-- (2026-12-12, pilote) une valeur que nous n'avons pas posée et pas encore vue passer (les signaux sont différés :
-- le serveur peut changer la lumière de la map dans le même paquet que EnArene) = celle du serveur
local function noterServeur(s)
	local cur = s.obj[s.prop]
	if s.moi == nil or cur ~= s.moi then s.serveur = cur end
	return cur
end

local function appliquerUn(s)
	pcall(function()
		if noterServeur(s) ~= s.lobby then s.obj[s.prop] = s.lobby end
		s.moi = s.obj[s.prop]
	end)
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

-- la propriété a changé : si ce n'est pas nous, c'est le serveur -> on garde SA valeur (et on reste au lobby)
local function surChangement(s)
	local ok, cur = pcall(function() return s.obj[s.prop] end)
	if not ok then return end
	if s.moi ~= nil and cur == s.moi then return end
	s.serveur = cur
	-- (pilote) l'état peut changer avant que ce defer ne tourne : on revérifie (sinon la lumière du lobby restait en match)
	if actif then task.defer(function() if actif then appliquerUn(s) end end) end
end

local function suivre(obj, prop, valeur)
	suivis[obj] = suivis[obj] or {}
	if suivis[obj][prop] then return end
	local ok, actuel = pcall(function() return obj[prop] end)
	if not ok then return end -- propriété inconnue : on n'y touche pas
	local s = { obj = obj, prop = prop, lobby = valeur, serveur = actuel, moi = nil }
	local okC = pcall(function()
		obj:GetPropertyChangedSignal(prop):Connect(function() surChangement(s) end)
	end)
	if not okC then return end
	suivis[obj][prop] = s
	table.insert(liste, s)
	if actif then appliquerUn(s) end
end

-- un enfant de Lighting que le serveur règle (il peut arriver après nous)
local function brancherEnfant(o)
	if o:IsA("Atmosphere") then
		for prop, v in pairs(VALEURS.Atmosphere) do suivre(o, prop, v) end
	elseif o.Name ~= "Lighting" and o.Name ~= "Atmosphere" and VALEURS[o.Name] then
		for prop, v in pairs(VALEURS[o.Name]) do suivre(o, prop, v) end
	end
end

local function dansLobby()
	return not joueur:GetAttribute("EnArene")
end

-- lobby -> lumière du lobby ; match -> lumière du serveur (de la map), tout de suite
local function majEtat()
	local enLobby = dansLobby()
	local veut = LUMIERE_LOBBY and enLobby and workspace:FindFirstChild("Lobby") ~= nil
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

---------------------------------------------------------------------------
-- LE RAYON DE SOLEIL (Puits_Lumiere) ET LES LAMPES DU TOIT (Lumiere_Toit_N)
---------------------------------------------------------------------------
local function construirePuits(mk, sol)
	local w = math.max(2, math.min(mk.Size.X, mk.Size.Z))
	local ancre = plaque("Puits", CFrame.new(mk.Position), nil, dossier)
	local a0 = nouveau("Attachment", { Name = "Haut" }, ancre)
	local a1 = nouveau("Attachment", { Name = "Bas" }, ancre)
	-- 3 rubans (toujours face à la caméra) : très transparents, plus forts au centre, effacés aux deux bouts
	for i, r in ipairs({ { 1, 0.955 }, { 0.7, 0.94 }, { 0.42, 0.925 } }) do
		local ruban = nouveau("Beam", { Attachment0 = a0, Attachment1 = a1, FaceCamera = true, Width0 = w * r[1], Width1 = w * r[1] * 1.08, Segments = 1,
			LightEmission = 1, LightInfluence = 0, Brightness = 1.4, Color = ColorSequence.new(COULEUR_SOLEIL),
			Transparency = NumberSequence.new({ NSK(0, 1), NSK(0.12, r[2]), NSK(0.8, math.min(1, r[2] + 0.015)), NSK(1, 1) }) }, ancre)
		-- (v4) il respire : chaque ruban à son rythme (5 à 6 s), de 1,4 à 1,9
		if RESPIRATION then
			local tw = TweenService:Create(ruban, TweenInfo.new(5 + i * 0.4, Enum.EasingStyle.Sine, Enum.EasingDirection.InOut, -1, true), { Brightness = 1.9 })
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

local function installer(lobby, marqueurs)
	if dossier then dossier:ClearAllChildren() end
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
				local lp = plaque(mk.Name, CFrame.new(mk.Position), nil, dossier)
				local eclat = tonumber(mk:GetAttribute("Eclat")) or ECLAT_LAMPE
				local l = nouveau("PointLight", { Range = tonumber(mk:GetAttribute("Portee")) or PORTEE_LAMPE, Brightness = eclat,
					Color = c3(255, 242, 226), Shadows = false }, lp)
				local d = mk.Position - lobby:GetPivot().Position
				table.insert(lampes, { lumiere = l, eclat = eclat, angle = math.atan2(d.X, d.Z) })
			end
		end
	end
end

function M.init(ctx)
	local _ = ctx
	-- la lumière : ce que le serveur règle (Lighting + Atmosphere + ArenaCouleurs / ArenaBloom / ArenaRayons)
	for prop, v in pairs(VALEURS.Lighting) do suivre(Lighting, prop, v) end
	for _, o in ipairs(Lighting:GetChildren()) do brancherEnfant(o) end
	Lighting.ChildAdded:Connect(brancherEnfant)
	-- match / lobby : tout de suite (avant même les autres modules)
	joueur:GetAttributeChangedSignal("EnArene"):Connect(majEtat)
	majEtat()
	task.spawn(function()
		local lobby = workspace:WaitForChild("Lobby", 60)
		if not lobby then return end
		local marqueurs = lobby:WaitForChild("Marqueurs", 20)
		if marqueurs then
			dossier = nouveau("Folder", { Name = "LobbyLumiereClient" }, dansLobby() and workspace or nil)
			installer(lobby, marqueurs)
			-- un marqueur du toit qui arrive (ou part) plus tard : on repose tout, une fois
			local prevu = false
			local function prevoir(c)
				if prevu or not (c.Name == "Puits_Lumiere" or string.match(c.Name, "^Lumiere_Toit_")) then return end
				prevu = true
				task.delay(0.5, function()
					prevu = false
					pcall(installer, lobby, marqueurs)
				end)
			end
			marqueurs.ChildAdded:Connect(prevoir)
			marqueurs.ChildRemoved:Connect(prevoir)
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
