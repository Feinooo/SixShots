--[[
	SIX SHOTS — LOBBY : ÉTAT (ModuleScript, enfant du LocalScript ClientLobby) — 2026-12-11, mission LOBBY
	Lit l'état du joueur publié par le serveur (attribut « Lobby » du joueur, JSON : voir docs/lobby/CONTRAT_UI.md)
	et l'état commun (attribut « LobbyGlobal » de ReplicatedStorage), prévient les menus quand ça change, envoie
	les actions au serveur (RemoteFunction ArenaRemotes.Lobby), reçoit ses événements (RemoteEvent LobbyEvt) et
	lance les achats Robux.
]]

local Players = game:GetService("Players")
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local HttpService = game:GetService("HttpService")
local MarketplaceService = game:GetService("MarketplaceService")

local C = require(ReplicatedStorage:WaitForChild("LobbyCommun"))
local joueur = Players.LocalPlayer
local remotes = ReplicatedStorage:WaitForChild("ArenaRemotes")
local rf = remotes:WaitForChild("Lobby")
local re = remotes:WaitForChild("LobbyEvt")

local Et = {}
Et.etat = {}    -- état du joueur (voir CONTRAT_UI.md)
Et.global = {}  -- état commun : noel { actif, fin, restants, limite }, manquants, ids, file, classeServeur

local abonnes = {}
local abonnesEvt = {}

local function lire()
	local ok, t = pcall(function() return HttpService:JSONDecode(joueur:GetAttribute("Lobby") or "{}") end)
	if ok and type(t) == "table" then Et.etat = t end
	local ok2, g = pcall(function() return HttpService:JSONDecode(ReplicatedStorage:GetAttribute("LobbyGlobal") or "{}") end)
	if ok2 and type(g) == "table" then
		Et.global = g
		-- ID des produits : ceux du serveur s'il les a (sinon ceux du module)
		if type(g.ids) == "table" then
			for cle, id in pairs(g.ids) do
				if tonumber(id) and tonumber(id) ~= 0 then C.ID_PRODUITS[cle] = tonumber(id) end
			end
		end
	end
end
lire()

local function prevenir()
	for _, f in ipairs(abonnes) do
		task.spawn(f, Et.etat, Et.global)
	end
end
joueur:GetAttributeChangedSignal("Lobby"):Connect(function() lire() prevenir() end)
ReplicatedStorage:GetAttributeChangedSignal("LobbyGlobal"):Connect(function() lire() prevenir() end)

-- f(etat, global) à chaque changement (et tout de suite une fois)
function Et.surChange(f)
	table.insert(abonnes, f)
	task.spawn(f, Et.etat, Et.global)
end

-- événements du serveur : t = "ouverture", "palier", "bonus", "achat", "annonce", "message", "classeTrouve",
-- "classeFin" (voir CONTRAT_UI.md). f(donnees)
function Et.surEvt(type, f)
	abonnesEvt[type] = abonnesEvt[type] or {}
	table.insert(abonnesEvt[type], f)
end
re.OnClientEvent:Connect(function(t)
	if type(t) ~= "table" then return end
	for _, f in ipairs(abonnesEvt[t.t] or {}) do task.spawn(f, t) end
end)

