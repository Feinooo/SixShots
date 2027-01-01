--[[
	SIX SHOTS — PANNEAU ADMIN, côté serveur (ModuleScript ServerScriptService.AdminLobby) — 2026-12-12, mission LOBBY v3
	Demande du user : « un panneau admin, genre give de gold, buy n'importe quelle boîte, donner n'importe quoi à
	n'importe qui, etc. ». Le panneau (StarterPlayerScripts.ClientLobby.Admin) envoie ses demandes ICI par la
	RemoteFunction ArenaRemotes.AdminPanneau (le nom « Admin » est déjà pris : RemoteEvent du mode invincible).

	(2026-12-13, LOBBY v5, docs/lobby_v5/admin) demandes du user : « mets en français le panneau admin » et « je veux
	pouvoir réinitialiser ma progression dans le jeu : tu mets cette option dans mon panneau admin ».
	  - Toutes les réponses de ce module (ligne d'état, historique, infos) sont EN FRANÇAIS (le panneau est en français
	    pour tous les admins). Les termes du jeu (noms des caisses, rangs) passent par le dictionnaire français du jeu
	    (ReplicatedStorage.Traduction) ; les noms des skins et des maps restent tels quels. Les messages envoyés aux
	    JOUEURS (« Admin gift: ... ») restent en anglais : leur jeu les traduit dans leur langue.
	  - REMISE À ZÉRO DE LA PROGRESSION (A.resetPreparer puis A.reset avec le code reçu : deux temps, jamais par
	    erreur) : le profil redevient celui d'un NOUVEAU joueur. Ce qui est gardé et pourquoi : voir GARDER plus bas et
	    docs/lobby_v5/admin/COMPTE_RENDU.md. Sa propre progression partout ; celle d'un autre joueur seulement dans
	    Studio (profils de test : en jeu publié, un clic de trop effacerait pour de vrai les achats d'un joueur).
	  - « VOIR COMME UN JOUEUR NORMAL » (A.vueNormale) : attribut serveur VueNormale de l'admin, le temps de la session
	    (ni MODE_TESTEUR ni ADMIN.TOUT_DEBLOQUE pour ses skins : Economie.estTesteur le lit).
	  - Outils de test : luck (E.donnerLuck / E.retirerLuck de l'agent ÉCONOMIE), VIP de test (A.vip).

	SÉCURITÉ
	  - CHAQUE appel vérifie ctx.estAdmin(joueur) ICI (Studio, ou UserId dans CONFIG.ADMIN.IDS ; le MODE_TESTEUR ne
	    rend PAS admin). Sinon : refus, rien n'est fait.
	  - Types et bornes vérifiés (nombres entiers stricts, plafonds, ids qui existent dans le catalogue, joueur cible
	    présent), anti-rafale (8 appels / s par admin), rien n'est lu dans un attribut que le client peut écrire (les
	    attributs VueNormale / VIP lus ici sont posés par le serveur : ceux qu'un client poserait restent chez lui).
	  - Données : mêmes champs `d` et mêmes fonctions qu'Economie (E.donnerXp, E.ouvrir, E.migrer, E.connexion,
	    E.ecrireDonnees). On ne touche jamais aux données d'un joueur dont le chargement a raté (ctx.chargeOk) : une
	    écriture écraserait sa vraie sauvegarde.
	  - HOLLYQUILL (skin d'événement numéroté) : (2026-12-22, décision du user, remplace celle du 2026-12-12) DONNÉ à un
	    joueur par le panneau, il a un VRAI numéro et compte dans les 100 (refusé s'il n'en reste plus) ; pour un ADMIN
	    (donné à soi-même, caisse, OPEN FREE), c'est un #000, hors des 100. Retirer : d'abord ses exemplaires #000 ou
	    sans numéro ; sinon le vrai, et son numéro retourne dans le stock. Une remise à zéro garde les vrais numéros.
	    WYRMFIRE (palier 50 premium seulement) : demande une confirmation.
	  - Chaque action : print("[ADMIN] ...") + historique des 60 dernières (qui, quoi, à qui, quand) montré au panneau.

	JOUEUR HORS LIGNE (par son UserId) : boîte aux lettres (DataStore « AdminCadeaux », « AdminCadeaux_STUDIO » dans
	Studio, en mémoire si Studio n'a pas accès aux DataStores ; clé = UserId ; UpdateAsync), appliquée à sa prochaine
	connexion par M.joueurCharge(joueur). Jamais donné deux fois : chaque cadeau a un id gardé dans d.adminRecus.

	ctx = { E = Economie, C = LobbyCommun, CONFIG, estAdmin, donnees, chargeOk, publier, sauvegarderAsync,
	        dossierRemotes, evt (RemoteEvent LobbyEvt, facultatif),
	        ordonnes (OrderedDataStores des top 100, facultatif), classementsEcrits (facultatif), classe (module Classe, facultatif),
	        serveur = { etat, lancerMaintenant, finirMatch, choisirCarte, pauseBots } }  (docs/lobby_v3/admin, docs/lobby_v5/admin)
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
	RESERVE = 300,             -- (2026-12-23) protection invisible : demandes d'avance par admin (aucun clic d'humain refusé)
	PAR_SECONDE = 60,          -- ... et ce qui se remplit par seconde
	TOURS_MAX = 40,            -- demandes qui attendent leur tour au plus (TOUT LE MONDE, boîte hors ligne)
	PAUSE_TOUS = 1.5,          -- s entre deux actions « TOUT LE MONDE »
	PAUSE_MESSAGE = 5,         -- s entre deux messages à tout le serveur
	RECUS = 60,                -- ids de cadeaux hors ligne gardés dans d.adminRecus
	LUCK_DUREE_MAX = 30 * 86400, -- luck temporaire donnée par l'admin : 30 jours au plus
	RESET_VALIDITE = 120,      -- s pendant lesquelles le code de confirmation d'une remise à zéro reste bon
	RESET_PAUSE = 10,          -- s entre deux remises à zéro par le même admin
}

-- (2026-12-13, LOBBY v5) noms des 9 top 100 (OrderedDataStore, clé = UserId) : SECOURS si ArenaServer ne passe pas
-- ctx.ordonnes (mêmes noms que CLASSEMENTS dans ArenaServer)
local STORES_CLASSEMENTS = { "SS_Kills_v2", "SS_MeilleureSerie_v2", "SS_MeilleureSuite_v2", "SS_Victoires_v2", "SS_Classe_v2",
	"SS_ClasseKills_v2", "SS_ClasseSerie_v2", "SS_ClasseVictoires_v2", "SS_ClasseSuite_v2" }

local boite            -- DataStore des cadeaux hors ligne
local reAnnonce        -- RemoteEvent ArenaRemotes.AdminAnnonce : message d'un admin à tout le serveur
local historique = {}  -- { { t, qui, quoi, cible } }, le plus récent d'abord
local appels = {}      -- [joueur] = heures des derniers appels (anti-rafale)
local dernierTous, dernierMessage, refusVus = {}, {}, {}
local dernierBoite = {} -- [admin] = heure du dernier accès à la boîte aux lettres (budget DataStore)
local resets = {}      -- [admin] = { code, cible = Player, t } : remise à zéro préparée, en attente de confirmation
local dernierReset = {} -- [admin] = heure de sa dernière remise à zéro
local vipTest = {}     -- [joueur] = true | false : VIP DE TEST (sans toucher au vrai game pass) ; nil = le vrai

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

-- termes du jeu en français (dictionnaire du jeu ; chargé à la 1re demande, jamais au démarrage du serveur)
local Tr = nil
local function fr(texte)
	if Tr == nil then
		local ok, mod = pcall(function() return require(ReplicatedStorage:WaitForChild("Traduction", 5)) end)
		Tr = (ok and type(mod) == "table") and mod or false
	end
	if not Tr then return texte end
	local ok, res = pcall(Tr.traduire, texte, "fr")
	return (ok and type(res) == "string") and res or texte
end
-- nombre à la française : « 2 500 », « -1 000 », « 1,5 »
local function nb(n)
	n = tonumber(n) or 0
	if n ~= math.floor(n) then return (string.gsub(string.format("%.2f", n), "0+$", ""):gsub("%.$", ""):gsub("%.", ",")) end
	return (string.gsub(C.formater(n), ",", " "))
end
local function pluriel(n, mot)
	return nb(n) .. " " .. mot .. ((math.abs(tonumber(n) or 0) >= 2) and "s" or "")
end
-- durée lisible : « 5 min », « 2 h », « 3 j 4 h », « permanente »
local function frDuree(s)
	if s == "perm" then return "permanente" end
	s = math.max(0, math.floor(tonumber(s) or 0))
	local j, h, m = s // 86400, (s % 86400) // 3600, (s % 3600) // 60
	if j > 0 then return j .. " j" .. (h > 0 and (" " .. h .. " h") or "") end
	if h > 0 then return h .. " h" .. (m > 0 and (" " .. string.format("%02d", m) .. " min") or "") end
	return math.max(1, m) .. " min"
end
local function nomCaisse(id)
	local c = C.CAISSE[id]
	return c and fr(c.nom) or tostring(id)
end
-- texte français d'une récompense (« 2 500 pièces », « +750 XP », « 5 x CAISSE DE PRIME », « GAIA »)
local function frRecompense(r)
	if type(r) ~= "table" then return "?" end
	if r.t == "pieces" then return pluriel(r.n, "pièce") end
	if r.t == "xp" then return "+" .. nb(r.n) .. " XP" end
	if r.t == "caisse" then return ((r.n or 1) > 1 and (nb(r.n) .. " x ") or "") .. nomCaisse(r.id) end
	if r.t == "objet" then
		local o = C.OBJET[r.id]
		return o and string.upper(o.nom) or tostring(r.id)
	end
	if r.t == "lot" then
		local l = {}
		for _, x in ipairs(r.liste or {}) do table.insert(l, frRecompense(x)) end
		return table.concat(l, " + ")
	end
	return "?"
end
-- un skin ou un LOT (« GAIA », « 2 500 pièces », « CAISSE DE PRIME ») : historique des ouvertures
local function nomObjet(id)
	local o = C.OBJET[id]
	-- (2027-01-01, mission BUNDLES) un Sheriff et son couteau assorti portent le même nom : on dit lequel
	if o then return string.upper(o.nom) .. (C.paireDe(id) and (o.type == "couteau" and " (COUTEAU)" or " (SHERIFF)") or "") end
	local l = C.LOT[id]
	return l and frRecompense(l.r) or tostring(id)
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

-- réponses des crochets de la boucle des manches (ArenaServer, en anglais) -> français
local MANCHE_FR = {
	{ "^Match starts now %(no vote%)$", "Le match commence maintenant (sans vote)" },
	{ "^Match starts now$", "Le match commence maintenant" },
	{ "^Not enough players ready %((%d+) / (%d+)%)$", "Pas assez de joueurs prêts (%1 / %2)" },
	{ "^A match is already running$", "Un match est déjà en cours" },
	{ "^No match running$", "Aucun match en cours" },
	{ "^Match ended$", "Match terminé" },
	{ "^Next map: vote$", "Prochaine map : au vote" },
	{ "^Unknown map$", "Map inconnue" },
	{ "^Next match: (.+)$", "Prochain match : %1" },
	{ "^(.+) starts now$", "%1 commence maintenant" },
}
local function frManche(msg)
	msg = tostring(msg or "")
	for _, m in ipairs(MANCHE_FR) do
		local res, n = string.gsub(msg, m[1], m[2])
		if n > 0 then return res end
	end
	return msg
end

-- (2026-12-23) ADMINS NOMMÉS PAR LE USER (voir plus bas « ADMINS ») : magasins, et lignes du journal pas encore écrites
local Adm = { magasin = nil, journal = nil, lu = false, aEcrire = {}, tous = {}, tousLu = -99 }

local function noter(admin, quoi, cible)
	local e = { t = os.time(), qui = admin and admin.Name or "boîte aux lettres", quoi = tostring(quoi), cible = tostring(cible or "") }
	table.insert(Adm.aEcrire, e) -- (2026-12-23) journal gardé, lisible de tous les serveurs
	table.insert(historique, 1, e)
	while #historique > LIM.HISTORIQUE do table.remove(historique) end
	print(string.format("[ADMIN] %s -> %s : %s", e.qui, e.cible, e.quoi))
end

-- message rapide chez un joueur (toast du lobby, visible aussi en match) : EN ANGLAIS (traduit par son jeu)
local function prevenir(j, texte)
	local re = ctx.evt or ctx.dossierRemotes:FindFirstChild("LobbyEvt")
	if re and j and j.Parent then re:FireClient(j, { t = "message", texte = texte }) end
end

local function tropVite(j)
	local t = os.clock()
	local h = appels[j] or { n = LIM.RESERVE, t = t }
	appels[j] = h
	h.n = math.min(LIM.RESERVE, h.n + (t - h.t) * LIM.PAR_SECONDE)
	h.t = t
	if h.n < 1 then return true end
	h.n -= 1
	return false
end

-- (2026-12-23, demande du user) une pause entre deux demandes ne REFUSE plus le clic : la demande attend son tour, dans
-- l'ordre des clics. table = heure du dernier tour par admin ; false = file pleine (un programme, pas un humain)
local function attendreTour(tours, admin, pause)
	local maintenant = os.clock()
	local tour = math.max(maintenant, (tours[admin] or -99) + pause)
	if tour - maintenant > pause * LIM.TOURS_MAX then return false end
	tours[admin] = tour
	if tour > maintenant then task.wait(tour - maintenant) end
	return ctx.estAdmin(admin) == true -- (retiré des admins pendant l'attente : ses demandes en file ne passent plus)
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

-- LUCK (agent ÉCONOMIE, docs/lobby_v5/economie/API.md) : branchée seulement si ses fonctions existent
local function luckBranchee() return type(E.donnerLuck) == "function" end
local function luckMax() return (C.LUCK and tonumber(C.LUCK.MAX)) or 2 end
-- luck active d'un joueur (le plus fort du permanent et du temporaire en cours) ; 1 = aucune
local function luckActive(d)
	if type(d) ~= "table" or type(d.luck) ~= "table" then return 1 end
	if type(C.luckActive) == "function" then
		local ok, m = pcall(C.luckActive, d.luck, os.time())
		if ok and tonumber(m) then return tonumber(m) end
	end
	local l, m = d.luck, 1
	if tonumber(l.perm) then m = math.max(m, l.perm) end
	if tonumber(l.temp) and tonumber(l.fin) and l.fin > os.time() then m = math.max(m, l.temp) end
	return m
end

---------------------------------------------------------------------------
-- CE QUE LE PANNEAU SAIT DONNER
-- valider(a, b) -> true, a, b (normalisés) | false, message ; texte(a, b) -> description pour l'historique ;
-- appliquer(j, d, a, b) -> true, description, cadeau (texte ANGLAIS montré au joueur, ou nil) | false, message.
-- tous = permis pour TOUT LE MONDE ; horsLigne = permis pour un joueur hors ligne (boîte aux lettres).
---------------------------------------------------------------------------
local DEF = {}

DEF.pieces = { tous = true, horsLigne = true,
	valider = function(n)
		n = entier(n, -LIM.PIECES, LIM.PIECES)
		if not n or n == 0 then return false, "Pièces : de -1 000 000 à 1 000 000 (pas 0)" end
		return true, n
	end,
	texte = function(n) return (n > 0 and "+" or "") .. pluriel(n, "pièce") end,
	appliquer = function(_, d, n)
		local avant = tonumber(d.pieces) or 0
		d.pieces = math.clamp(avant + n, 0, LIM.SOLDE_MAX)
		local delta = d.pieces - avant
		if delta == 0 then return false, n < 0 and "Il a déjà 0 pièce" or "Pièces déjà au maximum" end
		return true, (delta > 0 and "+" or "") .. pluriel(delta, "pièce"),
			delta > 0 and C.texteRecompense({ t = "pieces", n = delta }) or nil
	end }

DEF.xp = { tous = true, horsLigne = true,
	valider = function(n)
		n = entier(n, 1, LIM.XP)
		if not n then return false, "XP : de 1 à 100 000" end
		return true, n
	end,
	texte = function(n) return "+" .. nb(n) .. " XP" end,
	appliquer = function(j, _, n)
		E.donnerXp(j, n) -- paliers passés, bonus du palier 50, bandeau « TIER UNLOCKED » chez lui
		return true, "+" .. nb(n) .. " XP", "+" .. C.formater(n) .. " XP"
	end }

DEF.palier = { tous = false, horsLigne = true,
	valider = function(n)
		n = entier(n, 1, C.PASSE.PALIERS_MAX)
		if not n then return false, "Palier : de 1 à " .. C.PASSE.PALIERS_MAX end
		return true, n
	end,
	texte = function(n) return "palier mis à " .. n end,
	appliquer = function(_, d, n)
		d.niveau = n
		d.xp = 0
		return true, "palier mis à " .. n
	end }

DEF.premium = { tous = true, horsLigne = true,
	valider = function(oui)
		if type(oui) ~= "boolean" then return false, "Demande invalide" end
		return true, oui
	end,
	texte = function(oui) return oui and "passe premium ACTIVÉ" or "passe premium RETIRÉ" end,
	appliquer = function(_, d, oui)
		local avant = d.passe.premium == true
		if avant == oui then return false, oui and "Déjà premium" or "Pas premium" end
		d.passe.premium = oui
		return true, oui and "passe premium ACTIVÉ" or "passe premium RETIRÉ", oui and "PREMIUM PASS" or nil
	end }

DEF.caisse = { tous = true, horsLigne = true,
	valider = function(id, n)
		if not (chaine(id) and C.CAISSE[id]) then return false, "Caisse inconnue" end
		n = entier(n, 1, LIM.CAISSES)
		if not n then return false, "Caisses : de 1 à " .. LIM.CAISSES end
		return true, id, n
	end,
	texte = function(id, n) return "+" .. frRecompense({ t = "caisse", id = id, n = n }) end,
	appliquer = function(_, d, id, n)
		d.caisses[id] = (tonumber(d.caisses[id]) or 0) + n
		return true, "+" .. frRecompense({ t = "caisse", id = id, n = n }), C.texteRecompense({ t = "caisse", id = id, n = n })
	end }

DEF.objet = { tous = true, horsLigne = true,
	valider = function(id, confirme)
		local o = chaine(id) and C.OBJET[id]
		if not o then return false, "Objet inconnu" end
		if not E.installe(id) then return false, nomObjet(id) .. " n'est pas installé dans ce jeu" end
		if not E.sorti(id) then return false, nomObjet(id) .. " n'est pas encore sorti : personne ne peut l'avoir avant sa date" end -- (2026-12-31)
		-- objet numéroté ou réservé au palier 50 premium : seulement après la question du panneau
		if (o.limite or passeSeulement(id)) and confirme ~= true then return false, "Confirme d'abord" end
		return true, id, confirme == true
	end,
	texte = function(id) return "donné : " .. nomObjet(id) end,
	appliquer = function(j, d, id)
		local o = C.OBJET[id]
		local g = C.partiePrincipale(id)
		local deja = E.possede(d, id)
		-- (2026-12-19, DOUBLONS ET ÉCHANGES) déjà à lui : un exemplaire EN PLUS (doublon), si ça s'échange
		if deja and not C.echangeable(g, id) then return false, "Déjà possédé (ne s'échange pas : pas de doublon)" end
		-- (2026-12-22, décision du user) skin d'événement : un VRAI numéro (un des 100) pour un joueur, #000 pour un admin
		local numero = nil
		if o.limite then
			numero = E.numeroZero(j) and 0 or E.reserverExemplaire(j, d)
			if not numero then return false, "Rien n'est donné : il ne reste plus d'exemplaire de " .. nomObjet(id) .. " (ou la sauvegarde ne répond pas)" end
		end
		-- (2026-12-19) un bundle : son Sheriff ET son couteau (même numéro)
		E.ajouterUn(d, g, id, numero)
		if g == "S" and C.partieExiste("K", id) then E.ajouterUn(d, "K", id, numero) end
		local num = numero and (" " .. C.texteNumero(numero)) or ""
		if deja then
			return true, "doublon donné : " .. nomObjet(id) .. num .. " (x" .. E.nombre(d, g, id) .. ")", string.upper(C.nomPrecis(id)) .. num
		end
		return true, "donné : " .. nomObjet(id) .. num, string.upper(C.nomPrecis(id)) .. num
	end }

DEF.retirer = { tous = false, horsLigne = false,
	valider = function(id)
		local o = chaine(id) and C.OBJET[id]
		if not o then return false, "Objet inconnu" end
		if id == ctx.CONFIG.SKIN_DEPART or id == C.COUTEAU_CLASSIC then return false, "Tout le monde a celui-là" end
		return true, id
	end,
	texte = function(id) return "retiré : " .. nomObjet(id) end,
	appliquer = function(j, d, id)
		-- (2026-12-19, DOUBLONS ET ÉCHANGES) retire TOUS ses exemplaires SANS numéro (Sheriff, doublons, couteau d'un
		-- bundle). (2026-12-22) + les #000 (exemplaires d'admin)
		local retires, rendus = 0, {}
		for _, g in ipairs({ "S", "K" }) do
			if C.partieExiste(g, id) then
				while E.retirerUn(d, g, id, nil) or E.retirerUn(d, g, id, 0) do retires += 1 end
			end
		end
		-- (2026-12-22) il n'a que de VRAIS exemplaires : ceux pris au registre à SON nom et encore entiers (Sheriff et
		-- couteau) sont retirés, leur numéro retourne dans le stock ; un numéro reçu dans un échange reste à lui
		if retires == 0 and C.OBJET[id].limite then
			local aLui = E.numerosDuRegistre(j.UserId)
			for _, n in ipairs(E.numeros(d, "S", id)) do
				if table.find(aLui, n) and (not C.partieExiste("K", id) or table.find(E.numeros(d, "K", id), n)) then
					E.retirerUn(d, "S", id, n)
					E.retirerUn(d, "K", id, n)
					retires += 1
					table.insert(rendus, C.texteNumero(n))
					if type(d.numerosARendre) ~= "table" then d.numerosARendre = {} end
					table.insert(d.numerosARendre, n)
				end
			end
			if #rendus > 0 then task.spawn(E.rendreNumeros, j, d) end
		end
		if retires == 0 then
			if d.exemplaires[id] then
				return false, "Exemplaire " .. C.texteNumero(d.exemplaires[id]) .. " reçu dans un échange : impossible de le retirer"
			end
			return false, "Pas possédé"
		end
		-- s'il l'avait en main : retour au skin de départ / au couteau Classic (sauf mode testeur)
		if d.skin == id and not E.peutEquiperSheriff(j, d, id) then d.skin = ctx.CONFIG.SKIN_DEPART end
		if d.couteau == id and not E.estTesteur(j) and not E.possedeCouteau(d, id) then d.couteau = C.COUTEAU_CLASSIC end
		-- (2026-12-13, LOBBY v5) retirer la BASE d'un skin peut rendre une de ses couleurs équipée inéquipable (ÉCONOMIE)
		if type(E.verifierEquipement) == "function" then pcall(E.verifierEquipement, j, d) end
		if #rendus > 0 then return true, "retiré : " .. nomObjet(id) .. " " .. table.concat(rendus, ", ") .. " (remis dans le stock)" end
		return true, "retiré : " .. nomObjet(id) .. (retires > 1 and (" (" .. retires .. " exemplaires)") or "")
	end }

DEF.resetPasse = { tous = false, horsLigne = false,
	valider = function() return true end,
	texte = function() return "récompenses du passe à réclamer de nouveau" end,
	appliquer = function(_, d)
		d.passe.rf, d.passe.rp = {}, {}
		return true, "récompenses du passe à réclamer de nouveau"
	end }

DEF.jourSuivant = { tous = false, horsLigne = false,
	valider = function() return true end,
	texte = function() return "cadeau du jour : jour suivant" end,
	appliquer = function(j, d)
		d.connexion.date = "" -- comme si on était le lendemain : la récompense suivante tombe tout de suite
		E.connexion(j, d)
		return true, "cadeau du jour : jour " .. tostring(d.connexion.jour) .. " donné"
	end }

DEF.jour = { tous = false, horsLigne = false,
	valider = function(n)
		n = entier(n, 1, #C.CONNEXION)
		if not n then return false, "Jour : de 1 à " .. #C.CONNEXION end
		return true, n
	end,
	texte = function(n) return "cadeau du jour : jour " .. n end,
	appliquer = function(j, d, n)
		d.connexion.jour = n - 1
		d.connexion.date = ""
		E.connexion(j, d)
		return true, "cadeau du jour : jour " .. tostring(d.connexion.jour) .. " donné"
	end }

DEF.rp = { tous = false, horsLigne = true,
	valider = function(n)
		n = entier(n, 0, LIM.RP)
		if not n then return false, "RP : de 0 à " .. nb(LIM.RP) end
		return true, n
	end,
	texte = function(n) return "RP du classé mis à " .. nb(n) end,
	appliquer = function(_, d, n)
		d.classe.rp = n
		d.classe.best = math.max(tonumber(d.classe.best) or 0, n)
		d.rpClasse = n -- valeur du classement RANKED (comme Classe.finDuel)
		return true, "RP du classé mis à " .. nb(n)
	end }

-- (2026-12-13, LOBBY v5) LUCK de test : mult (plus que x1, au plus C.LUCK.MAX), duree en secondes (30 s à 30 jours ;
-- une temporaire donnée ici REMPLACE la temporaire en cours et commence maintenant) ou "perm" (remplace la
-- permanente). E.donnerLuck (agent ÉCONOMIE, docs/lobby_v5/economie/API.md) : publie, sauvegarde, prévient le joueur.
DEF.luck = { tous = true, horsLigne = true,
	valider = function(mult, duree)
		if not luckBranchee() then return false, "La luck n'est pas encore branchée (E.donnerLuck manque dans Economie)" end
		if type(mult) ~= "number" or mult ~= mult or math.abs(mult) == math.huge then return false, "Multiplicateur invalide" end
		mult = math.floor(mult * 100 + 0.5) / 100
		if mult <= 1 or mult > luckMax() then return false, "Multiplicateur : plus que x1 et au plus x" .. nb(luckMax()) end
		if duree ~= "perm" then
			duree = entier(duree, 30, LIM.LUCK_DUREE_MAX)
			if not duree then return false, "Durée : de 30 secondes à 30 jours, ou permanente" end
		end
		return true, mult, duree
	end,
	texte = function(mult, duree) return "luck x" .. nb(mult) .. " (" .. frDuree(duree) .. ")" end,
	appliquer = function(j, d, mult, duree)
		local ok, r, msg = pcall(E.donnerLuck, j, d, mult, duree)
		if not ok then
			warn("[ADMIN] E.donnerLuck : " .. tostring(r))
			return false, "Erreur de la luck (voir la sortie du serveur)"
		end
		if r == false then return false, "Luck refusée par l'économie (" .. tostring(msg or "?") .. ")" end
		-- pas de message « Admin gift » : E.donnerLuck prévient déjà le joueur (événement « luck », raison « admin »)
		return true, "luck x" .. nb(mult) .. " (" .. frDuree(duree) .. ")"
	end }

DEF.retirerLuck = { tous = true, horsLigne = false,
	valider = function()
		if type(E.retirerLuck) ~= "function" then return false, "Retirer la luck n'est pas encore branché (E.retirerLuck manque)" end
		return true
	end,
	texte = function() return "luck retirée" end,
	appliquer = function(j, d)
		local l = type(d.luck) == "table" and d.luck or {}
		if luckActive(d) <= 1 and not tonumber(l.perm) and not tonumber(l.temp) then return false, "Aucune luck à retirer" end
		local ok, r, msg = pcall(E.retirerLuck, j, d) -- quoi = nil : la permanente ET la temporaire
		if not ok then
			warn("[ADMIN] E.retirerLuck : " .. tostring(r))
			return false, "Erreur de la luck (voir la sortie du serveur)"
		end
		if r == false then return false, "Luck : rien n'a été retiré (" .. tostring(msg or "?") .. ")" end
		return true, "luck retirée (permanente et temporaire)"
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
	return not attendreTour(dernierBoite, admin, 1)
end

local function boiteLire(uid)
	if not boite then return nil end
	local ok, v = pcall(function() return boite:GetAsync(tostring(uid)) end)
	if not ok then return nil end
	return (type(v) == "table" and type(v.l) == "table") and v.l or {}
end

local function boiteAjouter(admin, uid, quoi, a, b)
	if not boite then return false, "Les cadeaux hors ligne ne marchent pas ici (DataStore indisponible)" end
	if boiteTropVite(admin) then return false, "Réessaie" end
	local nom = nomDe(uid)
	if not nom then return false, "Aucun compte Roblox avec cet ID" end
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
		return false, "Problème de sauvegarde, réessaie"
	end
	if plein then return false, nom .. " a déjà " .. LIM.BOITE .. " cadeaux en attente" end
	local desc = DEF[quoi].texte(a, b)
	noter(admin, desc .. " (hors ligne, donné à sa prochaine connexion)", nom .. " #" .. uid)
	return true, desc .. "  ->  " .. nom .. " (hors ligne : donné à sa prochaine connexion)"
end

---------------------------------------------------------------------------
-- DONNER (un joueur, TOUT LE MONDE, ou hors ligne)
-- cible = "moi" | "tous" | UserId d'un joueur de ce serveur (nombre) | "hl<UserId>" (joueur hors ligne)
---------------------------------------------------------------------------
-- joueur de ce serveur désigné par la cible ("moi" ou son UserId) ; nil sinon
local function joueurCible(admin, cible)
	if cible == "moi" then return admin end
	local uid = entier(cible, -9e15, 9e15)
	return uid and uid ~= 0 and Players:GetPlayerByUserId(uid) or nil
end

-- (2026-12-23, décision du user : le mode admin reste SON mode) ce qu'un admin nommé ne peut PAS faire à un autre joueur.
-- Sur lui-même, il fait ce qu'il veut ; le OWNER peut tout. Renvoie la raison du refus, ou nil.
-- 1) RETIRER : premium, luck, skins, pièces (tout ça s'achète en Robux). 2) DONNER un HOLLYQUILL (un des 100).
local function reserve(quoi, a)
	if (quoi == "premium" and a == false) or quoi == "retirerLuck" or quoi == "retirer" or (quoi == "pieces" and a < 0) then
		return "Réservé au OWNER : retirer quelque chose à un autre joueur"
	end
	if quoi == "objet" and C.OBJET[a].limite then return "Réservé au OWNER : donner un " .. nomObjet(a) .. " (100 dans tout le jeu)" end
	return nil
end
local function estOwner(uid) return table.find(ctx.CONFIG.ADMIN.IDS, uid) ~= nil end
-- 3) toucher au OWNER. 4) les retraits déguisés : un palier plus bas, une luck plus faible ou plus courte à la place de la
-- sienne. d = données de la cible (nil = hors ligne : on ne sait pas ce qu'il a)
local function refuse(admin, uid, quoi, a, b, d)
	if ctx.CONFIG.ADMIN.role(admin) == "OWNER" or uid == admin.UserId then return nil end
	if estOwner(uid) then return "Réservé au OWNER : personne d'autre ne change son compte" end
	local raison = reserve(quoi, a)
	if raison then return raison end
	if quoi == "palier" then
		if not d then return "Palier : il doit être sur ce serveur (seul le OWNER peut le changer hors ligne)" end
		if a <= (tonumber(d.niveau) or 1) then return "Réservé au OWNER : baisser un palier (il est au palier " .. tostring(d.niveau) .. ")" end
	elseif quoi == "luck" then
		if not d then return "Luck : il doit être sur ce serveur (seul le OWNER peut la donner hors ligne)" end
		local l = type(d.luck) == "table" and d.luck or {}
		if b == "perm" then
			if a < (tonumber(l.perm) or 1) then return "Réservé au OWNER : baisser une luck permanente" end
		elseif tonumber(l.temp) and tonumber(l.fin) and l.fin > os.time() and (a < l.temp or os.time() + b < l.fin) then
			return "Réservé au OWNER : remplacer sa luck par une plus faible ou plus courte"
		end
	end
	return nil
end

local function donner(admin, quoi, cible, a, b)
	local def = type(quoi) == "string" and DEF[quoi]
	if not def then return false, "Demande inconnue" end
	local okV, va, vb = def.valider(a, b)
	if not okV then return false, va end

	-- joueur hors ligne choisi par son UserId
	local hl = chaine(cible, 24) and string.match(cible, "^hl(%d+)$")
	if hl then
		local uid = entier(tonumber(hl), 1, 9e15)
		if not uid then return false, "ID Roblox invalide" end
		if not def.horsLigne then return false, "Pas pour un joueur hors ligne : il doit être sur ce serveur" end
		local ici = Players:GetPlayerByUserId(uid)
		local non = refuse(admin, uid, quoi, va, vb, ici and ctx.donnees[ici] or nil)
		if non then return false, non end
		-- il est sur ce serveur : donné tout de suite (dans Studio on passe quand même par la boîte, pour la tester)
		if Players:GetPlayerByUserId(uid) and not STUDIO then
			cible = uid
		else
			return boiteAjouter(admin, uid, quoi, va, vb)
		end
	end

	local liste, mode
	if cible == "tous" then
		if not def.tous then return false, "Pas pour TOUT LE MONDE : choisis un joueur" end
		local non = ctx.CONFIG.ADMIN.role(admin) ~= "OWNER" and reserve(quoi, va)
		if non then return false, non end
		if not attendreTour(dernierTous, admin, LIM.PAUSE_TOUS) then return false, "Réessaie" end
		liste, mode = Players:GetPlayers(), "tous"
	else
		local j = joueurCible(admin, cible)
		if not j then return false, "Ce joueur n'est plus sur le serveur" end
		liste, mode = { j }, "un"
	end

	local nOk, nSaute, desc, erreur = 0, 0, nil, nil
	for _, j in ipairs(liste) do
		local d = ctx.donnees[j]
		local non = d and refuse(admin, j.UserId, quoi, va, vb, d)
		if non then
			nSaute += 1
			erreur = non
		elseif d and chargeOk(j) then
			local ok, r1, r2, r3 = pcall(def.appliquer, j, d, va, vb)
			if ok and r1 then
				nOk += 1
				-- (2026-12-22) à tout le monde : chacun a SON numéro, le résumé n'en montre aucun
				desc = desc or ((mode == "tous" and quoi == "objet") and def.texte(va, vb) or r2)
				ctx.publier(j)
				ctx.sauvegarderAsync(j)
				if r3 and j ~= admin then prevenir(j, "Admin gift: " .. r3) end
				if mode == "un" then noter(admin, r2, j.Name) end
			else
				nSaute += 1
				erreur = ok and r2 or "Erreur (voir la sortie du serveur)"
				if not ok then warn("[ADMIN] " .. quoi .. " : " .. tostring(r1)) end
			end
		else
			nSaute += 1
			erreur = "Ses données n'ont pas chargé : rien ne peut être sauvegardé pour lui"
		end
	end
	if mode == "un" then
		if nOk == 0 then return false, tostring(erreur or "Rien n'a été fait") end
		return true, desc .. "  ->  " .. liste[1].Name
	end
	if nOk == 0 then return false, tostring(erreur or "Personne") end
	local suite = nSaute > 0 and (", " .. nSaute .. " sauté" .. (nSaute > 1 and "s" or "")) or ""
	noter(admin, desc .. " (" .. pluriel(nOk, "joueur") .. suite .. ")", "TOUT LE MONDE")
	return true, desc .. "  ->  " .. pluriel(nOk, "joueur") .. (nSaute > 0 and ("  (" .. nSaute .. " sauté" .. (nSaute > 1 and "s" or "") .. ")") or "")
end

---------------------------------------------------------------------------
-- VIP DE TEST (sans toucher au vrai game pass) et VUE « JOUEUR NORMAL »
---------------------------------------------------------------------------
-- VIP de test (agent ÉCONOMIE : E.basculerVIPTest(joueur, true | false | nil) garde d'accord l'attribut VIP, lu par
-- tous les clients, et « vip » de l'attribut Lobby ; le vrai game pass n'est jamais touché) ; false si pas branché
local function vipBranche() return type(E.basculerVIPTest) == "function" end
local function estVip(j)
	if type(E.estVIP) == "function" then
		local ok, v = pcall(E.estVIP, j)
		if ok then return v == true end
	end
	return j:GetAttribute("VIP") == true
end

---------------------------------------------------------------------------
-- REMISE À ZÉRO DE LA PROGRESSION (2026-12-13, LOBBY v5)
-- Le profil redevient celui d'un NOUVEAU joueur. GARDÉ (et pourquoi) :
--   recus, adminRecus : reçus des achats Robux / des cadeaux hors ligne déjà livrés (sinon un reçu rejoué livrerait
--                       une 2e fois) ;
--   reglages          : ses réglages (langue, sensibilité, volume...) ;
--   version*          : drapeaux de migration (sinon les migrations se rejouent sur un profil neuf) ;
--   verrou            : la session de ce serveur (réécrite à chaque sauvegarde) ;
--   un VRAI exemplaire numéroté (HOLLYQUILL #n) : il est au registre des 100 (tous serveurs) à son UserId ; la
--                       migration le lui rendrait de toute façon, et le rendre au stock changerait le compteur global
--                       de tous les serveurs -> il le garde, l'exemplaire ne revient pas dans le stock ;
--   vipSaisons, badges : (2026-12-23) le VIP de saison acheté et les badges « VIP SEASON n » (gardés à vie) ;
--   le game pass 2X COINS : achat Roblox lié au compte, pas dans la sauvegarde (le créateur du jeu l'a d'office).
-- Tout le reste repart à zéro (champ inconnu compris : un nouveau joueur ne l'a pas). Un champ ajouté plus tard qui
-- doit survivre à une remise à zéro : l'ajouter à GARDER.
---------------------------------------------------------------------------
-- (2026-12-19) limitesRecus : le registre des 100 ne redonne jamais un exemplaire déjà reçu (même parti dans un échange)
-- (2026-12-22) recusLimite (tous ses numéros reçus) et numerosARendre (à rendre au stock) : pareil
-- (2026-12-23) vipSaisons (VIP acheté en Robux pour une saison), badges, badge (gagnés à vie) : pareil
local GARDER = { recus = true, adminRecus = true, reglages = true, verrou = true, limitesRecus = true, recusLimite = true, numerosARendre = true,
	vipSaisons = true, badges = true, badge = true, badgeNeuf = true }
local function garde(cle)
	return GARDER[cle] == true or (type(cle) == "string" and string.sub(cle, 1, 7) == "version")
end
-- statistiques remises à 0 (mêmes champs que le chargement d'ArenaServer)
local STATS = { "pieces", "xp", "kills", "morts", "victoires", "meilleureSerie", "suiteVictoires", "meilleureSuite", "seriePersistante" }

-- vrais exemplaires numérotés : { [id] = plus petit numéro } et (2026-12-19, échanges) la liste de TOUS, partie par
-- partie : { { g = "S" / "K", id, n }, ... } (le Sheriff et le couteau d'un bundle peuvent venir de deux exemplaires)
-- (2026-12-22) avecZero = true : aussi les #000 d'admin (ils ne sont pas dans le registre : une remise à zéro les enlève)
local function numerotes(d, avecZero)
	local l, parties = {}, {}
	if type(d.numeros) == "table" and next(d.numeros) ~= nil then
		for cle, nums in pairs(d.numeros) do
			local g, id = string.match(tostring(cle), "^(%u):(.+)$")
			local o = id and C.OBJET[id]
			if o and o.limite and type(nums) == "table" then
				for _, n in ipairs(nums) do
					n = tonumber(n)
					if n and (n > 0 or avecZero) then
						table.insert(parties, { g = g, id = id, n = n })
						if not l[id] or l[id] == 0 or (n > 0 and n < l[id]) then l[id] = n end
					end
				end
			end
		end
	else
		for id, num in pairs(type(d.exemplaires) == "table" and d.exemplaires or {}) do
			local o = C.OBJET[id]
			if o and o.limite and tonumber(num) then
				l[id] = tonumber(num)
				table.insert(parties, { g = "S", id = id, n = l[id] })
				if o.couteau then table.insert(parties, { g = "K", id = id, n = l[id] }) end
			end
		end
	end
	return l, parties
end

-- peut-on remettre ce joueur à zéro maintenant ? -> true | false, raison
local function resetPermis(admin, j)
	if not j or not j.Parent then return false, "Ce joueur n'est plus sur le serveur" end
	if j ~= admin and not STUDIO then
		return false, "Seulement TA progression (celle d'un autre joueur : seulement dans Studio, profils de test)"
	end
	if not chargeOk(j) then return false, "Ses données n'ont pas chargé : rien ne peut être sauvegardé" end
	if ReplicatedStorage:GetAttribute("ServeurClasse") == true then return false, "Pas sur un serveur de duel classé" end
	if j:GetAttribute("EnArene") == true then return false, "Reviens d'abord au lobby (pas pendant un match)" end
	if ctx.classe and type(ctx.classe.enFile) == "function" and ctx.classe.enFile(j) then
		return false, "Quitte d'abord la file du classé"
	end
	return true
end

-- ce qui sera perdu / gardé, avec SES chiffres (montré dans la fenêtre de confirmation)
local function resumeReset(j, d)
	local perdu, gardeL = {}, {}
	local function p(t) table.insert(perdu, t) end
	local function g(t) table.insert(gardeL, t) end
	local num = numerotes(d)
	local skins, nSkins = {}, 0
	for _, o in ipairs(C.OBJETS) do
		if d.skins[o.id] == true and o.id ~= ctx.CONFIG.SKIN_DEPART and not num[o.id] then
			nSkins += 1
			if #skins < 8 then table.insert(skins, string.upper(o.nom)) end
		end
	end
	local nCaisses = 0
	for _, n in pairs(d.caisses or {}) do nCaisses += math.max(0, tonumber(n) or 0) end
	local nRecl = 0
	for _, piste in ipairs({ d.passe.rf or {}, d.passe.rp or {} }) do
		for _, v in pairs(piste) do if v then nRecl += 1 end end
	end
	p(pluriel(d.pieces or 0, "pièce") .. " -> 0")
	p("Passe : palier " .. tostring(d.niveau) .. " (" .. nb(d.xp or 0) .. " XP) -> palier 1 ; "
		.. pluriel(nRecl, "récompense") .. " réclamée" .. (nRecl >= 2 and "s" or "") .. " -> 0")
	p("Passe premium : " .. (d.passe.premium and "OUI -> non (remets-le avec ACTIVER LE PREMIUM si besoin)" or "non"))
	p("Skins : " .. (nSkins == 0 and "aucun en plus de Service" or (nSkins .. " (" .. table.concat(skins, ", ") .. (nSkins > #skins and ", ..." or "") .. ")"))
		.. " -> Service seulement ; couteau -> Classic")
	p("Caisses en attente : " .. nCaisses .. " -> 0")
	local m = luckActive(d)
	if m > 1 then p("Luck : x" .. nb(m) .. " active (achetée ou donnée) -> aucune") end
	p("Stats : " .. pluriel(d.kills or 0, "kill") .. ", " .. pluriel(d.victoires or 0, "victoire") .. ", meilleure série " .. nb(d.meilleureSerie or 0)
		.. ", kills à vie par arme -> 0")
	local cl = d.classe or {}
	p("Classé : " .. nb(cl.rp or 0) .. " RP, " .. pluriel(cl.n or 0, "duel") .. " -> " .. nb(C.CLASSE.RP_DEPART) .. " RP, 0 duel")
	p("Cadeaux du jour : jour " .. tostring(d.connexion and d.connexion.jour or 0) .. " -> le jour 1 est donné tout de suite")
	local offres = {}
	for k, v in pairs(d.offres or {}) do if v then table.insert(offres, tostring(k)) end end
	if #offres > 0 then p("Offres uniques déjà prises (" .. table.concat(offres, ", ") .. ") -> de nouveau proposées") end
	p(STUDIO and "Top 100 : rien à retirer (Studio n'y écrit jamais)" or "Top 100 : tes lignes sont retirées (mise à jour en 2 min au plus)")
	for id, n in pairs(num) do
		g(string.upper(C.OBJET[id].nom) .. " " .. C.texteNumero(n) .. " (vrai exemplaire numéroté : il reste à toi, il ne revient pas dans le stock)")
	end
	g("Tes réglages (langue, sensibilité, son...)")
	g("Les reçus de tes achats Robux (un achat n'est jamais livré deux fois)")
	g("Le VIP de la saison et les badges de saison")
	g("Le game pass 2X COINS : il est lié au compte Roblox, pas à la sauvegarde (le créateur du jeu l'a d'office)")
	if STUDIO then g("STUDIO : seul ton profil de test change ; ta vraie sauvegarde n'est pas touchée") end
	return perdu, gardeL
end

-- retire ses lignes des 9 top 100 (jamais depuis Studio : ils montrent son VRAI profil)
local function retirerClassements(j)
	if STUDIO then return end
	local uid = tostring(j.UserId)
	local liste = {}
	if type(ctx.ordonnes) == "table" then
		for _, s in pairs(ctx.ordonnes) do table.insert(liste, s) end
	else
		for _, nom in ipairs(STORES_CLASSEMENTS) do
			local ok, s = pcall(function() return DataStoreService:GetOrderedDataStore(nom) end)
			if ok and s then table.insert(liste, s) end
		end
	end
	for _, s in ipairs(liste) do
		local ok, err = pcall(function() s:RemoveAsync(uid) end)
		if not ok then warn("[ADMIN] top 100 : " .. tostring(err)) end
	end
end

-- LA remise à zéro (données en mémoire -> chemin normal : migrer, connexion, publier, écrire)
-- (2026-12-24) sansCadeau = true : à la connexion (M.remiseGenerale), le cadeau du jour 1 est donné juste après par E.surArrivee
local function remettreAZero(j, d, sansCadeau)
	local _, partiesNum = numerotes(d)
	-- 1) tout ce qui n'est pas GARDÉ disparaît (on vide la MÊME table : tout le serveur la voit pareil)
	for k in pairs(d) do
		if not garde(k) then d[k] = nil end
	end
	-- 2) le profil d'un joueur qui arrive (comme le chargement d'ArenaServer)
	for _, champ in ipairs(STATS) do d[champ] = 0 end
	d.niveau = 1
	d.starter = nil
	d.skins = {}
	d.exemplaires = {}
	-- (2026-12-19) exemplaires (doublons, couteaux de bundle, numéros) : seuls les vrais numérotés restent, partie par partie
	d.doublons, d.lames, d.numeros = {}, {}, {}
	for _, p in ipairs(partiesNum) do E.ajouterUn(d, p.g, p.id, p.n) end
	d.skin = ctx.CONFIG.SKIN_DEPART
	d.couteau = C.COUTEAU_CLASSIC
	d.killsArmes = {}
	d.luck = {} -- (agent ÉCONOMIE) aucune luck ; d.couleursAnciennes est parti avec le reste (versionCouleurs gardé)
	if type(d.reglages) ~= "string" then d.reglages = "" end
	-- 3) les champs du lobby par défaut (passe, caisses, connexion, classé, offres, luck...) : la même migration qu'à
	-- l'arrivée (les drapeaux version* sont gardés : rien n'est rejoué)
	E.migrer(j, d)
	-- 4) comme un nouveau joueur qui arrive : le cadeau du jour 1 (écran DAILY REWARDS)
	if not sansCadeau then E.connexion(j, d) end
end

---------------------------------------------------------------------------
-- GRANDE REMISE À ZÉRO DE LA SORTIE (2026-12-24, demande du user : « remets à 0 l'expérience de tous les joueurs, moi aussi »)
-- Chaque compte qui a joué AVANT repart de zéro UNE fois, à sa prochaine connexion (ArenaServer, charger) : d.versionRemise
-- garde le numéro de la dernière remise faite. Un compte tout neuf est seulement noté.
--   - copie de secours d'abord : DataStore « SixShots_AvantRemise<n> », clé « J_<UserId> » (jamais réécrite). Copie ratée :
--     rien n'est effacé cette fois-ci, on réessaie à sa prochaine connexion.
--   - il a déjà payé en Robux (d.recus) : la sauvegarde ne dit pas CE QU'il a acheté, et un achat ne s'efface jamais. Il garde
--     palier, pièces, skins, caisses, passe et luck ; ses statistiques repartent à zéro. (Le OWNER repart de zéro quand même.)
--   - gardé pour tous : la même chose que la remise à zéro du panneau (GARDER), + le VIP que le OWNER s'est donné et les titres.
-- Les top 100, la liste des admins et la boîte des cadeaux ont changé de DataStore (« _v2 ») : ils repartent vides, les anciens
-- ne sont pas effacés. Refaire une remise générale un jour : M.REMISE + 1, et « _v3 » pour les top 100 (ici et ArenaServer).
---------------------------------------------------------------------------
M.REMISE = 1
function M.remiseGenerale(joueur, d, neuf)
	-- (pas chargeOk(joueur) : ctx.donnees[joueur] n'est rempli qu'après charger)
	if ctx.chargeOk[joueur] ~= true or (tonumber(d.versionRemise) or 0) >= M.REMISE then return end
	if neuf then
		d.versionRemise = M.REMISE
		return
	end
	if not M.avantRemise then
		local nom = "SixShots_AvantRemise" .. M.REMISE .. (STUDIO and "_STUDIO" or "")
		M.avantRemise = E.enMemoire and E.memoire() or DataStoreService:GetDataStore(nom)
	end
	local copie = false
	for essai = 1, 3 do
		local ok, err = pcall(function()
			M.avantRemise:UpdateAsync("J_" .. joueur.UserId, function(v)
				if v ~= nil then return nil end -- déjà copiée (serveur tombé avant l'écriture) : la première est la bonne
				return d, { joueur.UserId }
			end)
		end)
		if ok then copie = true break end
		warn("[REMISE] copie de secours de " .. joueur.Name .. " : " .. tostring(err))
		task.wait(essai)
	end
	if not copie then return end
	local paye = type(d.recus) == "table" and next(d.recus) ~= nil and ctx.CONFIG.ADMIN.role(joueur) ~= "OWNER"
	if paye then
		for _, champ in ipairs({ "kills", "morts", "victoires", "meilleureSerie", "suiteVictoires", "meilleureSuite" }) do d[champ] = 0 end
		d.killsArmes, d.classe, d.rpClasse = {}, nil, nil
		E.migrer(joueur, d)
	else
		local vip, titres = d.vipOwner, d.titresOff
		remettreAZero(joueur, d, true)
		d.vipOwner, d.titresOff = vip, titres
	end
	d.versionRemise = M.REMISE
	print("[REMISE] " .. joueur.Name .. (paye and " : statistiques à zéro (il a payé en Robux : le reste est gardé)" or " : repart de zéro"))
end

---------------------------------------------------------------------------
-- ADMINS (2026-12-23, demande du user) : le OWNER (CONFIG.ADMIN.IDS, écrit dans le code : personne ne peut le retirer) nomme
-- et retire des admins depuis son panneau, présents ou absents. Liste gardée dans le DataStore « Admins » (clé « liste » :
-- { l = { ["userId"] = { n = pseudo, t = heure } } }), recopiée dans CONFIG.ADMIN.NOMMES sur CHAQUE serveur : tout de suite
-- par MessagingService, et relue toutes les 60 s au cas où un message se perd. Une lecture ratée ne change rien (jamais
-- une liste vidée par une panne). Les admins ont le panneau SAUF : nommer / retirer un admin, retirer quoi que ce soit à un
-- autre joueur, donner un HOLLYQUILL, toucher au OWNER (reserve / refuse, plus haut ; rôle revérifié à chaque demande).
-- JOURNAL : DataStore « AdminJournal » (clé « j »), les 150 dernières actions de tous les admins sur tous les serveurs.
---------------------------------------------------------------------------
local SUJET_ADMINS, ADMINS_MAX, JOURNAL_MAX = "SixShotsAdmins", 25, 150
local function role(j) return ctx.CONFIG.ADMIN.role(j) end

local function changerRole(j, nouveau)
	ctx.CONFIG.ADMIN.preparer(j) -- attributs Titre / Admin / Invincible (ArenaServer)
	if not nouveau then pcall(E.basculerVIPTest, j, nil) end -- son VIP d'essai part avec son titre
	local d = ctx.donnees[j]
	if d then
		-- un ancien admin ne garde pas équipé un skin que seul le panneau lui débloquait
		if not nouveau and chargeOk(j) and type(E.verifierEquipement) == "function" then pcall(E.verifierEquipement, j, d) end
		ctx.publier(j)
	end
	prevenir(j, nouveau and "You are now an ADMIN!" or "You are no longer an admin")
end

local function appliquerAdmins(l)
	local avant = {}
	for _, j in ipairs(Players:GetPlayers()) do avant[j] = role(j) or false end
	local N = ctx.CONFIG.ADMIN.NOMMES
	table.clear(N)
	for cle, a in pairs(type(l) == "table" and l or {}) do
		local uid = tonumber(cle)
		if uid and type(a) == "table" then N[uid] = { n = tostring(a.n or uid), t = tonumber(a.t) or 0 } end
	end
	for j, r in pairs(avant) do
		local apres = role(j) or false
		if apres ~= r and j.Parent then task.spawn(changerRole, j, apres or nil) end
	end
end
local function lireAdmins()
	if not Adm.magasin then return false end
	-- (sans le cache de 4 s de GetAsync : sinon un serveur prévenu d'un retrait pouvait relire l'ancienne liste)
	local ok, v = pcall(function()
		local o = Instance.new("DataStoreGetOptions")
		o.UseCache = false
		return Adm.magasin:GetAsync("liste", o)
	end)
	if not ok then return false end
	Adm.lu = true
	appliquerAdmins(type(v) == "table" and v.l or {})
	return true
end
-- change la liste (f(l) -> true si elle a changé, ou false, raison) ; écrit, applique ici, prévient les autres serveurs
local function ecrireAdmins(f)
	if not Adm.magasin then return false, "La liste des admins ne marche pas ici (DataStore indisponible)" end
	local change, raison, liste = false, nil, nil
	local ok, err = pcall(function()
		Adm.magasin:UpdateAsync("liste", function(v)
			v = type(v) == "table" and v or {}
			v.l = type(v.l) == "table" and v.l or {}
			change, raison = f(v.l)
			liste = v.l
			if not change then return nil end
			return v
		end)
	end)
	if not ok then
		warn("[ADMIN] liste des admins : " .. tostring(err))
		return false, "Problème de sauvegarde, réessaie"
	end
	Adm.lu = true
	appliquerAdmins(liste)
	if not change then return false, raison end
	task.spawn(function()
		for essai = 1, 3 do
			if pcall(function() game:GetService("MessagingService"):PublishAsync(SUJET_ADMINS, os.time()) end) then return end
			if STUDIO then return end
			task.wait(2 * essai)
		end
	end)
	return true
end

local function ecrireJournal()
	if #Adm.aEcrire == 0 or not Adm.journal then return end
	local lot = Adm.aEcrire
	Adm.aEcrire = {}
	local ok = pcall(function()
		Adm.journal:UpdateAsync("j", function(v)
			local l = type(v) == "table" and v or {}
			for _, e in ipairs(lot) do table.insert(l, { t = e.t, qui = e.qui, quoi = string.sub(e.quoi, 1, 160), cible = e.cible }) end
			while #l > JOURNAL_MAX do table.remove(l, 1) end
			return l
		end)
	end)
	if not ok then
		-- raté : on réessaie au prochain tour (jamais plus de JOURNAL_MAX lignes en attente)
		for _, e in ipairs(Adm.aEcrire) do table.insert(lot, e) end
		while #lot > JOURNAL_MAX do table.remove(lot, 1) end
		Adm.aEcrire = lot
	end
end

-- { proprio = true si c'est le user, admins = { { u, n, t, ici } }, journal = { le plus récent d'abord } }
local function etatAdmins(admin)
	local l = {}
	for uid, a in pairs(ctx.CONFIG.ADMIN.NOMMES) do
		table.insert(l, { u = uid, n = a.n, t = a.t, ici = Players:GetPlayerByUserId(uid) ~= nil or nil })
	end
	table.sort(l, function(a, b) return a.t > b.t end)
	if os.clock() - Adm.tousLu > 8 and Adm.journal then
		Adm.tousLu = os.clock()
		local ok, v = pcall(function() return Adm.journal:GetAsync("j") end)
		if ok then Adm.tous = type(v) == "table" and v or {} end
	end
	local journal = {}
	for i = #Adm.aEcrire, 1, -1 do table.insert(journal, Adm.aEcrire[i]) end
	for i = #Adm.tous, 1, -1 do
		if #journal >= 80 then break end
		table.insert(journal, Adm.tous[i])
	end
	return { proprio = role(admin) == "OWNER" or nil, admins = l, journal = journal, max = ADMINS_MAX, lu = Adm.lu or nil }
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

-- (2026-12-31) admin = celui qui regarde : seul le OWNER voit les couteaux pas encore sortis
local function detail(j, admin)
	local d = ctx.donnees[j]
	local r = { u = j.UserId, n = j.Name, dn = j.DisplayName, ok = chargeOk(j) or nil,
		vip = estVip(j) or nil, vipT = E.vipTest[j], normal = j:GetAttribute("VueNormale") == true or nil }
	if not d then return r end
	local inv = {}
	for _, o in ipairs(C.OBJETS) do
		if E.possede(d, o.id) and E.visible(admin, o.id) then table.insert(inv, o.id) end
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
	r.eqS = E.visible(admin, d.skin) and d.skin or "Service"
	r.eqK = E.visible(admin, d.couteau) and d.couteau or C.COUTEAU_CLASSIC
	r.ex = numerotes(d, true)
	-- luck : multiplicateur actif, permanent, temporaire et secondes restantes (le client compte à rebours)
	local l = type(d.luck) == "table" and d.luck or nil
	r.luck = {
		m = luckActive(d),
		perm = l and tonumber(l.perm) or nil,
		temp = (l and tonumber(l.temp) and tonumber(l.fin) and l.fin > os.time()) and tonumber(l.temp) or nil,
		reste = (l and tonumber(l.fin) and l.fin > os.time()) and (l.fin - os.time()) or nil,
	}
	-- pays où les objets aléatoires payants sont interdits : sa luck ne s'applique pas (E.luckDe = 1)
	if type(E.luckDe) == "function" and r.luck.m > 1 then
		local ok, applique = pcall(E.luckDe, j, d)
		if ok and tonumber(applique) and applique <= 1 then r.luck.bloque = true end
	end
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
			admin = ctx.estAdmin(j) or nil, role = role(j), ok = chargeOk(j) or nil,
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
			toutDebloque = (ctx.CONFIG.ADMIN and ctx.CONFIG.ADMIN.TOUT_DEBLOQUE == true) or nil,
			classe = okO and ouverture or nil, studio = STUDIO, boite = boite ~= nil,
			-- (2026-12-13, LOBBY v5) outils de test : branchés ou pas (boutons grisés sinon)
			luck = luckBranchee() or nil, luckR = (type(E.retirerLuck) == "function") or nil, luckMax = luckMax(),
			vip = vipBranche() or nil, normal = admin:GetAttribute("VueNormale") == true or nil,
			proprio = role(admin) == "OWNER" or nil,
		},
	}
	local j = joueurCible(admin, cible)
	if j then res.cible = detail(j, admin) end
	return true, res
end

---------------------------------------------------------------------------
-- ACTIONS DU PANNEAU (RemoteFunction AdminPanneau) : A.<nom>(admin, ...) -> ok, résultat
---------------------------------------------------------------------------
local A = {}

A.infos = function(admin, cible)
	return infos(admin, cible)
end

-- (2026-12-23) liste des admins et journal (tous les admins le voient)
A.admins = function(admin)
	return true, etatAdmins(admin)
end
-- nomme un admin : qui = UserId (nombre) d'un joueur de ce serveur, ou pseudo Roblox (joueur absent). OWNER seulement.
A.nommer = function(admin, qui)
	if role(admin) ~= "OWNER" then return false, "Refusé : seul le OWNER nomme des admins" end
	local uid = entier(qui, -9e15, 9e15)
	if not uid then
		if not chaine(qui, 30) then return false, "Tape un pseudo Roblox" end
		local pseudo = string.match(qui, "^@?([%w_]+)$")
		if not pseudo then return false, "Pseudo invalide (lettres, chiffres et _ seulement)" end
		local ok, id = pcall(function() return Players:GetUserIdFromNameAsync(pseudo) end)
		if not ok or not id then return false, "Aucun compte Roblox avec le pseudo " .. pseudo end
		uid = id
	end
	if uid == 0 then return false, "Demande invalide" end
	if table.find(ctx.CONFIG.ADMIN.IDS, uid) then return false, "C'est le OWNER : il a déjà tous les droits" end
	local j = Players:GetPlayerByUserId(uid)
	local nom = j and j.Name or nomDe(uid)
	if not nom then return false, "Aucun compte Roblox avec cet ID" end
	local ok, raison = ecrireAdmins(function(l)
		if l[tostring(uid)] then return false, nom .. " est déjà admin" end
		local n = 0
		for _ in pairs(l) do n += 1 end
		if n >= ADMINS_MAX then return false, "Déjà " .. ADMINS_MAX .. " admins : retires-en un d'abord" end
		l[tostring(uid)] = { n = nom, t = os.time() }
		return true
	end)
	if not ok then return false, raison end
	noter(admin, "nommé ADMIN", nom)
	return true, nom .. " est maintenant ADMIN" .. (j and "" or " (il le verra à sa prochaine visite)")
end
A.destituer = function(admin, uid)
	if role(admin) ~= "OWNER" then return false, "Refusé : seul le OWNER retire des admins" end
	uid = entier(uid, -9e15, 9e15)
	if not uid then return false, "Demande invalide" end
	local nom = "#" .. uid
	local ok, raison = ecrireAdmins(function(l)
		local a = l[tostring(uid)]
		if not a then return false, "Il n'est déjà plus admin" end
		nom = tostring(a.n or nom)
		l[tostring(uid)] = nil
		return true
	end)
	if not ok then return false, raison end
	noter(admin, "n'est plus ADMIN", nom)
	return true, nom .. " n'est plus admin (partout, tout de suite)"
end

A.donner = function(admin, quoi, cible, a, b)
	return donner(admin, quoi, cible, a, b)
end

-- boîte d'un joueur hors ligne : son nom + les cadeaux qui l'attendent
A.boite = function(admin, uid)
	uid = entier(uid, 1, 9e15)
	if not uid then return false, "Tape un User ID Roblox (des chiffres seulement)" end
	if boiteTropVite(admin) then return false, "Réessaie" end
	local nom = nomDe(uid)
	if not nom then return false, "Aucun compte Roblox avec cet ID" end
	local l = boiteLire(uid)
	if not l then return false, "Les cadeaux hors ligne ne marchent pas ici (DataStore indisponible)" end
	local textes = {}
	for _, c in ipairs(l) do
		local def = type(c) == "table" and DEF[c.q]
		if def then
			local ok, t = pcall(def.texte, c.a, c.b)
			table.insert(textes, (ok and t or "?") .. "  (par " .. tostring(c.par) .. ")")
		end
	end
	return true, { u = uid, nom = nom, n = #l, liste = textes, ici = (Players:GetPlayerByUserId(uid) ~= nil and not STUDIO) or nil }
end

-- vide la boîte d'un joueur hors ligne (cadeaux annulés)
A.boiteVider = function(admin, uid)
	uid = entier(uid, 1, 9e15)
	if not uid or not boite then return false, "Demande invalide" end
	if estOwner(uid) and role(admin) ~= "OWNER" then return false, "Réservé au OWNER : personne d'autre ne change son compte" end
	if boiteTropVite(admin) then return false, "Réessaie" end
	local n = 0
	local ok = pcall(function()
		boite:UpdateAsync(tostring(uid), function(v)
			n = (type(v) == "table" and type(v.l) == "table") and #v.l or 0
			return { l = {} }
		end)
	end)
	if not ok then return false, "Problème de sauvegarde, réessaie" end
	noter(admin, "annulé " .. pluriel(n, "cadeau") .. " hors ligne", "#" .. uid)
	return true, pluriel(n, "cadeau") .. " annulé" .. (n >= 2 and "s" or "")
end

-- ouvre n'importe quelle caisse GRATUITEMENT pour soi (vrai tirage, vraies chances, avec SA luck ; un HOLLYQUILL qui
-- sort est un #000 : il ne compte PAS dans les 100). Le panneau joue ensuite l'ouverture complète.
A.ouvrir = function(admin, caisseId, n)
	local c = chaine(caisseId) and C.CAISSE[caisseId]
	if not c then return false, "Caisse inconnue" end
	n = entier(n, 1, LIM.OUVRIR)
	if not n then return false, "De 1 à " .. LIM.OUVRIR .. " caisses" end
	if admin:GetAttribute("EnArene") then return false, "Reviens au lobby pour ouvrir des caisses" end
	local d = ctx.donnees[admin]
	if not d or not chargeOk(admin) then return false, "Tes données n'ont pas chargé" end
	local liste, noms = {}, {}
	for _ = 1, n do
		d.caisses[caisseId] = (tonumber(d.caisses[caisseId]) or 0) + 1
		local res = E.ouvrir(admin, d, caisseId, true) -- true = hors des 100 (cadeau de l'admin)
		if not res then
			-- tirage impossible (rien ne peut sortir) : la caisse ajoutée est reprise
			d.caisses[caisseId] = math.max(0, (tonumber(d.caisses[caisseId]) or 1) - 1)
			break
		end
		table.insert(liste, res)
		table.insert(noms, nomObjet(res.id) .. (res.numero and (" " .. C.texteNumero(res.numero)) or "") .. (res.doublon and " (doublon)" or ""))
	end
	if #liste == 0 then return false, "Rien ne peut sortir de cette caisse pour l'instant" end
	ctx.publier(admin)
	noter(admin, "ouvert gratuitement " .. #liste .. " x " .. fr(c.nom) .. " : " .. table.concat(noms, ", "), admin.Name)
	return true, liste
end

-- outils de manche (crochets écrits par le pilote dans ArenaServer : ctx.serveur ; leurs réponses anglaises sont
-- traduites ici)
A.manche = function(admin, quoi, val)
	local s = ctx.serveur or {}
	if quoi == "pause" then
		if type(val) ~= "boolean" then return false, "Demande invalide" end
		if val and ReplicatedStorage:GetAttribute("Etat") ~= "Match" then return false, "Les bots ne se mettent en pause que pendant un match" end
		if s.pauseBots then
			s.pauseBots(val)
		else
			ReplicatedStorage:SetAttribute("BotsEnPause", val) -- secours si le crochet n'est pas encore écrit
		end
		noter(admin, val and "bots EN PAUSE (ce match seulement)" or "bots ACTIFS", "SERVEUR")
		return true, val and "Bots en pause (ce match seulement)" or "Bots de nouveau actifs"
	elseif quoi == "lancer" then
		if not s.lancerMaintenant then return false, "Pas encore branché (serveur.lancerMaintenant)" end
		local ok, msg = s.lancerMaintenant(admin)
		if ok then noter(admin, "lancer le match maintenant", "SERVEUR") end
		return ok == true, frManche(msg or (ok and "Match starts now" or "?"))
	elseif quoi == "finir" then
		if not s.finirMatch then return false, "Pas encore branché (serveur.finirMatch)" end
		local ok, msg = s.finirMatch()
		if ok then noter(admin, "match terminé", "SERVEUR") end
		return ok == true, frManche(msg or (ok and "Match ended" or "?"))
	elseif quoi == "carte" then
		if not s.choisirCarte then return false, "Pas encore branché (serveur.choisirCarte)" end
		if val ~= "" and not (chaine(val) and carteValide(val)) then return false, "Map inconnue" end
		local ok, msg = s.choisirCarte(val ~= "" and val or nil)
		if ok then noter(admin, val ~= "" and ("map suivante : " .. tostring(carteValide(val).nom)) or "map suivante : au vote", "SERVEUR") end
		return ok == true, frManche(msg or "?")
	end
	return false, "Demande inconnue"
end

-- message à tout le serveur (filtré par Roblox : c'est un texte écrit par quelqu'un et lu par les autres)
A.message = function(admin, texte)
	if type(texte) ~= "string" or #texte > 800 then return false, "Demande invalide" end
	texte = string.gsub(texte, "%c", " ")
	texte = string.gsub(texte, "^%s+", "")
	texte = string.gsub(texte, "%s+$", "")
	local n = utf8.len(texte)
	if not n or n == 0 then return false, "Écris d'abord un message" end
	if n > LIM.MESSAGE then return false, "Trop long (" .. LIM.MESSAGE .. " lettres au plus)" end
	if os.clock() - (dernierMessage[admin] or -99) < LIM.PAUSE_MESSAGE then return false, "Attends quelques secondes" end
	local okF, filtre = pcall(function()
		local r = TextService:FilterStringAsync(texte, admin.UserId, Enum.TextFilterContext.PublicChat)
		return r:GetNonChatStringForBroadcastAsync()
	end)
	if not okF or type(filtre) ~= "string" or filtre == "" then return false, "Le message n'a pas pu être vérifié, réessaie" end
	dernierMessage[admin] = os.clock()
	reAnnonce:FireAllClients({ texte = filtre })
	noter(admin, "message : " .. filtre, "TOUT LE MONDE")
	return true, "Message envoyé à tout le monde"
end

-- (2026-12-13, LOBBY v5) VIP DE TEST d'un joueur de ce serveur : valeur = true (VIP), false (pas VIP, même avec le
-- vrai game pass), nil = retour au vrai. Rien n'est sauvegardé ; le vrai game pass n'est jamais touché.
A.vip = function(admin, cible, valeur)
	if valeur ~= nil and type(valeur) ~= "boolean" then return false, "Demande invalide" end
	if not vipBranche() then return false, "Le VIP n'est pas encore branché (E.basculerVIPTest manque dans Economie)" end
	local j = joueurCible(admin, cible)
	if not j then return false, "Choisis un joueur de ce serveur" end
	if j ~= admin and role(admin) ~= "OWNER" and (estOwner(j.UserId) or valeur == false) then
		return false, estOwner(j.UserId) and "Réservé au OWNER : personne d'autre ne change son compte" or "Réservé au OWNER : couper le VIP d'un autre joueur"
	end
	local ok, err = pcall(E.basculerVIPTest, j, valeur)
	if not ok then
		warn("[ADMIN] E.basculerVIPTest : " .. tostring(err))
		return false, "Erreur du VIP (voir la sortie du serveur)"
	end
	vipTest[j] = valeur
	local t = (valeur == true and "VIP de test ACTIVÉ") or (valeur == false and "VIP de test COUPÉ (comme sans game pass)") or "VIP : retour au vrai game pass"
	noter(admin, t, j.Name)
	-- (2026-12-23, demande du user) le OWNER qui se le donne à LUI-MÊME le garde à ses prochaines visites (d.vipOwner, relu par
	-- Economie.verifierVIP) ; pour les autres, il s'arrête quand ils quittent
	local d = ctx.donnees[j]
	if j == admin and role(admin) == "OWNER" and d and chargeOk(j) then
		d.vipOwner = valeur
		ctx.sauvegarderAsync(j)
		return true, t .. "  ->  " .. j.Name .. " (gardé à tes prochaines visites)"
	end
	return true, t .. "  ->  " .. j.Name .. " (rien n'est sauvegardé)"
end

-- (2026-12-13, LOBBY v5) « VOIR COMME UN JOUEUR NORMAL » : pour CET admin, le temps de la session, ni MODE_TESTEUR ni
-- ADMIN.TOUT_DEBLOQUE pour ses skins (Economie.estTesteur lit l'attribut serveur VueNormale). Ce qu'il ne possède
-- pas ne peut plus rester équipé : retour à Service / au Classic, comme pour un joueur normal.
local function vueNormale(admin, oui)
	admin:SetAttribute("VueNormale", oui or nil)
	local d = ctx.donnees[admin]
	if not d then return end
	if oui and chargeOk(admin) then
		local change = false
		if type(E.verifierEquipement) == "function" then
			-- (agent ÉCONOMIE) même règle que partout : couleurs sans la base comprises
			local ok, r = pcall(E.verifierEquipement, admin, d)
			change = ok and r == true
		end
		if not E.peutEquiperSheriff(admin, d, d.skin or "") then
			d.skin = ctx.CONFIG.SKIN_DEPART
			change = true
		end
		if E.couteauModele(admin, d) ~= d.couteau then
			d.couteau = C.COUTEAU_CLASSIC
			change = true
		end
		if change then ctx.sauvegarderAsync(admin) end
	end
	ctx.publier(admin)
end
A.vueNormale = function(admin, oui)
	if type(oui) ~= "boolean" then return false, "Demande invalide" end
	vueNormale(admin, oui)
	noter(admin, oui and "vue « joueur normal » ACTIVÉE" or "vue « joueur normal » COUPÉE", admin.Name)
	return true, oui and "Vue « joueur normal » activée : tu ne vois et n'équipes que ce que tu possèdes (jusqu'à ta déconnexion)"
		or "Vue « joueur normal » coupée : retour au mode testeur / tout débloqué"
end

-- (2026-12-13, LOBBY v5) REMISE À ZÉRO, 1er temps : vérifie, prépare un code à usage unique et renvoie ce qui sera
-- perdu / gardé (avec ses chiffres). Rien n'est encore touché.
A.resetPreparer = function(admin, cible)
	local j = joueurCible(admin, cible)
	if not j then return false, "Choisis TOI (ou, dans Studio, un joueur de ce serveur)" end
	local ok, raison = resetPermis(admin, j)
	if not ok then return false, raison end
	local d = ctx.donnees[j]
	local perdu, gardeL = resumeReset(j, d)
	local code = HttpService:GenerateGUID(false)
	resets[admin] = { code = code, cible = j, t = os.clock() }
	return true, { code = code, nom = j.Name, dn = j.DisplayName, moi = (j == admin) or nil, studio = STUDIO or nil,
		perdu = perdu, garde = gardeL }
end

-- 2e temps : seulement avec le code du 1er (moins de 2 min), après le bouton maintenu du panneau
A.reset = function(admin, code)
	local p = resets[admin]
	resets[admin] = nil
	if not p or type(code) ~= "string" or code ~= p.code then return false, "Confirmation invalide : recommence" end
	if os.clock() - p.t > LIM.RESET_VALIDITE then return false, "La confirmation a expiré : recommence" end
	if os.clock() - (dernierReset[admin] or -999) < LIM.RESET_PAUSE then return false, "Attends quelques secondes" end
	local j = p.cible
	local ok, raison = resetPermis(admin, j)
	if not ok then return false, raison end
	dernierReset[admin] = os.clock()
	local d = ctx.donnees[j]
	remettreAZero(j, d)
	-- les menus ouverts se mettent à jour (attributs Pieces, Skins, KillStreakPersistant, KillsArmes, Lobby...)
	ctx.publier(j)
	local ecrit = E.ecrireDonnees(j, d, false)
	-- top 100 : ses anciennes valeurs partent ; une 2e fois un peu plus tard (une sauvegarde déjà en route aurait pu
	-- réécrire une vieille valeur entre-temps) ; la mémoire « déjà écrit » d'ArenaServer est oubliée
	if type(ctx.classementsEcrits) == "table" then ctx.classementsEcrits[j] = nil end
	task.spawn(retirerClassements, j)
	if not STUDIO then
		task.delay(20, function()
			if type(ctx.classementsEcrits) == "table" and j.Parent then ctx.classementsEcrits[j] = nil end
			retirerClassements(j)
		end)
	end
	-- sa propre remise à zéro : « joueur normal » activé (sinon MODE_TESTEUR / TOUT_DEBLOQUE lui montrent tout débloqué
	-- et le test trompe)
	if j == admin then vueNormale(admin, true) end
	noter(admin, "PROGRESSION REMISE À ZÉRO" .. (ecrit and "" or " (sauvegarde à la prochaine écriture)"), j.Name)
	return true, { nom = j.Name, ecrit = ecrit or nil, normal = (j == admin) or nil }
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
			return DataStoreService:GetDataStore(STUDIO and "AdminCadeaux_STUDIO" or "AdminCadeaux_v2") -- (2026-12-24) _v2 : vidée à la sortie
		end)
		boite = ok and s or nil
		if not ok then warn("[ADMIN] DataStore AdminCadeaux indisponible : " .. tostring(s)) end
	end
	-- (2026-12-23) liste des admins et journal : même séparation Studio / jeu publié
	if E.enMemoire and E.memoire then
		Adm.magasin, Adm.journal = E.memoire(), E.memoire()
	else
		-- (2026-12-24, demande du user) _v2 : liste repartie VIDE à la sortie, plus aucun admin nommé avant ; seul le OWNER reste
		pcall(function() Adm.magasin = DataStoreService:GetDataStore(STUDIO and "Admins_STUDIO" or "Admins_v2") end)
		pcall(function() Adm.journal = DataStoreService:GetDataStore(STUDIO and "AdminJournal_STUDIO" or "AdminJournal") end)
	end
	task.spawn(function()
		while not lireAdmins() do task.wait(10) end
		while task.wait(60) do lireAdmins() end
	end)
	task.spawn(function()
		while task.wait(20) do ecrireJournal() end
	end)
	game:BindToClose(ecrireJournal)
	if not STUDIO then
		task.spawn(function()
			for essai = 1, 5 do
				local ok = pcall(function()
					game:GetService("MessagingService"):SubscribeAsync(SUJET_ADMINS, function()
						task.wait(1)
						lireAdmins()
					end)
				end)
				if ok then return end
				task.wait(5 * essai)
			end
		end)
	end

	-- (ne PAS toucher au RemoteEvent « Admin » d'ArenaServer : invincibilité) ; réutilisés s'ils existent déjà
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
			return false, "Refusé : tu n'es pas admin"
		end
		-- 2) action connue, pas de rafale
		local f = type(action) == "string" and A[action]
		if not f then return false, "Demande inconnue" end
		if tropVite(joueur) then return false, "Réessaie" end
		local ok, r1, r2 = pcall(f, joueur, ...)
		if not ok then
			warn("[ADMIN] " .. action .. " : " .. tostring(r1))
			return false, "Erreur (voir la sortie du serveur)"
		end
		return r1, r2
	end

	Players.PlayerRemoving:Connect(function(j)
		appels[j], dernierTous[j], dernierMessage[j], refusVus[j], dernierBoite[j] = nil, nil, nil, nil, nil
		resets[j], dernierReset[j], vipTest[j] = nil, nil, nil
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
		-- (2026-12-31) un couteau pas encore sorti sur ce serveur (horloge en retard, date repoussée) attend dans la boîte
		local pasSorti = type(cadeau) == "table" and cadeau.q == "objet" and C.OBJET[cadeau.a] ~= nil and not E.sorti(cadeau.a)
		if type(cadeau) == "table" and type(cadeau.id) == "string" and not pasSorti then
			faits[cadeau.id] = true
			if not d.adminRecus[cadeau.id] then
				d.adminRecus[cadeau.id] = os.time()
				local def = DEF[cadeau.q]
				local okV, va, vb = false, nil, nil
				if def and def.horsLigne then
					local okP, a, b, c = pcall(def.valider, cadeau.a, cadeau.b)
					if okP then okV, va, vb = a, b, c end
				end
				if okV then
					local ok, r1, r2, r3 = pcall(def.appliquer, joueur, d, va, vb)
					if ok and r1 then
						noter(nil, "(cadeau hors ligne de " .. tostring(cadeau.par) .. ") " .. tostring(r2), joueur.Name)
						if r3 then table.insert(textes, r3) end
					else
						-- (2026-12-22) skin d'événement pas réservé (plus d'exemplaire, ou panne) : le cadeau reste dans la boîte
						local o = cadeau.q == "objet" and C.OBJET[cadeau.a]
						if o and o.limite then
							faits[cadeau.id] = nil
							d.adminRecus[cadeau.id] = nil
						end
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
