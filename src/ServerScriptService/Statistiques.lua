--[[
	SIX SHOTS — STATISTIQUES (ModuleScript « Statistiques » dans ServerScriptService) — 2026-12-24
	Demande du user : « mets des funnels pour me faire des retours sur mon jeu, pourquoi les gens quittent ».

	Envoie à Roblox (AnalyticsService) les étapes que passent les joueurs. À lire dans Creator Hub > Analytics (Funnels, Custom),
	ou par Open Cloud : docs/stats/LIRE_LES_STATS.md (étapes, questions, requêtes).

	  FUNNEL DE DÉPART (une fois par joueur) : ETAPES ci-dessous. Où on perd les nouveaux, de l'arrivée au 3e match.
	  FUNNEL « Match » (à chaque match)      : entré > premier kill > match fini > rejoue.
	  FUNNEL « Achat Robux »                 : boutique ouverte > fenêtre d'achat vue > acheté.
	  FUNNEL « Premier match » (2026-12-25)  : jusqu'où il tient dans son 1er match : 30 s, 1, 2, 3 min, fini, caisse ouverte.
	  FUNNEL « Premiere mort » (2026-12-25)  : meurt > réapparaît > encore là 30 s après > match fini (part-il à cause d'elle ?).
	  ÉVÉNEMENTS : « Depart » (OÙ il était quand il a quitté), « Resultat du match » (kills, place, map),
	               « Duree du chargement » et « Attente avant 1er match » (secondes),
	               « Premiere mort » (secondes depuis l'entrée ; par qui, avec quoi, kills avant).

	RÈGLES
	  - Rien ne part de Studio (Roblox ne le permet pas) : attribut ServerStorage « TestStats » = true pour voir dans la Sortie ce
	    qui serait envoyé.
	  - Le OWNER et les ADMIN ne sont jamais comptés (EXCLURE_ADMINS) : ils fausseraient les chiffres.
	  - Ne JAMAIS changer le numéro ou le sens d'une étape déjà en ligne : en ajouter une à la fin.
	  - Les noms restent sans accent ni apostrophe. Limites Roblox : 10 funnels, 100 événements, 3 champs par événement.
	  - Une erreur ici ne doit jamais toucher au jeu : chaque fonction publique attrape les siennes (voir « public »).
]]

local AnalyticsService = game:GetService("AnalyticsService")
local HttpService = game:GetService("HttpService")
local Players = game:GetService("Players")
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local RunService = game:GetService("RunService")
local ServerStorage = game:GetService("ServerStorage")

local ST = {}
ST.EXCLURE_ADMINS = true

local ETAPES = {
	"Arrivee",               -- 1 : il a rejoint le jeu
	"Chargement fini",       -- 2 : l'écran de chargement s'est effacé
	"Sheriff choisi",        -- 3 : revolver de départ choisi
	"Veut jouer",            -- 4 : il a voté pour une map, ou appuyé sur PLAY / JOIN MATCH
	"Dans le match",         -- 5 : placé dans l'arène
	"Premier tir",           -- 6
	"Premier kill",          -- 7
	"Premier match fini",    -- 8 : encore là à la fin du match
	"Deuxieme match",        -- 9 : il est revenu jouer
	"Trois matchs finis",    -- 10
}
local MATCH = { "Entre dans le match", "Premier kill", "Match fini", "Rejoue" }
local ACHAT = { "Boutique ouverte", "Fenetre achat vue", "Achete" }
-- (2026-12-25, demande du user : savoir à quel moment ils quittent leur premier match) seulement tant qu'il n'a fini aucun match
local PREMIER = { "Entre dans le 1er match", "Encore la a 30 s", "Encore la a 1 min", "Encore la a 2 min", "Encore la a 3 min", "1er match fini",
	"1re caisse ouverte" } -- (2026-12-28) 7 : combien partent entre la fin du match et leur caisse gratuite ?
local REPERES = { 30, 60, 120, 180 } -- (s) les étapes 2 à 5 de PREMIER
local MORT = { "Premiere mort", "Reapparu", "Encore la 30 s apres", "1er match fini" }

local STUDIO = RunService:IsStudio()
local CHAMPS = {
	Enum.AnalyticsCustomFieldKeys.CustomField01.Name,
	Enum.AnalyticsCustomFieldKeys.CustomField02.Name,
	Enum.AnalyticsCustomFieldKeys.CustomField03.Name,
}

local C = nil
local ctx = nil
local actif = false
local fermeture = false -- le serveur s'arrête : ce n'est pas le joueur qui s'en va
local fiches = {}       -- [joueur] = sa visite (voir « fiche »)

---------------------------------------------------------------------------
-- ENVOI
---------------------------------------------------------------------------
local function champs(a, b, c)
	return { [CHAMPS[1]] = a, [CHAMPS[2]] = b, [CHAMPS[3]] = c }
end
local function compte(joueur)
	if not actif then return false end
	return STUDIO or not (ST.EXCLURE_ADMINS and ctx.estAdmin(joueur))
end
local function montrer(joueur, ...)
	if ServerStorage:GetAttribute("TestStats") == true then print("[STATS] " .. joueur.Name, ...) end
end

local function evenement(joueur, nom, valeur, a, b, c)
	if not compte(joueur) then return end
	if STUDIO then montrer(joueur, nom, valeur, a, b, c) return end
	AnalyticsService:LogCustomEvent(joueur, nom, valeur, champs(a, b, c))
end
local function etapeFunnel(joueur, funnel, session, noms, n, a, b)
	if not compte(joueur) then return end
	if STUDIO then montrer(joueur, funnel .. " " .. n .. " " .. noms[n], session, a, b) return end
	AnalyticsService:LogFunnelStepEvent(joueur, funnel, session, n, noms[n], champs(a, b))
end

---------------------------------------------------------------------------
-- LA VISITE D'UN JOUEUR
---------------------------------------------------------------------------
local function fiche(joueur)
	local f = fiches[joueur]
	if not f then
		f = {
			t0 = os.clock(), -- arrivée
			charge = nil,    -- os.clock() de la fin de son écran de chargement
			etape = 0,       -- dernière étape de départ envoyée pendant cette visite
			veut = false,    -- a voté / PLAY depuis son dernier retour au lobby
			entrees = 0,     -- entrées en match
			mort = false,
			match = nil,     -- { id = funnelSessionId, numero = manche, no = n° de match du joueur, kill, fini }
			finis = 0,       -- matchs finis pendant cette visite
			rang = nil,      -- place à son dernier match fini
			achat = nil,     -- funnelSessionId de l'achat en cours
			messages = 0, minute = 0,
		}
		fiches[joueur] = f
	end
	return f
end
local function donnees(joueur)
	return ctx.donnees[joueur]
end
-- d.parties ne compte pas une partie rejointe tard (moins de 90 s de présence) : celles de la visite comptent aussi
local function partiesFinies(joueur)
	local d = donnees(joueur)
	return math.max(d and math.floor(tonumber(d.parties) or 0) or 0, fiche(joueur).finis)
end
local function tranche(n)
	if n <= 1 then return tostring(n) end
	return n <= 3 and "2-3" or n <= 9 and "4-9" or "10+"
end

-- toujours dans l'arène, dans CE match pas encore fini ?
local function dansLeMatch(joueur, f, m)
	return joueur.Parent == Players and fiches[joueur] == f and f.match == m and not m.fini and m.numero == ctx.manche.numero
		and joueur:GetAttribute("EnArene") == true
end
-- dans « delai » secondes, s'il y est encore : cette étape
local function repere(joueur, f, m, delai, funnel, noms, n)
	task.delay(delai, function()
		local ok, err = pcall(function()
			if dansLeMatch(joueur, f, m) then etapeFunnel(joueur, funnel, m.id, noms, n) end
		end)
		if not ok then warn("[STATS] " .. funnel .. " : " .. tostring(err)) end
	end)
end

-- étape du funnel de départ : jamais en arrière, une fois par visite (Roblox ignore celles des visites d'avant)
local function etape(joueur, f, n)
	if n <= f.etape then return end
	f.etape = n
	if not compte(joueur) then return end
	if STUDIO then montrer(joueur, "Depart du joueur " .. n .. " " .. ETAPES[n]) return end
	AnalyticsService:LogOnboardingFunnelStepEvent(joueur, n, ETAPES[n])
end

-- où est-il en ce moment ? (lu quand il quitte)
local function lieu(joueur, f)
	if fermeture then return "Serveur ferme" end
	if joueur:GetAttribute("VersDuel") == true then return "Parti en duel classe" end
	if joueur:GetAttribute("ServeurPlein") == true then return "Serveur plein" end -- (2026-12-24) envoyé vers un autre serveur
	if not f.charge then return "Ecran de chargement" end
	local d = donnees(joueur)
	if d and type(d.starter) ~= "string" then return "Choix du Sheriff" end
	if joueur:GetAttribute("EntreeArene") then return "Chargement de la map" end
	if joueur:GetAttribute("EnArene") == true then
		if ctx.manche.etat == "Fin" then return "Fin du match" end
		return f.mort and "En match - mort" or "En match - vivant"
	end
	local m = f.match
	if m and not m.fini then return "Lobby - sorti du match avant la fin" end -- (menu, ou renvoyé car absent)
	if m then return "Lobby - apres un match" end
	return f.veut and "Lobby - attend le depart" or "Lobby - pas encore vote"
end

---------------------------------------------------------------------------
-- APPELS DU JEU (ArenaServer : LOBBY.ST ; Economie : ctx.stats)
---------------------------------------------------------------------------
local function public(nom, f)
	local dit = false
	ST[nom] = function(joueur, ...)
		-- (déjà parti : sa visite est close, on n'en rouvre pas une)
		if not actif or not joueur or (joueur.Parent ~= Players and nom ~= "depart") then return end
		local ok, err = pcall(f, joueur, fiche(joueur), ...)
		if not ok and not dit then
			dit = true -- (une seule fois : ces fonctions sont appelées à chaque tir)
			warn("[STATS] " .. nom .. " : " .. tostring(err))
		end
	end
end

public("starter", function(joueur, f) etape(joueur, f, 3) end)
public("veutJouer", function(joueur, f)
	f.veut = true
	etape(joueur, f, 4)
end)
public("tir", function(joueur, f)
	if f.etape < 6 then etape(joueur, f, 6) end
end)
-- attaque = le dernier coup reçu (ArenaServer, fiche.derniereAttaque : par, arme, t) ; plus de 10 s avant : il est mort tout seul
public("mort", function(joueur, f, attaque)
	f.mort = true
	local m = f.match
	if not (m and m.premier) or m.mort or not dansLeMatch(joueur, f, m) then return end
	m.mort = true
	local a = attaque and attaque.par and os.clock() - attaque.t <= 10 and attaque or nil
	local par = "Par - " .. (not a and "personne" or a.par.joueur and "un joueur" or "un bot")
	local avant = "Kills avant - " .. tranche(m.kills or 0)
	etapeFunnel(joueur, "Premiere mort", m.id, MORT, 1, par, avant)
	evenement(joueur, "Premiere mort", math.floor(os.clock() - m.t0 + 0.5), par, "Arme - " .. (a and tostring(a.arme) or "aucune"), avant)
end)
public("kill", function(joueur, f)
	etape(joueur, f, 7)
	local m = f.match
	if m then m.kills = (m.kills or 0) + 1 end
	if m and not m.kill then
		m.kill = true
		etapeFunnel(joueur, "Match", m.id, MATCH, 2)
	end
end)

-- son perso vient d'être placé ; entree = il arrive du lobby (pas une réapparition après une mort)
public("apparu", function(joueur, f, enArene, entree)
	f.mort = false
	if not enArene then
		f.veut = false
		return
	end
	if not entree then
		local m = f.match -- réapparaît après une mort
		if m and m.mort and not m.revenu then
			m.revenu = true
			etapeFunnel(joueur, "Premiere mort", m.id, MORT, 2)
			repere(joueur, f, m, 30, "Premiere mort", MORT, 3)
		end
		return
	end
	local numero = ctx.manche.numero
	local avant = f.match
	if avant and avant.numero == numero then return end -- repassé par le lobby pendant le même match
	f.entrees += 1
	if f.entrees == 1 and f.charge then
		evenement(joueur, "Attente avant 1er match", math.floor(os.clock() - f.charge + 0.5))
	end
	if avant and avant.fini then etapeFunnel(joueur, "Match", avant.id, MATCH, 4) end
	local finies = partiesFinies(joueur)
	local no = "Match no - " .. tranche(finies + 1)
	local carte = "Map - " .. (ctx.manche.carte and ctx.manche.carte.id or "?")
	f.match = { id = joueur.UserId .. ":" .. string.sub(game.JobId, 1, 8) .. ":" .. numero, numero = numero, no = no, carte = carte }
	etape(joueur, f, finies >= 1 and 9 or 5)
	etapeFunnel(joueur, "Match", f.match.id, MATCH, 1, carte, no)
	if finies == 0 then
		-- (il peut arriver en cours de route : ce qu'il restait à jouer est dans les champs)
		local m = f.match
		local reste = (ReplicatedStorage:GetAttribute("Fin") or 0) - workspace:GetServerTimeNow()
		m.premier, m.t0 = true, os.clock()
		etapeFunnel(joueur, "Premier match", m.id, PREMIER, 1, carte, "Reste - " .. (reste > 180 and "plus de 3 min" or reste > 60 and "1 a 3 min" or "moins de 1 min"))
		for i, s in ipairs(REPERES) do repere(joueur, f, m, s, "Premier match", PREMIER, i + 1) end
	end
end)

-- fin d'un match (après les récompenses : d.parties compte déjà celui-ci)
public("finMatch", function(joueur, f, rang, kills)
	local m = f.match
	if not m or m.fini or m.numero ~= ctx.manche.numero or joueur:GetAttribute("EnArene") ~= true then return end
	m.fini = true
	f.finis += 1
	f.rang = rang
	etape(joueur, f, partiesFinies(joueur) >= 3 and 10 or 8)
	etapeFunnel(joueur, "Match", m.id, MATCH, 3)
	if m.premier then etapeFunnel(joueur, "Premier match", m.id, PREMIER, 6) end
	if m.mort then etapeFunnel(joueur, "Premiere mort", m.id, MORT, 4) end
	evenement(joueur, "Resultat du match", kills, "Place - " .. rang, m.carte, m.no)
end)

-- (2026-12-28) une caisse vient d'être ouverte : seule compte sa toute première, gagnée à la fin du match qu'il vient de finir
public("caisse", function(joueur, f, id)
	local m = f.match
	if id ~= "Premiere" or not (m and m.premier and m.fini) or m.caisse then return end
	m.caisse = true
	etapeFunnel(joueur, "Premier match", m.id, PREMIER, 7)
end)

-- un achat Robux vient d'être donné (reçu)
public("achat", function(joueur, f, cle)
	etapeFunnel(joueur, "Achat Robux", f.achat or HttpService:GenerateGUID(false), ACHAT, 3, "Produit - " .. tostring(cle))
	f.achat = nil
end)

-- il quitte : appelé en premier dans PlayerRemoving (ses données sont encore là)
public("depart", function(joueur, f)
	evenement(joueur, "Depart", math.floor(os.clock() - f.t0 + 0.5), "Ou - " .. lieu(joueur, f),
		"Matchs finis - " .. tranche(partiesFinies(joueur)), "Derniere place - " .. (f.rang and tostring(f.rang) or "aucune"))
	fiches[joueur] = nil
end)

---------------------------------------------------------------------------
-- MESSAGES DU CLIENT (ClientLobby/Stats) : ils ne servent qu'aux statistiques, rien n'en dépend dans le jeu
---------------------------------------------------------------------------
local MESSAGES = {
	charge = function(joueur, f)
		if f.charge then return end
		f.charge = os.clock()
		etape(joueur, f, 2)
		evenement(joueur, "Duree du chargement", math.floor(f.charge - f.t0 + 0.5))
	end,
	boutique = function(joueur, f)
		f.achat = HttpService:GenerateGUID(false)
		etapeFunnel(joueur, "Achat Robux", f.achat, ACHAT, 1)
	end,
	-- fenêtre d'achat Roblox refermée SANS acheter (un achat passe par le reçu : « achat »)
	fenetre = function(joueur, f, id)
		-- (produitParId ne connaît pas les game pass : 2X COINS à part)
		local p = type(id) == "number" and (C.produitParId(id) or id == C.ID_PRODUITS.X2_COINS and C.PRODUIT.X2_COINS) or nil
		if not p then return end
		f.achat = f.achat or HttpService:GenerateGUID(false)
		etapeFunnel(joueur, "Achat Robux", f.achat, ACHAT, 2, "Produit - " .. p.cle)
	end,
}
local function surMessage(joueur, quoi, valeur)
	local f = fiche(joueur)
	local minute = math.floor(os.clock() / 60)
	if f.minute ~= minute then f.minute, f.messages = minute, 0 end
	f.messages += 1
	if f.messages > 20 then return end
	local g = type(quoi) == "string" and MESSAGES[quoi]
	if g then g(joueur, f, valeur) end
end

---------------------------------------------------------------------------
-- BRANCHEMENT : c = { donnees, manche, estAdmin, dossierRemotes, classe }
---------------------------------------------------------------------------
function ST.init(c)
	ctx = c
	C = require(ReplicatedStorage:WaitForChild("LobbyCommun"))
	-- serveur de duel classé : ni lobby ni parcours normal, rien n'est compté
	actif = not (c.classe and c.classe.estServeurClasse)
	local r = Instance.new("RemoteEvent")
	r.Name = "Stats"
	r.OnServerEvent:Connect(function(joueur, quoi, valeur)
		if not actif or joueur.Parent ~= Players then return end
		local ok, err = pcall(surMessage, joueur, quoi, valeur)
		if not ok then warn("[STATS] message : " .. tostring(err)) end
	end)
	r.Parent = c.dossierRemotes
	if not actif then return end
	local function surArrivee(joueur)
		local ok, err = pcall(function() etape(joueur, fiche(joueur), 1) end)
		if not ok then warn("[STATS] arrivee : " .. tostring(err)) end
	end
	Players.PlayerAdded:Connect(surArrivee)
	for _, j in ipairs(Players:GetPlayers()) do surArrivee(j) end
	game:BindToClose(function() fermeture = true end)
end

return ST
