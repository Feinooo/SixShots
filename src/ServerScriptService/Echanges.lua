--[[
	SIX SHOTS — PROFILS ET ÉCHANGES ENTRE JOUEURS (ModuleScript, ServerScriptService.Echanges) — 2026-12-19
	Demande du user : « des doublons [...] une option pour pouvoir trade avec les gens : si on clique sur l'avatar de la
	personne on puisse voir son profil ou lui demander de faire un échange ».
	Branché par Economie.init (Ech.init(ctx, E, A)) : ajoute ses actions à la RemoteFunction ArenaRemotes.Lobby et
	envoie ses événements par LobbyEvt. Côté client : StarterPlayerScripts.ClientLobby.Echanges.

	Règles (décisions du user) : que des skins (pas de pièces) ; ne s'échangent pas : les 5 Sheriffs de départ, les
	skins du passe de combat, le couteau Classic (LobbyCommun C.echangeable) ; le Sheriff et le couteau d'un bundle
	(HOLLYQUILL) s'échangent séparément ou ensemble ; un bot du lobby montre un profil mais refuse les échanges.

	Sûreté :
	  - tout est vérifié ici (le client ne fait que proposer) : objets possédés, échangeables, numéros détenus ;
	  - une offre qui change remet les deux « prêts » à zéro, et on n'accepte que la VERSION de l'offre qu'on a vue ;
	    quand les deux sont prêts : C.ECHANGE.COMPTE s de compte à rebours (chacun peut encore annuler), puis l'échange
	    se fait d'un bloc (calculé sur des copies, appliqué seulement si tout passe : jamais à moitié) et les deux
	    sauvegardes partent tout de suite ;
	  - Roblox : PolicyService IsPaidItemTradingAllowed vrai pour les DEUX joueurs (Economie : E.echangePermis) ;
	  - jamais en match, sur un serveur de duel classé, dans la file du classé, ni si ses données n'ont pas chargé.

	Actions (Et.action côté client) : Profil(cible), EchangeDemander(cible), EchangeRepondre(uid, oui),
	EchangeOffre(liste), EchangePret(version, oui), EchangeAnnuler(), EchangeTest() (Studio + admin : un faux partenaire).
	cible = UserId d'un joueur, ou nom d'un bot du lobby (workspace.LobbyBots).
	Événements (LobbyEvt) : echangeDemande, echangeRefus, echangeOuvert, echangeMaj, echangeFerme, echangeFini.
	Une offre = liste d'exemplaires { g = "S" / "K", id, num = numéro ou nil }.
]]

local Players = game:GetService("Players")
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local RunService = game:GetService("RunService")
local DataStoreService = game:GetService("DataStoreService")

local C = require(ReplicatedStorage:WaitForChild("LobbyCommun"))

local Ech = {}
local ctx, E
local STUDIO = RunService:IsStudio()
local CE = C.ECHANGE
local INACTIF_MAX = 300 -- s sans rien dans un échange ouvert : il se ferme tout seul

