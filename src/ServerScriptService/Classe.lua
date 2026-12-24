--[[
	SIX SHOTS — MODE CLASSÉ (ModuleScript, ServerScriptService.Classe) — 2026-12-11, mission LOBBY
	DUEL 1 CONTRE 1 entre vrais joueurs (jamais de bots), premier à 7 kills (4 min max, égalité = match nul).
	  - FILE D'ATTENTE pour tous les serveurs : MemoryStore (SortedMap « SS_FileClasse_v1 », trié par RP). Chaque
	    serveur cherche pour ses joueurs en file l'adversaire au niveau le plus proche ; la fenêtre s'élargit avec
	    l'attente. On réserve l'adversaire avec UpdateAsync (jamais 2 duels pour le même joueur).
	  - DUEL dans un SERVEUR RÉSERVÉ du même jeu (TeleportOptions.ReservedServerId = GUID du duel) ; la fiche du duel
	    (les 2 joueurs, leurs RP) est dans le MemoryStore (HashMap « SS_DuelsClasse_v1 »).
	  - Points (RP) façon Elo (LobbyCommun.CLASSE / RANGS). Quitter un duel commencé = défaite.
	  - Le serveur de duel garde les règles du jeu (armes, maps, tout pareil), sans bots, et ses stats ne comptent pas
	    dans les classements du mode normal (le Script principal teste Cl.estServeurClasse).
	Test dans Studio : attribut ServerStorage « TestClasse » = true AVANT Play -> ce serveur joue le rôle d'un serveur
	de duel (1 joueur suffit, avec un mannequin d'admin) ; Lobby:Test « classeResultat » simule un résultat.
	Ne marche vraiment qu'en jeu publié (téléportations, plusieurs serveurs).
]]

local Players = game:GetService("Players")
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local ServerStorage = game:GetService("ServerStorage")
local MemoryStoreService = game:GetService("MemoryStoreService")
local TeleportService = game:GetService("TeleportService")
local HttpService = game:GetService("HttpService")
local RunService = game:GetService("RunService")

local C = require(ReplicatedStorage:WaitForChild("LobbyCommun"))

local Cl = {}
local ctx
local STUDIO = RunService:IsStudio()

Cl.testStudio = STUDIO and ServerStorage:GetAttribute("TestClasse") == true
Cl.estServeurClasse = Cl.testStudio or (game.PrivateServerId ~= "" and game.PrivateServerOwnerId == 0)
Cl.nbFile = 0

local file = {}      -- [joueur] = { t0 = os.clock(), rafraichi = os.clock(), trouve = matchId }
-- (2026-12-23) heure de la dernière écriture par joueur : rejoindre / quitter très vite n'écrit dans le MemoryStore qu'une fois
-- toutes les 2 s (son quota est commun à tout le jeu). Aucun clic refusé : la boucle de la file écrit pour lui juste après
local ecritFile = setmetatable({}, { __mode = "k" })
local duel = nil     -- serveur de duel : { id, attendus = { [uid] = rp }, debut, commence, fini, departs = {} }

-- MemoryStore (pcall : le service peut manquer)
local fileMS, duelsMS
do
	local ok1, a = pcall(function() return MemoryStoreService:GetSortedMap("SS_FileClasse_v1") end)
	if ok1 then fileMS = a end
	local ok2, b = pcall(function() return MemoryStoreService:GetHashMap("SS_DuelsClasse_v1") end)
	if ok2 then duelsMS = b end
end

local function evt(joueur, t)
	if joueur and joueur.Parent and ctx and ctx.evt then ctx.evt:FireClient(joueur, t) end
end
local function msg(joueur, texte)
	evt(joueur, { t = "message", texte = texte })
end

---------------------------------------------------------------------------
-- RÉGLAGES DU SERVEUR DE DUEL (appelé tout de suite après CONFIG, avant sa publication aux clients)
---------------------------------------------------------------------------
function Cl.configurer(CONFIG)
	if not Cl.estServeurClasse then return end
	CONFIG.REMPLIR_AVEC_BOTS = 0
	CONFIG.JOUEURS_MIN = Cl.testStudio and 1 or 2
	CONFIG.KILLS_VICTOIRE = C.CLASSE.KILLS_VICTOIRE
	CONFIG.DUREE_MATCH = C.CLASSE.DUREE
	CONFIG.DUREE_VOTE = 8
	ReplicatedStorage:SetAttribute("ServeurClasse", true)
end

---------------------------------------------------------------------------
-- FILE D'ATTENTE (serveurs normaux)
---------------------------------------------------------------------------
function Cl.enFile(joueur)
	return file[joueur] ~= nil
end

local function entree(joueur, d, matchId)
	return { u = joueur.UserId, rp = d.classe.rp, job = game.JobId, t = os.time(), m = matchId }
end

function Cl.rejoindre(joueur)
	if Cl.estServeurClasse then return false, "Already in ranked" end
	local d = ctx.donnees[joueur]
	if not d then return false, "Loading..." end
	-- (2026-12-12) le classé est FERMÉ jusqu'à C.CLASSE.OUVERTURE (compte à rebours dans les menus) ; les admins
	-- peuvent y entrer avant pour tester. En Studio, l'attribut ReplicatedStorage.OuvertureClasseTest remplace la date.
	local ouverture = (STUDIO and tonumber(ReplicatedStorage:GetAttribute("OuvertureClasseTest"))) or C.classeOuverture()
	if os.time() < ouverture and not ctx.estAdmin(joueur) then
		return false, "Ranked opens soon"
	end
	if d.niveau < C.CLASSE.PALIER_MIN and not ctx.estAdmin(joueur) then
		return false, "Ranked unlocks at tier " .. C.CLASSE.PALIER_MIN
	end
	if file[joueur] then return true, "queued" end
	if not fileMS then return false, "Ranked is unavailable right now" end
	if os.clock() - (ecritFile[joueur] or -99) < 2 then
		file[joueur] = { t0 = os.clock(), rafraichi = -99, attend = true } -- (écrit par « chercher » au prochain tour)
		ctx.publier(joueur)
		return true, "queued"
	end
	ecritFile[joueur] = os.clock()
	local ok = pcall(function()
		fileMS:SetAsync(tostring(joueur.UserId), entree(joueur, d), 120, d.classe.rp)
	end)
	if not ok then return false, "Ranked is unavailable right now" end
	file[joueur] = { t0 = os.clock(), rafraichi = os.clock() }
	ctx.publier(joueur)
	return true, "queued"
end

function Cl.quitter(joueur)
	if not file[joueur] then return true, "left" end
	if file[joueur].trouve then return false, "Match found!" end
	local jamaisEcrit = file[joueur].attend
	file[joueur] = nil
	if fileMS and not jamaisEcrit then pcall(function() fileMS:RemoveAsync(tostring(joueur.UserId)) end) end
	if joueur.Parent then ctx.publier(joueur) end
	return true, "left"
end

-- téléporte le joueur vers le serveur de duel (GUID = id du duel) ; 3 essais
local function partirEnDuel(joueur, matchId)
	local f = file[joueur]
	if f then f.trouve = matchId end
	evt(joueur, { t = "classeTrouve", dans = 4 })
	task.wait(4)
	if not joueur.Parent then return end
	-- sauvegarde avant de partir (le serveur de duel attend que la session soit rendue)
	ctx.sauvegarder(joueur)
	local options = Instance.new("TeleportOptions")
	options.ReservedServerId = matchId
	options:SetTeleportData({ duel = matchId })
	joueur:SetAttribute("VersDuel", true) -- (2026-12-24) statistiques : il change de serveur, il ne quitte pas le jeu
	for essai = 1, 3 do
		local ok, err = pcall(function() TeleportService:TeleportAsync(game.PlaceId, { joueur }, options) end)
		if ok then return end
		warn("[CLASSÉ] Téléportation ratée (" .. essai .. ") : " .. tostring(err))
		task.wait(2)
	end
	joueur:SetAttribute("VersDuel", nil)
	file[joueur] = nil
	if fileMS then pcall(function() fileMS:RemoveAsync(tostring(joueur.UserId)) end) end
	msg(joueur, "Couldn't join the duel. Try again.")
	ctx.publier(joueur)
end

-- essaie de trouver un adversaire pour ce joueur
local function chercher(joueur, f)
	local d = ctx.donnees[joueur]
	if not d or not fileMS then return end
	local cle = tostring(joueur.UserId)
	local rp = d.classe.rp
	local attente = os.clock() - f.t0
	local fenetre = math.min(1200, 100 + 12 * attente)
	-- mon entrée : quelqu'un m'a déjà choisi ?
	local okM, moi = pcall(function() return fileMS:GetAsync(cle) end)
	if okM and type(moi) == "table" and type(moi.m) == "string" then
		if string.sub(moi.m, 1, 1) ~= "?" then
			task.spawn(partirEnDuel, joueur, moi.m)
			return
		end
		-- ma propre réservation restée en plan (tour raté) : je la retire
		pcall(function()
			fileMS:UpdateAsync(cle, function(v)
				if type(v) ~= "table" or v.m ~= moi.m then return nil end
				v.m = nil
				return v
			end, 120)
		end)
		return
	end
	if os.clock() - f.rafraichi > 30 then
		f.rafraichi, f.attend = os.clock(), nil
		ecritFile[joueur] = os.clock()
		pcall(function() fileMS:SetAsync(cle, entree(joueur, d), 120, rp) end)
		if file[joueur] ~= f then pcall(function() fileMS:RemoveAsync(cle) end) return end -- (parti pendant l'écriture)
	end
	local okR, items = pcall(function()
		return fileMS:GetRangeAsync(Enum.SortDirection.Ascending, 40, { sortKey = rp - fenetre }, { sortKey = rp + fenetre })
	end)
	if not okR or type(items) ~= "table" then return end
	local meilleur, ecart = nil, math.huge
	for _, it in ipairs(items) do
		local v = it.value
		if it.key ~= cle and type(v) == "table" and not v.m and os.time() - (tonumber(v.t) or 0) < 150 then
			local e = math.abs((tonumber(v.rp) or 0) - rp)
			if e < ecart then meilleur, ecart = it, e end
		end
	end
	if not meilleur then return end
	local matchId = HttpService:GenerateGUID(false)
	-- 1) je me réserve moi-même (personne ne m'a pris entre-temps)
	local moiOk = false
	pcall(function()
		fileMS:UpdateAsync(cle, function(v)
			moiOk = false
			if type(v) ~= "table" or v.m then return nil end
			v.m = "?" .. matchId
			moiOk = true
			return v
		end, 120)
	end)
	if not moiOk then return end
	-- 2) je réserve l'adversaire (seulement s'il est encore libre)
	local luiOk, lui = false, nil
	pcall(function()
		fileMS:UpdateAsync(meilleur.key, function(v)
			luiOk = false
			if type(v) ~= "table" or v.m then return nil end
			v.m = matchId
			lui = v
			luiOk = true
			return v
		end, 120)
	end)
	if not luiOk then
		-- raté : je me libère
		pcall(function()
			fileMS:UpdateAsync(cle, function(v)
				if type(v) ~= "table" then return nil end
				v.m = nil
				return v
			end, 120)
		end)
		return
	end
	-- 3) la fiche du duel, puis on part (l'autre serveur voit son « m » au prochain tour)
	if duelsMS then
		pcall(function()
			duelsMS:SetAsync(matchId, { a = joueur.UserId, b = lui.u, rpa = rp, rpb = lui.rp, t = os.time() }, 900)
		end)
	end
	pcall(function() fileMS:RemoveAsync(cle) end)
	task.spawn(partirEnDuel, joueur, matchId)
end

local function boucleFile()
	local dernierCompte = 0
	while true do
		task.wait(2 + math.random() * 1.2)
		for joueur, f in pairs(file) do
			if not joueur.Parent then
				file[joueur] = nil
			elseif not f.trouve then
				local ok, err = pcall(chercher, joueur, f)
				if not ok then warn("[CLASSÉ] " .. tostring(err)) end
			end
		end
		-- nombre de joueurs en file (affiché dans le lobby), toutes les 10 s
		if fileMS and os.clock() - dernierCompte > 10 then
			dernierCompte = os.clock()
			local ok, items = pcall(function() return fileMS:GetRangeAsync(Enum.SortDirection.Ascending, 200) end)
			if ok and type(items) == "table" then
				local n = 0
				for _, it in ipairs(items) do
					if type(it.value) == "table" and not it.value.m and os.time() - (tonumber(it.value.t) or 0) < 150 then n += 1 end
				end
				if n ~= Cl.nbFile then
					Cl.nbFile = n
					ctx.publierGlobal()
				end
			end
		end
	end
end

---------------------------------------------------------------------------
-- SERVEUR DE DUEL
---------------------------------------------------------------------------
local function retourJeu(joueurs, texte)
	for _, j in ipairs(joueurs) do
		if j.Parent then
			if texte then msg(j, texte) end
			task.spawn(function()
				ctx.sauvegarder(j)
				for _ = 1, 4 do
					local ok = pcall(function() TeleportService:TeleportAsync(game.PlaceId, { j }) end)
					if ok then return end
					task.wait(3)
				end
				if j.Parent then j:Kick("Ranked duel over. Rejoin SixShot Revolvers to keep playing!") end
			end)
		end
	end
end

local function lireDuel()
	if duel then return end
	local id = game.PrivateServerId
	duel = { id = id, attendus = {}, debut = os.clock(), departs = {} }
	if Cl.testStudio then return end
	if duelsMS and id ~= "" then
		for _ = 1, 5 do
			local ok, v = pcall(function() return duelsMS:GetAsync(id) end)
			if ok and type(v) == "table" then
				duel.attendus[tostring(v.a)] = v.rpa
				duel.attendus[tostring(v.b)] = v.rpb
				return
			end
			task.wait(1)
		end
	end
end

function Cl.surArrivee(joueur)
	if not Cl.estServeurClasse then return end
	lireDuel()
	if not Cl.testStudio and next(duel.attendus) and not duel.attendus[tostring(joueur.UserId)] then
		retourJeu({ joueur }, "This duel is private.")
		return
	end
	joueur:SetAttribute("Pret", true)
	joueur:SetAttribute("EnDuel", true)
	msg(joueur, "RANKED DUEL - first to " .. C.CLASSE.KILLS_VICTOIRE .. " kills")
end

-- le duel commence (demarrerMatch)
function Cl.debutMatch()
	if duel then duel.commence = true end
end

-- RP : applique un résultat entre deux joueurs PRÉSENTS dans ce serveur (ou partis : donnees encore là)
local function appliquer(dA, dB, uidA, uidB, scoreA)
	local function un(d, uidAutre, rpAutre, score)
		local cl = d.classe
		local now = os.time()
		local memes = 0
		for _, r in ipairs(cl.recents) do
			if r.u == uidAutre and now - (r.t or 0) < 3600 then memes += 1 end
		end
		local k = (cl.n < C.CLASSE.PLACEMENT) and C.CLASSE.K_PLACEMENT or C.CLASSE.K
		local delta = C.variationElo(cl.rp, rpAutre, score, k)
		local bloque = memes >= C.CLASSE.MEME_ADVERSAIRE_MAX
		if bloque then delta = 0 end
		local avant = cl.rp
		cl.rp = math.max(0, cl.rp + delta)
		cl.n += 1
		if score == 1 then cl.v += 1 elseif score == 0 then cl.d += 1 else cl.nul += 1 end
		-- victoires d'affilée en classé (un nul ou une défaite coupe la suite)
		cl.suite = (score == 1) and ((cl.suite or 0) + 1) or 0
		cl.suiteMax = math.max(cl.suiteMax or 0, cl.suite)
		cl.best = math.max(cl.best, cl.rp)
		table.insert(cl.recents, 1, { u = uidAutre, t = now })
		while #cl.recents > 10 do table.remove(cl.recents) end
		d.rpClasse = cl.rp
		return { avant = avant, apres = cl.rp, delta = cl.rp - avant, bloque = bloque or nil }
	end
	local rpA, rpB = dA.classe.rp, dB.classe.rp
	return un(dA, uidB, rpB, scoreA), un(dB, uidA, rpA, 1 - scoreA)
end

-- fin du duel (finirMatch) : liste triée du Script { cle = "J<uid>", kills, ... } ; renvoie { [joueur] = infos }
function Cl.finDuel(liste)
	if not duel or duel.fini then return {} end
	duel.fini = true
	local res = {}
	local a, b = liste[1], liste[2]
	local function joueurDe(e)
		return e and e.userId and Players:GetPlayerByUserId(e.userId)
	end
	local jA, jB = joueurDe(a), joueurDe(b)
	if jA and jB then
		local score = (a.kills > b.kills) and 1 or ((a.kills == b.kills) and 0.5 or 0)
		local dA, dB = ctx.donnees[jA], ctx.donnees[jB]
		if dA and dB then
			local rA, rB = appliquer(dA, dB, jA.UserId, jB.UserId, score)
			rA.score, rB.score = score, 1 - score
			res[jA], res[jB] = rA, rB
		end
	elseif jA and Cl.testStudio then
		-- test Studio (seul + mannequin) : contre un adversaire fictif de même niveau
		local d = ctx.donnees[jA]
		if d then
			local fictif = { classe = { rp = d.classe.rp, n = 10, v = 0, d = 0, nul = 0, best = 0, recents = {} } }
			local score = (a.kills >= C.CLASSE.KILLS_VICTOIRE) and 1 or 0
			res[jA] = (appliquer(d, fictif, jA.UserId, -1, score))
			res[jA].score = score
		end
	end
	for j, r in pairs(res) do
		r.rang = C.rangDe(r.apres).texte
		r.rangAvant = C.rangDe(r.avant).texte
		evt(j, { t = "classeFin", res = r })
		ctx.publier(j)
		task.spawn(ctx.sauvegarder, j)
	end
	return res
end

-- après l'écran de fin : tout le monde retourne au jeu normal
function Cl.apresFin()
	if not Cl.estServeurClasse or Cl.testStudio then return end
	retourJeu(Players:GetPlayers(), nil)
end

-- départ d'un joueur (AVANT sa sauvegarde) : file, ou abandon d'un duel commencé = défaite
function Cl.surDepart(joueur)
	if file[joueur] then
		file[joueur] = nil
		if fileMS then task.spawn(function() pcall(function() fileMS:RemoveAsync(tostring(joueur.UserId)) end) end) end
	end
	if not Cl.estServeurClasse or not duel or duel.fini then return end
	if not duel.commence then return end
	local autre
	for _, j in ipairs(Players:GetPlayers()) do
		if j ~= joueur then autre = j end
	end
	local dA, dB = ctx.donnees[joueur], autre and ctx.donnees[autre]
	if dA and dB then
		duel.fini = true
		local rA, rB = appliquer(dA, dB, joueur.UserId, autre.UserId, 0)
		rB.score, rB.abandon = 1, true
		rB.rang = C.rangDe(rB.apres).texte
		rB.rangAvant = C.rangDe(rB.avant).texte
		evt(autre, { t = "classeFin", res = rB })
		ctx.publier(autre)
		task.spawn(ctx.sauvegarder, autre)
		if ctx.finirMatch then task.defer(ctx.finirMatch) end
		local _ = rA -- (le RP du partant est déjà enregistré dans ses données, sauvegardées juste après)
	end
end

-- serveur de duel : l'adversaire n'arrive pas -> on rentre sans rien perdre
local function surveillerArrivees()
	task.wait(5)
	while duel and not duel.commence do
		if os.clock() - duel.debut > 60 then
			retourJeu(Players:GetPlayers(), "Your opponent didn't show up. No points lost.")
			return
		end
		task.wait(1)
	end
end

---------------------------------------------------------------------------
-- INIT
---------------------------------------------------------------------------
function Cl.init(contexte)
	ctx = contexte
	if Cl.estServeurClasse then
		lireDuel()
		if not Cl.testStudio then task.spawn(surveillerArrivees) end
	else
		task.spawn(boucleFile)
	end
	TeleportService.TeleportInitFailed:Connect(function(joueur, resultat, message)
		warn("[CLASSÉ] TeleportInitFailed " .. joueur.Name .. " : " .. tostring(resultat) .. " " .. tostring(message))
		joueur:SetAttribute("VersDuel", nil)
		if file[joueur] then
			file[joueur] = nil
			msg(joueur, "Couldn't join the duel. Try again.")
			ctx.publier(joueur)
		end
	end)
end

-- (test Studio) simule un résultat de duel contre un adversaire fictif de même niveau
function Cl.simuler(joueur, score)
	local d = ctx.donnees[joueur]
	if not d then return end
	local fictif = { classe = { rp = d.classe.rp, n = 10, v = 0, d = 0, nul = 0, best = 0, recents = {} } }
	local r = appliquer(d, fictif, joueur.UserId, -1, score)
	r.score = score
	r.rang = C.rangDe(r.apres).texte
	r.rangAvant = C.rangDe(r.avant).texte
	evt(joueur, { t = "classeFin", res = r })
	ctx.publier(joueur)
end

return Cl
