--[[
	SIX SHOTS — LOBBY v5 : le PODIUM, côté SERVEUR (ModuleScript « LobbyPodiumServeur » dans ServerScriptService)
	2026-12-13, agent PODIUM (docs/lobby_v5/CONTRAT_PODIUM.md ; notes docs/lobby_v5/podium/).

	Ce que montre le podium du lobby (le client : StarterPlayerScripts/ClientLobby/LobbyPodium.lua) :
	  1. les 3 meilleurs du DERNIER MATCH joué sur ce serveur (ceux qui ont fait au moins 1 kill), bots compris ;
	  2. tant qu'aucun match n'a été joué : le top 3 du classement KILLS (tous serveurs) ;
	  3. sinon (Studio, classements vides) : des statues et « PLAY A MATCH TO BE HERE ».
	Les avatars sont construits ICI, une fois par mise à jour (API *Async*, dans des pcall, 2 essais), nettoyés (aucun
	script, aucun outil, aucune collision) et rangés dans ReplicatedStorage.PodiumAvatars :
	  - « Place_1 » .. « Place_3 » (attributs Version, Rang) ; une place sans avatar (échec, joueur inconnu) = statue ;
	  - « Statue » : un avatar de base (HumanoidDescription par défaut) que le client dore / argente / bronze.
	Un bot = une copie de son modèle de départ (id.modeleBase : aucune arme, donc jamais de skin interdit).
	L'attribut ReplicatedStorage « Podium » (JSON) dit ce qu'il faut montrer :
	  { v = version, mode = "match" | "kills" | "vide", carte = "nom de la map" ou "",
	    places = { { r = rang, n = pseudo, k = kills, u = userId (0 = aucun), b = bot, a = avatar fourni } } }
	Le client attend que les modèles de la même Version soient arrivés (10 s au plus, sinon statues).

	Branché par 3 petits patchs d'ArenaServer (docs/lobby_v5/podium/patchs/ArenaServer.server.lua.json) :
	LOBBY.P = ce module (s'il existe), finirMatch -> M.finMatch(liste, scores, carte), la boucle des classements ->
	M.classement(cacheClassements). Sans ce module, rien ne change (LOBBY.P = {}).
]]

local Players = game:GetService("Players")
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local HttpService = game:GetService("HttpService")

local M = {}

local NB_PLACES = 3
local ATTRIBUT = "Podium"
local NOM_DOSSIER = "PodiumAvatars"
local ESSAIS = 2              -- essais par avatar (appel web)
local ATTENTE_MAX = 20        -- s : au-delà, on publie sans les avatars en retard (statues)
local CACHE_MAX = 12          -- avatars gardés (le même joueur deux fois de suite : pas de nouvel appel)
local CACHE_DUREE = 900       -- s

local version = 0
local mode = "vide"
local signatureKills = nil    -- le top 3 du classement déjà montré (on ne reconstruit pas pour rien)
local numero = 0              -- n° de la dernière mise à jour lancée (une plus récente annule les plus vieilles)
local cache = {}              -- [userId] = { modele = Model, t = os.clock() }
local statueEnCours = false

local function dossier()
	local d = ReplicatedStorage:FindFirstChild(NOM_DOSSIER)
	if not d then
		d = Instance.new("Folder")
		d.Name = NOM_DOSSIER
		d.Parent = ReplicatedStorage
	end
	return d
end

-- aucun script, aucun outil, aucune collision ; pas de nom ni de barre de vie au-dessus de la tête
local function nettoyer(m)
	for _, d in ipairs(m:GetDescendants()) do
		if d:IsA("LuaSourceContainer") or d:IsA("BackpackItem") or d:IsA("ForceField") or d:IsA("Sound")
			or d:IsA("LayerCollector") then
			d:Destroy()
		elseif d:IsA("BasePart") then
			d.Anchored = false
			d.CanCollide = false
			d.CanQuery = false
			d.CanTouch = false
			d.Massless = true
		end
	end
	local hum = m:FindFirstChildOfClass("Humanoid")
	if hum then
		hum.DisplayDistanceType = Enum.HumanoidDisplayDistanceType.None
		hum.HealthDisplayType = Enum.HumanoidHealthDisplayType.AlwaysOff
	end
	return m
end

local function depuisDescription(desc)
	local ok, m = pcall(function()
		return Players:CreateHumanoidModelFromDescriptionAsync(desc, Enum.HumanoidRigType.R15)
	end)
	if ok and typeof(m) == "Instance" and m:IsA("Model") then return nettoyer(m) end
	warn("[PODIUM] avatar impossible à construire : " .. tostring(m))
	return nil
end

-- l'apparence d'un joueur : celle qu'on voit en jeu s'il est encore là, sinon celle de son compte (web)
local function descriptionDe(userId)
	local j = Players:GetPlayerByUserId(userId)
	local hum = j and j.Character and j.Character:FindFirstChildOfClass("Humanoid")
	if hum then
		local ok, d = pcall(function() return hum:GetAppliedDescription() end)
		if ok and d then return d end
	end
	local ok, d = pcall(function() return Players:GetHumanoidDescriptionFromUserIdAsync(userId) end)
	if ok and d then return d end
	return nil
end

local function rangerCache(userId, m)
	if cache[userId] and cache[userId].modele then cache[userId].modele:Destroy() end
	cache[userId] = { modele = m:Clone(), t = os.clock() }
	local n, plusVieux = 0, nil
	for id, c in pairs(cache) do
		n += 1
		if not plusVieux or c.t < cache[plusVieux].t then plusVieux = id end
	end
	if n > CACHE_MAX and plusVieux then
		cache[plusVieux].modele:Destroy()
		cache[plusVieux] = nil
	end
end

local function avatarJoueur(userId)
	if type(userId) ~= "number" or userId <= 0 then return nil end -- (Studio : joueurs de test -> statue)
	local c = cache[userId]
	if c and c.modele and os.clock() - c.t < CACHE_DUREE then return c.modele:Clone() end
	for essai = 1, ESSAIS do
		local desc = descriptionDe(userId)
		local m = desc and depuisDescription(desc)
		if m then
			rangerCache(userId, m)
			return m
		end
		if essai < ESSAIS then task.wait(2) end
	end
	return nil
end

local function avatarBot(id)
	if type(id) ~= "table" or typeof(id.modeleBase) ~= "Instance" then return nil end
	local ok, m = pcall(function() return id.modeleBase:Clone() end)
	if ok and m then return nettoyer(m) end
	return nil
end

-- la statue de base (une fois ; réessayée à chaque mise à jour si elle a échoué)
local function assurerStatue()
	if statueEnCours or dossier():FindFirstChild("Statue") then return end
	statueEnCours = true
	task.spawn(function()
		local desc = Instance.new("HumanoidDescription")
		local m = depuisDescription(desc)
		desc:Destroy()
		if m then
			m.Name = "Statue"
			m:SetAttribute("Statue", true)
			m.Parent = dossier()
		end
		statueEnCours = false
	end)
end

local function publier(nouveauMode, carte, entrees, modeles, n)
	if n ~= numero then -- une mise à jour plus récente est passée devant
		for _, m in pairs(modeles) do m:Destroy() end
		return
	end
	version += 1
	local d = dossier()
	for _, ch in ipairs(d:GetChildren()) do
		if ch.Name ~= "Statue" then ch:Destroy() end
	end
	local places = {}
	for r, e in ipairs(entrees) do
		local m = modeles[r]
		if m then
			m.Name = "Place_" .. r
			m:SetAttribute("Version", version)
			m:SetAttribute("Rang", r)
			m.Parent = d
		end
		places[r] = { r = r, n = e.n, k = e.k, u = (type(e.u) == "number" and e.u > 0) and e.u or 0, b = e.b == true,
			a = m ~= nil }
	end
	mode = nouveauMode
	ReplicatedStorage:SetAttribute(ATTRIBUT, HttpService:JSONEncode({
		v = version, mode = nouveauMode, carte = carte or "", places = places,
	}))
end

-- construit les avatars (bots tout de suite, joueurs en parallèle) puis publie
local function construireEtPublier(nouveauMode, carte, entrees)
	numero += 1
	local n = numero
	assurerStatue()
	local modeles, restants = {}, 0
	for r, e in ipairs(entrees) do
		if e.b then
			modeles[r] = avatarBot(e.id)
		elseif type(e.u) == "number" and e.u > 0 then
			restants += 1
			task.spawn(function()
				local ok, m = pcall(avatarJoueur, e.u)
				if ok and m then
					if n == numero and restants > 0 then modeles[r] = m else m:Destroy() end
				end
				restants -= 1
			end)
		end
		e.id = nil
	end
	local debut = os.clock()
	while restants > 0 and os.clock() - debut < ATTENTE_MAX do task.wait(0.25) end
	restants = 0 -- (un avatar qui arrive après : jeté)
	publier(nouveauMode, carte, entrees, modeles, n)
end

-- FIN DE MATCH (task.spawn depuis finirMatch) : liste = classement final trié (cle, nom, kills, bot, userId) ;
-- scores[cle].idBot = l'identité du bot (son modèle de départ)
function M.finMatch(liste, scores, carte)
	if type(liste) ~= "table" then return end
	local entrees = {}
	for _, e in ipairs(liste) do
		if #entrees >= NB_PLACES then break end
		if (tonumber(e.kills) or 0) > 0 then
			local s = type(scores) == "table" and scores[e.cle] or nil
			table.insert(entrees, {
				n = tostring(e.nom or "?"), k = tonumber(e.kills) or 0, u = e.userId, b = e.bot == true,
				id = s and s.idBot or nil,
			})
		end
	end
	if #entrees == 0 then return end -- personne n'a marqué : on garde ce qui est montré
	signatureKills = nil
	construireEtPublier("match", carte, entrees)
end

-- CLASSEMENTS (toutes les 120 s) : tant qu'aucun match n'a été joué ici, le top 3 des KILLS
function M.classement(cacheClassements)
	if mode == "match" then return end
	local l = type(cacheClassements) == "table" and cacheClassements.kills or nil
	local entrees = {}
	if type(l) == "table" then
		for i = 1, math.min(NB_PLACES, #l) do
			local e = l[i]
			if type(e) == "table" and (tonumber(e.v) or 0) > 0 then
				table.insert(entrees, { n = tostring(e.n or "?"), k = tonumber(e.v) or 0, u = tonumber(e.u) or 0, b = false })
			end
		end
	end
	local sig = HttpService:JSONEncode(entrees)
	if sig == signatureKills then return end
	signatureKills = sig
	if #entrees == 0 then
		if version == 0 then
			numero += 1
			assurerStatue()
			publier("vide", "", {}, {}, numero)
		end
		return
	end
	task.spawn(construireEtPublier, "kills", "", entrees)
end

-- au démarrage : la statue de base + « rien encore » (les classements arrivent quelques secondes après)
task.defer(function()
	if version == 0 then
		numero += 1
		assurerStatue()
		publier("vide", "", {}, {}, numero)
	end
end)

return M