-- action serveur ; renvoie ok, resultat (resultat = message d'erreur si ok == false)
function Et.action(nom, ...)
	local args = table.pack(...)
	local ok, a, b = pcall(function() return rf:InvokeServer(nom, table.unpack(args, 1, args.n)) end)
	if not ok then return false, "Connection problem" end
	return a, b
end

---------------------------------------------------------------------------
-- RACCOURCIS
---------------------------------------------------------------------------
function Et.pieces() return tonumber(Et.etat.p) or 0 end
function Et.niveau() return tonumber(Et.etat.niv) or 1 end
function Et.possede(id)
	for _, x in ipairs(Et.etat.inv or {}) do
		if x == id then return true end
	end
	return false
end
-- peut-il l'équiper ? (possédé, ou mode testeur / admin « tout débloqué »)
-- (2026-12-13, LOBBY v5) une COULEUR de skin exige aussi son skin de base (sauf couleur gardée d'avant la v5 : Lobby.ca)
function Et.equipable(id)
	if Et.etat.tout == true then return true end
	if not Et.possede(id) then return false end
	local base = C.baseDe and C.baseDe(id) or nil
	if base and not C.possedeBase(Et.possede, C.OBJET[id]) and not table.find(type(Et.etat.ca) == "table" and Et.etat.ca or {}, id) then return false end
	return true
end
-- (2026-12-31, mission COUTEAUX) pas encore sorti (C.SORTIES ; la liste vient du serveur, et sans elle on cache)
function Et.aVenir(id)
	if C.dateSortie(id) == nil then return false end
	local l = Et.global.avenir
	return type(l) ~= "table" or table.find(l, id) ~= nil
end
-- montrable dans les menus : installé dans le jeu, et sorti (av = le OWNER, qui voit tout avant)
function Et.installe(id)
	if Et.etat.av ~= true and Et.aVenir(id) then return false end
	for _, x in ipairs(Et.global.manquants or {}) do
		if x == id then return false end
	end
	return C.OBJET[id] ~= nil or id == C.COUTEAU_CLASSIC
end
-- étiquette NEW à cet endroit ("COUTEAUX" = onglet KNIFE, ou l'id d'une caisse) ? Jamais pour un nouveau joueur (nv absent)
function Et.nouveau(lieu)
	local nv = Et.etat.nv
	if type(nv) ~= "table" or type(Et.global.avenir) ~= "table" then return false end
	local q = C.sortieRecente(lieu, function(id) return Et.installe(id) and not Et.aVenir(id) end,
		workspace:GetServerTimeNow() + (tonumber(Et.global.ds) or 0))
	return q ~= nil and (tonumber(type(nv.vu) == "table" and nv.vu[lieu]) or 0) < q
end
function Et.vuNouveau(lieu)
	if Et.nouveau(lieu) then task.spawn(Et.action, "VuNouveau", lieu) end
end
-- CHANCES ET OUVERTURES : epoques[caisse] = numéro de la photo des sorties des chances reçues. Il repart avec l'ouverture ; s'il est
-- périmé le serveur refuse sans rien prendre (C.COTES_CHANGEES)
local epoques = {}
function Et.cotes(id)
	local ok, res = Et.action("Cotes", id)
	if ok and type(res) == "table" and res[1] then epoques[id] = res[1].ep end
	return ok, res
end
-- ep = la photo que le joueur a VUE, si ce n'est pas la dernière reçue (écran d'ouverture : le menu CRATES caché derrière se recharge)
function Et.epoqueVue(id) return epoques[id] end
function Et.ouvrirCaisse(id, mode, ep) return Et.action("Ouvrir", id, mode, ep or epoques[id]) end
function Et.ouvrirLot(id, n, mode, ep) return Et.action("OuvrirLot", id, n, mode or "gratuite", ep or epoques[id]) end
function Et.exemplaire(id)
	local ex = Et.etat.ex
	return type(ex) == "table" and ex[id] or nil
end
-- (2026-12-19) DOUBLONS ET ÉCHANGES : exemplaires de la partie g (« S » = le Sheriff, « K » = le couteau) d'un objet
function Et.nombre(g, id)
	local nb = Et.etat.nb
	return type(nb) == "table" and (tonumber(nb[C.clePartie(g, id)]) or 0) or 0
end
-- (2026-12-23) exemplaires liés à ce compte (skin de la première caisse) : ni échange, ni vente
function Et.lies(g, id)
	local li = Et.etat.li
	return type(li) == "table" and (tonumber(li[C.clePartie(g, id)]) or 0) or 0
end
-- numéros des exemplaires numérotés de cette partie (liste triée, vide s'il n'en a pas)
function Et.numeros(g, id)
	local n = Et.etat.num
	local l = type(n) == "table" and n[C.clePartie(g, id)]
	return type(l) == "table" and l or {}
end
-- possède-t-il ce COUTEAU ? (le couteau d'un bundle compte à part : il s'échange sans son Sheriff)
function Et.possedeCouteau(id)
	if id == C.COUTEAU_CLASSIC then return true end
	local o = C.OBJET[id]
	if not o then return false end
	if o.type == "couteau" then return Et.possede(id) end
	return o.couteau == true and Et.nombre("K", id) > 0
end
-- peut-il échanger ? (Roblox : PolicyService ; le serveur revérifie tout)
function Et.peutEchanger() return Et.etat.ech == true end
function Et.caisses(id)
	local c = Et.etat.cai
	return type(c) == "table" and (tonumber(c[id]) or 0) or 0
end
function Et.reclame(piste, n)
	for _, x in ipairs((piste == "P" and Et.etat.rp or Et.etat.rf) or {}) do
		if tonumber(x) == n then return true end
	end
	return false
end
-- nombre de récompenses du passe à réclamer (pastille sur le bouton PASS)
function Et.aReclamer()
	local n = 0
	for i = 1, Et.niveau() do
		if not Et.reclame("F", i) then n += 1 end
		if (Et.etat.prem or i == 1) and not Et.reclame("P", i) then n += 1 end
	end
	return n
end
function Et.restreint() return Et.etat.restr == true end
-- (2026-12-23) pays où les objets aléatoires payants sont VRAIMENT interdits (restreint est vrai aussi tant que le pays n'est pas
-- connu) : les caisses du passe premium y sont remplacées par des pièces
function Et.sansCaisses() return Et.etat.restr == true and Et.etat.pol == true end
function Et.noelActif() return type(Et.global.noel) == "table" and Et.global.noel.actif == true end

---------------------------------------------------------------------------
-- (2026-12-13, LOBBY v5) LUCK, VIP, COULEURS DE SKIN (format : docs/lobby_v5/economie/API.md)
---------------------------------------------------------------------------
-- la luck publiée par le serveur : { m, perm, temp, fin, bloque } (m = 1 si aucune ; jamais nil)
function Et.luck()
	local l = type(Et.etat.luck) == "table" and Et.etat.luck or {}
	-- (2026-12-23) vip = heure de fin de la luck x2 du VIP de la saison (nil = pas VIP)
	return { m = tonumber(l.m) or 1, perm = tonumber(l.perm), temp = tonumber(l.temp), fin = tonumber(l.fin), vip = tonumber(l.vip), bloque = l.bloque == true }
end
-- luck active MAINTENANT (heure du serveur) : passe à la suivante pile à la fin du minuteur, sans attendre le serveur
function Et.luckActive()
	local l = Et.luck()
	if l.bloque then return 1 end
	return C.luckActive(l, workspace:GetServerTimeNow())
end
-- secondes restantes de la luck temporaire (0 s'il n'y en a pas)
function Et.luckRestante()
	local l = Et.luck()
	if not l.temp or not l.fin then return 0 end
	return math.max(0, l.fin - workspace:GetServerTimeNow())
end
-- VIP : le joueur local / n'importe quel joueur (attribut « VIP » posé par le serveur)
function Et.vip() return Et.etat.vip == true end
-- (2026-12-23) VIP DE SAISON : la saison en cours (C.saisonActuelle, heure du serveur) ou nil ; secondes avant sa fin ; mes
-- badges « VIP SEASON n » ({ n, ... } triés) et celui que je montre (nil = aucun)
function Et.saison() return C.saisonActuelle(workspace:GetServerTimeNow()) end
function Et.saisonRestante()
	local s = Et.saison()
	return s and math.max(0, s.fin - workspace:GetServerTimeNow()) or 0
end
function Et.badges()
	local l = {}
	for _, n in ipairs(type(Et.etat.bad) == "table" and Et.etat.bad or {}) do
		if tonumber(n) then table.insert(l, tonumber(n)) end
	end
	table.sort(l)
	return l
end
function Et.badgePorte() return tonumber(Et.etat.badE) end
-- ce que cet achat ne changerait PAS maintenant : "perm" (il a déjà ça pour toujours), "vip" (son VIP le donne déjà jusqu'à la
-- fin de la saison), nil = il change quelque chose. fini = true : il serait même terminé avant la fin du VIP (achat perdu)
function Et.achatInutile(cle)
	local p = C.PRODUIT[cle]
	if not p then return nil end
	if p.cle == "X2_COINS" then return Et.vip() and "vip" or nil end
	if p.type ~= "luck" then return nil end
	local l, m = Et.luck(), tonumber(p.mult) or 1
	if not p.perm and (l.perm or 1) >= m then return "perm" end
	local t = workspace:GetServerTimeNow()
	if l.vip and l.vip > t and C.LUCK.MULT_VIP >= m then
		local debut = (l.temp and l.fin and l.fin > t) and l.fin or t
		return "vip", not p.perm and debut + (tonumber(p.duree) or 0) <= l.vip
	end
	return nil
end
function Et.estVIP(pl) return pl ~= nil and pl:GetAttribute("VIP") == true end
-- ce qui ne peut pas sortir d'une caisse pour lui (même règle que le serveur : pas installé, HOLLYQUILL épuisé).
-- (2026-12-22) un HOLLYQUILL déjà à lui peut ressortir (doublon avec son propre numéro)
function Et.indispo()
	return function(id)
		if not Et.installe(id) or Et.aVenir(id) then return true end -- (le OWNER a les chances de tout le monde)
		local o = C.OBJET[id]
		if o and o.limite then
			local n = Et.global.noel
			if type(n) == "table" and (tonumber(n.restants) or 1) <= 0 then return true end
		end
		return false
	end
end
-- chances d'une caisse calculées ici (fiche « DETAILS » de la luck : sans / avec) ; luck par défaut = la sienne.
-- Les chances du menu des caisses restent celles du serveur (action « Cotes »).
function Et.chances(caisseId, luck)
	return C.chances(caisseId, Et.indispo(), luck or Et.luckActive())
end
-- état d'une couleur de skin : "equipable", "sansBase" (à lui sans la base : cadeau de l'admin), "achetable",
-- "base" (il lui faut d'abord le skin de base), "indispo" (pas installée, pas de produit)
function Et.etatCouleur(id)
	local o = C.OBJET[id]
	if not o or not o.base or not o.produit or not C.PRODUIT[o.produit] or not Et.installe(id) then return "indispo" end
	if Et.possede(id) then return Et.equipable(id) and "equipable" or "sansBase" end
	return C.possedeBase(Et.possede, o) and "achetable" or "base"
end
function Et.peutAcheterCouleur(id)
	return C.peutAcheterCouleur(Et.possede, id)
end

-- (2027-01-02, demande du user) BUNDLES (C.BUNDLES) montrables à ce joueur : les deux moitiés installées et sorties (le OWNER les voit
-- avant), dans l'ordre de C.BUNDLES. Même quand il a déjà tout : l'écran dit alors OWNED.
function Et.bundles()
	local l = {}
	for _, b in ipairs(C.BUNDLES) do
		if Et.installe(b.sheriff) and Et.installe(b.couteau) then table.insert(l, b) end
	end
	return l
end
-- ses moitiés d'un bundle : aSheriff, aCouteau
function Et.moities(b) return Et.possede(b.sheriff), Et.possede(b.couteau) end

---------------------------------------------------------------------------
-- ACHATS ROBUX (cle = clé de LobbyCommun.PRODUITS)
---------------------------------------------------------------------------
function Et.prixRobux(cle)
	local p = C.PRODUIT[cle]
	return p and p.robux or 0
end
-- un produit est-il proposable à ce joueur ? (pas déjà pris si unique ; pas d'aléatoire payant s'il est interdit)
function Et.produitVisible(cle)
	local p = C.PRODUIT[cle]
	if not p then return false end
	if p.retire then return false end -- (2026-12-12, LOBBY v4) plus proposé (ex. : la STARTER, plus vendue)
	if p.aleatoire and Et.restreint() then return false end
	if p.unique and type(Et.etat.off) == "table" and Et.etat.off[cle] then return false end
	if (p.type == "premium" or p.type == "premiumPlus") and Et.etat.prem then return false end
	-- (2026-12-13, LOBBY v5) chaque game pass n'est caché que s'il l'a déjà (avant : avoir 2X COINS cachait TOUS les game pass)
	if p.type == "gamepass" and p.cle == "X2_COINS" and Et.etat.x2 then return false end
	-- (2026-12-23) VIP de saison : seulement pendant une saison, et s'il ne l'a pas déjà
	if p.type == "vip" and (Et.vip() or Et.saison() == nil) then return false end
	-- une luck à durée ne sert à rien à celui qui a déjà la même pour toujours
	if p.type == "luck" and Et.achatInutile(cle) == "perm" then return false end
	-- (LOBBY v5) luck permanente : cachée s'il en a déjà une au moins aussi forte
	if p.type == "luck" and p.perm and (Et.luck().perm or 1) >= (tonumber(p.mult) or 1) then return false end
	-- (LOBBY v5) couleur : proposée tant qu'elle est installée et pas à lui (même sans la base : le menu dit alors
	-- « GET <BASE> FIRST »)
	if p.type == "couleur" and (not Et.installe(p.objet) or Et.possede(p.objet)) then return false end
	-- (2027-01-02) bundle : sorti, installé, et il lui manque au moins une moitié
	if p.type == "bundle" then
		local b = C.BUNDLE[p.bundle]
		return Et.installe(b.sheriff) and Et.installe(b.couteau) and not (Et.possede(b.sheriff) and Et.possede(b.couteau))
	end
	if p.type == "caisse" and C.CAISSE[p.id] and C.CAISSE[p.id].evenement == "noel" and not Et.noelActif() then return false end
	if p.type == "paliers" and Et.niveau() >= C.PASSE.PALIERS_MAX then return false end
	return true
