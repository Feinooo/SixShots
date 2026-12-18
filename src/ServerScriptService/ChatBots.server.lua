--[[
	SIXSHOT REVOLVERS — CHAT DES BOTS (Script : ServerScriptService.ChatBots)
	2026-12-11, demande du user : « que des fois les bots écrivent dans le chat pour réagir à certaines choses, pour
	faire genre que ce sont de vrais joueurs ».
	Ici on décide QUI parle, QUAND et QUELLE réaction ; chaque client écrit la phrase dans SA langue
	(StarterPlayerScripts.ClientChatBots + ReplicatedStorage.Traductions.<langue>.bots).
	Réactions : début et fin de partie (gg), bot tué par un joueur (tir, tête, couteau, finisher), baril, chute,
	bot qui tue un joueur (ou se venge), séries de kills, et réponses quand un joueur écrit « gg » ou dit bonjour.
	Pas trop souvent : un bot attend PAUSE_BOT s entre deux messages, tous les bots ensemble PAUSE_GLOBALE s, et
	au plus MAX_PAR_MINUTE messages par minute. Les phrases sont fixes (aucun texte de joueur n'est répété).
	Le serveur du jeu (ArenaServer) prévient d'un kill par ServerStorage.ArenaEvenements:Fire("Kill", infos).
]]

local Players = game:GetService("Players")
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local ServerStorage = game:GetService("ServerStorage")

local REGLES = {
	ACTIF = true,
	PAUSE_BOT = 20,        -- s minimum entre deux messages d'un même bot
	PAUSE_GLOBALE = 5,     -- s minimum entre deux messages de bots
	MAX_PAR_MINUTE = 4,    -- (2026-12-11, après test : 11 messages en 4 min, un peu trop bavard -> environ 7)
	-- chance qu'un bot réagisse (0..1)
	MORT_JOUEUR = 0.28, MORT_TETE = 0.4, MORT_COUTEAU = 0.5, MORT_FINISHER = 0.45, MORT_BARIL = 0.45, MORT_CHUTE = 0.5,
	MORT_PAR_BOT = 0.06, KILL_JOUEUR = 0.16, VENGEANCE = 0.45, SERIE_BOT = 0.5, SERIE_JOUEUR = 0.35,
	DEBUT = { 0.55, 0.2 },          -- 1er bot, 2e bot
	FIN = { 0.9, 0.55, 0.25 },      -- 1er, 2e, 3e bot
	REP_GG = 0.55, REP_SALUT = 0.4,
}

local T = require(ReplicatedStorage:WaitForChild("Traduction"))

local remote = ReplicatedStorage:FindFirstChild("ChatBot")
if not remote then
	remote = Instance.new("RemoteEvent")
	remote.Name = "ChatBot"
	remote.Parent = ReplicatedStorage
end
local evenements = ServerStorage:FindFirstChild("ArenaEvenements")
if not evenements then
	evenements = Instance.new("BindableEvent")
	evenements.Name = "ArenaEvenements"
	evenements.Parent = ServerStorage
end

local etatBots = {}      -- pseudo -> { dernier = os.clock(), tuePar = pseudo du dernier joueur qui l'a tué }
local derniereGlobale = 0
local envois = {}        -- os.clock() des derniers messages (limite par minute)
local derniereRepGg, derniereRepSalut = 0, 0

-- bots de la partie en cours (gardés même quand leur corps a disparu : un bot mort peut dire gg à la fin)
local botsDuMatch = {}
local function noterBot(m)
	if m:IsA("Model") and not m:GetAttribute("Mannequin") and m.Name ~= "Dummy" then botsDuMatch[m.Name] = true end
end
task.spawn(function()
	local dossier = workspace:WaitForChild("ArenaBots", 60)
	if not dossier then return end
	dossier.ChildAdded:Connect(function(m)
		task.defer(function() if m.Parent then noterBot(m) end end)
	end)
	for _, m in ipairs(dossier:GetChildren()) do noterBot(m) end
end)
-- (2026-12-18, FIN DE PARTIE) partie automatique : les bots qui se promènent au lobby (mêmes pseudos que ceux du match
-- suivant) répondent aussi à « hi » / « gg »
local function noterBotsLobby()
	local lb = workspace:FindFirstChild("LobbyBots")
	if lb then
		for _, m in ipairs(lb:GetChildren()) do noterBot(m) end
	end
end
task.spawn(function()
	local lb = workspace:WaitForChild("LobbyBots", 120)
	if not lb then return end
	lb.ChildAdded:Connect(function(m)
		task.defer(function() if m.Parent then noterBot(m) end end)
	end)
	noterBotsLobby()
end)

local function bots()
	local liste = {}
	for nom in pairs(botsDuMatch) do table.insert(liste, nom) end
	return liste
end

local function estBot(nom)
	return nom ~= nil and botsDuMatch[nom] == true
end

local function etat(nom)
	local e = etatBots[nom]
	if not e then
		e = { dernier = -math.huge, bavard = 0.6 + math.random() * 0.8 } -- certains bots parlent plus que d'autres
		etatBots[nom] = e
	end
	return e
end

local function peutParler(nom, maintenant)
	if not REGLES.ACTIF then return false end
	local e = etat(nom)
	if maintenant - e.dernier < REGLES.PAUSE_BOT then return false end
	if maintenant - derniereGlobale < REGLES.PAUSE_GLOBALE then return false end
	local recents = 0
	for i = #envois, 1, -1 do
		if maintenant - envois[i] < 60 then recents += 1 else table.remove(envois, i) end
	end
	return recents < REGLES.MAX_PAR_MINUTE
end

-- le bot `nom` dit une phrase de la réaction `cle` après `delai` secondes (le temps de « taper »)
local function dire(nom, cle, delai, param)
	local n = T.nbPhrases(cle)
	if n == 0 then return end
	-- une phrase avec {1} a besoin d'un pseudo : sinon on en tire une autre
	local variante
	for _ = 1, 6 do
		variante = math.random(1, n)
		local p = T.phraseBot(cle, variante, "en")
		if param or not (p and string.find(p, "{1}")) then break end
		variante = nil
	end
	if not variante then return end
	local e = etat(nom)
	local maintenant = os.clock()
	-- on réserve tout de suite (deux événements proches ne font pas parler deux fois le même bot)
	e.dernier = maintenant + (delai or 0)
	derniereGlobale = maintenant + (delai or 0)
	table.insert(envois, maintenant)
	task.delay(delai or 0, function()
		remote:FireAllClients(nom, cle, variante, param)
	end)
end

local function tenter(nom, cle, chance, delaiMin, delaiMax, param)
	if not nom or not estBot(nom) then return false end
	local maintenant = os.clock()
	if not peutParler(nom, maintenant) then return false end
	if math.random() > chance * etat(nom).bavard then return false end
	dire(nom, cle, delaiMin + math.random() * (delaiMax - delaiMin), param)
	return true
end

local function auHasard(liste)
	for i = #liste, 2, -1 do
		local j = math.random(1, i)
		liste[i], liste[j] = liste[j], liste[i]
	end
	return liste
end

---------------------------------------------------------------------------
-- KILLS (envoyés par ArenaServer)
---------------------------------------------------------------------------
-- infos = { tueur, tueurBot, tueurJoueur, victime, victimeBot, victimeJoueur, cause, tete, serie, finisher }
local function surKill(i)
	if type(i) ~= "table" then return end
	local tueurJoueur = i.tueur and not i.tueurBot
	-- 1) la victime est un bot : il réagit (il est mort, il tape au clavier)
	if i.victimeBot and i.victime then
		local e = etat(i.victime)
		if tueurJoueur then e.tuePar = i.tueur end
		local parle = false
		if i.cause == "Vide" then
			parle = tenter(i.victime, "mort_chute", REGLES.MORT_CHUTE, 1, 2.5)
		elseif i.cause == "Baril" then
			parle = tenter(i.victime, "mort_baril", REGLES.MORT_BARIL, 1, 2.5)
		elseif tueurJoueur then
			if i.finisher and i.finisher ~= "Ragdoll" then
				parle = tenter(i.victime, "mort_finisher", REGLES.MORT_FINISHER, 2, 4)
			end
			if not parle and (i.cause == "Knife" or i.cause == "KnifeFinisher") then
				parle = tenter(i.victime, "mort_couteau", REGLES.MORT_COUTEAU, 1.2, 3)
			end
			if not parle and i.tete then
				parle = tenter(i.victime, "mort_tete", REGLES.MORT_TETE, 1.2, 3)
			end
			if not parle then
				tenter(i.victime, "mort_joueur", REGLES.MORT_JOUEUR, 1, 3)
			end
		elseif i.tueurBot then
			tenter(i.victime, "mort_joueur", REGLES.MORT_PAR_BOT, 1, 3)
		end
	end
	-- 2) un bot tue un vrai joueur
	if i.tueurBot and i.tueur and i.victime and not i.victimeBot then
		local e = etat(i.tueur)
		if e.tuePar == i.victime then
			e.tuePar = nil
			if not tenter(i.tueur, "vengeance", REGLES.VENGEANCE, 0.8, 2) then
				tenter(i.tueur, "kill_joueur", REGLES.KILL_JOUEUR, 0.8, 2.5, i.victime)
			end
		else
			tenter(i.tueur, "kill_joueur", REGLES.KILL_JOUEUR, 0.8, 2.5, i.victime)
		end
	end
	-- 3) séries de kills (5, 8, 12...)
	local s = tonumber(i.serie) or 0
	if s == 5 or s == 8 or s == 12 or s == 16 then
		if i.tueurBot then
			tenter(i.tueur, "serie_bot", REGLES.SERIE_BOT, 1, 2.5)
		elseif tueurJoueur then
			for _, b in ipairs(auHasard(bots())) do
				if b ~= i.victime and tenter(b, "serie_joueur", REGLES.SERIE_JOUEUR, 1.5, 3.5, i.tueur) then break end
			end
		end
	end
