--[[
	SIX SHOTS — QUÊTES (ModuleScript, ServerScriptService.Quetes) — 2026-12-23
	Compte les quêtes du jour, de la semaine et des Sheriffs COMMON, et donne leurs récompenses. Catalogue, chiffres et dates :
	ReplicatedStorage.QuetesCommun. Branché par Economie (E.init) ; ses actions s'ajoutent à celles du menu (table A).
	Le client ne dit JAMAIS où il en est : seuls E.recompenseKill et E.finMatch font avancer (Qt.kill, Qt.partie).

	SAUVEGARDE d.quetes = {
		vj = n° du jour,     j = { { id, n, r }, x3 }, jb = true : bonus du jour pris,
		vs = n° de semaine,  s = { { id, n, r }, x3 }, sb = true : bonus de la semaine pris,
		a = { Frontier = 12 },  -- quêtes des Sheriffs COMMON
	}   (n = avancement, r = true : récompense prise)
	Une quête finie mais pas réclamée quand le jour (ou la semaine) change est PAYÉE toute seule : rien n'est jamais perdu.
	PUBLIÉ (attribut « Lobby », clé q) : { j, jb, jf, s, sb, sf, a } ; jf / sf = heure unix des prochaines quêtes ;
	a[arme] = avancement, -1 = Sheriff déjà à lui ; pas de a tant que le Sheriff de départ n'est pas choisi.
]]

local Players = game:GetService("Players")
local ReplicatedStorage = game:GetService("ReplicatedStorage")

local C = require(ReplicatedStorage:WaitForChild("LobbyCommun"))
local Q = require(ReplicatedStorage:WaitForChild("QuetesCommun"))

local Qt = {}
local ctx, E

-- (Studio) décalage en jours pour essayer le changement de jour / de semaine : action Test « quete », « jours|1 »
local decalage = 0
local function maintenant() return os.time() + decalage * 86400 end
local function entier(v) return math.max(0, math.floor(tonumber(v) or 0)) end
local function evt(joueur, t)
	if joueur and joueur.Parent then ctx.evt:FireClient(joueur, t) end
end

---------------------------------------------------------------------------
-- LES DEUX SÉRIES QUI CHANGENT : jour (« j ») et semaine (« s »)
---------------------------------------------------------------------------
local SERIES = {
	{ cle = "j", v = "vj", b = "jb", fin = "jf", numero = Q.jour, tirer = Q.duJour, expire = Q.finJour, bonus = Q.JOUR_BONUS },
	{ cle = "s", v = "vs", b = "sb", fin = "sf", numero = Q.semaine, tirer = Q.deLaSemaine, expire = Q.finSemaine, bonus = Q.SEMAINE_BONUS },
}
local PAR_CLE = { j = SERIES[1], s = SERIES[2] }

local function finie(e)
	local x = Q.PAR_ID[e.id]
	return x ~= nil and entier(e.n) >= x.but
end
local function toutesFinies(liste)
	for _, e in ipairs(liste) do
		if not finie(e) then return false end
	end
	return #liste > 0
end

-- (appelé par Economie.migrer, avant que le joueur soit prêt) remet seulement la forme de la sauvegarde d'aplomb
function Qt.migrer(d)
	if type(d.quetes) ~= "table" then d.quetes = {} end
	local q = d.quetes
	for _, se in ipairs(SERIES) do
		local propre = {}
		for _, e in ipairs(type(q[se.cle]) == "table" and q[se.cle] or {}) do
			if type(e) == "table" and type(e.id) == "string" then
				table.insert(propre, { id = e.id, n = entier(e.n), r = e.r == true or nil })
			end
		end
		q[se.cle], q[se.v], q[se.b] = propre, tonumber(q[se.v]), q[se.b] == true or nil
	end
	local a = {}
	for arme, n in pairs(type(q.a) == "table" and q.a or {}) do
		if Q.PAR_ARME[arme] then a[arme] = math.min(entier(n), Q.PAR_ARME[arme].but) end
	end
	q.a = a
end

local function payer(joueur, d, x, lignes)
	E.donner(joueur, d, { t = "pieces", n = x.pieces }, lignes)
	if x.xp > 0 then E.donner(joueur, d, { t = "xp", n = x.xp }, lignes) end
	return lignes
end