local demandes = {}        -- [cible] = { [demandeur] = os.clock() d'expiration }
local dernieresDemandes = {} -- [demandeur] = { [cible] = os.clock() de la dernière demande }
local sessions = {}        -- [joueur] = session ouverte
local compteurSessions = 0
local journal = nil        -- DataStore des échanges (support : qui a donné quoi à qui, quand)

---------------------------------------------------------------------------
-- OUTILS
---------------------------------------------------------------------------
-- faux partenaire de test (Studio) : une table, pas un Player
local function estFaux(j) return type(j) == "table" end
local function evt(j, t)
	if estFaux(j) then
		if j.surEvt then task.spawn(j.surEvt, t) end
		return
	end
	if j and j.Parent and ctx.evt then ctx.evt:FireClient(j, t) end
end
local function donneesDe(j)
	if estFaux(j) then return j.d end
	if not (j and ctx.chargeOk[j]) then return nil end
	return ctx.donnees[j]
end
local function nomDe(j) return j.DisplayName or j.Name end

-- pourquoi ce joueur ne peut pas échanger maintenant (nil = il peut). moi = c'est celui qui demande.
local function raisonPasLibre(j, moi)
	if estFaux(j) then return nil end
	if not (j and j.Parent) then return "This player left" end
	if ReplicatedStorage:GetAttribute("ServeurClasse") == true or (ctx.classe and ctx.classe.estServeurClasse == true) then
		return "Trading isn't available on this server"
	end
	if not ctx.chargeOk[j] then return moi and "Loading..." or "This player is still loading" end
	if E.echangePermis[j] ~= true then
		return moi and "Trading isn't available for your account" or "This player can't trade"
	end
	-- (2026-12-23) contre les comptes créés à la chaîne (les caisses donnent maintenant des skins) : les échanges s'ouvrent
	-- après C.ECHANGE.PARTIES_MIN parties finies. Pas pour l'équipe du jeu (OWNER, ADMIN).
	local dj = ctx.donnees[j]
	local reste = CE.PARTIES_MIN - (dj and tonumber(dj.parties) or 0)
	if reste > 0 and not ctx.estAdmin(j) then
		return moi and ("Matches to finish before you can trade: " .. reste) or "This player can't trade yet"
	end
	if j:GetAttribute("EnArene") == true then return moi and "You're in a match" or "This player is in a match" end
	if ctx.classe and type(ctx.classe.enFile) == "function" and ctx.classe.enFile(j) then
		return moi and "Leave the ranked queue first" or "This player is in the ranked queue"
	end
	return nil
end

---------------------------------------------------------------------------
-- OFFRES : lecture (vérifiée) et échange d'un bloc
---------------------------------------------------------------------------
-- offre envoyée par le client -> liste propre { { g, id, num }, ... } | nil, raison
local function lireOffre(d, brut)
	if type(brut) ~= "table" then return nil, "?" end
	local n = #brut
	if n > CE.MAX_OBJETS then return nil, "Too many skins" end
	local propre, sansNum, zeros, vus = {}, {}, {}, {}
	for i = 1, n do
		local x = brut[i]
		if type(x) ~= "table" then return nil, "?" end
		local g, id, num = x.g, x.id, x.num
		if (g ~= "S" and g ~= "K") or type(id) ~= "string" then return nil, "?" end
		if not C.echangeable(g, id) or not E.sorti(id) then return nil, "This skin can't be traded" end -- (2026-12-31) ni avant sa sortie
		if num ~= nil then
			num = tonumber(num)
			if not num then return nil, "?" end
			local cle = C.clePartie(g, id) .. "#" .. num
			if num == 0 then
				-- (2026-12-22) exemplaires d'admin #000 : ils portent tous le même numéro, on les compte
				zeros[cle] = (zeros[cle] or 0) + 1
				local aLui = 0
				for _, x in ipairs(E.numeros(d, g, id)) do
					if x == 0 then aLui += 1 end
				end
				if zeros[cle] > aLui then return nil, "You don't own this skin anymore" end
			else
				if vus[cle] then return nil, "?" end
				vus[cle] = true
				if not table.find(E.numeros(d, g, id), num) then return nil, "You don't own this skin anymore" end
			end
		else
			local cle = C.clePartie(g, id)
			sansNum[cle] = (sansNum[cle] or 0) + 1
			local libres = E.nombre(d, g, id) - #E.numeros(d, g, id)
			if sansNum[cle] > libres then return nil, "You don't own this skin anymore" end
			if sansNum[cle] > libres - E.nombreLies(d, g, id) then return nil, "This skin can't be traded" end -- (2026-12-23) lié
		end
		table.insert(propre, { g = g, id = id, num = num })
	end
	return propre
end
Ech.lireOffre = lireOffre

local CHAMPS = { "skins", "doublons", "lames", "numeros", "exemplaires", "lies" }
local function copie(d)
	local c = { starter = d.starter }
	for _, k in ipairs(CHAMPS) do
		c[k] = {}
		for a, b in pairs(d[k] or {}) do c[k][a] = type(b) == "table" and table.clone(b) or b end
	end
	return c
end
local function recopier(d, c)
	for _, k in ipairs(CHAMPS) do
		if type(d[k]) ~= "table" then d[k] = {} end
		table.clear(d[k])
		for a, b in pairs(c[k]) do d[k][a] = b end
	end
end
-- A donne oA et reçoit oB (et B l'inverse) : calculé sur des copies, recopié seulement si TOUT passe
local function appliquer(dA, dB, oA, oB)
	local cA, cB = copie(dA), copie(dB)
	for _, x in ipairs(oA) do if not E.retirerUn(cA, x.g, x.id, x.num) then return false end end
	for _, x in ipairs(oB) do if not E.retirerUn(cB, x.g, x.id, x.num) then return false end end
	for _, x in ipairs(oA) do if not E.ajouterUn(cB, x.g, x.id, x.num) then return false end end
	for _, x in ipairs(oB) do if not E.ajouterUn(cA, x.g, x.id, x.num) then return false end end
	recopier(dA, cA)
	recopier(dB, cB)
	return true
end
Ech.appliquer = appliquer

---------------------------------------------------------------------------
-- SESSIONS
---------------------------------------------------------------------------
local function autreDe(s, j) return s.a == j and s.b or s.a end

local function etatPour(s, j, type_)
	local autre = autreDe(s, j)
	return {
		t = type_ or "echangeMaj", id = s.id, v = s.v,
		moi = { offre = s.offre[j], pret = s.pret[j] == true },
		lui = { offre = s.offre[autre], pret = s.pret[autre] == true, nom = nomDe(autre), uid = autre.UserId },
		fin = s.fin, -- heure serveur (workspace:GetServerTimeNow) de la fin du compte à rebours, ou nil
	}
end
local function envoyer(s, type_)
	evt(s.a, etatPour(s, s.a, type_))
	evt(s.b, etatPour(s, s.b, type_))
end

-- ferme la session ; raison (montrée aux deux) : "cancel", "left", "match", "idle", "changed", "error" ; par = qui l'a fermée
local function fermer(s, raison, par, sansMessage)
	if s.ferme then return end
	s.ferme = true
	s.jeton += 1
	for _, c in ipairs(s.conns) do c:Disconnect() end
	for _, j in ipairs({ s.a, s.b }) do
		if sessions[j] == s then sessions[j] = nil end
		if not sansMessage then evt(j, { t = "echangeFerme", id = s.id, raison = raison, par = par and nomDe(par) or nil, moi = par == j }) end
	end
end

-- une offre ou un « prêt » a changé : tout le monde redevient « pas prêt », le compte à rebours s'arrête
local function changer(s)
	s.v += 1
	s.jeton += 1
	s.pret = {}
	s.fin = nil
	s.actif = os.clock()
end

-- les deux sont prêts et le compte à rebours est fini : L'ÉCHANGE
local function historique(d, autre, donne, recu)
	if type(d.echanges) ~= "table" then d.echanges = {} end
	table.insert(d.echanges, 1, { t = os.time(), avec = nomDe(autre), uid = autre.UserId, d = donne, r = recu })
	while #d.echanges > CE.HISTORIQUE do table.remove(d.echanges) end
end

local function finir(s, jeton)
	if s.ferme or s.jeton ~= jeton then return end
	if not (s.pret[s.a] and s.pret[s.b]) then return end
	local dA, dB = donneesDe(s.a), donneesDe(s.b)
	if not dA or not dB or raisonPasLibre(s.a, true) or raisonPasLibre(s.b, true) then
		fermer(s, "cancel")
		return
	end
	local oA = lireOffre(dA, s.offre[s.a])
	local oB = lireOffre(dB, s.offre[s.b])
	if not oA or not oB or #oA + #oB == 0 then
		fermer(s, "changed")
		return
	end
	if not appliquer(dA, dB, oA, oB) then
		fermer(s, "error")
		return
	end
	for _, p in ipairs({ { s.a, dA, oA, oB }, { s.b, dB, oB, oA } }) do
		local j, d, donne, recu = p[1], p[2], p[3], p[4]
		if not estFaux(j) then
			historique(d, autreDe(s, j), donne, recu)
			pcall(E.verifierEquipement, j, d)
			ctx.publier(j)
			task.spawn(ctx.sauvegarder, j) -- (2026-12-23) les DEUX tout de suite, sans l'attente de 6,6 s de sauvegarderAsync
		end
		evt(j, { t = "echangeFini", id = s.id, nom = nomDe(autreDe(s, j)), donne = donne, recu = recu })
	end
	fermer(s, nil, nil, true)
	-- journal (support) : jamais depuis Studio
	if journal and not STUDIO and not estFaux(s.a) and not estFaux(s.b) then
		task.spawn(function()
			local cle = "E" .. os.time() .. "_" .. s.a.UserId .. "_" .. s.b.UserId
			pcall(function()
				journal:SetAsync(cle, { t = os.time(), a = s.a.UserId, b = s.b.UserId, oa = oA, ob = oB }, { s.a.UserId, s.b.UserId })
			end)
		end)
	end
	print(string.format("[ECHANGES] %s <-> %s : %d contre %d skin(s)", nomDe(s.a), nomDe(s.b), #oA, #oB))
end

local function ouvrir(a, b)
	compteurSessions += 1
	local s = { id = compteurSessions, a = a, b = b, offre = { [a] = {}, [b] = {} }, pret = {}, v = 1, jeton = 0, fin = nil,
		actif = os.clock(), conns = {} }
	sessions[a], sessions[b] = s, s
	for _, j in ipairs({ a, b }) do
		if not estFaux(j) then
			-- il part en match (portail, départ de la partie) : l'échange s'arrête
			table.insert(s.conns, j:GetAttributeChangedSignal("EnArene"):Connect(function()
				if j:GetAttribute("EnArene") == true then fermer(s, "match", j) end
			end))
		end
		-- les demandes en attente entre ces deux-là sont réglées
		if demandes[j] then demandes[j][autreDe(s, j)] = nil end
	end
	envoyer(s, "echangeOuvert")
	return s
end

---------------------------------------------------------------------------
-- PROFILS
---------------------------------------------------------------------------
local function profilJoueur(p, d)
	local cl = type(d.classe) == "table" and d.classe or {}
	-- (2026-12-31) ce qui n'est pas encore sorti (chez le OWNER) ne se montre à personne
	local col = {}
	for _, e in ipairs(E.collection(d)) do
		if E.sorti(e.id) then table.insert(col, e) end
	end
	return {
		bot = false, uid = p.UserId, nom = p.DisplayName, pseudo = p.Name,
		niv = tonumber(d.niveau) or 1, kills = tonumber(d.kills) or 0, morts = tonumber(d.morts) or 0,
		victoires = tonumber(d.victoires) or 0, serie = tonumber(d.meilleureSerie) or 0,
		rp = (tonumber(cl.n) or 0) > 0 and tonumber(cl.rp) or nil,
		skin = E.sorti(d.skin) and d.skin or "Service", couteau = E.sorti(d.couteau) and d.couteau or C.COUTEAU_CLASSIC, vip = E.estVIP and E.estVIP(p) or nil,
		col = col,
	}
end

-- un bot : un profil qui a l'air vrai et qui ne bouge pas (tiré de son nom, LobbyCommun.hasardBot : même palier que dans le tableau)
local BOT_SKINS = { { "Service", 1 }, { "Frontier", 3 }, { "Marshal", 6 }, { "Ironclad", 10 }, { "Tactical", 15 } }
local function profilBot(nom)
	local r = C.hasardBot(nom)
	local niv = r:NextInteger(C.PALIERS_BOTS[1], C.PALIERS_BOTS[2])
	local kills = niv * r:NextInteger(18, 40)
	local col = {}
	for _, x in ipairs(BOT_SKINS) do
		if niv >= x[2] then table.insert(col, { g = "S", id = x[1], n = 1 }) end
	end
	return {
		bot = true, nom = nom, pseudo = nom, niv = niv, kills = kills, morts = math.floor(kills * r:NextNumber(0.7, 1.35)),
		victoires = math.floor(niv * r:NextNumber(0.8, 2.2)), serie = r:NextInteger(3, math.min(12, 3 + math.floor(niv / 3))),
		skin = col[r:NextInteger(1, #col)].id, couteau = C.COUTEAU_CLASSIC, col = col,
		peut = false, raison = "bot",
	}
end

-- un bot du serveur, au lobby ou en match (cliqué dans le lobby, ou dans le tableau des joueurs)
local function estBot(nom)
	if type(nom) ~= "string" then return false end
	local dossier = workspace:FindFirstChild("LobbyBots")
	local m = dossier and dossier:FindFirstChild(nom)
	return (m ~= nil and m:IsA("Model")) or table.find(C.botsServeur(), nom) ~= nil
end

-- peut-il échanger avec ce joueur ? -> true | false, raison
local function peutEchanger(j, cible)
	if cible == j then return false, "?" end
	local r = raisonPasLibre(j, true)
	if r then return false, r end
	r = raisonPasLibre(cible, false)
	if r then return false, r end
	if sessions[cible] then return false, "This player is already trading" end
	return true
end

---------------------------------------------------------------------------
-- FAUX PARTENAIRE (Studio + admin) : tester tout l'écran d'échange seul
---------------------------------------------------------------------------
local function fauxPartenaire()
	local f = { Name = "TestTrader", DisplayName = "TestTrader", UserId = -77 }
	local d = { starter = "Service", skins = {}, doublons = {}, lames = {}, numeros = {}, exemplaires = {} }
	local n = 0
	for _, o in ipairs(C.OBJETS) do
		if o.source == "caisse" and E.installe(o.id) and n < 6 then
			n += 1
			E.ajouterUn(d, C.partiePrincipale(o.id), o.id)
			if n <= 2 then E.ajouterUn(d, C.partiePrincipale(o.id), o.id) end
		end
	end
	-- (2026-12-22) numéroté : on voit que le numéro suit l'échange
	E.ajouterUn(d, "S", "Hollyquill", 12)
	E.ajouterUn(d, "K", "Hollyquill", 12)
	f.d = d
	-- il propose 2 objets à l'ouverture, et devient prêt 1,5 s après son partenaire
	f.surEvt = function(t)
		local s = sessions[f]
		if not s or s.ferme then return end
		if t.t == "echangeOuvert" then
			task.wait(1)
			local offre = {}
			for _, e in ipairs(E.collection(d)) do
				if #offre < 2 and C.echangeable(e.g, e.id) then table.insert(offre, { g = e.g, id = e.id, num = e.nums and e.nums[1] or nil }) end
			end
			-- (2026-12-22) toujours son HOLLYQUILL #12 dans l'offre
			table.insert(offre, { g = "S", id = "Hollyquill", num = 12 })
			if sessions[f] == s and not s.ferme then
				s.offre[f] = offre
				changer(s)
				envoyer(s)
			end
		elseif t.t == "echangeMaj" and t.lui.pret and not t.moi.pret then
			local v = s.v
			task.wait(1.5)
			if sessions[f] == s and not s.ferme and s.v == v and s.pret[autreDe(s, f)] then
				Ech.pret(f, v, true)
			end
		end
	end
	return f
end

---------------------------------------------------------------------------
-- ACTIONS
---------------------------------------------------------------------------
function Ech.pret(j, v, oui)
	local s = sessions[j]
	if not s or s.ferme then return false, "This trade is over" end
	if oui then
		if tonumber(v) ~= s.v then return false, "The offer changed: check it again" end
		local dA, dB = donneesDe(s.a), donneesDe(s.b)
		if not (dA and dB) then return false, "Loading..." end
		local oA, oB = lireOffre(dA, s.offre[s.a]), lireOffre(dB, s.offre[s.b])
		if not oA or not oB then return false, "You don't own this skin anymore" end
		if #oA + #oB == 0 then return false, "Add a skin first" end
		s.pret[j] = true
	else
		s.pret[j] = nil
	end
	s.actif = os.clock()
	s.jeton += 1
	s.fin = nil
	if s.pret[s.a] and s.pret[s.b] then
		s.fin = workspace:GetServerTimeNow() + CE.COMPTE
		local jt = s.jeton
		task.delay(CE.COMPTE, finir, s, jt)
	end
	envoyer(s)
	return true
end

local function installerActions(A)
	A.Profil = function(j, d, cible)
		if type(cible) == "string" then
			if not estBot(cible) then return false, "This player left" end
			return true, profilBot(cible)
		end
		local p = type(cible) == "number" and Players:GetPlayerByUserId(cible) or nil
		if not p then return false, "This player left" end
		local dp = donneesDe(p)
		if not dp then return false, "This player is still loading" end
		local prof = profilJoueur(p, dp)
		if p ~= j then
			prof.peut, prof.raison = peutEchanger(j, p)
		else
			prof.moi = true
		end
		return true, prof
	end

	A.EchangeDemander = function(j, d, cible)
		local r = raisonPasLibre(j, true)
		if r then return false, r end
		if sessions[j] then return false, "Finish your trade first" end
		-- un bot du lobby : il « réfléchit » un peu, puis refuse (comme un joueur qui n'échange pas)
		if type(cible) == "string" then
			if not estBot(cible) then return false, "This player left" end
			task.delay(1.5 + math.random() * 1.5, function()
				evt(j, { t = "echangeRefus", nom = cible, raison = "bot" })
			end)
			return true, "sent"
		end
		local p = type(cible) == "number" and Players:GetPlayerByUserId(cible) or nil
		if not p then return false, "This player left" end
		local ok, raison = peutEchanger(j, p)
		if not ok then return false, raison end
		local maintenant = os.clock()
		dernieresDemandes[j] = dernieresDemandes[j] or {}
		local avant = dernieresDemandes[j][p]
		if avant and maintenant - avant < CE.ATTENTE_DEMANDE then return false, "Wait a few seconds before asking again" end
		-- il m'a déjà demandé : on ouvre tout de suite
		if demandes[j] and demandes[j][p] and demandes[j][p] > maintenant then
			ouvrir(p, j)
			return true, "open"
		end
		dernieresDemandes[j][p] = maintenant
		demandes[p] = demandes[p] or {}
		demandes[p][j] = maintenant + CE.DEMANDE_EXPIRE
		evt(p, { t = "echangeDemande", uid = j.UserId, nom = j.DisplayName, pseudo = j.Name, duree = CE.DEMANDE_EXPIRE })
		task.delay(CE.DEMANDE_EXPIRE + 0.5, function()
			local l = demandes[p]
			if l and l[j] and l[j] <= os.clock() then
				l[j] = nil
				evt(j, { t = "echangeRefus", nom = p.DisplayName, raison = "expire" })
			end
		end)
		return true, "sent"
	end

	A.EchangeRepondre = function(j, d, uid, oui)
		local dem = type(uid) == "number" and Players:GetPlayerByUserId(uid) or nil
		local l = demandes[j]
		local exp = dem and l and l[dem]
		if l and dem then l[dem] = nil end
		if not exp or exp < os.clock() then return false, "This request expired" end
		if oui ~= true then
			evt(dem, { t = "echangeRefus", nom = j.DisplayName, raison = "refus" })
			return true
		end
		local r = raisonPasLibre(j, true)
		if r then return false, r end
		if sessions[j] then return false, "Finish your trade first" end
		local ok, raison = peutEchanger(j, dem)
		if not ok then
			evt(dem, { t = "echangeRefus", nom = j.DisplayName, raison = "occupe" })
			return false, raison
		end
		ouvrir(dem, j)
		return true
	end

	A.EchangeOffre = function(j, d, liste)
		local s = sessions[j]
		if not s or s.ferme then return false, "This trade is over" end
		local propre, raison = lireOffre(d, liste)
		if not propre then return false, raison end
		s.offre[j] = propre
		changer(s)
		envoyer(s)
		return true, s.v
	end

	A.EchangePret = function(j, d, v, oui)
		return Ech.pret(j, v, oui == true)
	end

	A.EchangeAnnuler = function(j, d)
		local s = sessions[j]
		if s then fermer(s, "cancel", j) end
		return true
	end

	-- Studio + admin : un faux partenaire « TestTrader » (il propose 2 skins et accepte après toi)
	A.EchangeTest = function(j, d)
		if not STUDIO or not ctx.estAdmin(j) then return false, "?" end
		if sessions[j] then return false, "Finish your trade first" end
		local f = fauxPartenaire()
		ouvrir(f, j)
		return true
	end
end

---------------------------------------------------------------------------
-- INIT
---------------------------------------------------------------------------
function Ech.enCours(j) return sessions[j] ~= nil end

function Ech.init(contexte, eco, A)
	ctx, E = contexte, eco
	if not STUDIO then
		local ok, s = pcall(function() return DataStoreService:GetDataStore("SS_Echanges_v1") end)
		if ok then journal = s end
	end
	installerActions(A)
	Players.PlayerRemoving:Connect(function(j)
		local s = sessions[j]
		if s then fermer(s, "left", j) end
		demandes[j] = nil
		dernieresDemandes[j] = nil
		for _, l in pairs(demandes) do l[j] = nil end
		for _, l in pairs(dernieresDemandes) do l[j] = nil end
	end)
	-- échanges oubliés (personne ne bouge depuis INACTIF_MAX s) : fermés
	task.spawn(function()
		while true do
			task.wait(10)
			local vus = {}
			for _, s in pairs(sessions) do
				if not vus[s] then
					vus[s] = true
					if not s.ferme and os.clock() - s.actif > INACTIF_MAX then fermer(s, "idle") end
				end
			end
		end
	end)
	return Ech
end

return Ech
