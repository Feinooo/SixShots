--[[
	SIX SHOTS — PANNEAU ADMIN, côté serveur (ModuleScript ServerScriptService.AdminLobby) — 2026-12-12, mission LOBBY v3
	Demande du user : « un panneau admin, genre give de gold, buy n'importe quelle boîte, donner n'importe quoi à
	n'importe qui, etc. ». Le panneau (StarterPlayerScripts.ClientLobby.Admin) envoie ses demandes ICI par la
	RemoteFunction ArenaRemotes.AdminPanneau (le nom « Admin » est déjà pris : RemoteEvent du mode invincible F2).

	SÉCURITÉ
	  - CHAQUE appel vérifie ctx.estAdmin(joueur) ICI (Studio, ou UserId dans CONFIG.ADMIN.IDS ; le MODE_TESTEUR ne
	    rend PAS admin). Sinon : refus, rien n'est fait.
	  - Types et bornes vérifiés (nombres entiers stricts, plafonds, ids qui existent dans le catalogue, joueur cible
	    présent), anti-rafale (8 appels / s par admin), rien n'est lu dans un attribut que le client peut écrire.
	  - Données : mêmes champs `d` et mêmes fonctions qu'Economie (E.donnerXp, E.ouvrir, E.reserverExemplaire,
	    E.connexion, E.annoncer, E.ecrireDonnees). On ne touche jamais aux données d'un joueur dont le chargement a
	    raté (ctx.chargeOk) : une écriture écraserait sa vraie sauvegarde.
	  - HOLLYQUILL (100 exemplaires) : le donner consomme un VRAI exemplaire (numéro écrit, annonce), échoue proprement
	    s'il n'en reste plus, un seul joueur à la fois, jamais retiré (le registre des 100 le lui rendrait). WYRMFIRE
	    (palier 50 premium seulement) : demande une confirmation (drapeau « confirme » envoyé après la question du
	    panneau « Only from Battle Pass tier 50. Give anyway? »).
	  - Chaque action : print("[ADMIN] ...") + historique des 60 dernières (qui, quoi, à qui, quand) montré au panneau.

	JOUEUR HORS LIGNE (par son UserId) : boîte aux lettres (DataStore « AdminCadeaux », « AdminCadeaux_STUDIO » dans
	Studio, en mémoire si Studio n'a pas accès aux DataStores ; clé = UserId ; UpdateAsync), appliquée à sa prochaine
	connexion par M.joueurCharge(joueur). Jamais donné deux fois : chaque cadeau a un id gardé dans d.adminRecus.

	ctx = { E = Economie, C = LobbyCommun, CONFIG, estAdmin, donnees, chargeOk, publier, sauvegarderAsync,
	        dossierRemotes, evt (RemoteEvent LobbyEvt, facultatif),
	        serveur = { etat, lancerMaintenant, finirMatch, choisirCarte, pauseBots } }  (docs/lobby_v3/admin)
]]

local Players = game:GetService("Players")
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local DataStoreService = game:GetService("DataStoreService")
local HttpService = game:GetService("HttpService")
local RunService = game:GetService("RunService")
local TextService = game:GetService("TextService")

local M = {}
local ctx, E, C
local STUDIO = RunService:IsStudio()

-- plafonds (par action)
local LIM = {
	PIECES = 1000000,          -- pièces données ou retirées en une fois
	SOLDE_MAX = 1000000000,    -- solde maximal d'un joueur
	XP = 100000,
	CAISSES = 50,
	OUVRIR = 5,                -- caisses ouvertes gratuitement d'un coup
	RP = 10000,
	MESSAGE = 150,             -- caractères d'un message à tout le serveur
	BOITE = 25,                -- cadeaux en attente pour un joueur hors ligne
	HISTORIQUE = 60,
	PAR_SECONDE = 8,           -- appels par seconde et par admin (le panneau en fait ~1 par clic + 1 toutes les 2 s)
	PAUSE_TOUS = 1.5,          -- s entre deux actions « EVERYONE »
	PAUSE_MESSAGE = 5,         -- s entre deux messages à tout le serveur
	RECUS = 60,                -- ids de cadeaux hors ligne gardés dans d.adminRecus
}

local boite            -- DataStore des cadeaux hors ligne
local reAnnonce        -- RemoteEvent ArenaRemotes.AdminAnnonce : message d'un admin à tout le serveur
local historique = {}  -- { { t, qui, quoi, cible } }, le plus récent d'abord
local appels = {}      -- [joueur] = heures des derniers appels (anti-rafale)
local dernierTous, dernierMessage, refusVus = {}, {}, {}
local dernierBoite = {} -- [admin] = heure du dernier accès à la boîte aux lettres (budget DataStore)