-- nouveau jour / nouvelle semaine : paie ce qui était fini, puis tire les suivantes. Renvoie true si quelque chose a changé.
local function rafraichir(joueur, d)
	local q, change = d.quetes, false
	for _, se in ipairs(SERIES) do
		local num = se.numero(maintenant())
		local tirage = se.tirer(num)
		if q[se.v] ~= num then
			local lignes = {}
			for _, e in ipairs(q[se.cle]) do
				if not e.r and finie(e) then payer(joueur, d, Q.PAR_ID[e.id], lignes) end
			end
			if not q[se.b] and toutesFinies(q[se.cle]) then E.donner(joueur, d, se.bonus, lignes) end
			local neuves = {}
			for i, x in ipairs(tirage) do neuves[i] = { id = x.id, n = 0 } end
			q[se.v], q[se.cle], q[se.b] = num, neuves, nil
			change = true
			if #lignes > 0 then evt(joueur, { t = "quetesPayees", lignes = lignes }) end
		else
			-- le catalogue a changé pendant la journée (mise à jour du jeu) : une quête disparue est remplacée
			for i, x in ipairs(tirage) do
				local e = q[se.cle][i]
				if not (e and Q.PAR_ID[e.id]) then
					q[se.cle][i] = { id = x.id, n = 0 }
					change = true
				end
			end
		end
	end
	return change
end

---------------------------------------------------------------------------
-- LES SHERIFFS COMMON
---------------------------------------------------------------------------
-- ce Sheriff a-t-il une quête pour ce joueur ? (jamais celui du départ ; rien tant qu'il n'a pas choisi)
local function armeOuverte(d, x)
	return type(d.starter) == "string" and C.estStarter(d.starter) and x.arme ~= d.starter and E.installe(x.arme)
end

---------------------------------------------------------------------------
-- AVANCER
---------------------------------------------------------------------------
-- gains = { kills = 1, tetes = 1... }. Ne publie pas : l'appelant (kill, fin de partie) le fait juste après.
local function avancer(joueur, d, gains)
	rafraichir(joueur, d)
	local q = d.quetes
	for _, se in ipairs(SERIES) do
		local avant = toutesFinies(q[se.cle])
		for _, e in ipairs(q[se.cle]) do
			local x = Q.PAR_ID[e.id]
			local g = x and gains[x.c]
			if g and e.n < x.but then
				e.n = math.min(x.but, e.n + g)
				if e.n >= x.but then evt(joueur, { t = "quete", g = se.cle, id = e.id }) end
			end
		end
		if not avant and toutesFinies(q[se.cle]) then evt(joueur, { t = "quete", g = se.b }) end
	end
	for _, x in ipairs(Q.ARMES) do
		local g = gains[x.c]
		local n = entier(q.a[x.arme])
		if g and n < x.but and armeOuverte(d, x) and not E.possede(d, x.arme) then
			q.a[x.arme] = math.min(x.but, n + g)
			if n + g >= x.but then evt(joueur, { t = "quete", g = "a", id = x.arme }) end
		end
	end
end

-- infos = { tete, couteau, glisse, serie } ; serie = kills sans mourir, CE kill compris
function Qt.kill(joueur, d, infos)
	local serie = entier(infos.serie)
	avancer(joueur, d, {
		kills = 1,
		tetes = infos.tete and 1 or nil,
		couteau = infos.couteau and 1 or nil,
		glisse = infos.glisse and 1 or nil,
		serie3 = (serie > 0 and serie % 3 == 0) and 1 or nil,
		serie5 = (serie > 0 and serie % 5 == 0) and 1 or nil,
	})
end

-- partie finie (assez de présence : Economie.finMatch). Le classé compte comme une partie, mais ni podium ni victoire : à deux,
-- on y serait toujours dans les 3 premiers.
function Qt.partie(joueur, d, rang, classe, victoire, kills)
	avancer(joueur, d, {
		parties = 1,
		podium = (not classe and rang <= 3 and entier(kills) > 0) and 1 or nil,
		victoires = (not classe and victoire) and 1 or nil,
	})
end

---------------------------------------------------------------------------
-- PUBLIER (Economie.publier)
---------------------------------------------------------------------------
function Qt.etat(d)
	local q = d.quetes
	local t = {}
	for _, se in ipairs(SERIES) do
		t[se.cle], t[se.b], t[se.fin] = q[se.cle], q[se.b], se.expire(maintenant())
	end
	if type(d.starter) == "string" and C.estStarter(d.starter) then
		t.a = {}
		for _, x in ipairs(Q.ARMES) do
			if armeOuverte(d, x) then t.a[x.arme] = E.possede(d, x.arme) and -1 or entier(q.a[x.arme]) end
		end
	end
	return t