end

evenements.Event:Connect(function(type_, infos)
	if type_ == "Kill" then
		local ok, err = pcall(surKill, infos)
		if not ok then warn("[CHAT BOTS] " .. tostring(err)) end
	end
end)

---------------------------------------------------------------------------
-- DÉBUT / FIN DE PARTIE (attribut « Etat » publié par ArenaServer)
---------------------------------------------------------------------------
local function gagnantDesScores()
	local brut = ReplicatedStorage:GetAttribute("Scores")
	if type(brut) ~= "string" then return nil end
	local ok, liste = pcall(function() return game:GetService("HttpService"):JSONDecode(brut) end)
	if not ok or type(liste) ~= "table" then return nil end
	table.sort(liste, function(a, b)
		if (a.k or 0) ~= (b.k or 0) then return (a.k or 0) > (b.k or 0) end
		if (a.m or 0) ~= (b.m or 0) then return (a.m or 0) < (b.m or 0) end
		return (a.t or 0) < (b.t or 0)
	end)
	local g = liste[1]
	if g and (g.k or 0) > 0 then return g.n end
	return nil
end

ReplicatedStorage:GetAttributeChangedSignal("Etat"):Connect(function()
	local e = ReplicatedStorage:GetAttribute("Etat")
	if e ~= "Match" and e ~= "Fin" then
		-- entre deux parties (attente, vote) : les bots de la partie suivante seront de nouveaux pseudos
		botsDuMatch = {}
		etatBots = {}
		noterBotsLobby() -- (2026-12-18) les bots du lobby
	elseif e == "Match" then
		-- les bots apparaissent juste après le début : on attend un peu
		task.delay(3, function()
			local liste = auHasard(bots())
			for n, chance in ipairs(REGLES.DEBUT) do
				local b = liste[n]
				if b then tenter(b, "debut", chance, 1 + n * 2, 4 + n * 3) end
			end
		end)
	elseif e == "Fin" then
		local gagnant = gagnantDesScores()
		local liste = auHasard(bots())
		local n = 0
		if gagnant and table.find(liste, gagnant) then
			etat(gagnant).dernier = -math.huge
			derniereGlobale = 0
			if tenter(gagnant, "victoire", 0.6, 1.5, 3) then n = 1 end
		end
		for _, b in ipairs(liste) do
			if b ~= gagnant then
				local chance = REGLES.FIN[n + 1]
				if not chance then break end
				etat(b).dernier = -math.huge -- en fin de partie, tout le monde peut dire gg
				derniereGlobale = 0
				if tenter(b, "fin", chance, 1.5 + n * 1.5, 3.5 + n * 2) then n += 1 end
			end
		end
	end
end)

