--[[
	SIX SHOTS — ÉCONOMIE DU LOBBY (ModuleScript, ServerScriptService.Economie) — 2026-12-11, mission LOBBY
	Branché par le Script principal (ServerScriptService.Script = ArenaServer) avec E.init(ctx). S'occupe de :
	  - la SAUVEGARDE du joueur avec VERROU DE SESSION (même DataStore qu'avant, même clé « J_<UserId> ») : un seul
	    serveur à la fois écrit les données d'un joueur (téléportations du mode classé) ;
	  - l'inventaire (Sheriff + couteau choisis à part), les pièces, le PASSE (niveau = palier), les CAISSES
	    (chances, doublons rendus en pièces), la limite de 100 HOLLYQUILL (compteur global, UpdateAsync),
	  - les récompenses de CONNEXION, les ACHATS ROBUX (ProcessReceipt : jamais payé sans rien, jamais reçu 2 fois),
	  - les règles Roblox des objets aléatoires payants (PolicyService : pays où c'est interdit).
	Catalogue et chiffres : ReplicatedStorage.LobbyCommun. Détails : docs/lobby/ECONOMIE.md.
]]

local Players = game:GetService("Players")
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local DataStoreService = game:GetService("DataStoreService")
local MarketplaceService = game:GetService("MarketplaceService")
local PolicyService = game:GetService("PolicyService")
local HttpService = game:GetService("HttpService")
local RunService = game:GetService("RunService")

local C = require(ReplicatedStorage:WaitForChild("LobbyCommun"))

local E = {}
local ctx -- donné par le Script principal (voir init)
local STUDIO = RunService:IsStudio()
local VERROU_EXPIRE = 150 -- s : un verrou plus vieux appartient à un serveur mort (sauvegarde auto toutes les 120 s)

E.restreint = {}   -- [joueur] = true : objets aléatoires payants interdits dans son pays (ou politique inconnue)
E.x2 = {}          -- [joueur] = true : game pass 2X COINS
E.recusNonEcrits = {} -- [joueur] = { [PurchaseId] = true } : achat donné mais pas encore écrit dans la sauvegarde
E.match = {}       -- [joueur] = { kills = n payés, xp = XP du match, t0 = entrée dans l'arène }
E.limite = { n = 0, p = {}, lu = 0 } -- cache du compteur des HOLLYQUILL (tous serveurs)
E.limiteTest = nil -- (Studio seulement) limite abaissée pour tester l'épuisement

---------------------------------------------------------------------------
-- STORES
---------------------------------------------------------------------------
local function store(nom)
	local ok, res = pcall(function() return DataStoreService:GetDataStore(nom) end)
	if ok then return res end
	warn("[LOBBY] DataStore " .. nom .. " indisponible : " .. tostring(res))
	return nil
end
-- (Studio seulement) faux DataStore en mémoire, mêmes appels ; les valeurs passent par JSON comme un vrai DataStore
-- (une table impossible à sauvegarder pour de vrai échoue donc aussi ici)
function E.memoire()
	local t = {}
	local function copie(v)
		if v == nil then return nil end
		return HttpService:JSONDecode(HttpService:JSONEncode(v))
	end
	return {
		GetAsync = function(_, cle) return copie(t[cle]) end,
		SetAsync = function(_, cle, v) t[cle] = copie(v) end,
		RemoveAsync = function(_, cle)
			local v = t[cle]
			t[cle] = nil
			return v
		end,
		UpdateAsync = function(_, cle, f)
			local nv = f(copie(t[cle]))
			if nv ~= nil then t[cle] = copie(nv) end
			return copie(t[cle])
		end,
		donnees = t, -- pour les tests (Test « ancien »)
	}
end

---------------------------------------------------------------------------
-- OUTILS
---------------------------------------------------------------------------
local function aujourdhui(t)
	return os.date("!%Y-%m-%d", t or os.time())
end
local function prochainMinuitUTC()
	local t = os.time()
	return t - (t % 86400) + 86400
end
local function donnees(joueur) return ctx.donnees[joueur] end
local function evt(joueur, t)
	if joueur and joueur.Parent then ctx.evt:FireClient(joueur, t) end
end
function E.estTesteur(joueur)
	return ctx.CONFIG.MODE_TESTEUR == true or (ctx.CONFIG.ADMIN.TOUT_DEBLOQUE and ctx.estAdmin(joueur))
end

-- un objet est-il INSTALLÉ dans ce jeu ? (skin du Sheriff : sa fiche SKINS + son modèle 3D + ses textures)
local dispoCache = {}
function E.installe(id)
	if dispoCache[id] ~= nil then return dispoCache[id] end
	local o = C.OBJET[id]
	local ok = false
	if o and o.type == "couteau" then
		ok = ctx.dossierModeles:FindFirstChild("Knife_" .. id) ~= nil
	elseif o and o.type == "sheriff" then
		local s = ctx.SKIN_PAR_ID[id]
		ok = s ~= nil and ctx.dossierModeles:FindFirstChild("Sheriff_" .. id) ~= nil
		if ok and s.modele and not ReplicatedStorage:FindFirstChild(s.modele) then ok = false end
		if ok and s.modeleCouteau and not ReplicatedStorage:FindFirstChild(s.modeleCouteau) then ok = false end
		if ok and type(s.textures) == "string" then
			local sa = ReplicatedStorage:FindFirstChild("SkinsSA")
			ok = sa ~= nil and sa:FindFirstChild(s.textures) ~= nil
		end
	end
	dispoCache[id] = ok
	return ok
end

function E.possede(d, id)
	if id == ctx.CONFIG.SKIN_DEPART or id == C.COUTEAU_CLASSIC then return true end
	return d.skins[id] == true
end

-- couteaux que le joueur peut choisir : le Classic, le couteau assorti de chaque skin de Sheriff possédé qui en a un,
-- et les couteaux seuls possédés
function E.couteauxPossedes(joueur, d)
	local liste = { C.COUTEAU_CLASSIC }
	local tout = E.estTesteur(joueur)
	for _, o in ipairs(C.OBJETS) do
		if E.installe(o.id) and (tout or E.possede(d, o.id)) then
			if o.type == "couteau" or (o.type == "sheriff" and o.couteau) then table.insert(liste, o.id) end
		end
	end
	return liste
end

local function peutEquiperSheriff(joueur, d, id)
	local o = C.OBJET[id]
	if not o or o.type ~= "sheriff" or not E.installe(id) then return false end
	return E.possede(d, id) or E.estTesteur(joueur)
end
local function peutEquiperCouteau(joueur, d, id)
	if id == C.COUTEAU_CLASSIC then return true end
	local o = C.OBJET[id]
	if not o or not E.installe(id) then return false end
	if o.type == "sheriff" and not o.couteau then return false end
	return E.possede(d, id) or E.estTesteur(joueur)
end
E.peutEquiperSheriff = peutEquiperSheriff

-- id du modèle de couteau à donner (ArenaModeles.Knife_<id>) : le couteau choisi, sinon le Classic
function E.couteauModele(joueur, d)
	local id = d and d.couteau or C.COUTEAU_CLASSIC
	if not d or not peutEquiperCouteau(joueur, d, id) or not ctx.dossierModeles:FindFirstChild("Knife_" .. id) then
		id = C.COUTEAU_CLASSIC
	end
	return id
end
-- nom et rareté sur les armes données (carte d'arme du HUD) ; un HOLLYQUILL porte son numéro d'exemplaire
function E.decorerArmes(joueur, d, arme, cou)
	local function nom(o)
		local num = d and d.exemplaires[o.id]
		return num and (o.nom .. "  #" .. num .. "/" .. C.NOEL.LIMITE) or o.nom
	end
	local o = C.OBJET[tostring(arme:GetAttribute("Skin"))]
	if o then
		arme:SetAttribute("NomSkin", nom(o))
		arme:SetAttribute("PrixSkin", C.RARETE[o.rarete].prixEq)
	end
	local k = tostring(cou:GetAttribute("Skin"))
	local ok = C.OBJET[k]
	if k ~= C.COUTEAU_CLASSIC and ok then
		cou:SetAttribute("NomSkin", nom(ok))
		cou:SetAttribute("PrixSkin", C.RARETE[ok.rarete].prixEq)
	else
		cou:SetAttribute("NomSkin", nil)
		cou:SetAttribute("PrixSkin", nil)
	end
end

---------------------------------------------------------------------------
-- CHARGEMENT / SAUVEGARDE AVEC VERROU DE SESSION
---------------------------------------------------------------------------
-- Renvoie ok, donnees (table brute ou nil pour un nouveau joueur). ok = false : DataStore en panne (pas de
-- sauvegarde cette session, comme avant).
function E.chargerDonnees(joueur)
	local magasin = E.magasin
	if not magasin then return false, nil end
	local cle = "J_" .. joueur.UserId
	-- Studio : profil À PART (les tests ne touchent jamais aux vraies données). La 1re fois, copie du vrai profil.
	if STUDIO and E.magasinReel then
		local okS, studio = pcall(function() return magasin:GetAsync(cle) end)
		if okS and studio == nil then
			local okR, reel = pcall(function() return E.magasinReel:GetAsync(cle) end)
			if okR and type(reel) == "table" then
				reel.verrou = nil
				pcall(function() magasin:SetAsync(cle, reel) end)
			end
		end
	end
	-- (Studio, stores en mémoire) attribut ServerStorage « TestAncien » : le joueur arrive avec un VIEUX profil.
	-- (2026-12-12, LOBBY v4) profil du lobby v3 qui a des skins SUPPRIMÉS (camos, couteaux seuls) mêlés aux skins
	-- gardés, un skin et un couteau supprimés équipés, un HOLLYQUILL numéroté et des paliers réclamés -> on vérifie qu'il
	-- se charge sans erreur, ne perd que les supprimés, repasse sur Service / le Classic et garde #37 et ses kills
	if E.enMemoire and game:GetService("ServerStorage"):GetAttribute("TestAncien") and magasin.donnees[cle] == nil then
		magasin.donnees[cle] = {
			pieces = 12345, xp = 400, niveau = 23, kills = 812, morts = 640, victoires = 31, meilleureSerie = 14,
			suiteVictoires = 2, meilleureSuite = 4, seriePersistante = 3, versionSkins = 2, versionLobby = 1, versionPasse = 2,
			skins = { Service = true, Frontier = true, Marshal = true, Gaia = true, WaterGun = true, RGX_Crimson = true,
				Hollyquill = true, Stock = true, Tan = true, Sunset = true, Sakura = true, CandyCane = true, Frostbite = true,
				K_Ruby = true, K_Ranger = true, K_Rookie = true },
			exemplaires = { Hollyquill = 37 }, skin = "Sakura", couteau = "K_Ruby",
			passe = { premium = true, rf = { ["14"] = true, ["20"] = true }, rp = { ["10"] = true } },
			caisses = { Starter = 2, Noel = 1 }, offres = { STARTER_PACK = true },
			reglages = "{\"sensi\":0.62,\"volume\":0.8,\"fov\":78}",
			killsArmes = { RGX = 300, Gaia = 120, WaterGun = 45, Basique = 12, Sakura = 7, Stock = 50 },
		}
	end
	local essai = 0
	while joueur.Parent do
		essai += 1
		local verrouille, resultat = false, nil
		local ok, err = pcall(function()
			magasin:UpdateAsync(cle, function(ancien)
				verrouille, resultat = false, nil
				local d = type(ancien) == "table" and ancien or nil
				local v = d and d.verrou
				if type(v) == "table" and v.job ~= game.JobId and (os.time() - (tonumber(v.t) or 0)) < VERROU_EXPIRE and essai <= 8 then
					verrouille = true -- un autre serveur a encore la session (téléportation en cours) : on attend
					return nil
				end
				d = d or {}
				d.verrou = { job = game.JobId, t = os.time() }
				resultat = d
				return d
			end)
		end)
		if not ok then
			warn("[LOBBY] Chargement raté pour " .. joueur.Name .. " : " .. tostring(err))
			if essai >= 3 then return false, nil end
			task.wait(2)
		elseif not verrouille then
			return true, resultat
		else
			task.wait(2)
		end
	end
	return false, nil
end

-- Écrit les données ; liberer = true au départ du joueur (rend la session). Renvoie true si c'est écrit.
function E.ecrireDonnees(joueur, d, liberer)
	local magasin = E.magasin
	if not magasin or not d then return false end
	local cle = "J_" .. joueur.UserId
	local perdu = false
	local ok, err = pcall(function()
		magasin:UpdateAsync(cle, function(ancien)
			perdu = false
			local v = type(ancien) == "table" and ancien.verrou
			if type(v) == "table" and v.job ~= game.JobId and (os.time() - (tonumber(v.t) or 0)) < VERROU_EXPIRE then
				perdu = true -- un autre serveur a pris la session : surtout ne pas écraser ses données
				return nil
			end
			d.verrou = (not liberer) and { job = game.JobId, t = os.time() } or nil
			return d
		end)
	end)
	if not ok then warn("[LOBBY] Sauvegarde ratée pour " .. joueur.Name .. " : " .. tostring(err)) end
	if perdu then warn("[LOBBY] " .. joueur.Name .. " : session prise par un autre serveur, pas d'écriture ici.") end
	return ok and not perdu
end

---------------------------------------------------------------------------
-- MIGRATION : ajoute les champs du lobby sans rien enlever (appelé par charger, à chaque connexion)
---------------------------------------------------------------------------
function E.migrer(joueur, d)
	if type(d.passe) ~= "table" then d.passe = {} end
	local pa = d.passe
	pa.premium = pa.premium == true
	if type(pa.rf) ~= "table" then pa.rf = {} end -- paliers gratuits réclamés : { ["12"] = true }
	if type(pa.rp) ~= "table" then pa.rp = {} end -- paliers premium réclamés
	if type(d.caisses) ~= "table" then d.caisses = {} end
	for id, n in pairs(d.caisses) do
		d.caisses[id] = (C.CAISSE[id] and tonumber(n)) and math.max(0, math.floor(n)) or nil
	end
	if type(d.connexion) ~= "table" then d.connexion = { jour = 0, date = "", vu = true } end
	if type(d.classe) ~= "table" then d.classe = {} end
	local cl = d.classe
	cl.rp = tonumber(cl.rp) or C.CLASSE.RP_DEPART
	-- n / v / d / nul = duels joués / gagnés / perdus / nuls ; kills, serieMax = kills et meilleure série de kills EN
	-- CLASSÉ ; suite, suiteMax = victoires d'affilée en classé (séparées du mode normal)
	for _, k in ipairs({ "n", "v", "d", "nul", "kills", "serieMax", "suite", "suiteMax" }) do cl[k] = tonumber(cl[k]) or 0 end
	cl.best = tonumber(cl.best) or cl.rp
	if type(cl.recents) ~= "table" then cl.recents = {} end
	if type(d.recus) ~= "table" then d.recus = {} end
	if type(d.exemplaires) ~= "table" then d.exemplaires = {} end
	if type(d.offres) ~= "table" then d.offres = {} end
	if type(d.jourBonus) ~= "table" then d.jourBonus = { date = "", n = 0 } end
	-- (v1) NIVEAU = PALIER DU PASSE : on garde le niveau qu'avait le joueur (50 au plus) et son XP (sous le coût du
	-- palier). Les récompenses des paliers déjà atteints sont à réclamer dans le passe (rien n'est perdu).
	if (tonumber(d.versionLobby) or 0) < 1 then
		d.niveau = math.clamp(math.floor(tonumber(d.niveau) or 1), 1, C.PASSE.PALIERS_MAX)
		d.xp = math.max(0, math.floor(tonumber(d.xp) or 0))
		if d.niveau < C.PASSE.PALIERS_MAX then d.xp = math.min(d.xp, C.coutPalier(d.niveau) - 1) else d.xp = 0 end
		-- couteau : avant, il suivait le skin du Sheriff ; on garde ce qu'il voyait
		local o = C.OBJET[d.skin or ""]
		d.couteau = (o and o.couteau) and d.skin or C.COUTEAU_CLASSIC
		d.versionLobby = 1
	end
	d.niveau = math.clamp(math.floor(tonumber(d.niveau) or 1), 1, C.PASSE.PALIERS_MAX)
	if type(d.couteau) ~= "string" then d.couteau = C.COUTEAU_CLASSIC end
	-- (2026-12-12, LOBBY v4) MÉNAGE DES SKINS (une seule fois : versionSkins 3) : les skins supprimés (camos, couteaux
	-- seuls : absents de C.OBJET) sortent des skins du joueur, sans rien rendre (jeu pas encore sorti : décision du
	-- user). S'il en avait un d'équipé (Sheriff ou couteau), il repasse sur Service / le Classic juste en dessous. Les
	-- exemplaires numérotés (d.exemplaires) et les kills à vie (d.killsArmes) ne bougent pas.
	if (tonumber(d.versionSkins) or 0) < 3 then
		for id in pairs(d.skins) do
			if C.OBJET[id] == nil then d.skins[id] = nil end
		end
		d.versionSkins = 3
	end
	-- le HOLLYQUILL n'est plus offert : on ne le garde équipé que s'il est possédé (ou en mode testeur)
	if not peutEquiperSheriff(joueur, d, d.skin or "") then d.skin = ctx.CONFIG.SKIN_DEPART end
	if not peutEquiperCouteau(joueur, d, d.couteau) then d.couteau = C.COUTEAU_CLASSIC end
	-- exemplaire numéroté réservé mais pas enregistré (serveur tombé entre les deux) : on le rend
	local num = E.limite.p[tostring(joueur.UserId)]
	if num and not d.skins.Hollyquill then
		d.skins.Hollyquill = true
		d.exemplaires.Hollyquill = num
	end
	-- (2026-12-12, LOBBY v2) le passe a changé (plus lent, objets déplacés, WYRMFIRE au 50 premium). Le palier atteint
	-- (niveau) est gardé tel quel. Un palier DÉJÀ RÉCLAMÉ dont la nouvelle récompense est un objet pas encore possédé
	-- le donne tout de suite : personne ne perd ce qu'il a déjà gagné en avançant.
	if (tonumber(d.versionPasse) or 0) < 2 then
		local function objets(r, f)
			if type(r) ~= "table" then return end
			if r.t == "objet" then f(r.id) end
			if r.t == "lot" then for _, x in ipairs(r.liste) do objets(x, f) end end
		end
		for _, piste in ipairs({ { C.PASSE.GRATUIT, pa.rf }, { C.PASSE.PREMIUM, pa.rp } }) do
			for k, v in pairs(piste[2]) do
				if v then
					objets(piste[1][tonumber(k) or 0], function(id)
						if C.OBJET[id] and not E.possede(d, id) then d.skins[id] = true end
					end)
				end
			end
		end
		d.versionPasse = 2
	end
end

-- (2026-12-12) MODE CLASSÉ FERMÉ jusqu'à une date (C.CLASSE.OUVERTURE). En Studio, l'action Test « ouvertureClasse »
-- pose l'attribut ReplicatedStorage.OuvertureClasseTest (heure unix) pour essayer l'ouverture sans toucher au réglage.
function E.classeOuverture()
	local t = STUDIO and ReplicatedStorage:GetAttribute("OuvertureClasseTest")
	return tonumber(t) or C.classeOuverture()
end
function E.classeOuverte()
	return os.time() >= E.classeOuverture()
end

---------------------------------------------------------------------------
-- ÉTAT PUBLIÉ (attribut « Lobby » du joueur, JSON) : tout ce que les menus du lobby affichent
---------------------------------------------------------------------------
local function liste(set)
	local t = {}
	for k, v in pairs(set) do
		if v then table.insert(t, tonumber(k) or k) end
	end
	return t
end
function E.publier(joueur)
	local d = donnees(joueur)
	if not d then return end
	local inv = {}
	local tout = E.estTesteur(joueur)
	for _, o in ipairs(C.OBJETS) do
		if E.possede(d, o.id) then table.insert(inv, o.id) end
	end
	local cai = {}
	for id, n in pairs(d.caisses) do
		if n > 0 then cai[id] = n end
	end
	local niv = d.niveau
	local cl = d.classe
	local etat = {
		p = d.pieces, niv = niv, xp = d.xp,
		xpMax = niv < C.PASSE.PALIERS_MAX and C.coutPalier(niv) or C.ECO.XP_BONUS,
		prem = d.passe.premium, rf = liste(d.passe.rf), rp = liste(d.passe.rp),
		inv = inv, couteaux = E.couteauxPossedes(joueur, d), tout = tout or nil,
		eqS = d.skin, eqK = d.couteau, ex = d.exemplaires, cai = cai,
		cx = { j = d.connexion.jour, vu = d.connexion.vu == true, prochain = prochainMinuitUTC() },
		cl = { rp = cl.rp, n = cl.n, v = cl.v, d = cl.d, nul = cl.nul, best = cl.best,
			k = cl.kills, sm = cl.serieMax, su = cl.suite, sum = cl.suiteMax,
			ok = (niv >= C.CLASSE.PALIER_MIN or ctx.estAdmin(joueur)), file = ctx.classe and ctx.classe.enFile(joueur) or nil },
		off = d.offres, x2 = E.x2[joueur] == true, restr = E.restreint[joueur] == true,
		bj = (d.jourBonus.date == aujourdhui()) and math.max(0, C.ECO.BONUS_JOUR - d.jourBonus.n) or C.ECO.BONUS_JOUR,
		adm = ctx.estAdmin(joueur) or nil, -- admin : peut entrer dans le classé avant son ouverture (tests)
	}
	joueur:SetAttribute("Lobby", HttpService:JSONEncode(etat))
end

-- état commun à tous (ReplicatedStorage « LobbyGlobal ») : événement de Noël, compteur, objets pas installés
function E.publierGlobal()
	local limite = E.limiteTest or C.NOEL.LIMITE
	local manquants = {}
	for _, o in ipairs(C.OBJETS) do
		if not E.installe(o.id) then table.insert(manquants, o.id) end
	end
	ReplicatedStorage:SetAttribute("LobbyGlobal", HttpService:JSONEncode({
		noel = { actif = C.noelActif(), fin = C.finNoel(), restants = math.max(0, limite - E.limite.n), limite = limite },
		manquants = manquants, ids = C.ID_PRODUITS, file = ctx.classe and ctx.classe.nbFile or 0,
		classeServeur = ctx.classe and ctx.classe.estServeurClasse or nil,
		classeOuverture = E.classeOuverture(), -- heure unix d'ouverture du classé (compte à rebours des menus)
	}))
end

---------------------------------------------------------------------------
-- XP / PALIERS (le niveau du joueur = son palier du passe)
---------------------------------------------------------------------------
function E.donnerXp(joueur, montant)
	local d = donnees(joueur)
	montant = math.floor(tonumber(montant) or 0)
	if not d or montant <= 0 then return end
	d.xp += montant
	local monte, bonus = 0, 0
	while d.niveau < C.PASSE.PALIERS_MAX and d.xp >= C.coutPalier(d.niveau) do
		d.xp -= C.coutPalier(d.niveau)
		d.niveau += 1
		monte += 1
	end
	if d.niveau >= C.PASSE.PALIERS_MAX then
		while d.xp >= C.ECO.XP_BONUS do
			d.xp -= C.ECO.XP_BONUS
			d.pieces += C.ECO.BONUS_PIECES
			bonus += 1
		end
	end
	ctx.publier(joueur)
	if monte > 0 then
		ctx.R.Niveau:FireClient(joueur, d.niveau, 0)
		evt(joueur, { t = "palier", niv = d.niveau, n = monte })
	end
	if bonus > 0 then evt(joueur, { t = "bonus", pieces = bonus * C.ECO.BONUS_PIECES }) end
end

---------------------------------------------------------------------------
-- RÉCOMPENSES EN JEU
---------------------------------------------------------------------------
function E.debutMatch()
	E.match = {}
end
local function fiche(joueur)
	local f = E.match[joueur]
	if not f then
		f = { kills = 0, xp = 0, t0 = os.clock() }
		E.match[joueur] = f
	end
	return f
end
-- le joueur entre dans l'arène (sa présence compte depuis sa 1re entrée du match)
function E.entreeArene(joueur)
	fiche(joueur)
end
local function piecesJeu(joueur, n)
	return n * (E.x2[joueur] and C.ECO.MULT_X2 or 1)
end
-- kill (bot ou joueur) : pièces + XP, plafonnés par partie. Renvoie les pièces gagnées.
function E.recompenseKill(joueur, tete)
	local d = donnees(joueur)
	if not d then return 0 end
	local f = fiche(joueur)
	f.kills += 1
	if f.kills > C.ECO.KILLS_PAYES_MAX then return 0 end
	local gain = piecesJeu(joueur, C.ECO.PIECES_KILL + (tete and C.ECO.PIECES_TETE or 0))
	d.pieces += gain
	local xp = C.ECO.XP_KILL + (tete and C.ECO.XP_TETE or 0)
	f.xp += xp
	E.donnerXp(joueur, xp)
	return gain
end
-- fin d'une partie normale : rang (1 = 1er) ; renvoie pieces, xp, raison (nil si rien)
function E.finMatch(joueur, rang, classe, victoire)
	local d = donnees(joueur)
	local f = E.match[joueur]
	if not d or not f or not rang then return 0, 0, "absent" end
	if os.clock() - f.t0 < C.ECO.PRESENCE_MIN or not joueur:GetAttribute("Pret") then return 0, 0, "absent" end
	local pieces, xp
	if classe then
		pieces = C.ECO.PIECES_CLASSE_FIN + (victoire and C.ECO.PIECES_CLASSE_VICTOIRE or 0)
		xp = C.ECO.XP_CLASSE_FIN + (victoire and C.ECO.XP_CLASSE_VICTOIRE or 0)
	else
		pieces = C.ECO.PIECES_FIN + (C.ECO.PIECES_PLACE[rang] or 0)
		xp = C.ECO.XP_FIN + (C.ECO.XP_PLACE[rang] or 0)
	end
	pieces = piecesJeu(joueur, pieces)
	-- bonus du jour : les 3 premières parties finies de la journée comptent double en XP (kills compris)
	local jb = d.jourBonus
	if jb.date ~= aujourdhui() then jb.date, jb.n = aujourdhui(), 0 end
	local double = false
	if jb.n < C.ECO.BONUS_JOUR then
		jb.n += 1
		double = true
		xp += xp + f.xp
	end
	d.pieces += pieces
	E.donnerXp(joueur, xp)
	return pieces, xp, double and "bonus" or nil
end

---------------------------------------------------------------------------
-- RÉCOMPENSES (passe, connexion, produits)
---------------------------------------------------------------------------
-- donne une récompense ; renvoie une liste de « lignes » pour l'écran (objets obtenus, doublons...)
local donnerObjet
function E.donner(joueur, d, r, lignes)
	lignes = lignes or {}
	if type(r) ~= "table" then return lignes end
	if r.t == "pieces" then
		d.pieces += r.n
		table.insert(lignes, { t = "pieces", n = r.n })
	elseif r.t == "xp" then
		table.insert(lignes, { t = "xp", n = r.n })
		task.defer(E.donnerXp, joueur, r.n)
	elseif r.t == "caisse" then
		d.caisses[r.id] = (d.caisses[r.id] or 0) + (r.n or 1)
		table.insert(lignes, { t = "caisse", id = r.id, n = r.n or 1 })
	elseif r.t == "objet" then
		table.insert(lignes, donnerObjet(joueur, d, r.id))
	elseif r.t == "lot" then
		for _, x in ipairs(r.liste) do E.donner(joueur, d, x, lignes) end
	end
	return lignes
end
-- donne un objet ; déjà possédé = doublon rendu en pièces
donnerObjet = function(joueur, d, id)
	local o = C.OBJET[id]
	if not o then return { t = "rien" } end
	if E.possede(d, id) then
		local n = C.RARETE[o.rarete].doublon or 0
		d.pieces += n
		return { t = "objet", id = id, doublon = true, pieces = n }
	end
	d.skins[id] = true
	return { t = "objet", id = id }
end

---------------------------------------------------------------------------
-- LIMITE DES 100 HOLLYQUILL (tous serveurs) : DataStore « SS_Limites_v1 », clé C.NOEL.CLE_LIMITE,
-- valeur { n = exemplaires donnés, p = { [UserId] = numéro } }. UpdateAsync = jamais un 101e, même à la seconde près.
---------------------------------------------------------------------------
function E.lireLimite()
	if not E.magasinLimites then return end
	local ok, v = pcall(function() return E.magasinLimites:GetAsync(C.NOEL.CLE_LIMITE) end)
	if ok then
		v = type(v) == "table" and v or {}
		E.limite.n = tonumber(v.n) or 0
		E.limite.p = type(v.p) == "table" and v.p or {}
		E.limite.lu = os.clock()
		E.publierGlobal()
	end
end
-- réserve un exemplaire pour ce joueur : renvoie son numéro, ou nil (épuisé / panne)
function E.reserverExemplaire(joueur)
	if not E.magasinLimites then return nil end
	local uid = tostring(joueur.UserId)
	local limite = E.limiteTest or C.NOEL.LIMITE
	for _ = 1, 3 do
		local numero
		local ok = pcall(function()
			E.magasinLimites:UpdateAsync(C.NOEL.CLE_LIMITE, function(v)
				numero = nil
				v = type(v) == "table" and v or {}
				v.n = tonumber(v.n) or 0
				v.p = type(v.p) == "table" and v.p or {}
				if v.p[uid] then numero = v.p[uid] return nil end -- déjà le sien (jamais 2)
				if v.n >= limite then return nil end -- épuisé
				v.n += 1
				v.p[uid] = v.n
				numero = v.n
				E.limite.n, E.limite.p = v.n, v.p
				return v
			end)
		end)
		if ok then
			E.publierGlobal()
			return numero
		end
		task.wait(1)
	end
	return nil
end

---------------------------------------------------------------------------
-- CAISSES
---------------------------------------------------------------------------
function E.caisseDisponible(id)
	local c = C.CAISSE[id]
	if not c then return false end
	if c.evenement == "noel" then return C.noelActif() end
	return true
end
-- objets qui ne peuvent PAS sortir pour ce joueur (pas installés, HOLLYQUILL épuisé ou déjà à lui)
function E.indispo(joueur, d)
	local limite = E.limiteTest or C.NOEL.LIMITE
	return function(id)
		if not E.installe(id) then return true end
		local o = C.OBJET[id]
		if o and o.limite then
			if E.limite.n >= limite then return true end
			if d and E.possede(d, id) then return true end
		end
		return false
	end
end
function E.cotes(joueur, caisseId)
	local d = donnees(joueur)
	local res = {}
	for _, e in ipairs(C.chances(caisseId, E.indispo(joueur, d))) do
		table.insert(res, { id = e.id, rarete = e.rarete, pct = e.pct, possede = d and E.possede(d, e.id) or false, lot = e.lot })
	end
	return res
end
local rng = Random.new()
local function tirer(joueur, d, caisseId, exclure)
	local base = E.indispo(joueur, d)
	-- Studio (action Test « forcer ») : le prochain tirage donne cet objet s'il peut sortir de cette caisse
	if STUDIO and E.forcer then
		local f = E.forcer
		E.forcer = nil
		for _, e in ipairs(C.chances(caisseId, function(id) return base(id) or (exclure and exclure[id]) end)) do
			if e.id == f then return f end
		end
	end
	local liste = C.chances(caisseId, function(id) return base(id) or (exclure and exclure[id]) end)
	local x = rng:NextNumber() * 100
	local cumul = 0
	for _, e in ipairs(liste) do
		cumul += e.pct
		if x < cumul then return e.id end
	end
	return liste[#liste] and liste[#liste].id or nil
end
-- ouvre une caisse (déjà payée ou gagnée : le compte d.caisses est décrémenté ici). Renvoie le résultat ou nil, msg.
-- horsCompte = true (panneau admin, OPEN FREE) : un HOLLYQUILL qui sort ne prend PAS un des 100 (pas de numéro)
function E.ouvrir(joueur, d, caisseId, horsCompte)
	if (d.caisses[caisseId] or 0) <= 0 then return nil, "No crate" end
	d.caisses[caisseId] -= 1
	local exclure = {}
	local id = tirer(joueur, d, caisseId, exclure)
	local numero
	local o = id and C.entree(id) -- (2026-12-12, LOBBY v4) un skin ou un LOT
	if o and o.limite and not horsCompte then
		numero = E.reserverExemplaire(joueur)
		if not numero then
			-- épuisé entre-temps (ou panne) : on retire depuis les chances sans lui
			exclure[id] = true
			id = tirer(joueur, d, caisseId, exclure)
			o = id and C.entree(id)
		end
	end
	if not o then
		d.caisses[caisseId] += 1
		return nil, "Try again"
	end
	local res
	if C.LOT[id] then
		-- (2026-12-12, LOBBY v4) un LOT : donné tout de suite (pièces, caisse ; l'XP passe par E.donnerXp juste après)
		local r = C.LOT[id].r
		E.donner(joueur, d, r)
		res = { caisse = caisseId, id = id, rarete = o.rarete, lot = table.clone(r) }
	else
		local ligne = donnerObjet(joueur, d, id)
		if numero then d.exemplaires[id] = numero end
		res = { caisse = caisseId, id = id, rarete = o.rarete, doublon = ligne.doublon, pieces = ligne.pieces, numero = numero }
	end
	ctx.publier(joueur)
	if numero then
		-- un HOLLYQUILL : écrit tout de suite
		task.spawn(E.ecrireDonnees, joueur, d, false)
		E.annoncer(joueur, id, numero)
	else
		ctx.sauvegarderAsync(joueur)
	end
	return res
end
-- annonce à tout le serveur (fil des messages) quand un HOLLYQUILL sort
function E.annoncer(joueur, id, numero)
	for _, j in ipairs(Players:GetPlayers()) do
		evt(j, { t = "annonce", nom = joueur.DisplayName, id = id, numero = numero })
	end
end

---------------------------------------------------------------------------
-- CONNEXION (10 jours)
---------------------------------------------------------------------------
function E.connexion(joueur, d)
	local cx = d.connexion
	if cx.date == aujourdhui() then return end
	local jour = (math.floor(tonumber(cx.jour) or 0) % #C.CONNEXION) + 1
	local r = C.CONNEXION[jour]
	-- (2026-12-12) la CHRISTMAS CRATE X2 seulement pendant Noël ET tant qu'il reste des HOLLYQUILL (sinon la version
	-- normale du 10e jour : BOUNTY CRATE)
	if r.noel and C.noelActif() and E.limite.n < (E.limiteTest or C.NOEL.LIMITE) then r = r.noel end
	local lignes = E.donner(joueur, d, r)
	cx.jour, cx.date, cx.vu = jour, aujourdhui(), false
	cx.lignes = lignes
	ctx.publier(joueur)
	ctx.sauvegarderAsync(joueur)
end

---------------------------------------------------------------------------
-- ACHATS ROBUX
---------------------------------------------------------------------------
local function appliquerProduit(joueur, d, produit)
	local lignes = {}
	local ouverture
	if produit.type == "pieces" then
		E.donner(joueur, d, { t = "pieces", n = produit.n }, lignes)
	elseif produit.type == "premium" or produit.type == "premiumPlus" then
		if d.passe.premium then
			E.donner(joueur, d, { t = "pieces", n = C.ECO.PIECES_PREMIUM_DOUBLE }, lignes) -- déjà premium (ne devrait pas arriver) : rendu en pièces
		else
			d.passe.premium = true
			table.insert(lignes, { t = "premium" })
		end
		if produit.type == "premiumPlus" then
			E.donnerPaliers(joueur, d, produit.n, lignes)
		end
	elseif produit.type == "paliers" then
		E.donnerPaliers(joueur, d, produit.n, lignes)
	elseif produit.type == "caisse" then
		if E.restreint[joueur] then
			-- pays où c'est interdit (ne devrait pas arriver : le bouton est caché) : le prix en pièces
			-- (LOBBY v4) caisse plus vendue en pièces (STARTER) : ~15 pièces par Robux
			E.donner(joueur, d, { t = "pieces", n = C.CAISSE[produit.id].prix or produit.robux * 15 }, lignes)
		else
			d.caisses[produit.id] = (d.caisses[produit.id] or 0) + 1
			ouverture = produit.id
		end
	elseif produit.type == "pack" then
		d.offres[produit.cle] = true
		for _, r in ipairs(produit.liste) do E.donner(joueur, d, r, lignes) end
	end
	if produit.unique then d.offres[produit.cle] = true end
	return lignes, ouverture
end
-- +n paliers (sans dépasser 50 ; au-delà : C.ECO.PIECES_PALIER_EN_TROP pièces par palier)
function E.donnerPaliers(joueur, d, n, lignes)
	local reste = 0
	for _ = 1, n do
		if d.niveau < C.PASSE.PALIERS_MAX then
			d.niveau += 1
		else
			reste += 1
		end
	end
	if d.niveau >= C.PASSE.PALIERS_MAX then d.xp = 0 end
	if reste > 0 then E.donner(joueur, d, { t = "pieces", n = reste * C.ECO.PIECES_PALIER_EN_TROP }, lignes) end
	table.insert(lignes, { t = "paliers", n = n, niv = d.niveau })
	task.defer(function()
		ctx.R.Niveau:FireClient(joueur, d.niveau, 0)
		evt(joueur, { t = "palier", niv = d.niveau, n = n })
	end)
end

-- produitForce : (Studio, action Test « recu ») produit choisi par sa clé, les ID Roblox n'existant pas encore
local function traiterRecu(info, produitForce)
	local joueur = Players:GetPlayerByUserId(info.PlayerId)
	if not joueur then return Enum.ProductPurchaseDecision.NotProcessedYet end
	local d
	for _ = 1, 40 do -- jusqu'à 20 s le temps que ses données arrivent
		d = donnees(joueur)
		if d or not joueur.Parent then break end
		task.wait(0.5)
	end
	if not d or not ctx.chargeOk[joueur] then return Enum.ProductPurchaseDecision.NotProcessedYet end
	local cle = tostring(info.PurchaseId)
	E.recusNonEcrits[joueur] = E.recusNonEcrits[joueur] or {}
	if d.recus[cle] then
		-- déjà donné : jamais 2 fois. « Accordé » seulement une fois l'achat ÉCRIT dans la sauvegarde
		if E.recusNonEcrits[joueur][cle] then
			if not E.ecrireDonnees(joueur, d, false) then return Enum.ProductPurchaseDecision.NotProcessedYet end
			E.recusNonEcrits[joueur][cle] = nil
		end
		return Enum.ProductPurchaseDecision.PurchaseGranted
	end
	local produit = produitForce or C.produitParId(info.ProductId)
	if not produit then
		warn("[LOBBY] Produit inconnu : " .. tostring(info.ProductId))
		return Enum.ProductPurchaseDecision.NotProcessedYet
	end
	local okA, lignes, ouverture = pcall(appliquerProduit, joueur, d, produit)
	if not okA then
		warn("[LOBBY] Achat " .. produit.cle .. " : " .. tostring(lignes))
		return Enum.ProductPurchaseDecision.NotProcessedYet
	end
	d.recus[cle] = os.time()
	-- on garde les 80 derniers reçus (les plus vieux sont réglés depuis longtemps)
	local n = 0
	for _ in pairs(d.recus) do n += 1 end
	if n > 80 then
		local tri = {}
		for k, t in pairs(d.recus) do table.insert(tri, { k = k, t = t }) end
		table.sort(tri, function(a, b) return a.t < b.t end)
		for i = 1, n - 80 do d.recus[tri[i].k] = nil end
	end
	local res
	if ouverture then res = E.ouvrir(joueur, d, ouverture) end
	ctx.publier(joueur)
	local ecrit = E.ecrireDonnees(joueur, d, false)
	evt(joueur, { t = "achat", cle = produit.cle, lignes = lignes })
	if res then evt(joueur, { t = "ouverture", res = res }) end
	if not ecrit then
		E.recusNonEcrits[joueur][cle] = true
		return Enum.ProductPurchaseDecision.NotProcessedYet -- Roblox réessaiera ; d.recus évite le double
	end
	return Enum.ProductPurchaseDecision.PurchaseGranted
end
local function processReceipt(info)
	return traiterRecu(info, nil)
end

local function verifierX2(joueur)
	local id = C.ID_PRODUITS.X2_COINS
	if id == 0 then return end
	local ok, a = pcall(function() return MarketplaceService:UserOwnsGamePassAsync(joueur.UserId, id) end)
	if ok then
		E.x2[joueur] = a == true
		E.publier(joueur)
	end
end

local function verifierPolitique(joueur)
	-- tant que PolicyService n'a pas répondu : prudent (objets aléatoires payants cachés et refusés)
	E.restreint[joueur] = true
	for essai = 1, 3 do
		local ok, info = pcall(function() return PolicyService:GetPolicyInfoForPlayerAsync(joueur) end)
		if ok and type(info) == "table" then
			E.restreint[joueur] = info.ArePaidRandomItemsRestricted == true
			E.publier(joueur)
			return
		end
		task.wait(2 * essai)
	end
	-- politique inconnue : on reste prudent (objets aléatoires payants cachés)
	E.restreint[joueur] = true
	E.publier(joueur)
end

---------------------------------------------------------------------------
-- ACTIONS DES MENUS (RemoteFunction « Lobby »)
---------------------------------------------------------------------------
local A = {}
A.Equiper = function(joueur, d, genre, id)
	if genre == "sheriff" then
		if not peutEquiperSheriff(joueur, d, id) then return false, "Not owned" end
		d.skin = id
	elseif genre == "couteau" then
		if not peutEquiperCouteau(joueur, d, id) then return false, "Not owned" end
		d.couteau = id
	else
		return false, "?"
	end
	ctx.publier(joueur)
	ctx.sauvegarderAsync(joueur)
	return true, "Equipped"
end
A.Cotes = function(joueur, d, caisseId)
	if not C.CAISSE[caisseId] then return false, "?" end
	return true, E.cotes(joueur, caisseId)
end
A.Ouvrir = function(joueur, d, caisseId, mode)
	local c = C.CAISSE[caisseId]
	if not c then return false, "?" end
	if joueur:GetAttribute("EnArene") then return false, "Finish your match first" end
	if mode == "pieces" then
		if c.gagnable or not c.prix then return false, "This crate can only be won" end
		if E.restreint[joueur] then return false, "Crates can't be bought in your country" end
		if not E.caisseDisponible(caisseId) then return false, "This crate is no longer available" end
		if d.pieces < c.prix then return false, "Not enough coins" end
		d.pieces -= c.prix
		d.caisses[caisseId] = (d.caisses[caisseId] or 0) + 1
	elseif (d.caisses[caisseId] or 0) <= 0 then
		return false, "You don't have this crate"
	end
	local res, msg = E.ouvrir(joueur, d, caisseId)
	if not res then return false, msg end
	return true, res
end
-- (2026-12-12, LOBBY v3) ouvre n caisses DÉJÀ POSSÉDÉES d'un coup (les 5 CHRISTMAS CRATE X2 du 10e jour) : jamais
-- d'achat ici. Renvoie la liste des résultats (même format que Ouvrir), dans l'ordre des tirages.
A.OuvrirLot = function(joueur, d, caisseId, n)
	if not C.CAISSE[caisseId] then return false, "?" end
	if joueur:GetAttribute("EnArene") then return false, "Finish your match first" end
	n = math.floor(tonumber(n) or 0)
	if n < 1 or n > 5 then return false, "?" end
	if (d.caisses[caisseId] or 0) < n then return false, "You don't have this crate" end
	local liste = {}
	for _ = 1, n do
		local res, msg = E.ouvrir(joueur, d, caisseId)
		if not res then
			if #liste == 0 then return false, msg end
			break
		end
		table.insert(liste, res)
	end
	return true, liste
end
A.Reclamer = function(joueur, d, piste, n)
	n = math.floor(tonumber(n) or 0)
	local liste = (piste == "P") and C.PASSE.PREMIUM or C.PASSE.GRATUIT
	local fait = (piste == "P") and d.passe.rp or d.passe.rf
	local r = liste[n]
	if not r then return false, "?" end
	if n > d.niveau then return false, "Reach tier " .. n .. " first" end
	if piste == "P" and not d.passe.premium and n ~= 1 then return false, "Premium Pass needed" end
	if fait[tostring(n)] then return false, "Already claimed" end
	fait[tostring(n)] = true
	local lignes = E.donner(joueur, d, r)
	ctx.publier(joueur)
	ctx.sauvegarderAsync(joueur)
	return true, lignes
end
A.ReclamerTout = function(joueur, d)
	local lignes = {}
	for n = 1, d.niveau do
		if not d.passe.rf[tostring(n)] then
			d.passe.rf[tostring(n)] = true
			E.donner(joueur, d, C.PASSE.GRATUIT[n], lignes)
		end
		if (d.passe.premium or n == 1) and not d.passe.rp[tostring(n)] then
			d.passe.rp[tostring(n)] = true
			E.donner(joueur, d, C.PASSE.PREMIUM[n], lignes)
		end
	end
	ctx.publier(joueur)
	ctx.sauvegarderAsync(joueur)
	return true, lignes
end
A.VuJour = function(joueur, d)
	d.connexion.vu = true
	d.connexion.lignes = nil
	ctx.publier(joueur)
	return true, true
end
A.Jour = function(joueur, d)
	return true, { jour = d.connexion.jour, lignes = d.connexion.lignes, vu = d.connexion.vu }
end
-- SKIN SHOP : achat direct en pièces, SEULEMENT dans les pays où les caisses payantes sont interdites
A.AcheterDirect = function(joueur, d, id)
	if not E.restreint[joueur] then return false, "Open crates to get skins" end
	local o = C.OBJET[id]
	if not o or not E.installe(id) then return false, "?" end
	if o.source ~= "caisse" and not (o.source == "noel" and not o.limite and C.noelActif()) then return false, "Not for sale" end
	if E.possede(d, id) then return false, "Already owned" end
	local prix = C.RARETE[o.rarete].direct
	if not prix or d.pieces < prix then return false, "Not enough coins" end
	d.pieces -= prix
	d.skins[id] = true
	ctx.publier(joueur)
	ctx.sauvegarderAsync(joueur)
	return true, { t = "objet", id = id }
end
A.Classe = function(joueur, d, quoi)
	if not ctx.classe then return false, "Ranked unavailable" end
	if quoi == "rejoindre" then return ctx.classe.rejoindre(joueur) end
	if quoi == "quitter" then return ctx.classe.quitter(joueur) end
	return false, "?"
end
-- OUTILS DE TEST (Studio, ou admin) : simuler les jours, donner des pièces, régler le palier...
A.Test = function(joueur, d, quoi, valeur)
	-- seulement dans Studio (profil de test à part) : en jeu publié, personne ne peut se donner quoi que ce soit
	if not STUDIO then return false, "Studio only" end
	if quoi == "pieces" then
		d.pieces = math.max(0, d.pieces + (tonumber(valeur) or 0))
	elseif quoi == "palier" then
		d.niveau = math.clamp(math.floor(tonumber(valeur) or 1), 1, C.PASSE.PALIERS_MAX)
		d.xp = 0
	elseif quoi == "xp" then
		E.donnerXp(joueur, tonumber(valeur) or 0)
	elseif quoi == "jour" then
		-- simule le jour suivant : la récompense du jour d'après tombe tout de suite
		d.connexion.date = ""
		E.connexion(joueur, d)
	elseif quoi == "jourA" then
		d.connexion.jour = math.clamp(math.floor(tonumber(valeur) or 0), 0, #C.CONNEXION)
		d.connexion.date = ""
		E.connexion(joueur, d)
	elseif quoi == "caisse" then
		if C.CAISSE[valeur] then d.caisses[valeur] = (d.caisses[valeur] or 0) + 1 end
	elseif quoi == "premium" then
		d.passe.premium = not d.passe.premium
	elseif quoi == "recu" then
		-- simule un reçu Robux (valeur = "CLE|PurchaseId") ; deux fois le même PurchaseId = donné une seule fois
		local cleP, achat = string.match(tostring(valeur), "^([%w_]+)|(.+)$")
		local produit = cleP and C.PRODUIT[cleP]
		if not produit then return false, "bad product" end
		local decision = traiterRecu({ PlayerId = joueur.UserId, ProductId = 0, PurchaseId = achat }, produit)
		return true, decision.Name
	elseif quoi == "resetPasse" then
		d.passe.rf, d.passe.rp = {}, {}
	elseif quoi == "forcer" then
		E.forcer = valeur
	elseif quoi == "limiteTest" then
		-- Studio : abaisse la limite (ex. 1) pour tester l'épuisement ; nil = 100
		E.limiteTest = tonumber(valeur)
		E.publierGlobal()
	elseif quoi == "retirer" then
		d.skins[valeur] = nil
		d.exemplaires[valeur] = nil
	elseif quoi == "restreint" then
		E.restreint[joueur] = not E.restreint[joueur]
	elseif quoi == "classeResultat" then
		if ctx.classe then ctx.classe.simuler(joueur, tonumber(valeur) or 1) end
	elseif quoi == "rp" then
		d.classe.rp = math.max(0, math.floor(tonumber(valeur) or C.CLASSE.RP_DEPART))
	elseif quoi == "ouvertureClasse" then
		-- (2026-12-12) essai de l'ouverture du classé : valeur = secondes à partir de maintenant (0 = ouvert tout de
		-- suite, 30 = dans 30 s) ; nil = retour au vrai réglage C.CLASSE.OUVERTURE
		local s = tonumber(valeur)
		ReplicatedStorage:SetAttribute("OuvertureClasseTest", s and (os.time() + s) or nil)
		E.publierGlobal()
		for _, j in ipairs(Players:GetPlayers()) do if ctx.donnees[j] then ctx.publier(j) end end
	else
		return false, "?"
	end
	ctx.publier(joueur)
	return true, quoi
end

---------------------------------------------------------------------------
-- INIT
---------------------------------------------------------------------------
-- ctx = { CONFIG, SKINS, SKIN_PAR_ID, donnees, chargeOk, publier, sauvegarderAsync, estAdmin, R, dossierRemotes,
--         dossierModeles, classe (module Classe, optionnel) }
function E.init(contexte)
	ctx = contexte
	local nom = ctx.CONFIG.DATASTORE
	if STUDIO then
		E.magasin = store(nom .. "_STUDIO")
		E.magasinReel = store(nom)
		E.magasinLimites = store("SS_Limites_v1_STUDIO")
		-- Studio SANS « Enable Studio Access to API Services » : stores EN MÉMOIRE (vidés à la fin du Play) pour
		-- pouvoir tout tester quand même (achats, caisses, limite, passe). Jamais en jeu publié.
		local okSonde = E.magasin and pcall(function() return E.magasin:GetAsync("Sonde") end)
		if not okSonde then
			warn("[LOBBY] Studio sans accès aux DataStores : sauvegarde EN MÉMOIRE pour ce Play (rien n'est gardé).")
			E.magasin = E.memoire()
			E.magasinReel = nil
			E.magasinLimites = E.memoire()
			E.enMemoire = true
		end
	else
		E.magasin = store(nom)
		E.magasinLimites = store("SS_Limites_v1")
	end
	ctx.evt = Instance.new("RemoteEvent")
	ctx.evt.Name = "LobbyEvt"
	ctx.evt.Parent = ctx.dossierRemotes
	local rf = Instance.new("RemoteFunction")
	rf.Name = "Lobby"
	rf.Parent = ctx.dossierRemotes
	local derniers = {}
	rf.OnServerInvoke = function(joueur, action, ...)
		local d = donnees(joueur)
		if not d then return false, "Loading..." end
		local f = type(action) == "string" and A[action]
		if not f then return false, "?" end
		-- pas plus de 8 actions par seconde
		local t = os.clock()
		local h = derniers[joueur] or {}
		derniers[joueur] = h
		table.insert(h, t)
		while h[1] and t - h[1] > 1 do table.remove(h, 1) end
		if #h > 8 then return false, "Slow down" end
		local ok, a, b = pcall(f, joueur, d, ...)
		if not ok then
			warn("[LOBBY] action " .. action .. " : " .. tostring(a))
			return false, "Error"
		end
		return a, b
	end
	Players.PlayerRemoving:Connect(function(j)
		derniers[j] = nil
		E.restreint[j] = nil
		E.x2[j] = nil
		E.match[j] = nil
		E.recusNonEcrits[j] = nil -- ses reçus partent avec la sauvegarde du départ (ArenaServer)
	end)
	MarketplaceService.ProcessReceipt = processReceipt
	MarketplaceService.PromptGamePassPurchaseFinished:Connect(function(joueur, id, achete)
		if achete and id == C.ID_PRODUITS.X2_COINS then
			E.x2[joueur] = true
			E.publier(joueur)
		end
	end)
	task.spawn(function()
		while true do
			E.lireLimite()
			task.wait(60)
		end
	end)
	-- fin de l'événement de Noël : le global change tout seul à l'heure dite
	task.spawn(function()
		local actif = C.noelActif()
		while true do
			task.wait(30)
			if C.noelActif() ~= actif then
				actif = C.noelActif()
				E.publierGlobal()
			end
		end
	end)
	E.publierGlobal()
end

-- à l'arrivée du joueur (après le chargement de ses données)
function E.surArrivee(joueur)
	local d = donnees(joueur)
	if not d then return end
	if E.restreint[joueur] == nil then E.restreint[joueur] = true end -- prudent tant que PolicyService n'a pas répondu
	E.connexion(joueur, d)
	task.spawn(verifierPolitique, joueur)
	task.spawn(verifierX2, joueur)
end

return E