end

---------------------------------------------------------------------------
-- RÉCLAMER
---------------------------------------------------------------------------
local function reclamerArme(joueur, d, x, lignes)
	if not (x and armeOuverte(d, x)) then return false, "?" end
	if E.possede(d, x.arme) then return false, "Already claimed" end
	if entier(d.quetes.a[x.arme]) < x.but then return false, "Finish this quest first" end
	E.donner(joueur, d, { t = "objet", id = x.arme }, lignes)
	return true
end
-- cle : « j » ou « s » ; i : 1 à 3, ou « bonus »
local function reclamerSerie(joueur, d, se, i, lignes)
	local q = d.quetes
	if i == "bonus" then
		if q[se.b] then return false, "Already claimed" end
		if not toutesFinies(q[se.cle]) then return false, "Finish this quest first" end
		q[se.b] = true
		E.donner(joueur, d, se.bonus, lignes)
		return true
	end
	local e = q[se.cle][tonumber(i) or 0]
	if not e then return false, "?" end
	if e.r then return false, "Already claimed" end
	if not finie(e) then return false, "Finish this quest first" end
	e.r = true
	payer(joueur, d, Q.PAR_ID[e.id], lignes)
	return true
end

local function brancherActions(A)
	-- groupe : « j », « s » (quoi = 1 à 3 ou « bonus ») ou « a » (quoi = id du Sheriff). Renvoie les lignes reçues.
	A.Quete = function(joueur, d, groupe, quoi, id)
		local change = rafraichir(joueur, d)
		local lignes = {}
		local ok, msg
		if groupe == "a" then
			ok, msg = reclamerArme(joueur, d, type(quoi) == "string" and Q.PAR_ARME[quoi] or nil, lignes)
		elseif type(groupe) == "string" and PAR_CLE[groupe] then
			-- (id = la quête qu'il voyait : minuit vient de passer, ce n'est plus la même ; l'ancienne a été payée toute seule)
			local e = d.quetes[groupe][tonumber(quoi) or 0]
			if e and id ~= nil and e.id ~= id then
				ok, msg = false, "New quests are here!"
			else
				ok, msg = reclamerSerie(joueur, d, PAR_CLE[groupe], quoi, lignes)
			end
		else
			return false, "?"
		end
		if ok or change then
			ctx.publier(joueur)
			ctx.sauvegarderAsync(joueur)
		end
		if not ok then return false, msg end
		return true, lignes
	end
end

---------------------------------------------------------------------------
-- ARRIVÉE, HORLOGE, TESTS
---------------------------------------------------------------------------
function Qt.surArrivee(joueur, d)
	if rafraichir(joueur, d) then ctx.sauvegarderAsync(joueur) end
	ctx.publier(joueur)
end

-- Studio seulement (Economie, action Test « quete ») : « j|2|99 » avancement d'une quête, « a|Frontier|39 », « jours|1 » avance
-- l'horloge des quêtes d'un jour, « zero » tout à zéro
function Qt.test(joueur, d, valeur)
	local a, b, n = string.match(tostring(valeur), "^(%w+)|?(%w*)|?(%d*)$")
	if a == "zero" then
		d.quetes = nil
		Qt.migrer(d)
	elseif a == "jours" then
		decalage += tonumber(b) or 0
	elseif a == "a" and Q.PAR_ARME[b] then
		d.quetes.a[b] = tonumber(n) or 0
	elseif PAR_CLE[a or ""] and d.quetes[a][tonumber(b) or 0] then
		d.quetes[a][tonumber(b)].n = tonumber(n) or 0
	else
		return false, "?"
	end
	rafraichir(joueur, d)
	return true
end

function Qt.init(contexte, economie, A)
	ctx, E = contexte, economie
	brancherActions(A)
	-- minuit (ou lundi) passe pendant qu'il joue : ses nouvelles quêtes arrivent dans la demi-minute
	task.spawn(function()
		while true do
			task.wait(20)
			for _, j in ipairs(Players:GetPlayers()) do
				local d = ctx.donnees[j]
				if d and type(d.quetes) == "table" and d.quetes.vj then
					local ok, change = pcall(rafraichir, j, d)
					if not ok then
						warn("[LOBBY] quêtes de " .. j.Name .. " : " .. tostring(change))
					elseif change then
						ctx.publier(j)
						ctx.sauvegarderAsync(j)
					end
				end
			end
		end
	end)
end

return Qt