---------------------------------------------------------------------------
-- RÉPONSES AU CHAT DES JOUEURS (« gg », « salut »...) : on ne répète jamais ce que le joueur a écrit
---------------------------------------------------------------------------
local MOTS_GG = { "^gg", "good game", "bien jou", "buen juego", "bom jogo", "gut gespielt", "ben giocato" }
local MOTS_SALUT = { "^hi$", "^hi ", "^hello", "^hey", "^yo$", "^yo ", "^salut", "^bonjour", "^cc$", "^coucou", "^hola", "^oi$", "^ola", "^olá", "^hallo", "^ciao", "^привет", "^merhaba", "^halo" }

local function correspond(msg, liste)
	for _, motif in ipairs(liste) do
		if string.find(msg, motif) then return true end
	end
	return false
end

local function surMessage(joueur, message)
	if type(message) ~= "string" then return end
	local msg = string.lower(string.match(message, "^%s*(.-)%s*$") or "")
	if msg == "" or #msg > 60 then return end
	local maintenant = os.clock()
	local cle, chance
	if correspond(msg, MOTS_GG) and maintenant - derniereRepGg > 20 then
		cle, chance = "rep_gg", REGLES.REP_GG
	elseif correspond(msg, MOTS_SALUT) and maintenant - derniereRepSalut > 25 then
		cle, chance = "rep_salut", REGLES.REP_SALUT
	end
	if not cle then return end
	if cle == "rep_gg" then derniereRepGg = maintenant else derniereRepSalut = maintenant end
	-- un seul tirage : le premier bot libre répond (ou personne)
	for _, b in ipairs(auHasard(bots())) do
		if peutParler(b, maintenant) then
			tenter(b, cle, chance, 1.5, 4)
			return
		end
	end
end

local function surJoueur(joueur)
	joueur.Chatted:Connect(function(message) surMessage(joueur, message) end)
end
Players.PlayerAdded:Connect(surJoueur)
for _, j in ipairs(Players:GetPlayers()) do surJoueur(j) end