end
-- ouvre la fenêtre d'achat Roblox ; renvoie false, message si impossible
function Et.acheter(cle)
	local p = C.PRODUIT[cle]
	local id = C.ID_PRODUITS[cle]
	if not p or not id or id == 0 then return false, "Coming soon" end
	if not Et.produitVisible(cle) then return false, "Not available" end
	-- (2026-12-13, LOBBY v5) couleur de skin : le SERVEUR vérifie la base et ouvre lui-même la fenêtre d'achat
	if p.type == "couleur" then
		return Et.action("AcheterCouleur", p.objet)
	end
	if p.type == "bundle" then return Et.action("AcheterBundle", p.bundle) end -- (2027-01-02) pareil : le serveur vérifie et ouvre la fenêtre
	-- (2026-12-23) une luck à durée qui finirait avant son VIP serait perdue : on ne la vend pas
	local deja, perdu = Et.achatInutile(cle)
	if deja == "vip" and perdu then return false, "Your VIP already gives you 2X LUCK until the season ends" end
	-- (LOBBY v5) luck temporaire : pas au-delà de 30 jours de temps restant
	if p.type == "luck" and not p.perm and Et.luckRestante() + (tonumber(p.duree) or 0) > C.LUCK.DUREE_MAX then
		return false, "You already have the most luck time (30 days)"
	end
	local ok, err = pcall(function()
		if p.type == "gamepass" then
			MarketplaceService:PromptGamePassPurchase(joueur, id)
		else
			MarketplaceService:PromptProductPurchase(joueur, id)
		end
	end)
	if not ok then return false, tostring(err) end
	return true
end

return Et
