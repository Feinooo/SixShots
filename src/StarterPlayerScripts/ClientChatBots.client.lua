--[[
	SIXSHOT REVOLVERS — CHAT DES BOTS, AFFICHAGE (LocalScript : StarterPlayerScripts.ClientChatBots)
	2026-12-11, demande du user : « que des fois les bots écrivent dans le chat pour réagir, comme de vrais joueurs ».
	Le serveur (ServerScriptService.ChatBots) choisit QUI parle, QUAND et QUELLE réaction (clé + n° de phrase) ;
	ici on écrit la phrase dans la langue du joueur (attribut « Langue », voir ClientTraduction), dans la fenêtre de
	chat (même présentation qu'un vrai joueur : pseudo coloré puis « : ») et dans une bulle au-dessus du bot.
]]

local Players = game:GetService("Players")
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local TextChatService = game:GetService("TextChatService")

local joueur = Players.LocalPlayer
local T = require(ReplicatedStorage:WaitForChild("Traduction"))
local C = require(ReplicatedStorage:WaitForChild("LobbyCommun")) -- (2026-12-23) les titres montrés : C.titresMontres
local remote = ReplicatedStorage:WaitForChild("ChatBot")
local COULEURS_TITRES = { OWNER = "#FF5A6B", ADMIN = "#8FC4FF", VIP = "#F2CF7E" }

-- couleur des pseudos du chat Roblox (même calcul que le chat par défaut : la couleur dépend du pseudo)
local COULEURS_NOMS = {
	Color3.fromRGB(253, 41, 67), Color3.fromRGB(1, 162, 255), Color3.fromRGB(2, 184, 87), BrickColor.new("Bright violet").Color,
	BrickColor.new("Bright orange").Color, BrickColor.new("Bright yellow").Color, BrickColor.new("Light reddish violet").Color,
	BrickColor.new("Brick yellow").Color,
}
local function couleurNom(nom)
	local v = 0
	for i = 1, #nom do
		local c = string.byte(nom, i)
		local inverse = #nom - i + 1
		if #nom % 2 == 1 then inverse -= 1 end
		if inverse % 4 >= 2 then c = -c end
		v += c
	end
	return COULEURS_NOMS[(v % #COULEURS_NOMS) + 1]
end

local function echapper(s)
	-- seulement & < > : les apostrophes restent telles quelles (« d'affilée » ne doit jamais s'afficher « d&apos;affilée »)
	return (string.gsub(s, "[&<>]", { ["&"] = "&amp;", ["<"] = "&lt;", [">"] = "&gt;" }))
end

local PREFIXE = "SixShotsBot|"
local enAttente = {} -- metadata -> pseudo du bot

TextChatService.OnIncomingMessage = function(message)
	local meta = message.Metadata
	if type(meta) == "string" and string.sub(meta, 1, #PREFIXE) == PREFIXE then
		local nom = enAttente[meta] or string.sub(meta, #PREFIXE + 1)
		local p = Instance.new("TextChatMessageProperties")
		p.PrefixText = string.format('<font color="#%s">%s:</font>', couleurNom(nom):ToHex(), echapper(nom))
		return p
	end
	-- (2026-12-13, LOBBY v5, agent ÉCONOMIE) TAG VIP : un joueur qui a le VIP de la saison (attribut « VIP » posé par le
	-- serveur) a « [VIP] » doré devant son pseudo dans le chat (une seule fonction OnIncomingMessage possible : fusionnée
	-- ici avec celle des bots). Purement visuel. (2026-12-23) tous les titres qu'il montre (C.titresMontres), OWNER ou ADMIN d'abord,
	-- puis VIP ; un titre retiré dans INVENTORY > TITLES disparaît ici aussi.
	local source = message.TextSource
	local auteur = source and Players:GetPlayerByUserId(source.UserId)
	local tag = ""
	for _, id in ipairs(auteur and C.titresMontres(auteur) or {}) do
		tag ..= string.format('<font color="%s"><b>[%s]</b></font> ', COULEURS_TITRES[id] or "#FFFFFF", id)
	end
	if tag ~= "" then
		local p = Instance.new("TextChatMessageProperties")
		p.PrefixText = tag .. message.PrefixText
		return p
	end
	return nil
end

local function canalGeneral()
	local canaux = TextChatService:FindFirstChild("TextChannels")
	return canaux and canaux:FindFirstChild("RBXGeneral")
end

-- (2026-12-11) les 4 dernières phrases dites : un bot ne répète pas ce qu'un autre vient d'écrire (« bien vu » x2)
local recentes = {}
local function choisirPhrase(cle, variante, langue, param)
	variante = math.max(1, math.floor(tonumber(variante) or 1))
	for k = 0, 5 do
		local ph = T.phraseBot(cle, variante + k, langue)
		if not ph then return nil end
		local utilisable = type(param) == "string" or not string.find(ph, "{1}")
		if utilisable and not table.find(recentes, ph) then return ph end
	end
	return T.phraseBot(cle, variante, langue)
end

local compteur = 0
remote.OnClientEvent:Connect(function(nom, cle, variante, param)
	if type(nom) ~= "string" or type(cle) ~= "string" then return end
	local langue = joueur:GetAttribute("Langue") or "en"
	local phrase = choisirPhrase(cle, variante, langue, param)
	if not phrase then return end
	table.insert(recentes, phrase)
	if #recentes > 4 then table.remove(recentes, 1) end
	if type(param) == "string" then
		phrase = string.gsub(phrase, "{1}", function() return param end)
	elseif string.find(phrase, "{1}") then
		return
	end
	local canal = canalGeneral()
	if canal then
		compteur += 1
		local meta = PREFIXE .. nom .. "|" .. compteur
		enAttente[meta] = nom
		pcall(function() canal:DisplaySystemMessage(echapper(phrase), meta) end)
		task.delay(5, function() enAttente[meta] = nil end)
	end
	-- bulle au-dessus du bot s'il est en vie dans l'arène
	local bots = workspace:FindFirstChild("ArenaBots")
	local modele = bots and bots:FindFirstChild(nom)
	-- (2026-12-18, FIN DE PARTIE) ou au lobby (partie automatique : les bots s'y promènent)
	if not modele and workspace:FindFirstChild("LobbyBots") then modele = workspace.LobbyBots:FindFirstChild(nom) end
	local tete = modele and modele:FindFirstChild("Head")
	local hum = modele and modele:FindFirstChildOfClass("Humanoid")
	if tete and hum and hum.Health > 0 then
		pcall(function() TextChatService:DisplayBubble(tete, phrase) end)
	end
end)