---------------------------------------------------------------------------
-- OUTILS
---------------------------------------------------------------------------
-- nombre ENTIER strict (pas de texte, pas de NaN ni d'infini) entre mini et maxi ; sinon nil
local function entier(v, mini, maxi)
	if type(v) ~= "number" or v ~= v or math.abs(v) == math.huge then return nil end
	if math.floor(v) ~= v or v < mini or v > maxi then return nil end
	return v
end
local function chaine(v, max)
	return type(v) == "string" and #v > 0 and #v <= (max or 40)
end
local function nomObjet(id)
	local o = C.OBJET[id]
	return o and string.upper(o.nom) or tostring(id)
end
-- le grand objectif du passe (WYRMFIRE) : ne s'obtient qu'au palier 50 premium
local function passeSeulement(id)
	local obj = C.PASSE and C.PASSE.OBJECTIF
	return (obj ~= nil and obj.id == id) or id == "Wyrmfire"
end
-- ses données sont-elles chargées pour de vrai ? (sinon on n'y touche pas : rien ne serait sauvegardé, ou pire)
local function chargeOk(j)
	return ctx.chargeOk ~= nil and ctx.chargeOk[j] == true and ctx.donnees[j] ~= nil
end

local function noter(admin, quoi, cible)
	local e = { t = os.time(), qui = admin and admin.Name or "mailbox", quoi = tostring(quoi), cible = tostring(cible or "") }
	table.insert(historique, 1, e)
	while #historique > LIM.HISTORIQUE do table.remove(historique) end
	print(string.format("[ADMIN] %s -> %s : %s", e.qui, e.cible, e.quoi))
end

-- message rapide chez un joueur (toast du lobby, visible aussi en match)
local function prevenir(j, texte)
	local re = ctx.evt or ctx.dossierRemotes:FindFirstChild("LobbyEvt")
	if re and j and j.Parent then re:FireClient(j, { t = "message", texte = texte }) end
end

local function tropVite(j)
	local t = os.clock()
	local h = appels[j] or {}
	appels[j] = h
	table.insert(h, t)
	while h[1] and t - h[1] > 1 do table.remove(h, 1) end
	return #h > LIM.PAR_SECONDE
end

local function cartes()
	local ok, l = pcall(function() return HttpService:JSONDecode(ReplicatedStorage:GetAttribute("CartesAdmin") or "[]") end)
	return (ok and type(l) == "table") and l or {}
end
local function carteValide(id)
	for _, c in ipairs(cartes()) do
		if type(c) == "table" and c.id == id then return c end
	end
	return nil
end

---------------------------------------------------------------------------
-- CE QUE LE PANNEAU SAIT DONNER
-- valider(a, b) -> true, a, b (normalisés) | false, message ; texte(a, b) -> description pour l'historique ;
-- appliquer(j, d, a, b) -> true, description, cadeau (texte montré au joueur ou nil) | false, message.
-- tous = permis pour EVERYONE ; horsLigne = permis pour un joueur hors ligne (boîte aux lettres).
---------------------------------------------------------------------------
local DEF = {}

DEF.pieces = { tous = true, horsLigne = true,
	valider = function(n)
		n = entier(n, -LIM.PIECES, LIM.PIECES)
		if not n or n == 0 then return false, "Coins: from -1,000,000 to 1,000,000 (not 0)" end
		return true, n
	end,
	texte = function(n) return (n > 0 and "+" or "") .. C.formater(n) .. " coins" end,
	appliquer = function(_, d, n)
		local avant = tonumber(d.pieces) or 0
		d.pieces = math.clamp(avant + n, 0, LIM.SOLDE_MAX)
		local delta = d.pieces - avant
		if delta == 0 then return false, n < 0 and "They have 0 coins" or "Coins already at the maximum" end
		return true, (delta > 0 and "+" or "") .. C.formater(delta) .. " coins",
			delta > 0 and C.texteRecompense({ t = "pieces", n = delta }) or nil
	end }

DEF.xp = { tous = true, horsLigne = true,
	valider = function(n)
		n = entier(n, 1, LIM.XP)
		if not n then return false, "XP: from 1 to 100,000" end
		return true, n
	end,
	texte = function(n) return "+" .. C.formater(n) .. " XP" end,
	appliquer = function(j, _, n)
		E.donnerXp(j, n) -- paliers passés, bonus du palier 50, bandeau « TIER UNLOCKED » chez lui
		local t = "+" .. C.formater(n) .. " XP"
		return true, t, t
	end }

DEF.palier = { tous = false, horsLigne = true,
	valider = function(n)
		n = entier(n, 1, C.PASSE.PALIERS_MAX)
		if not n then return false, "Tier: from 1 to " .. C.PASSE.PALIERS_MAX end
		return true, n
	end,
	texte = function(n) return "tier set to " .. n end,
	appliquer = function(_, d, n)
		d.niveau = n
		d.xp = 0
		return true, "tier set to " .. n
	end }

DEF.premium = { tous = true, horsLigne = true,
	valider = function(oui)
		if type(oui) ~= "boolean" then return false, "?" end
		return true, oui
	end,
	texte = function(oui) return oui and "premium pass ON" or "premium pass OFF" end,
	appliquer = function(_, d, oui)
		local avant = d.passe.premium == true
		if avant == oui then return false, oui and "Already premium" or "Not premium" end
		d.passe.premium = oui
		return true, oui and "premium pass ON" or "premium pass OFF", oui and "PREMIUM PASS" or nil
	end }

DEF.caisse = { tous = true, horsLigne = true,
	valider = function(id, n)
		if not (chaine(id) and C.CAISSE[id]) then return false, "Unknown crate" end
		n = entier(n, 1, LIM.CAISSES)
		if not n then return false, "Crates: from 1 to " .. LIM.CAISSES end
		return true, id, n
	end,
	texte = function(id, n) return "+" .. C.texteRecompense({ t = "caisse", id = id, n = n }) end,
	appliquer = function(_, d, id, n)
		d.caisses[id] = (tonumber(d.caisses[id]) or 0) + n
		local t = C.texteRecompense({ t = "caisse", id = id, n = n })
		return true, "+" .. t, t
	end }

DEF.objet = { tous = true, horsLigne = true,
	valider = function(id, confirme)
		local o = chaine(id) and C.OBJET[id]
		if not o then return false, "Unknown item" end
		if not E.installe(id) then return false, nomObjet(id) .. " is not installed in this game" end
		-- objet numéroté ou réservé au palier 50 premium : seulement après la question du panneau
		if (o.limite or passeSeulement(id)) and confirme ~= true then return false, "Confirm first" end
		return true, id, confirme == true
	end,
	texte = function(id) return "gave " .. nomObjet(id) end,
	appliquer = function(j, d, id)
		if E.possede(d, id) then return false, "Already owned" end
		local o = C.OBJET[id]
		if o.limite then
			-- un VRAI exemplaire numéroté (registre des 100, tous serveurs) : jamais un 101e
			local numero = E.reserverExemplaire(j)
			if not numero then return false, "No " .. nomObjet(id) .. " left (or the save is down): nothing given" end
			d.skins[id] = true
			d.exemplaires[id] = numero
			task.spawn(E.ecrireDonnees, j, d, false) -- écrit tout de suite (comme une caisse qui le donne)
			E.annoncer(j, id, numero)
			return true, "gave " .. nomObjet(id) .. " #" .. numero .. " / " .. C.NOEL.LIMITE, nomObjet(id)
		end
		d.skins[id] = true
		return true, "gave " .. nomObjet(id), nomObjet(id)
	end }

DEF.retirer = { tous = false, horsLigne = false,
	valider = function(id)
		local o = chaine(id) and C.OBJET[id]
		if not o then return false, "Unknown item" end
		if o.limite then return false, "Numbered copy: it can't be removed" end
		if id == ctx.CONFIG.SKIN_DEPART or id == C.COUTEAU_CLASSIC then return false, "Everyone has this one" end
		return true, id
	end,
	texte = function(id) return "removed " .. nomObjet(id) end,
	appliquer = function(j, d, id)
		if d.skins[id] ~= true then return false, "Not owned" end
		d.skins[id] = nil
		d.exemplaires[id] = nil
		-- s'il l'avait en main : retour au skin de départ / au couteau Classic (sauf mode testeur)
		if d.skin == id and not E.peutEquiperSheriff(j, d, id) then d.skin = ctx.CONFIG.SKIN_DEPART end
		if d.couteau == id and not E.estTesteur(j) then d.couteau = C.COUTEAU_CLASSIC end
		return true, "removed " .. nomObjet(id)
	end }

DEF.resetPasse = { tous = false, horsLigne = false,
	valider = function() return true end,
	texte = function() return "battle pass claims reset" end,
	appliquer = function(_, d)
		d.passe.rf, d.passe.rp = {}, {}
		return true, "battle pass claims reset"
	end }

DEF.jourSuivant = { tous = false, horsLigne = false,
	valider = function() return true end,
	texte = function() return "daily reward: next day" end,
	appliquer = function(j, d)
		d.connexion.date = "" -- comme si on était le lendemain : la récompense suivante tombe tout de suite
		E.connexion(j, d)
		return true, "daily reward: day " .. tostring(d.connexion.jour) .. " given"
	end }

DEF.jour = { tous = false, horsLigne = false,
	valider = function(n)
		n = entier(n, 1, #C.CONNEXION)
		if not n then return false, "Day: from 1 to " .. #C.CONNEXION end
		return true, n
	end,
	texte = function(n) return "daily reward: day " .. n end,
	appliquer = function(j, d, n)
		d.connexion.jour = n - 1
		d.connexion.date = ""
		E.connexion(j, d)
		return true, "daily reward: day " .. tostring(d.connexion.jour) .. " given"
	end }

DEF.rp = { tous = false, horsLigne = true,
	valider = function(n)
		n = entier(n, 0, LIM.RP)
		if not n then return false, "RP: from 0 to " .. C.formater(LIM.RP) end
		return true, n
	end,
	texte = function(n) return "ranked RP set to " .. C.formater(n) end,
	appliquer = function(_, d, n)
		d.classe.rp = n
		d.classe.best = math.max(tonumber(d.classe.best) or 0, n)
		d.rpClasse = n -- valeur du classement RANKED (comme Classe.finDuel)
		return true, "ranked RP set to " .. C.formater(n)
	end }

---------------------------------------------------------------------------
-- BOÎTE AUX LETTRES (joueur hors ligne)
---------------------------------------------------------------------------
local function nomDe(uid)
	local ok, nom = pcall(function() return Players:GetNameFromUserIdAsync(uid) end)
	if ok and type(nom) == "string" then return nom end
	return nil
end

-- au plus un accès à la boîte par seconde et par admin (les DataStores ont un budget par minute)
local function boiteTropVite(admin)
	if os.clock() - (dernierBoite[admin] or -99) < 1 then return true end
	dernierBoite[admin] = os.clock()
	return false
end

local function boiteLire(uid)
	if not boite then return nil end
	local ok, v = pcall(function() return boite:GetAsync(tostring(uid)) end)
	if not ok then return nil end
	return (type(v) == "table" and type(v.l) == "table") and v.l or {}
end

local function boiteAjouter(admin, uid, quoi, a, b)
	if not boite then return false, "Offline gifts are not available (DataStore)" end
	if boiteTropVite(admin) then return false, "Wait a second" end
	local nom = nomDe(uid)
	if not nom then return false, "No Roblox account with this ID" end
	local cadeau = { id = HttpService:GenerateGUID(false), q = quoi, a = a, b = b, par = admin.Name, t = os.time() }
	local plein = false
	local ok, err = pcall(function()
		boite:UpdateAsync(tostring(uid), function(v)
			plein = false
			v = type(v) == "table" and v or {}
			local l = type(v.l) == "table" and v.l or {}
			if #l >= LIM.BOITE then
				plein = true
				return nil
			end
			table.insert(l, cadeau)
			v.l = l
			return v
		end)
	end)
	if not ok then
		warn("[ADMIN] boîte " .. uid .. " : " .. tostring(err))
		return false, "Save problem, try again"
	end
	if plein then return false, nom .. " already has " .. LIM.BOITE .. " gifts waiting" end
	local desc = DEF[quoi].texte(a, b)
	noter(admin, desc .. " (offline, given at next join)", nom .. " #" .. uid)
	return true, desc .. "  ->  " .. nom .. " (offline: given at their next join)"
end

---------------------------------------------------------------------------
-- DONNER (un joueur, EVERYONE, ou hors ligne)
-- cible = "moi" | "tous" | UserId d'un joueur de ce serveur (nombre) | "hl<UserId>" (joueur hors ligne)
---------------------------------------------------------------------------
local function donner(admin, quoi, cible, a, b)
	local def = type(quoi) == "string" and DEF[quoi]
	if not def then return false, "?" end
	local okV, va, vb = def.valider(a, b)
	if not okV then return false, va end
	local o = quoi == "objet" and C.OBJET[va] or nil

	-- joueur hors ligne choisi par son UserId
	local hl = chaine(cible, 24) and string.match(cible, "^hl(%d+)$")
	if hl then
		local uid = entier(tonumber(hl), 1, 9e15)
		if not uid then return false, "Bad User ID" end
		if not def.horsLigne then return false, "Not for offline players: they must be on this server" end
		if o and o.limite then return false, "Numbered item: the player must be on this server" end
		-- il est sur ce serveur : donné tout de suite (dans Studio on passe quand même par la boîte, pour la tester)
		if Players:GetPlayerByUserId(uid) and not STUDIO then
			cible = uid
		else
			return boiteAjouter(admin, uid, quoi, va, vb)
		end
	end

	local liste, mode
	if cible == "moi" then
		liste, mode = { admin }, "un"
	elseif cible == "tous" then
		if not def.tous then return false, "Not for EVERYONE: pick one player" end
		if o and o.limite then return false, "Numbered item: one player at a time" end
		if os.clock() - (dernierTous[admin] or -99) < LIM.PAUSE_TOUS then return false, "Wait a second" end
		dernierTous[admin] = os.clock()
		liste, mode = Players:GetPlayers(), "tous"
	else
		local uid = entier(cible, -9e15, 9e15)
		local j = uid and uid ~= 0 and Players:GetPlayerByUserId(uid)
		if not j then return false, "This player is not on the server any more" end
		liste, mode = { j }, "un"
	end

	local nOk, nSaute, desc, erreur = 0, 0, nil, nil
	for _, j in ipairs(liste) do
		local d = ctx.donnees[j]
		if d and chargeOk(j) then
			local ok, r1, r2, r3 = pcall(def.appliquer, j, d, va, vb)
			if ok and r1 then
				nOk += 1
				desc = desc or r2
				ctx.publier(j)
				ctx.sauvegarderAsync(j)
				if r3 and j ~= admin then prevenir(j, "Admin gift: " .. r3) end
				if mode == "un" then noter(admin, r2, j.Name) end
			else
				nSaute += 1
				erreur = ok and r2 or "Error"
				if not ok then warn("[ADMIN] " .. quoi .. " : " .. tostring(r1)) end
			end
		else
			nSaute += 1
			erreur = "Their data did not load: nothing can be saved for them"
		end
	end
	if mode == "un" then
		if nOk == 0 then return false, tostring(erreur or "?") end
		return true, desc .. "  ->  " .. liste[1].Name
	end
	if nOk == 0 then return false, tostring(erreur or "Nobody") end
	noter(admin, desc .. " (" .. nOk .. " players" .. (nSaute > 0 and (", " .. nSaute .. " skipped") or "") .. ")", "EVERYONE")
	return true, desc .. "  ->  " .. nOk .. " players" .. (nSaute > 0 and ("  (" .. nSaute .. " skipped)") or "")
end

---------------------------------------------------------------------------
-- ÉTAT POUR LE PANNEAU
---------------------------------------------------------------------------
local function etatManche()
	local m = {
		etat = ReplicatedStorage:GetAttribute("Etat"), carte = ReplicatedStorage:GetAttribute("Carte"),
		fin = ReplicatedStorage:GetAttribute("Fin"), prets = ReplicatedStorage:GetAttribute("NbPrets"),
		pause = ReplicatedStorage:GetAttribute("BotsEnPause") == true,
	}
	local s = ctx.serveur
	if s and s.etat then
		local ok, e = pcall(s.etat)
		if ok and type(e) == "table" then
			m.prochaine = e.prochaine
			m.choix = e.choix
		end
	end
	m.branche = (s ~= nil and s.lancerMaintenant ~= nil) or nil -- les crochets de la boucle des manches sont-ils écrits ?
	return m
end

local function detail(j)
	local d = ctx.donnees[j]
	local r = { u = j.UserId, n = j.Name, dn = j.DisplayName, ok = chargeOk(j) or nil }
	if not d then return r end
	local inv = {}
	for _, o in ipairs(C.OBJETS) do
		if E.possede(d, o.id) then table.insert(inv, o.id) end
	end
	local cai = {}
	for id, n in pairs(d.caisses or {}) do
		if type(id) == "string" and tonumber(n) and n > 0 then cai[id] = n end
	end
	r.p = d.pieces
	r.niv = d.niveau
	r.xp = d.xp
	r.xpMax = (d.niveau < C.PASSE.PALIERS_MAX) and C.coutPalier(d.niveau) or C.ECO.XP_BONUS
	r.prem = (d.passe and d.passe.premium == true) or nil
	r.rp = d.classe and d.classe.rp or nil
	r.jour = d.connexion and d.connexion.jour or nil
	r.inv = inv
	r.cai = cai
	r.eqS = d.skin
	r.eqK = d.couteau
	return r
end

local function infos(admin, cible)
	local joueurs = {}
	for _, j in ipairs(Players:GetPlayers()) do
		local d = ctx.donnees[j]
		table.insert(joueurs, {
			u = j.UserId, n = j.Name, dn = j.DisplayName,
			p = d and d.pieces or nil, niv = d and d.niveau or nil,
			prem = (d and d.passe and d.passe.premium == true) or nil,
			arene = j:GetAttribute("EnArene") == true or nil,
			admin = ctx.estAdmin(j) or nil, ok = chargeOk(j) or nil,
		})
	end
	local histo = {}
	for i = 1, math.min(30, #historique) do histo[i] = historique[i] end
	local limite = E.limiteTest or C.NOEL.LIMITE
	local okO, ouverture = pcall(function() return E.classeOuverture and E.classeOuverture() or C.classeOuverture() end)
	local res = {
		joueurs = joueurs, historique = histo, manche = etatManche(),
		infos = {
			hl = math.max(0, limite - (tonumber(E.limite and E.limite.n) or 0)), hlMax = limite,
			noel = C.noelActif(), finNoel = C.finNoel(), testeur = ctx.CONFIG.MODE_TESTEUR == true,
			classe = okO and ouverture or nil, studio = STUDIO, boite = boite ~= nil,
		},
	}
	local j = (cible == "moi" and admin) or nil
	if not j then
		local uid = entier(cible, -9e15, 9e15)
		j = uid and uid ~= 0 and Players:GetPlayerByUserId(uid) or nil
	end
	if j then res.cible = detail(j) end
	return true, res
end

---------------------------------------------------------------------------
-- ACTIONS DU PANNEAU (RemoteFunction AdminPanneau) : A.<nom>(admin, ...) -> ok, résultat
---------------------------------------------------------------------------
local A = {}

A.infos = function(admin, cible)
	return infos(admin, cible)
end

A.donner = function(admin, quoi, cible, a, b)
	return donner(admin, quoi, cible, a, b)
end

-- boîte d'un joueur hors ligne : son nom + les cadeaux qui l'attendent
A.boite = function(admin, uid)
	uid = entier(uid, 1, 9e15)
	if not uid then return false, "Type a Roblox User ID (numbers only)" end
	if boiteTropVite(admin) then return false, "Wait a second" end
	local nom = nomDe(uid)
	if not nom then return false, "No Roblox account with this ID" end
	local l = boiteLire(uid)
	if not l then return false, "Offline gifts are not available (DataStore)" end
	local textes = {}
	for _, c in ipairs(l) do
		local def = type(c) == "table" and DEF[c.q]
		if def then
			local ok, t = pcall(def.texte, c.a, c.b)
			table.insert(textes, (ok and t or "?") .. "  (by " .. tostring(c.par) .. ")")
		end
	end
	return true, { u = uid, nom = nom, n = #l, liste = textes, ici = (Players:GetPlayerByUserId(uid) ~= nil and not STUDIO) or nil }
end

-- vide la boîte d'un joueur hors ligne (cadeaux annulés)
A.boiteVider = function(admin, uid)
	uid = entier(uid, 1, 9e15)
	if not uid or not boite then return false, "?" end
	if boiteTropVite(admin) then return false, "Wait a second" end
	local n = 0
	local ok = pcall(function()
		boite:UpdateAsync(tostring(uid), function(v)
			n = (type(v) == "table" and type(v.l) == "table") and #v.l or 0
			return { l = {} }
		end)
	end)
	if not ok then return false, "Save problem, try again" end
	noter(admin, "cancelled " .. n .. " offline gift(s)", "#" .. uid)
	return true, n .. " gift(s) cancelled"
end

-- ouvre n'importe quelle caisse GRATUITEMENT pour soi (vrai tirage, vraies chances ; un HOLLYQUILL qui sort est un
-- vrai exemplaire). Le panneau joue ensuite l'ouverture complète (Ouverture.jouer) avec les résultats.
A.ouvrir = function(admin, caisseId, n)
	local c = chaine(caisseId) and C.CAISSE[caisseId]
	if not c then return false, "Unknown crate" end
	n = entier(n, 1, LIM.OUVRIR)
	if not n then return false, "1 to " .. LIM.OUVRIR .. " crates" end
	if admin:GetAttribute("EnArene") then return false, "Go back to the lobby to open crates" end
	local d = ctx.donnees[admin]
	if not d or not chargeOk(admin) then return false, "Your data did not load" end
	local liste, noms = {}, {}
	for _ = 1, n do
		d.caisses[caisseId] = (tonumber(d.caisses[caisseId]) or 0) + 1
		local res = E.ouvrir(admin, d, caisseId)
		if not res then
			-- tirage impossible (rien ne peut sortir) : la caisse ajoutée est reprise
			d.caisses[caisseId] = math.max(0, (tonumber(d.caisses[caisseId]) or 1) - 1)
			break
		end
		table.insert(liste, res)
		table.insert(noms, nomObjet(res.id) .. (res.numero and (" #" .. res.numero) or "") .. (res.doublon and " (duplicate)" or ""))
	end
	if #liste == 0 then return false, "Nothing can drop from this crate right now" end
	ctx.publier(admin)
	noter(admin, "opened " .. #liste .. "x " .. c.nom .. " for free: " .. table.concat(noms, ", "), admin.Name)
	return true, liste
end

-- outils de manche (crochets écrits par le pilote dans ArenaServer : ctx.serveur)
A.manche = function(admin, quoi, val)
	local s = ctx.serveur or {}
	if quoi == "pause" then
		if type(val) ~= "boolean" then return false, "?" end
		if val and ReplicatedStorage:GetAttribute("Etat") ~= "Match" then return false, "Bots can only be paused during a match" end
		if s.pauseBots then
			s.pauseBots(val)
		else
			ReplicatedStorage:SetAttribute("BotsEnPause", val) -- secours si le crochet n'est pas encore écrit
		end
		noter(admin, val and "bots PAUSED (this match only)" or "bots ACTIVE", "SERVER")
		return true, val and "Bots paused (this match only)" or "Bots active again"
	elseif quoi == "lancer" then
		if not s.lancerMaintenant then return false, "Not connected yet (serveur.lancerMaintenant)" end
		local ok, msg = s.lancerMaintenant(admin)
		if ok then noter(admin, "start the match now", "SERVER") end
		return ok == true, tostring(msg or (ok and "Starting" or "?"))
	elseif quoi == "finir" then
		if not s.finirMatch then return false, "Not connected yet (serveur.finirMatch)" end
		local ok, msg = s.finirMatch()
		if ok then noter(admin, "ended the match", "SERVER") end
		return ok == true, tostring(msg or (ok and "Match ended" or "?"))
	elseif quoi == "carte" then
		if not s.choisirCarte then return false, "Not connected yet (serveur.choisirCarte)" end
		if val ~= "" and not (chaine(val) and carteValide(val)) then return false, "Unknown map" end
		local ok, msg = s.choisirCarte(val ~= "" and val or nil)
		if ok then noter(admin, val ~= "" and ("next map: " .. carteValide(val).nom) or "next map: vote", "SERVER") end
		return ok == true, tostring(msg or "?")
	end
	return false, "?"
end

-- message à tout le serveur (filtré par Roblox : c'est un texte écrit par quelqu'un et lu par les autres)
A.message = function(admin, texte)
	if type(texte) ~= "string" or #texte > 800 then return false, "?" end
	texte = string.gsub(texte, "%c", " ")
	texte = string.gsub(texte, "^%s+", "")
	texte = string.gsub(texte, "%s+$", "")
	local n = utf8.len(texte)
	if not n or n == 0 then return false, "Write a message first" end
	if n > LIM.MESSAGE then return false, "Too long (" .. LIM.MESSAGE .. " letters max)" end
	if os.clock() - (dernierMessage[admin] or -99) < LIM.PAUSE_MESSAGE then return false, "Wait a few seconds" end
	local okF, filtre = pcall(function()
		local r = TextService:FilterStringAsync(texte, admin.UserId, Enum.TextFilterContext.PublicChat)
		return r:GetNonChatStringForBroadcastAsync()
	end)
	if not okF or type(filtre) ~= "string" or filtre == "" then return false, "The message could not be checked, try again" end
	dernierMessage[admin] = os.clock()
	reAnnonce:FireAllClients({ texte = filtre })
	noter(admin, "message: " .. filtre, "EVERYONE")
	return true, "Message sent to everyone"
end

---------------------------------------------------------------------------
-- INIT (appelé par ArenaServer juste après LOBBY.E.init(ctxLobby))
---------------------------------------------------------------------------
function M.init(contexte)
	ctx = contexte
	E, C = ctx.E, ctx.C
	if not ctx.chargeOk then
		warn("[ADMIN] ctx.chargeOk manquant : le panneau refusera toute modification (à brancher par le pilote)")
	end
	-- boîte aux lettres : même séparation Studio / jeu publié que la sauvegarde (Economie)
	if E.enMemoire and E.memoire then
		boite = E.memoire()
	else
		local ok, s = pcall(function()
			return DataStoreService:GetDataStore(STUDIO and "AdminCadeaux_STUDIO" or "AdminCadeaux")
		end)
		boite = ok and s or nil
		if not ok then warn("[ADMIN] DataStore AdminCadeaux indisponible : " .. tostring(s)) end
	end

	-- (ne PAS toucher au RemoteEvent « Admin » d'ArenaServer : touches admin du match) ; réutilisés s'ils existent déjà
	local function remote(classe, nom)
		local r = ctx.dossierRemotes:FindFirstChild(nom)
		if r and r:IsA(classe) then return r end
		r = Instance.new(classe)
		r.Name = nom
		r.Parent = ctx.dossierRemotes
		return r
	end
	reAnnonce = remote("RemoteEvent", "AdminAnnonce")
	local rf = remote("RemoteFunction", "AdminPanneau")
	rf.OnServerInvoke = function(joueur, action, ...)
		-- 1) admin ? (vérifié ICI, à chaque appel)
		if not ctx.estAdmin(joueur) then
			if not refusVus[joueur] then
				refusVus[joueur] = true
				warn("[ADMIN] refusé : " .. joueur.Name .. " (" .. joueur.UserId .. ") n'est pas admin")
			end
			return false, "Not allowed"
		end
		-- 2) action connue, pas de rafale
		local f = type(action) == "string" and A[action]
		if not f then return false, "?" end
		if tropVite(joueur) then return false, "Slow down" end
		local ok, r1, r2 = pcall(f, joueur, ...)
		if not ok then
			warn("[ADMIN] " .. action .. " : " .. tostring(r1))
			return false, "Error"
		end
		return r1, r2
	end

	Players.PlayerRemoving:Connect(function(j)
		appels[j], dernierTous[j], dernierMessage[j], refusVus[j], dernierBoite[j] = nil, nil, nil, nil, nil
	end)
end

---------------------------------------------------------------------------
-- À LA CONNEXION (ArenaServer.surJoueur, une fois ses données chargées) : cadeaux hors ligne qui l'attendent
---------------------------------------------------------------------------
local function elaguer(recus)
	local l = {}
	for id, t in pairs(recus) do table.insert(l, { id = id, t = tonumber(t) or 0 }) end
	if #l <= LIM.RECUS then return end
	table.sort(l, function(a, b) return a.t > b.t end)
	for i = LIM.RECUS + 1, #l do recus[l[i].id] = nil end
end

function M.joueurCharge(joueur)
	if not ctx or not boite or not joueur.Parent or joueur.UserId <= 0 then return end
	local d = ctx.donnees[joueur]
	if not d or not chargeOk(joueur) then return end -- données pas chargées : la boîte garde tout pour la prochaine fois
	local cle = tostring(joueur.UserId)
	local okL, v = pcall(function() return boite:GetAsync(cle) end)
	if not okL or type(v) ~= "table" or type(v.l) ~= "table" or #v.l == 0 then return end
	if type(d.adminRecus) ~= "table" then d.adminRecus = {} end
	local faits, textes = {}, {}
	for _, cadeau in ipairs(v.l) do
		if type(cadeau) == "table" and type(cadeau.id) == "string" then
			faits[cadeau.id] = true
			if not d.adminRecus[cadeau.id] then
				d.adminRecus[cadeau.id] = os.time()
				local def = DEF[cadeau.q]
				local okV, va, vb = false, nil, nil
				if def and def.horsLigne then okV, va, vb = def.valider(cadeau.a, cadeau.b) end
				local o = cadeau.q == "objet" and okV and C.OBJET[va]
				if okV and not (o and o.limite) then
					local ok, r1, r2, r3 = pcall(def.appliquer, joueur, d, va, vb)
					if ok and r1 then
						noter(nil, "(offline gift from " .. tostring(cadeau.par) .. ") " .. tostring(r2), joueur.Name)
						if r3 then table.insert(textes, r3) end
					else
						warn("[ADMIN] cadeau hors ligne " .. tostring(cadeau.q) .. " pour " .. joueur.Name .. " : " .. tostring(ok and r2 or r1))
					end
				end
			end
		end
	end
	elaguer(d.adminRecus)
	ctx.publier(joueur)
	-- écrit d'abord ses données (avec d.adminRecus), PUIS vide la boîte : jamais perdu, jamais donné deux fois
	if not E.ecrireDonnees(joueur, d, false) then return end
	pcall(function()
		boite:UpdateAsync(cle, function(b)
			b = type(b) == "table" and b or {}
			local reste = {}
			for _, c in ipairs(type(b.l) == "table" and b.l or {}) do
				if not (type(c) == "table" and faits[c.id]) then table.insert(reste, c) end
			end
			b.l = reste
			return b
		end)
	end)
	if #textes > 0 then
		task.delay(6, function()
			for _, t in ipairs(textes) do
				prevenir(joueur, "Admin gift: " .. t)
				task.wait(2.6)
			end
		end)
	end
end

return M
