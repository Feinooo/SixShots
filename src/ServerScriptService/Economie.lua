--[[
	SIX SHOTS — ÉCONOMIE DU LOBBY (ModuleScript, ServerScriptService.Economie) — 2026-12-11, mission LOBBY
	Branché par le Script principal (ServerScriptService.Script = ArenaServer) avec E.init(ctx). S'occupe de :
	  - la SAUVEGARDE du joueur avec VERROU DE SESSION (même DataStore qu'avant, même clé « J_<UserId> ») : un seul
	    serveur à la fois écrit les données d'un joueur (téléportations du mode classé) ;
	  - l'inventaire (Sheriff + couteau choisis à part), les pièces, le PASSE (niveau = palier), les CAISSES
	    (chances, doublons rendus en pièces), la limite de 100 HOLLYQUILL (compteur global, UpdateAsync),
	  - (2026-12-19) les DOUBLONS gardés (exemplaires de chaque partie : E.nombre / E.ajouterUn / E.retirerUn), leur
	    VENTE, et le branchement des PROFILS / ÉCHANGES entre joueurs (module ServerScriptService.Echanges),
	  - les récompenses de CONNEXION, les ACHATS ROBUX (ProcessReceipt : jamais payé sans rien, jamais reçu 2 fois),
	  - les règles Roblox des objets aléatoires payants (PolicyService : pays où c'est interdit),
	  - (2026-12-23) le branchement des QUÊTES (module ServerScriptService.Quetes : E.quetes).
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
local Couleurs = require(ReplicatedStorage:WaitForChild("CouleursSkins")) -- (2026-12-23) les couleurs à 10 Robux

local E = {}
-- (2027-01-02, SKINS V2) les skins remplacés et leurs couleurs : ancien -> nouveau (voir la migration du profil)
E.REMPLACES = { Wingbeat = "Switchback", K_Monarch = "K_Switchback", BigCatch = "Andromeda", K_BigCatch = "K_Andromeda",
	Morpho = "Rosewood", LunaMoth = "Ivory", Glasswing = "Blackout", Peacock = "Emerald",
	FireTiger = "RedGiant", Bobber = "Pulsar", Bluegill = "Stardust", RainbowTrout = "Wormhole",
	-- (2027-01-02, SKINS V3) LAST TRAIN -> BLACKTHORN
	LastTrain = "Blackthorn", K_LastTrain = "K_Blackthorn",
	GoldenSpike = "Sandstorm", Turquoise = "Redwood", Snowplow = "Snowblind", NightOwl = "NightPatrol" }
-- le nouvel identifiant d'un skin remplacé ou d'une de ses couleurs ; nil : rien à changer (ou le nouveau n'existe pas : on garde l'ancien)
function E.remplace(id)
	id = tostring(id)
	local base = string.match(id, "^K_[^_]+") or string.match(id, "^[^_]+")
	local b = base and E.REMPLACES[base]
	if not b then return nil end
	local couleur = string.sub(id, #base + 2)
	local neuf = couleur == "" and b or (E.REMPLACES[couleur] and b .. "_" .. E.REMPLACES[couleur])
	return neuf and C.OBJET[neuf] and neuf or nil
end
-- (2027-01-02) un profil d'avant : skins, arme et couteau équipés, doublons et exemplaires liés passent au nouveau nom. Appelé par
-- le Script principal AVANT ses contrôles (un skin inconnu y redevient le skin de départ). Sans effet la deuxième fois.
function E.remplacerAnciens(d)
	local function somme(t)
		if type(t) ~= "table" then return end
		local l = {}
		for id, n in pairs(t) do if E.remplace(id) then table.insert(l, { id, n }) end end
		for _, x in ipairs(l) do
			local neuf = E.remplace(x[1])
			t[neuf] = (tonumber(t[neuf]) or 0) + (tonumber(x[2]) or 0)
			t[x[1]] = nil
		end
	end
	somme(d.doublons) somme(d.lies) somme(d.killsArmes)
	if type(d.secoursCouteaux) == "table" then somme(d.secoursCouteaux.dbl) somme(d.secoursCouteaux.lies) end
	if type(d.skins) == "table" then
		local l = {}
		for id, v in pairs(d.skins) do if v == true and E.remplace(id) then table.insert(l, id) end end
		for _, id in ipairs(l) do
			local neuf = E.remplace(id)
			if d.skins[neuf] == true and not C.OBJET[neuf].base then -- il avait déjà le nouveau : il lui reste deux exemplaires
				if type(d.doublons) ~= "table" then d.doublons = {} end
				d.doublons[neuf] = (tonumber(d.doublons[neuf]) or 0) + 1
			end
			d.skins[neuf], d.skins[id] = true, nil
		end
	end
	if type(d.skin) == "string" then d.skin = E.remplace(d.skin) or d.skin end
	if type(d.couteau) == "string" then d.couteau = E.remplace(d.couteau) or d.couteau end
end
local ctx -- donné par le Script principal (voir init)
local STUDIO = RunService:IsStudio()
local VERROU_EXPIRE = 150 -- s : un verrou plus vieux appartient à un serveur mort (sauvegarde auto toutes les 120 s)

E.restreint = {}   -- [joueur] = true : objets aléatoires payants interdits dans son pays (ou politique inconnue)
E.x2 = {}          -- [joueur] = true : game pass 2X COINS
E.recusNonEcrits = {} -- [joueur] = { [PurchaseId] = true } : achat donné mais pas encore écrit dans la sauvegarde
E.match = {}       -- [joueur] = { kills = n payés, xp = XP du match, t0 = entrée dans l'arène }
E.limite = { n = 0, p = {}, s = {}, lu = 0 } -- cache du registre des HOLLYQUILL (tous serveurs) ; n = exemplaires pris
E.limiteTest = nil -- (Studio seulement) limite abaissée pour tester l'épuisement
E.vipTest = {}     -- (LOBBY v5) [joueur] = true / false : VIP forcé par l'admin pour tester ; nil = le vrai VIP de la saison
E.politiqueSure = {} -- (2026-12-23) [joueur] = true : PolicyService a VRAIMENT répondu (jamais un abandon)
E.politiqueVue = {} -- (LOBBY v5) [joueur] = true : PolicyService a répondu (ou abandon après 3 essais)
-- (2026-12-19) [joueur] = true : PolicyService permet les ÉCHANGES d'objets payants (IsPaidItemTradingAllowed). Tous nos
-- skins échangeables peuvent venir d'un achat (caisses payables en Robux, couleurs à 10 R$) : sans ce feu vert (ou tant
-- que la politique n'a pas répondu), il ne peut pas échanger du tout (il voit quand même les profils).
E.echangePermis = {}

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
	-- (2026-12-13, LOBBY v5, agent ADMIN) « Voir comme un joueur normal » (panneau admin, attribut VueNormale posé par
	-- le SERVEUR, ServerScriptService.AdminLobby) : ni MODE_TESTEUR ni TOUT_DEBLOQUE pour ce joueur, le temps de la session
	if typeof(joueur) == "Instance" and joueur:GetAttribute("VueNormale") == true then return false end
	return ctx.CONFIG.MODE_TESTEUR == true or (ctx.CONFIG.ADMIN.TOUT_DEBLOQUE and ctx.estAdmin(joueur))
end

-- un objet est-il INSTALLÉ dans ce jeu ? (skin du Sheriff : sa fiche SKINS + son modèle 3D + ses textures)
local dispoCache = {}
function E.installe(id)
	if dispoCache[id] ~= nil then return dispoCache[id] end
	local o = C.OBJET[id]
	local ok = false
	if o and o.type == "couteau" then
		-- (2026-12-31) une couleur de couteau : le modèle de son couteau + sa texture ; un camouflage : son dossier de textures
		local sa = ReplicatedStorage:FindFirstChild("SkinsSA")
		ok = ctx.dossierModeles:FindFirstChild("Knife_" .. Couleurs.base(id)) ~= nil
		if ok and Couleurs.est(id) then ok = sa ~= nil and sa:FindFirstChild(id) ~= nil end
		if ok and o.textures then
			local dos = sa and sa:FindFirstChild(o.textures)
			ok = dos ~= nil and dos:FindFirstChild("Couteau") ~= nil -- (jamais vendu sans son motif)
		end
	elseif o and o.type == "sheriff" then
		local s = ctx.SKIN_PAR_ID[id]
		-- (2026-12-23) couleur à 10 Robux : l'arme de son skin de base + sa texture (CouleursSkins la monte à la demande)
		local sa = ReplicatedStorage:FindFirstChild("SkinsSA")
		local couleur = Couleurs.est(id)
		ok = s ~= nil and ctx.dossierModeles:FindFirstChild("Sheriff_" .. Couleurs.base(id)) ~= nil
		if ok and couleur then ok = sa ~= nil and sa:FindFirstChild(id) ~= nil end
		if ok and s.modele and not ReplicatedStorage:FindFirstChild(s.modele) then ok = false end
		if ok and s.modeleCouteau and not ReplicatedStorage:FindFirstChild(s.modeleCouteau) then ok = false end
		if ok and type(s.textures) == "string" then
			ok = sa ~= nil and sa:FindFirstChild(s.textures) ~= nil
		end
	end
	dispoCache[id] = ok
	return ok
end

function E.possede(d, id)
	if id == (d.starter or ctx.CONFIG.SKIN_DEPART) then return true end
	return d.skins[id] == true
end

---------------------------------------------------------------------------
-- (2026-12-31, mission COUTEAUX) DATES DE SORTIE (LobbyCommun.SORTIES). E.sortis = la PHOTO des objets datés déjà sortis, changée
-- en un seul endroit (E.surveillerSorties, chaque seconde) : le tirage, les chances affichées et les refus la lisent tous, jamais
-- l'heure. Une ouverture garde la photo de son début. E.epoque = numéro de la photo : l'écran renvoie celui des chances qu'il montre.
---------------------------------------------------------------------------
E.sortis, E.epoque = {}, 0
E.cotesVues = setmetatable({}, { __mode = "k" }) -- [joueur] = { [caisse] = jeton des dernières chances envoyées }
E.luckVue = setmetatable({}, { __mode = "k" }) -- [joueur] = { m = luck des dernières chances envoyées, baisse = quand elle a baissé }
-- Studio seulement : attribut ReplicatedStorage « SortiesTest » = secondes ajoutées à l'heure (action Test « sorties »)
function E.decalageSorties()
	return STUDIO and tonumber(ReplicatedStorage:GetAttribute("SortiesTest")) or 0
end
function E.surveillerSorties()
	local t, photo, change = os.time() + E.decalageSorties(), {}, false
	for _, o in ipairs(C.OBJETS) do
		local q = C.dateSortie(o.id)
		if q and t >= q then photo[o.id] = true end
		if photo[o.id] ~= E.sortis[o.id] then change = true end
	end
	if not change then return end
	E.sortis, E.epoque, E.changeA = photo, E.epoque + 1, os.clock()
	E.publierGlobal()
	for _, j in ipairs(Players:GetPlayers()) do
		if ctx.donnees[j] then pcall(ctx.publier, j) end -- (une erreur chez l'un ne prive pas les suivants)
	end
end
-- sorti pour tout le monde ?
function E.sorti(id)
	return C.dateSortie(id) == nil or E.sortis[id] == true
end
-- le OWNER voit, équipe et achète tout avant la date (en Studio : tout testeur) ; « Voir comme un joueur normal » le lui recache
function E.voitAvance(joueur)
	if typeof(joueur) ~= "Instance" or joueur:GetAttribute("VueNormale") == true then return false end
	local role = ctx.CONFIG.ADMIN.role(joueur)
	return role == "OWNER" or (STUDIO and role ~= nil)
end
function E.visible(joueur, id)
	return E.sorti(id) or E.voitAvance(joueur)
end

---------------------------------------------------------------------------
-- (2026-12-19) DOUBLONS ET ÉCHANGES : EXEMPLAIRES de chaque PARTIE d'un objet (LobbyCommun : "S" Sheriff, "K" couteau).
--   d.skins[id] = true       : au moins 1 exemplaire de la partie PRINCIPALE (inchangé : tout l'ancien code s'y fie)
--   d.doublons[id] = n       : exemplaires EN PLUS de la partie principale (n >= 1, sinon absent)
--   d.lames[id] = n          : exemplaires du COUTEAU d'un bundle (HOLLYQUILL), séparé de son Sheriff depuis les échanges
--   d.numeros["S:id"] = {..} : numéros des exemplaires numérotés détenus (triés) ; d.exemplaires[id] = le plus petit
--                              (affichage d'avant : carte d'arme du HUD, inventaire)
--   d.limitesRecus[limite]   : 1er numéro du registre des 100 donné à CE profil (gardé pour les anciens serveurs)
--   d.recusLimite[limite]    : (2026-12-22) TOUS les numéros du registre déjà donnés à ce profil : aucun n'est redonné,
--                              même si l'exemplaire est parti dans un échange
-- (2026-12-22, demande du user) numéro 0 = exemplaire d'ADMIN, hors des 100 (« #000 », C.texteNumero) : plusieurs 0 dans
-- la liste = plusieurs exemplaires #000.
-- Toujours passer par E.ajouterUn / E.retirerUn pour donner ou enlever un exemplaire.
---------------------------------------------------------------------------
local function entier(v) return math.max(0, math.floor(tonumber(v) or 0)) end

-- nombre d'exemplaires de la partie g ("S" / "K") de l'objet id
function E.nombre(d, g, id)
	if not C.partieExiste(g, id) then return 0 end
	if g == C.partiePrincipale(id) then
		if d.skins[id] == true then return 1 + entier(d.doublons and d.doublons[id]) end
		return E.possede(d, id) and 1 or 0 -- (Sheriff de départ)
	end
	return entier(d.lames and d.lames[id])
end
-- (2026-12-23) exemplaires LIÉS à ce compte (partie principale) : le skin EPIC de la première caisse. Il s'équipe comme les
-- autres, mais ne s'échange pas et ne se vend pas (sinon des comptes créés à la chaîne inonderaient les échanges).
function E.nombreLies(d, g, id)
	if g ~= C.partiePrincipale(id) then return 0 end
	return math.min(entier(d.lies and d.lies[id]), E.nombre(d, g, id))
end
-- possède-t-il ce COUTEAU ? (le Classic : tout le monde ; un couteau seul ; le couteau d'un bundle : sa partie « K »)
function E.possedeCouteau(d, id)
	if id == C.COUTEAU_CLASSIC then return true end
	local o = C.OBJET[id]
	if not o then return false end
	if o.type == "couteau" then return E.possede(d, id) end
	if o.type == "sheriff" and o.couteau then return E.nombre(d, "K", id) > 0 end
	return false
end
-- (2026-12-22, demande du user) les skins d'événement d'un ADMIN portent le numéro #000 et ne prennent jamais un des 100.
-- En Studio tout le monde est admin : attribut ServerStorage « TestPasAdmin » = true pour tester comme un joueur normal.
function E.numeroZero(joueur)
	if STUDIO and game:GetService("ServerStorage"):GetAttribute("TestPasAdmin") == true then return false end
	return ctx.estAdmin(joueur) == true
end
-- numéros détenus pour une partie (copie triée ; {} s'il n'en a pas)
function E.numeros(d, g, id)
	local l = d.numeros and d.numeros[C.clePartie(g, id)]
	return type(l) == "table" and table.clone(l) or {}
end
local function majExemplaire(d, id)
	local s, k = d.numeros[C.clePartie("S", id)], d.numeros[C.clePartie("K", id)]
	d.exemplaires[id] = (s and s[1]) or (k and k[1]) or nil
end
-- donne UN exemplaire de la partie g (numero : exemplaire numéroté). Renvoie true si c'est fait.
function E.ajouterUn(d, g, id, numero)
	if not C.partieExiste(g, id) then return false end
	if g == C.partiePrincipale(id) then
		if d.skins[id] == true then
			d.doublons[id] = entier(d.doublons[id]) + 1
		else
			d.skins[id] = true
			d.doublons[id] = nil
		end
	else
		d.lames[id] = E.nombre(d, "K", id) + 1
	end
	numero = tonumber(numero)
	if numero then
		local cle = C.clePartie(g, id)
		local l = d.numeros[cle] or {}
		if numero == 0 or not table.find(l, numero) then table.insert(l, numero) end
		C.trierNumeros(l)
		d.numeros[cle] = l
		majExemplaire(d, id)
	end
	return true
end
-- enlève UN exemplaire de la partie g : celui qui porte ce numéro, ou (numero = nil) un exemplaire SANS numéro.
-- Renvoie true si c'est fait (rien n'est touché sinon). L'arme équipée n'est pas vérifiée ici (E.verifierEquipement).
function E.retirerUn(d, g, id, numero)
	local n = E.nombre(d, g, id)
	if n <= 0 then return false end
	local principale = g == C.partiePrincipale(id)
	if principale and d.skins[id] ~= true then return false end -- Sheriff de départ : jamais
	local cle = C.clePartie(g, id)
	local l = d.numeros[cle]
	numero = tonumber(numero)
	if numero then
		local i = l and table.find(l, numero)
		if not i then return false end
		table.remove(l, i)
		if #l == 0 then d.numeros[cle] = nil end
	elseif n <= (l and #l or 0) then
		return false -- il ne reste que des exemplaires numérotés : il faut dire lequel
	end
	if principale then
		local dbl = entier(d.doublons[id])
		if dbl > 0 then
			d.doublons[id] = dbl > 1 and (dbl - 1) or nil
		else
			d.skins[id] = nil
			d.doublons[id] = nil
		end
		if d.lies and d.lies[id] then -- (2026-12-23) jamais plus d'exemplaires liés que d'exemplaires
			local l = math.min(entier(d.lies[id]), n - 1)
			d.lies[id] = l > 0 and l or nil
		end
	else
		d.lames[id] = n > 1 and (n - 1) or nil
	end
	majExemplaire(d, id)
	return true
end
-- toutes les parties possédées : { { g, id, n, nums }, ... } dans l'ordre du catalogue (Sheriff puis couteau)
function E.collection(d)
	local res = {}
	for _, o in ipairs(C.OBJETS) do
		for _, g in ipairs({ "S", "K" }) do
			if C.partieExiste(g, o.id) then
				local n = E.nombre(d, g, o.id)
				if n > 0 then
					local nums = E.numeros(d, g, o.id)
					local lies = E.nombreLies(d, g, o.id)
					table.insert(res, { g = g, id = o.id, n = n, nums = #nums > 0 and nums or nil, lies = lies > 0 and lies or nil })
				end
			end
		end
	end
	return res
end

-- couteaux que le joueur peut choisir : le Classic, le couteau assorti de chaque skin de Sheriff possédé qui en a un,
-- et les couteaux seuls possédés. (2026-12-19) le couteau d'un bundle compte à part (il s'échange seul).
function E.couteauxPossedes(joueur, d)
	local liste = { C.COUTEAU_CLASSIC }
	local tout = E.estTesteur(joueur)
	for _, o in ipairs(C.OBJETS) do
		if E.installe(o.id) and (o.type == "couteau" or (o.type == "sheriff" and o.couteau)) and (tout or E.possedeCouteau(d, o.id))
			and E.visible(joueur, o.id) then
			table.insert(liste, o.id)
		end
	end
	return liste
end

-- (2026-12-13, LOBBY v5) une COULEUR de skin (LobbyCommun : base) exige aussi son skin de BASE, sauf mode testeur /
-- admin tout débloqué (comme avant : tout est équipable), et sauf une couleur gardée d'avant la v5 (possédée sans la
-- base au moment de la migration : d.couleursAnciennes ; avant la migration, toute couleur possédée compte comme
-- ancienne). 2e valeur si le refus vient de la base : "base".
local function couleurAncienne(d, id)
	if (tonumber(d.versionCouleurs) or 0) < 1 then return true end
	return type(d.couleursAnciennes) == "table" and d.couleursAnciennes[id] == true
end
local function peutEquiperSheriff(joueur, d, id)
	local o = C.OBJET[id]
	if not o or o.type ~= "sheriff" or not E.installe(id) then return false end
	if not E.visible(joueur, id) then return false end -- (2027-01-01, mission BUNDLES) Sheriff pas encore sorti
	if E.estTesteur(joueur) then return true end
	if not E.possede(d, id) then return false end
	if o.base and not E.possede(d, o.base) and not couleurAncienne(d, id) then return false, "base" end
	return true
end
local function peutEquiperCouteau(joueur, d, id)
	if id == C.COUTEAU_CLASSIC then return true end
	local o = C.OBJET[id]
	if not o or not E.installe(id) then return false end
	if o.type == "sheriff" and not o.couteau then return false end
	if not E.visible(joueur, id) then return false end -- (2026-12-31) pas encore sorti
	if E.estTesteur(joueur) then return true end
	if not E.possedeCouteau(d, id) then return false end -- (2026-12-19) le couteau du bundle à part
	-- (2026-12-31) une couleur de couteau exige SON couteau, comme pour les Sheriffs (un camouflage : le Classic, que tous ont)
	if o.type == "couteau" and o.base and not C.possedeBase(function(x) return E.possede(d, x) end, o) then return false, "base" end
	return true
end
E.peutEquiperSheriff = peutEquiperSheriff
-- (2026-12-13, LOBBY v5) l'arme équipée n'est plus équipable (ex. l'admin a retiré la BASE d'une couleur équipée) :
-- retour à Service / au Classic. Renvoie true si ça a changé (publier ensuite).
function E.verifierEquipement(joueur, d)
	local change = false
	if not peutEquiperSheriff(joueur, d, d.skin or "") then
		d.skin = d.starter or ctx.CONFIG.SKIN_DEPART
		change = true
	end
	if not peutEquiperCouteau(joueur, d, d.couteau or "") then
		d.couteau = C.COUTEAU_CLASSIC
		change = true
	end
	return change
end

-- id du modèle de couteau à donner (ArenaModeles.Knife_<id>) : le couteau choisi, sinon le Classic
function E.couteauModele(joueur, d)
	local id = d and d.couteau or C.COUTEAU_CLASSIC
	if not d or not peutEquiperCouteau(joueur, d, id) or not ctx.dossierModeles:FindFirstChild("Knife_" .. Couleurs.base(id)) then
		id = C.COUTEAU_CLASSIC
	end
	return id
end
-- nom et rareté sur les armes données (carte d'arme du HUD) ; un HOLLYQUILL porte son numéro d'exemplaire
function E.decorerArmes(joueur, d, arme, cou)
	-- (2026-12-19) le numéro de LA partie (le Sheriff et le couteau d'un bundle peuvent venir de deux exemplaires)
	local function nom(o, g)
		local ido = C.baseDe(o.id) or o.id -- (2026-12-23) une couleur du Hollyquill garde le numéro de son exemplaire
		local nums = d and type(d.numeros) == "table" and d.numeros[C.clePartie(g, ido)]
		local num = (type(nums) == "table" and nums[1]) or (d and d.exemplaires[ido])
		return num and (o.nom .. "  " .. C.texteNumero(num)) or o.nom
	end
	local o = C.OBJET[tostring(arme:GetAttribute("Skin"))]
	if o then
		arme:SetAttribute("NomSkin", nom(o, "S"))
		arme:SetAttribute("PrixSkin", C.RARETE[o.rarete].prixEq)
	end
	local k = tostring(cou:GetAttribute("Skin"))
	local ok = C.OBJET[k]
	if k ~= C.COUTEAU_CLASSIC and ok then
		cou:SetAttribute("NomSkin", nom(ok, "K"))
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
			-- (2026-12-24) « TestAncien » = "paye" : il a déjà acheté en Robux (AdminLobby.remiseGenerale)
			recus = game:GetService("ServerStorage"):GetAttribute("TestAncien") == "paye" and { TestAchat = os.time() } or nil,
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
			-- (2026-12-31, mission COUTEAUX) copie des doublons et des liens des couteaux : une version du jeu d'AVANT les couteaux les
			-- efface à la lecture (elle ne les connaît pas) ; E.migrer les remet au retour de la nouvelle
			local secours = { dbl = {}, lies = {} }
			for id, n in pairs(d.doublons or {}) do
				if C.OBJET[id] and C.OBJET[id].type == "couteau" then secours.dbl[id] = n end
			end
			for id, n in pairs(d.lies or {}) do
				if C.OBJET[id] and C.OBJET[id].type == "couteau" then secours.lies[id] = n end
			end
			d.secoursCouteaux = (next(secours.dbl) or next(secours.lies)) and secours or nil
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
	-- (2026-12-23) d.caissesPay[id] = combien des caisses d.caisses[id] ont été PAYÉES (passe premium, pack, pièces) : elles ne
	-- s'ouvrent pas dans un pays où les objets aléatoires payants sont interdits (E.ouvrir)
	if type(d.caissesPay) ~= "table" then d.caissesPay = {} end
	for id, n in pairs(d.caissesPay) do d.caissesPay[id] = (C.CAISSE[id] and entier(n) > 0) and entier(n) or nil end
	-- (2026-12-19) DOUBLONS ET ÉCHANGES : tables des exemplaires (voir E.nombre), nettoyées
	for _, champ in ipairs({ "doublons", "lames", "numeros", "limitesRecus", "recusLimite", "lies" }) do
		if type(d[champ]) ~= "table" then d[champ] = {} end
	end
	-- (2026-12-31) revenu d'une version d'avant les couteaux : ses doublons et ses liens de couteaux (E.ecrireDonnees). Seulement ce
	-- qu'il possède encore ; la copie est réécrite à chaque sauvegarde, elle ne vaut jamais plus que le vrai compte.
	if type(d.secoursCouteaux) == "table" then
		for champ, cible in pairs({ dbl = "doublons", lies = "lies" }) do
			for id, n in pairs(type(d.secoursCouteaux[champ]) == "table" and d.secoursCouteaux[champ] or {}) do
				if d.skins[id] == true and entier(d[cible][id]) < entier(n) then d[cible][id] = entier(n) end
			end
		end
	end
	if type(d.nouveauxVus) ~= "table" then d.nouveauxVus = {} end -- étiquettes NEW déjà vues : { [lieu] = date de sortie }
	for id, n in pairs(d.doublons) do d.doublons[id] = (C.OBJET[id] and entier(n) > 0) and entier(n) or nil end
	-- (2026-12-23) d.lies[id] = exemplaires liés à ce compte (E.nombreLies) ; d.parties = parties FINIES (récompense de fin
	-- reçue) : l'achat RESTORE attend C.SERIE.PARTIES_MIN (les échanges : C.ECHANGE.PARTIES_MIN, 0 depuis le 2026-12-30).
	for id, n in pairs(d.lies) do d.lies[id] = (C.OBJET[id] and entier(n) > 0) and entier(n) or nil end
	if tonumber(d.parties) == nil then d.parties = entier(d.kills) >= 50 and 10 or 0 end
	d.invites = entier(d.invites) -- amis invités comptés (ancienne étape « INVITE A FRIEND », retirée le 2027-01-02)
	-- (2026-12-23) stand « FREE CRATE » : étapes faites { match, like, favori } et recu = sa caisse est donnée (une par compte). Un
	-- compte qui a déjà eu une caisse par ami (l'ancienne règle) l'a donc déjà reçue.
	if type(d.soutien) ~= "table" then d.soutien = d.invites > 0 and { ami = true, recu = true } or {} end
	if E.quetes then E.quetes.migrer(d) end -- (2026-12-23) quêtes du jour, de la semaine, des Sheriffs COMMON
	d.premiereCaisse = d.premiereCaisse == true -- sa première caisse (« FIRST SHOT CRATE ») lui a été donnée
	for id, n in pairs(d.lames) do d.lames[id] = (C.partieExiste("K", id) and entier(n) > 0) and entier(n) or nil end
	for cle, l in pairs(d.numeros) do
		local propre = {}
		if type(l) == "table" then
			for _, x in ipairs(l) do
				x = tonumber(x)
				if x and (x == 0 or not table.find(propre, x)) then table.insert(propre, math.floor(x)) end
			end
		end
		C.trierNumeros(propre)
		d.numeros[cle] = #propre > 0 and propre or nil
	end
	if type(d.echanges) ~= "table" then d.echanges = {} end
	-- une seule fois (versionInventaire 1) : le COUTEAU d'un bundle possédé devient sa propre partie (même numéro que son
	-- Sheriff) ; un exemplaire numéroté déjà là est noté dans d.numeros et d.limitesRecus (le registre ne le redonnera pas)
	if (tonumber(d.versionInventaire) or 0) < 1 then
		for id, v in pairs(d.skins) do
			local o = C.OBJET[id]
			if v == true and o and o.type == "sheriff" and o.couteau and entier(d.lames[id]) < 1 then d.lames[id] = 1 end
		end
		for id, num in pairs(d.exemplaires) do
			local o = C.OBJET[id]
			num = tonumber(num)
			if o and o.limite and num and d.skins[id] == true then
				d.numeros[C.clePartie("S", id)] = { num }
				if o.couteau then d.numeros[C.clePartie("K", id)] = { num } end
				d.limitesRecus[o.limite] = num
			end
		end
		d.versionInventaire = 1
	end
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
	-- (2027-01-02, missions SKINS V2 et V3) WINGBEAT, BIG CATCH et LAST TRAIN ont été remplacés : qui en a un (ou une de leurs couleurs
	-- à 10 Robux, même produit) reçoit SWITCHBACK, ANDROMEDA ou BLACKTHORN à la place. Personne ne perd rien, même gagné sur un vieux serveur.
	-- (E.remplacerAnciens : déjà fait par le Script principal au chargement ; ici au cas où un profil arrive autrement)
	E.remplacerAnciens(d)
	-- (2026-12-13, LOBBY v5) COULEURS DE SKIN (une seule fois : versionCouleurs 1) : une couleur possédée SANS son skin de
	-- base (gagnée avant la v5 dans une caisse, comme un skin entier) reste équipable (d.couleursAnciennes) ; les
	-- couleurs achetées ensuite (10 Robux) exigent la base. Rien n'est retiré à personne.
	if (tonumber(d.versionCouleurs) or 0) < 1 then
		local anciennes = {}
		for id in pairs(d.skins) do
			local o = C.OBJET[id]
			if o and o.base and not E.possede(d, o.base) then anciennes[id] = true end
		end
		d.couleursAnciennes = next(anciennes) and anciennes or nil
		d.versionCouleurs = 1
	end
	if type(d.couleursAnciennes) ~= "table" then d.couleursAnciennes = nil end
	-- (LOBBY v5) LUCK : d.luck = { perm, temp, fin } (nombres valides) ; une luck temporaire finie est effacée
	E.nettoyerLuck(d)
	-- (2026-12-23) VIP DE SAISON et BADGES : d.vipSaisons["n"] = true (saisons où il a eu le VIP), d.badges["n"] = true (badges
	-- « VIP SEASON n » reçus, gardés à vie), d.badge = n (celui qu'il montre ; false = aucun), d.badgeNeuf = n (reçu, pas encore vu)
	if type(d.vipSaisons) ~= "table" then d.vipSaisons = {} end
	if type(d.badges) ~= "table" then d.badges = {} end
	if d.badge and d.badges[tostring(d.badge)] ~= true then d.badge = false end
	if d.badgeNeuf and d.badges[tostring(d.badgeNeuf)] ~= true then d.badgeNeuf = nil end
	-- (2026-12-23) TITRES retirés par le joueur : d.titresOff["VIP"] = true (tous montrés par défaut) ; d.vipOwner = true / false : le VIP
	-- que le OWNER s'est donné (ou coupé) depuis son panneau, gardé d'une visite à l'autre
	if type(d.titresOff) ~= "table" then d.titresOff = {} end
	if type(d.vipOwner) ~= "boolean" then d.vipOwner = nil end
	-- (2026-12-16) choix du Sheriff de départ (1 des 5 basiques)
	if type(d.starter) == "string" and C.estStarter(d.starter) then
		d.skins[d.starter] = true
	else
		d.starter = nil
	end
	-- le HOLLYQUILL n'est plus offert : on ne le garde équipé que s'il est possédé (ou en mode testeur)
	if not peutEquiperSheriff(joueur, d, d.skin or "") then d.skin = d.starter or ctx.CONFIG.SKIN_DEPART end
	if not peutEquiperCouteau(joueur, d, d.couteau) then d.couteau = C.COUTEAU_CLASSIC end
	-- exemplaire numéroté réservé mais pas enregistré (serveur tombé entre les deux) : on le rend. (2026-12-19) seulement
	-- s'il n'a JAMAIS été donné à ce profil (d.limitesRecus) : un exemplaire parti dans un échange ne revient pas.
	-- (2026-12-22) un joueur peut avoir reçu PLUSIEURS numéros (doublons) : d.recusLimite les garde tous.
	if E.limite.lu == 0 then E.lireLimite() end -- (serveur tout neuf : le registre n'est pas encore lu)
	if type(d.recusLimite.Hollyquill) ~= "table" then d.recusLimite.Hollyquill = {} end
	if tonumber(d.limitesRecus.Hollyquill) then E.noterRecu(d, "Hollyquill", tonumber(d.limitesRecus.Hollyquill)) end
	for _, num in ipairs(E.numerosDuRegistre(joueur.UserId)) do
		if not table.find(d.recusLimite.Hollyquill, num) then
			E.ajouterUn(d, "S", "Hollyquill", num)
			E.ajouterUn(d, "K", "Hollyquill", num)
			E.noterRecu(d, "Hollyquill", num)
		end
	end
	E.convertirAdmin(joueur, d)
	-- (2026-12-12, LOBBY v2) le passe a changé (plus lent, objets déplacés, WYRMFIRE au 50 premium). Le palier atteint
	-- (niveau) est gardé tel quel. Un palier DÉJÀ RÉCLAMÉ dont la nouvelle récompense est un objet pas encore possédé
	-- le donne tout de suite : personne ne perd ce qu'il a déjà gagné en avançant.
	-- (2026-12-23, versionPasse 3) 6 skins de plus dans le passe (Solaris, Eclipse, Frostwyrm ; Crimsonite, Sovereign, Chronos) :
	-- un palier déjà réclamé donne son skin. Les pièces et la BOUNTY CRATE déplacées plus tôt : il reçoit la différence entre ce
	-- que ses paliers réclamés donnent maintenant et ce qu'ils ont donné (jamais moins). Un nouveau profil n'a rien réclamé.
	if (tonumber(d.versionPasse) or 0) == 2 then
		local AVANT = { -- pièces données avant par les paliers qui ont changé (0 = pas des pièces)
			rf = { [4] = 75, [5] = 75, [7] = 100, [9] = 100, [11] = 100, [13] = 125, [14] = 250, [16] = 125, [18] = 150, [19] = 150,
				[21] = 150, [23] = 175, [26] = 175, [27] = 200, [30] = 0 },
			rp = { [4] = 75, [6] = 75, [7] = 75, [8] = 100, [14] = 125, [16] = 125, [17] = 125, [18] = 125, [32] = 175, [33] = 175,
				[34] = 175, [36] = 200, [37] = 200 },
		}
		-- (2026-12-23) ce que ces paliers donnaient en version 3, FIGÉ (le passe a encore changé depuis : version 4 plus bas)
		local V3 = {
			rf = { [4] = 100, [5] = 100, [7] = 150, [9] = 150, [11] = 150, [13] = 0, [14] = 300, [16] = 150, [18] = 200, [19] = 200,
				[21] = 225, [23] = 0, [26] = 225, [27] = 0, [30] = 0 },
			rp = { [4] = 100, [6] = 100, [7] = 125, [8] = 0, [14] = 150, [16] = 175, [17] = 175, [18] = 0, [32] = 225, [33] = 225,
				[34] = 225, [36] = 250, [37] = 0 },
		}
		local du = 0
		for champ, t in pairs(AVANT) do
			for n, avant in pairs(t) do
				if pa[champ][tostring(n)] == true then du += V3[champ][n] - avant end
			end
		end
		if du > 0 then d.pieces = (tonumber(d.pieces) or 0) + du end
		if pa.rf["27"] == true and pa.rf["30"] ~= true then
			d.caisses.Bounty = (d.caisses.Bounty or 0) + 1
		elseif pa.rf["30"] == true and pa.rf["27"] ~= true then
			pa.rf["27"] = true -- sa BOUNTY CRATE, il l'a déjà eue au 30 : il reçoit les 200 pièces que donnait le 27
			d.pieces = (tonumber(d.pieces) or 0) + 200
		end
	end
	if (tonumber(d.versionPasse) or 0) < 3 then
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
		d.versionPasse = 3
	end
	-- (2026-12-23, versionPasse 4 : docs/economie_v7) des caisses à la place d'une partie des pièces. Un palier DÉJÀ RÉCLAMÉ qui
	-- donne maintenant une caisse redevient à réclamer, et les pièces déjà reçues restent ; un palier de pièces augmenté verse la
	-- différence. Personne ne perd rien. AVANT = les pièces que donnaient ces paliers (figées ici).
	if (tonumber(d.versionPasse) or 0) < 4 then
		local AVANT = {
			rf = { [1] = 50, [4] = 100, [5] = 100, [7] = 150, [9] = 150, [11] = 150, [16] = 150, [18] = 200, [19] = 200, [21] = 225,
				[26] = 225, [29] = 200, [31] = 200, [32] = 225, [34] = 225, [36] = 250, [38] = 250, [39] = 250, [41] = 275, [43] = 275,
				[45] = 300, [46] = 300, [48] = 350, [49] = 350 },
			rp = { [2] = 50, [3] = 50, [4] = 100, [5] = 300, [6] = 100, [7] = 125, [9] = 100, [11] = 100, [12] = 100, [13] = 100,
				[14] = 150, [15] = 400, [16] = 175, [17] = 175, [19] = 150, [21] = 150, [22] = 150, [23] = 150, [24] = 150, [25] = 400,
				[26] = 150, [27] = 150, [28] = 175, [29] = 175, [31] = 175, [32] = 225, [33] = 225, [34] = 225, [35] = 500, [36] = 250,
				[38] = 200, [39] = 200, [41] = 200, [42] = 200, [43] = 225, [44] = 225, [45] = 600, [46] = 225, [47] = 250, [48] = 250,
				[49] = 250 },
		}
		-- palier 50 déjà atteint mais pas encore réclamé : ses 500 pièces (parties du passe) étaient gagnées
		if (tonumber(d.niveau) or 1) >= 50 and pa.rf["50"] ~= true then d.pieces = (tonumber(d.pieces) or 0) + 500 end
		for champ, t in pairs(AVANT) do
			local piste = champ == "rp" and C.PASSE.PREMIUM or C.PASSE.GRATUIT
			for n, avant in pairs(t) do
				if pa[champ][tostring(n)] == true then
					if piste[n].t == "pieces" then
						d.pieces = (tonumber(d.pieces) or 0) + math.max(0, piste[n].n - avant)
					else
						pa[champ][tostring(n)] = nil
					end
				end
			end
		end
		d.versionPasse = 4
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
		if E.possede(d, o.id) and E.visible(joueur, o.id) then table.insert(inv, o.id) end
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
		eqS = E.visible(joueur, d.skin) and d.skin or "Service", eqK = E.visible(joueur, d.couteau) and d.couteau or C.COUTEAU_CLASSIC, ex = d.exemplaires, cai = cai,
		st = d.starter or false, -- (2026-12-16) Sheriff de départ choisi (false = doit encore choisir parmi les 5)
		pc = not d.premiereCaisse or nil, -- (2026-12-25) sa première caisse reste à gagner : annoncée en match (StarterPlayerScripts.CaissePremierMatch)
		cx = { j = d.connexion.jour, vu = d.connexion.vu == true, prochain = prochainMinuitUTC() },
		cl = { rp = cl.rp, n = cl.n, v = cl.v, d = cl.d, nul = cl.nul, best = cl.best,
			k = cl.kills, sm = cl.serieMax, su = cl.suite, sum = cl.suiteMax,
			ok = (niv >= C.CLASSE.PALIER_MIN or ctx.estAdmin(joueur)), file = ctx.classe and ctx.classe.enFile(joueur) or nil },
		off = d.offres, x2 = E.x2[joueur] == true, restr = E.restreint[joueur] == true,
		pol = E.politiqueSure[joueur] or nil, -- (2026-12-23) son pays est vraiment connu (restr = true tant qu'il ne l'est pas)
		bj = (d.jourBonus.date == aujourdhui()) and math.max(0, C.ECO.BONUS_JOUR - d.jourBonus.n) or C.ECO.BONUS_JOUR,
		adm = ctx.estAdmin(joueur) or nil, -- admin : peut entrer dans le classé avant son ouverture (tests)
		-- (2026-12-13, LOBBY v5) luck { m, perm, temp, fin, bloque }, VIP, couleurs gardées d'avant la v5 (liste d'ids)
		-- (format : docs/lobby_v5/economie/API.md)
		luck = E.luckPubliee(joueur, d), vip = E.estVIP(joueur) or nil,
		-- (2026-12-23) VIP de saison (vipS = saisons où il l'a, même finies), badges reçus, celui qu'il montre, le nouveau à fêter
		vipS = liste(d.vipSaisons), bad = liste(d.badges), badE = d.badge or nil, badN = d.badgeNeuf,
		ca = d.couleursAnciennes and liste(d.couleursAnciennes) or nil,
		-- (2026-12-19) DOUBLONS ET ÉCHANGES : nb = { ["S:Gaia"] = 2, ["K:Hollyquill"] = 1 } (toutes les parties possédées),
		-- num = numéros des exemplaires numérotés par partie, ech = true : il peut échanger (PolicyService)
		nb = {}, num = {}, ech = E.echangePermis[joueur] == true or nil,
		sout = d.soutien, -- (2026-12-23) stand « FREE CRATE » : { match, like, favori, ami, recu }
		q = E.quetes and E.quetes.etat(d) or nil, -- (2026-12-23) quêtes (format : ServerScriptService.Quetes)
		-- (2026-12-31, mission COUTEAUX) av = il voit ce qui n'est pas encore sorti (OWNER) ; nv = étiquettes NEW déjà vues, absent pour un
		-- nouveau joueur (sa première caisse, puis 3 parties finies) : rien de plus sur son écran
		av = E.voitAvance(joueur) or nil,
		nv = (d.premiereCaisse and entier(d.parties) >= 3) and { vu = d.nouveauxVus } or nil,
	}
	for _, e in ipairs(E.collection(d)) do
		if not E.visible(joueur, e.id) then continue end
		local cle = C.clePartie(e.g, e.id)
		etat.nb[cle] = e.n
		if e.nums then etat.num[cle] = e.nums end
		if e.lies then
			etat.li = etat.li or {} -- (2026-12-23) exemplaires liés : ni échange ni vente
			etat.li[cle] = e.lies
		end
	end
	joueur:SetAttribute("Lobby", HttpService:JSONEncode(etat))
end

-- état commun à tous (ReplicatedStorage « LobbyGlobal ») : événement de Noël, compteur, objets pas installés
function E.publierGlobal()
	local limite = E.limiteTest or C.NOEL.LIMITE
	local manquants = {}
	for _, o in ipairs(C.OBJETS) do
		if not E.installe(o.id) then table.insert(manquants, o.id) end
	end
	-- (2026-12-31) avenir = objets pas encore sortis (cachés par Et.installe, sauf au OWNER), ep = numéro de la photo des sorties
	local avenir = {}
	for _, o in ipairs(C.OBJETS) do
		if not E.sorti(o.id) then table.insert(avenir, o.id) end
	end
	ReplicatedStorage:SetAttribute("LobbyGlobal", HttpService:JSONEncode({
		noel = { actif = C.noelActif(), fin = C.finNoel(), restants = math.max(0, limite - E.limite.n), limite = limite },
		manquants = manquants, avenir = avenir, ep = E.epoque, ds = STUDIO and E.decalageSorties() or nil, ids = C.ID_PRODUITS, file = ctx.classe and ctx.classe.nbFile or 0,
		classeServeur = ctx.classe and ctx.classe.estServeurClasse or nil,
		classeOuverture = E.classeOuverture(), -- heure unix d'ouverture du classé (compte à rebours des menus)
	}))
end

---------------------------------------------------------------------------
-- XP / PALIERS (le niveau du joueur = son palier du passe)
---------------------------------------------------------------------------
-- (2026-12-18, LOBBY v5, agent OUVERTURE v2) le gros « LEVEL UP » (RE.Niveau, dessiné par le HUD du match) passait
-- PAR-DESSUS l'ouverture des caisses quand l'XP d'un lot faisait monter de niveau : pendant une ouverture, il est
-- RETENU (le dernier niveau seulement) et part quand le client envoie l'action « FinOuverture » (sécurité : 45 s)
local RETENUE_MAX = 45
E.retenueNiveau = setmetatable({}, { __mode = "k" })
local function retenirNiveau(joueur)
	local r = E.retenueNiveau[joueur]
	if r then
		r.fin = os.clock() + RETENUE_MAX
		return
	end
	r = { fin = os.clock() + RETENUE_MAX }
	E.retenueNiveau[joueur] = r
	task.spawn(function()
		while E.retenueNiveau[joueur] == r and os.clock() < r.fin do task.wait(1) end
		if E.retenueNiveau[joueur] == r then E.libererNiveau(joueur) end
	end)
end
function E.libererNiveau(joueur)
	local r = E.retenueNiveau[joueur]
	E.retenueNiveau[joueur] = nil
	if r and r.niveau and joueur.Parent then ctx.R.Niveau:FireClient(joueur, r.niveau, 0) end
end
local function annoncerNiveau(joueur, niveau)
	local r = E.retenueNiveau[joueur]
	if r and os.clock() < r.fin then
		r.niveau = niveau
	else
		ctx.R.Niveau:FireClient(joueur, niveau, 0)
	end
end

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
		annoncerNiveau(joueur, d.niveau)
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
		-- (2027-01-02) il reste moins de PRESENCE_MIN s : ce match ne comptera pas. Son bandeau « FREE CRATE » (CaissePremierMatch) ne
		-- lui promet alors pas la caisse pour celui-ci, mais pour le prochain
		local fin = ReplicatedStorage:GetAttribute("Fin") or 0
		joueur:SetAttribute("ArriveTard", fin > 0 and fin - workspace:GetServerTimeNow() < C.ECO.PRESENCE_MIN or nil)
	end
	return f
end
-- le joueur entre dans l'arène (sa présence compte depuis sa 1re entrée du match)
function E.entreeArene(joueur)
	fiche(joueur)
end
local function piecesJeu(joueur, n)
	return n * ((E.x2[joueur] or E.estVIP(joueur)) and C.ECO.MULT_X2 or 1) -- (2026-12-23) VIP de saison : x2 aussi (pas x4)
end
-- kill (bot ou joueur) : pièces + XP, plafonnés par partie. Renvoie les pièces gagnées.
-- (2026-12-23) infos (quêtes) = { couteau, glisse, serie = kills sans mourir }
function E.recompenseKill(joueur, tete, infos)
	local d = donnees(joueur)
	if not d then return 0 end
	local f = fiche(joueur)
	f.kills += 1
	if E.quetes and infos then -- (une erreur dans une quête ne doit jamais coûter le kill)
		infos.tete = tete
		local ok, err = pcall(E.quetes.kill, joueur, d, infos)
		if not ok then warn("[LOBBY] quêtes : " .. tostring(err)) end
	end
	if f.kills > C.ECO.KILLS_PAYES_MAX then return 0 end
	local gain = piecesJeu(joueur, C.ECO.PIECES_KILL + (tete and C.ECO.PIECES_TETE or 0))
	d.pieces += gain
	local xp = C.ECO.XP_KILL + (tete and C.ECO.XP_TETE or 0)
	f.xp += xp -- (XP de base : le bonus du jour se calcule dessus en fin de match)
	E.donnerXp(joueur, xp * (E.estVIP(joueur) and 2 or 1)) -- (2026-12-23) VIP de saison : XP x2
	return gain
end
-- fin d'une partie normale : rang (1 = 1er) ; renvoie pieces, xp, raison (nil si rien)
function E.finMatch(joueur, rang, classe, victoire)
	local d = donnees(joueur)
	local f = E.match[joueur]
	if not d or not f or not rang then return 0, 0, "absent" end
	if os.clock() - f.t0 < C.ECO.PRESENCE_MIN or not joueur:GetAttribute("Pret") then return 0, 0, "absent" end
	-- (2026-12-23, demande du user) sa toute première partie jusqu'à la fin : une FIRST SHOT CRATE (un skin ou un couteau, RARE ou
	-- EPIC), UNE fois par compte. Parti avant la fin : il l'aura à la fin de la prochaine. Pas ouverte : elle l'attend au lobby, sur
	-- tous les serveurs (elle est dans ses caisses). (2027-01-02, demande du user) rejointe en route : PRESENCE_MIN s au moins, contre les
	-- comptes créés exprès qui n'arrivaient que pour la fin.
	if not d.premiereCaisse then
		d.premiereCaisse = true
		d.caisses.Premiere = (d.caisses.Premiere or 0) + 1
		ctx.publier(joueur)
		ctx.sauvegarderAsync(joueur)
	end
	local pieces, xp
	if classe then
		pieces = C.ECO.PIECES_CLASSE_FIN + (victoire and C.ECO.PIECES_CLASSE_VICTOIRE or 0)
		xp = C.ECO.XP_CLASSE_FIN + (victoire and C.ECO.XP_CLASSE_VICTOIRE or 0)
	else
		pieces = C.ECO.PIECES_FIN + (C.ECO.PIECES_PLACE[rang] or 0)
		xp = C.ECO.XP_FIN + (C.ECO.XP_PLACE[rang] or 0)
	end
	pieces = piecesJeu(joueur, pieces)
	-- XP : x1, +1 avec le VIP de la saison (2026-12-23), +1 pendant les 3 premières parties finies de la journée (kills
	-- compris) ; donc x2 au plus sans VIP, x3 au plus avec (C.ECO.XP_MULT_MAX). Les kills ont déjà leur part « VIP »
	-- (recompenseKill) : la fin n'ajoute que leur part « bonus du jour ».
	local vip = E.estVIP(joueur)
	local jb = d.jourBonus
	if jb.date ~= aujourdhui() then jb.date, jb.n = aujourdhui(), 0 end
	local double = jb.n < C.ECO.BONUS_JOUR
	if double then jb.n += 1 end
	local mult = math.min(1 + (vip and 1 or 0) + (double and 1 or 0), C.ECO.XP_MULT_MAX)
	xp = xp * mult + (double and f.xp or 0)
	d.pieces += pieces
	if E.quetes then
		local ok, err = pcall(E.quetes.partie, joueur, d, rang, classe, victoire, f.kills)
		if not ok then warn("[LOBBY] quêtes : " .. tostring(err)) end
	end
	E.donnerXp(joueur, xp)
	d.parties = entier(d.parties) + 1 -- (2026-12-23) parties finies : ouvrent les échanges (C.ECHANGE.PARTIES_MIN)
	-- (2027-01-02) la caisse gratuite attend un match fini : favori déjà mis, elle arrive ici
	if not d.soutien.recu and d.soutien.match ~= true then E.etapeSoutien(joueur, d) end
	return pieces, xp, double and "bonus" or nil, vip and mult or nil
end

---------------------------------------------------------------------------
-- RÉCOMPENSES (passe, connexion, produits)
---------------------------------------------------------------------------
-- donne une récompense ; renvoie une liste de « lignes » pour l'écran (objets obtenus, doublons...)
local donnerObjet
-- (2026-12-23) payee = true : récompense payée (Robux ou pièces) ; ses caisses sont comptées dans d.caissesPay (E.ouvrir)
function E.donner(joueur, d, r, lignes, payee)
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
		if payee then d.caissesPay[r.id] = entier(d.caissesPay[r.id]) + (r.n or 1) end
		table.insert(lignes, { t = "caisse", id = r.id, n = r.n or 1 })
	elseif r.t == "objet" then
		table.insert(lignes, donnerObjet(joueur, d, r.id))
	elseif r.t == "lot" then
		for _, x in ipairs(r.liste) do E.donner(joueur, d, x, lignes, payee) end
	end
	return lignes
end
-- donne un objet. (2026-12-19, DOUBLONS ET ÉCHANGES) déjà possédé : un objet ÉCHANGEABLE est GARDÉ en plus (doublon :
-- garde = true, n = exemplaires maintenant ; à échanger ou vendre) ; un objet qui ne s'échange pas (skins de départ,
-- passe) est rendu en pièces comme avant. Un bundle (HOLLYQUILL) donne son Sheriff ET son couteau (même numéro).
donnerObjet = function(joueur, d, id, numero)
	local o = C.OBJET[id]
	if not o then return { t = "rien" } end
	local g = C.partiePrincipale(id)
	local deja = E.possede(d, id)
	if deja and not C.echangeable(g, id) then
		local n = C.RARETE[o.rarete].doublon or 0
		d.pieces += n
		return { t = "objet", id = id, doublon = true, pieces = n }
	end
	E.ajouterUn(d, g, id, numero)
	if g == "S" and C.partieExiste("K", id) then E.ajouterUn(d, "K", id, numero) end
	if deja then
		return { t = "objet", id = id, doublon = true, pieces = 0, garde = true, n = E.nombre(d, g, id) }
	end
	return { t = "objet", id = id }
end

---------------------------------------------------------------------------
-- LIMITE DES 100 HOLLYQUILL (tous serveurs) : DataStore « SS_Limites_v1 », clé C.NOEL.CLE_LIMITE, valeur
--   { n = plus grand numéro donné, p = { [UserId] = son 1er numéro }, s = { [UserId] = { ses numéros suivants } },
--     libres = { numéros rendus (exemplaires d'admin passés en #000), redonnés en premier } }.
-- UpdateAsync = jamais un 101e, même à la seconde près. (2026-12-22, demande du user : les DOUBLONS sont permis, un
-- joueur peut en avoir plusieurs, chacun avec son numéro ; avant : un seul par compte.)
---------------------------------------------------------------------------
local function registre(v)
	v = type(v) == "table" and v or {}
	v.n = tonumber(v.n) or 0
	for _, champ in ipairs({ "p", "s", "libres" }) do
		if type(v[champ]) ~= "table" then v[champ] = {} end
	end
	return v
end
local function garderRegistre(v)
	E.limite.n, E.limite.p, E.limite.s = v.n - #v.libres, v.p, v.s
	E.limite.lu = os.clock()
end
function E.lireLimite()
	if not E.magasinLimites then return end
	local ok, v = pcall(function() return E.magasinLimites:GetAsync(C.NOEL.CLE_LIMITE) end)
	if ok then
		garderRegistre(registre(v))
		E.publierGlobal()
	end
end
-- numéros du registre au nom de ce compte (liste) ; v = le registre, ou (nil) la copie en mémoire
function E.numerosDuRegistre(userId, v)
	v = v or E.limite
	local uid = tostring(userId)
	local l = {}
	if tonumber(v.p[uid]) then table.insert(l, tonumber(v.p[uid])) end
	for _, n in ipairs(type(v.s[uid]) == "table" and v.s[uid] or {}) do
		if tonumber(n) then table.insert(l, tonumber(n)) end
	end
	return l
end
-- note dans le profil un numéro du registre reçu (il ne sera jamais redonné)
function E.noterRecu(d, limite, numero)
	if type(d.recusLimite[limite]) ~= "table" then d.recusLimite[limite] = {} end
	if not table.find(d.recusLimite[limite], numero) then table.insert(d.recusLimite[limite], numero) end
	d.limitesRecus[limite] = d.limitesRecus[limite] or numero
end
-- réserve un exemplaire pour ce joueur : renvoie son numéro, ou nil (épuisé / panne). Le numéro est noté tout de suite
-- dans son profil ; une réservation à la fois par joueur (sinon deux ouvertures en même temps auraient le même).
local reservations = setmetatable({}, { __mode = "k" })
function E.reserverExemplaire(joueur, d)
	if not E.magasinLimites then return nil end
	while reservations[joueur] do task.wait() end
	reservations[joueur] = true
	local uid = tostring(joueur.UserId)
	local limite = E.limiteTest or C.NOEL.LIMITE
	local recus = type(d.recusLimite.Hollyquill) == "table" and d.recusLimite.Hollyquill or {}
	local numero
	for _ = 1, 3 do
		local ok = pcall(function()
			E.magasinLimites:UpdateAsync(C.NOEL.CLE_LIMITE, function(v)
				numero = nil
				v = registre(v)
				-- un numéro déjà à son nom mais jamais arrivé dans son profil (panne au milieu) : celui-là d'abord
				for _, n in ipairs(E.numerosDuRegistre(uid, v)) do
					if not table.find(recus, n) then
						numero = n
						garderRegistre(v)
						return nil
					end
				end
				if #v.libres > 0 then
					numero = table.remove(v.libres, 1)
				elseif v.n < limite then
					v.n += 1
					numero = v.n
				else
					return nil -- épuisé
				end
				if v.p[uid] == nil then
					v.p[uid] = numero
				else
					if type(v.s[uid]) ~= "table" then v.s[uid] = {} end
					table.insert(v.s[uid], numero)
				end
				garderRegistre(v)
				return v
			end)
		end)
		if ok then break end
		numero = nil
		task.wait(1)
	end
	if numero then E.noterRecu(d, "Hollyquill", numero) end
	reservations[joueur] = nil
	E.publierGlobal()
	return numero
end
-- (2026-12-22, demande du user) ADMIN : ses skins d'événement passent en #000. Ceux qui n'avaient pas de numéro (cadeaux
-- du panneau d'avant) et les vrais numéros pris au registre à SON nom ; un vrai numéro reçu dans un échange reste tel
-- quel. Un numéro dont il a encore le Sheriff ET le couteau est rendu aux joueurs (E.rendreNumeros, après la sauvegarde).
function E.convertirAdmin(joueur, d)
	if not E.numeroZero(joueur) then return end
	local aLui = {}
	for _, n in ipairs(E.numerosDuRegistre(joueur.UserId)) do aLui[n] = true end
	for _, o in ipairs(C.OBJETS) do
		if o.limite then
			local vus, parties = {}, 0
			for _, g in ipairs({ "S", "K" }) do
				if C.partieExiste(g, o.id) then
					parties += 1
					local l = E.numeros(d, g, o.id)
					for i, n in ipairs(l) do
						if n > 0 and aLui[n] then
							l[i] = 0
							vus[n] = (vus[n] or 0) + 1
						end
					end
					while #l < E.nombre(d, g, o.id) do table.insert(l, 0) end
					d.numeros[C.clePartie(g, o.id)] = #l > 0 and C.trierNumeros(l) or nil
				end
			end
			majExemplaire(d, o.id)
			for n, nb in pairs(vus) do
				if nb == parties then
					if type(d.numerosARendre) ~= "table" then d.numerosARendre = {} end
					if not table.find(d.numerosARendre, n) then table.insert(d.numerosARendre, n) end
				end
			end
		end
	end
end
-- rend au registre les numéros notés dans d.numerosARendre : d'abord le profil est écrit (il ne les a plus), puis le
-- registre ; une panne entre les deux : on recommence à la prochaine arrivée (jamais rendu deux fois)
function E.rendreNumeros(joueur, d)
	local l = d.numerosARendre
	if type(l) ~= "table" or #l == 0 or not E.magasinLimites or not ctx.chargeOk[joueur] then return end
	if not E.ecrireDonnees(joueur, d, false) then return end
	local uid = tostring(joueur.UserId)
	local ok = pcall(function()
		E.magasinLimites:UpdateAsync(C.NOEL.CLE_LIMITE, function(v)
			v = registre(v)
			local restent, change = {}, false
			for _, n in ipairs(E.numerosDuRegistre(uid, v)) do
				if table.find(l, n) then
					table.insert(v.libres, n)
					change = true
				else
					table.insert(restent, n)
				end
			end
			if not change then return nil end
			table.sort(v.libres)
			v.p[uid] = table.remove(restent, 1)
			v.s[uid] = #restent > 0 and restent or nil
			garderRegistre(v)
			return v
		end)
	end)
	if not ok then return end
	d.numerosARendre = nil
	E.publierGlobal()
	ctx.sauvegarderAsync(joueur)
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
-- objets qui ne peuvent PAS sortir pour ce joueur (pas installés, HOLLYQUILL épuisé). (2026-12-22, demande du user) un
-- HOLLYQUILL déjà possédé peut ressortir : c'est un doublon, avec son propre numéro.
-- (2026-12-23) la première caisse (sansDoublon) ne sort que des skins qu'il n'a pas encore, sauf s'il les a déjà tous.
-- (2026-12-31) ni un objet pas encore sorti, pour PERSONNE (les chances du OWNER sont celles de tout le monde). photo = E.sortis au
-- début de l'ouverture (nil : maintenant)
function E.indispo(joueur, d, caisseId, photo)
	photo = photo or E.sortis
	local limite = E.limiteTest or C.NOEL.LIMITE
	local c = caisseId and C.CAISSE[caisseId]
	local neufs = false
	if c and c.sansDoublon and d then
		for _, id in ipairs(c.objets) do
			if E.installe(id) and not E.possede(d, id) and (not C.dateSortie(id) or photo[id]) then neufs = true end
		end
	end
	return function(id)
		if not E.installe(id) then return true end
		if C.dateSortie(id) and not photo[id] then return true end
		if neufs and E.possede(d, id) then return true end
		local o = C.OBJET[id]
		if o and o.limite then
			if E.limite.n >= limite then return true end
		end
		return false
	end
end
function E.cotes(joueur, caisseId)
	local d = donnees(joueur)
	local res = {}
	-- (2026-12-13, LOBBY v5) chances AVEC la luck du joueur (règle Roblox : les chances affichées sont celles qui
	-- s'appliquent quand elle est active) ; base = le % sans luck (seulement si une luck est active : « 0.71% -> 1.43% »)
	local luck = d and E.luckDe(joueur, d) or 1
	local indispo = E.indispo(joueur, d, caisseId)
	-- (2027-01-02, demande du user) la première caisse, offerte et jamais vendue : son contenu, sans aucun pourcentage
	if C.CAISSE[caisseId] and C.CAISSE[caisseId].sansPourcent then
		for _, e in ipairs(C.chances(caisseId, indispo)) do
			table.insert(res, { id = e.id, rarete = e.rarete, possede = d and E.possede(d, e.id) or false, lot = e.lot, ep = E.jetonCotes(joueur, d) })
		end
		return res
	end
	local sans = {}
	if luck > 1 then
		for _, e in ipairs(C.chances(caisseId, indispo)) do sans[e.id] = e.pct end
	end
	for _, e in ipairs(C.chances(caisseId, indispo, luck)) do
		table.insert(res, { id = e.id, rarete = e.rarete, pct = e.pct, possede = d and E.possede(d, e.id) or false, lot = e.lot,
			base = sans[e.id], ep = E.jetonCotes(joueur, d) }) -- (2026-12-31) ep : à renvoyer avec Ouvrir / OuvrirLot
	end
	return res
end
local rng = Random.new()
local function tirer(joueur, d, caisseId, exclure, photo)
	local base = E.indispo(joueur, d, caisseId, photo)
	local luck = E.luckDe(joueur, d) -- (2026-12-13, LOBBY v5) la luck du joueur, pour TOUTES les ouvertures
	-- Studio (action Test « forcer ») : le prochain tirage donne cet objet s'il peut sortir de cette caisse
	if STUDIO and E.forcer then
		local f = E.forcer
		E.forcer = nil
		for _, e in ipairs(C.chances(caisseId, function(id) return base(id) or (exclure and exclure[id]) end)) do
			if e.id == f then return f end
		end
	end
	local liste = C.chances(caisseId, function(id) return base(id) or (exclure and exclure[id]) end, luck)
	local x = rng:NextNumber() * 100
	local cumul = 0
	for _, e in ipairs(liste) do
		cumul += e.pct
		if x < cumul then return e.id end
	end
	return liste[#liste] and liste[#liste].id or nil
end
-- ouvre une caisse (déjà payée ou gagnée : le compte d.caisses est décrémenté ici). Renvoie le résultat ou nil, msg.
-- horsCompte = true (panneau admin, OPEN FREE) : un HOLLYQUILL qui sort ne prend PAS un des 100 (#000). (2026-12-22)
-- pareil pour toutes les caisses d'un admin (E.numeroZero).
-- photo = les sorties au début d'une ouverture de plusieurs caisses (mêmes chances pour toutes)
function E.ouvrir(joueur, d, caisseId, horsCompte, photo)
	photo = photo or E.sortis
	if (d.caisses[caisseId] or 0) <= 0 then return nil, "No crate" end
	-- (2026-12-23) caisses PAYÉES (d.caissesPay) : jamais ouvertes dans un pays qui interdit les objets aléatoires payants (un joueur
	-- en voyage les garde pour plus tard) ; ailleurs elles partent en premier. Une caisse sortie d'une caisse payée l'est aussi.
	local pay = math.min(entier(d.caissesPay[caisseId]), d.caisses[caisseId])
	if pay > 0 and E.restreint[joueur] and pay >= d.caisses[caisseId] then
		return nil, E.politiqueSure[joueur] and "This crate can't be opened in your country" or "Try again in a moment"
	end
	local payee = pay > 0 and not E.restreint[joueur]
	d.caissesPay[caisseId] = payee and pay > 1 and pay - 1 or (not payee and pay > 0 and pay) or nil
	retenirNiveau(joueur) -- (v2) le LEVEL UP d'un lot d'XP attend la fin de l'ouverture (action FinOuverture)
	d.caisses[caisseId] -= 1
	local exclure = {}
	local id = tirer(joueur, d, caisseId, exclure, photo)
	local numero
	local o = id and C.entree(id) -- (2026-12-12, LOBBY v4) un skin ou un LOT
	if o and o.limite and (horsCompte or E.numeroZero(joueur)) then
		numero = 0
	elseif o and o.limite then
		numero = E.reserverExemplaire(joueur, d)
		if not numero then
			-- épuisé entre-temps (ou panne) : on retire depuis les chances sans lui
			exclure[id] = true
			id = tirer(joueur, d, caisseId, exclure, photo)
			o = id and C.entree(id)
		end
	end
	if not o then
		d.caisses[caisseId] += 1
		if payee then d.caissesPay[caisseId] = pay end
		return nil, "Try again"
	end
	local res
	if C.LOT[id] then
		-- (2026-12-12, LOBBY v4) un LOT : donné tout de suite (pièces, caisse ; l'XP passe par E.donnerXp juste après)
		local r = C.LOT[id].r
		E.donner(joueur, d, r, nil, payee)
		res = { caisse = caisseId, id = id, rarete = o.rarete, lot = table.clone(r) }
	else
		local ligne = donnerObjet(joueur, d, id, numero)
		-- (2026-12-19) garde = doublon GARDÉ (à échanger / vendre), n = exemplaires qu'il a maintenant
		res = { caisse = caisseId, id = id, rarete = o.rarete, doublon = ligne.doublon, pieces = ligne.pieces, numero = numero,
			garde = ligne.garde, n = ligne.n }
		if C.CAISSE[caisseId].lie then -- (2026-12-23) première caisse : cet exemplaire reste sur ce compte
			d.lies[id] = entier(d.lies[id]) + 1
			res.lie = true
		end
	end
	-- (2026-12-13, LOBBY v5) luck appliquée à ce tirage (l'écran peut afficher « 2X LUCK »)
	local luckTirage = E.luckDe(joueur, d)
	if luckTirage > 1 then res.luck = luckTirage end
	if ctx.stats then ctx.stats.caisse(joueur, caisseId) end -- (2026-12-28) statistiques
	ctx.publier(joueur)
	if numero then
		-- un HOLLYQUILL : écrit tout de suite
		task.spawn(E.ecrireDonnees, joueur, d, false)
		if numero > 0 then E.annoncer(joueur, id, numero) end -- (un #000 d'admin : pas d'annonce)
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
-- (2026-12-13, LOBBY v5) LUCK DES CAISSES (LobbyCommun.LUCK ; format : docs/lobby_v5/economie/API.md)
-- d.luck = { perm = x permanent | nil, temp = x temporaire | nil, fin = heure unix de fin du temporaire | nil }.
-- La plus forte s'applique (pas d'empilement) ; jamais dans un pays où les objets aléatoires payants sont interdits.
---------------------------------------------------------------------------
-- remet d.luck en ordre (nombres valides, plafonnés) ; une luck temporaire finie est effacée. Renvoie true si une
-- temporaire vient d'être effacée.
function E.nettoyerLuck(d)
	if type(d.luck) ~= "table" then d.luck = {} end
	local L = d.luck
	local perm, temp, fin = tonumber(L.perm), tonumber(L.temp), tonumber(L.fin)
	L.perm = (perm and perm > 1) and C.LUCK.MAX or nil -- (2026-12-23, demande du user) la x1,5 d'avant devient x2
	if temp and temp > 1 and fin and fin > os.time() then
		L.temp, L.fin = math.min(temp, C.LUCK.MAX), math.floor(fin)
		return false
	end
	local finie = L.temp ~= nil or L.fin ~= nil
	L.temp, L.fin = nil, nil
	return finie
end
-- luck appliquée aux caisses de ce joueur (1 = aucune)
function E.luckDe(joueur, d)
	if not d or E.restreint[joueur] then return 1 end
	return C.luckActive(E.luckComplete(joueur, d), os.time())
end
-- (2026-12-31) ce dont dépendent les chances montrées à ce joueur : la photo des sorties et sa luck. Les chances affichées repartent
-- avec l'ouverture : si l'un des deux a bougé, on ne tire pas (sinon des chances x2 à l'écran, et un tirage sans luck)
function E.jetonCotes(joueur, d)
	return E.epoque .. "|" .. E.luckDe(joueur, d)
end
-- (2026-12-23) d.luck + la luck du VIP de la saison (vip = heure de fin). Jamais écrite dans d.luck : elle finit avec le VIP
function E.luckComplete(joueur, d)
	local L = type(d.luck) == "table" and d.luck or {}
	return { perm = L.perm, temp = L.temp, fin = L.fin, vip = E.finVIP(joueur) }
end
-- ce que voit le client (attribut Lobby) : { m, perm, temp, fin, bloque }
function E.luckPubliee(joueur, d)
	local L = type(d.luck) == "table" and d.luck or {}
	local temp, fin = tonumber(L.temp), tonumber(L.fin)
	local enCours = temp ~= nil and fin ~= nil and fin > os.time()
	local vip = E.finVIP(joueur)
	local aUne = tonumber(L.perm) ~= nil or enCours or vip ~= nil
	return {
		m = E.luckDe(joueur, d), perm = tonumber(L.perm), vip = vip,
		temp = enCours and temp or nil, fin = enCours and fin or nil,
		-- pays restreint (PolicyService a répondu) : sa luck ne s'applique pas (chances de base affichées et tirées)
		bloque = (aUne and E.restreint[joueur] == true and E.politiqueVue[joueur] == true) or nil,
	}
end
local function prevenirLuck(joueur, d, raison)
	local L = E.luckPubliee(joueur, d)
	evt(joueur, { t = "luck", raison = raison, m = L.m, perm = L.perm, temp = L.temp, fin = L.fin })
end
-- ACHAT d'un produit « luck » (produit.mult + produit.duree, ou produit.perm) : ajoute ou prolonge, remplit les lignes
-- de l'écran d'achat ({ t = "luck", m, duree, fin } ou { t = "luck", m, perm = true } ; + pièces si une part est rendue)
function E.ajouterLuck(joueur, d, produit, lignes)
	E.nettoyerLuck(d)
	local L = d.luck
	local mult = math.clamp(tonumber(produit.mult) or 1, 1, C.LUCK.MAX)
	local valeur = (tonumber(produit.robux) or 0) * C.ECO.PIECES_PAR_ROBUX
	if produit.perm then
		if (tonumber(L.perm) or 1) >= mult then
			-- déjà une permanente au moins aussi forte (ne devrait pas arriver : le produit est caché) : rendue en pièces
			E.donner(joueur, d, { t = "pieces", n = valeur }, lignes)
		else
			L.perm = mult
			table.insert(lignes, { t = "luck", m = mult, perm = true })
		end
	else
		local maintenant = os.time()
		local duree = math.max(0, math.floor(tonumber(produit.duree) or 0))
		local enCours = L.temp ~= nil -- (nettoyée juste au-dessus : si elle est là, elle court encore)
		local fin = (enCours and L.fin or maintenant) + duree
		-- au plus 30 jours de temps restant (C.LUCK.DUREE_MAX) : ce qui dépasse est rendu en pièces au prorata
		local trop = math.clamp((fin - maintenant) - C.LUCK.DUREE_MAX, 0, duree)
		fin -= trop
		-- deux multiplicateurs différents (pas aujourd'hui : tous les temporaires sont x2) : le plus fort, sur tout le temps
		L.temp = enCours and math.max(L.temp, mult) or mult
		L.fin = fin
		if duree - trop > 0 then table.insert(lignes, { t = "luck", m = L.temp, duree = duree - trop, fin = fin }) end
		if trop > 0 and duree > 0 then
			E.donner(joueur, d, { t = "pieces", n = math.floor(valeur * trop / duree) }, lignes)
		end
	end
	task.defer(prevenirLuck, joueur, d, "achat")
end
-- (admin, tests) donne une luck : duree en secondes = temporaire qui REMPLACE la temporaire en cours (commence
-- maintenant) ; duree = "perm" = permanente (remplace). Textes en français (panneau admin).
function E.donnerLuck(joueur, d, mult, duree)
	if not d then return false, "Données du joueur absentes" end
	mult = tonumber(mult)
	if not mult or mult <= 1 then return false, "La luck doit être plus grande que 1" end
	mult = math.min(mult, C.LUCK.MAX)
	E.nettoyerLuck(d)
	local texte
	if duree == "perm" then
		d.luck.perm = mult
		texte = "luck x" .. mult .. " permanente donnée"
	else
		duree = math.floor(tonumber(duree) or 0)
		if duree <= 0 then return false, "La durée doit être plus grande que 0" end
		duree = math.min(duree, C.LUCK.DUREE_MAX)
		d.luck.temp, d.luck.fin = mult, os.time() + duree
		texte = "luck x" .. mult .. " donnée pour " .. C.formaterDuree(duree)
	end
	ctx.publier(joueur)
	ctx.sauvegarderAsync(joueur)
	prevenirLuck(joueur, d, "admin")
	return true, texte
end
-- (admin, tests) retire la luck : quoi = nil (tout), "perm" ou "temp"
function E.retirerLuck(joueur, d, quoi)
	if not d then return false, "Données du joueur absentes" end
	E.nettoyerLuck(d)
	local L = d.luck
	local avait = (quoi ~= "temp" and L.perm ~= nil) or (quoi ~= "perm" and L.temp ~= nil)
	if not avait then return false, "Aucune luck à retirer" end
	if quoi ~= "temp" then L.perm = nil end
	if quoi ~= "perm" then L.temp, L.fin = nil, nil end
	ctx.publier(joueur)
	ctx.sauvegarderAsync(joueur)
	prevenirLuck(joueur, d, "admin")
	return true, "luck retirée"
end

---------------------------------------------------------------------------
-- (2026-12-23, demande du user ; avant : un game pass, à vie et purement visuel) VIP DE LA SAISON : d.vipSaisons["n"] = true
-- pour chaque saison achetée ; actif seulement tant que CETTE saison est en cours (C.saisonActuelle, dates dans
-- ReplicatedStorage.Saison). Il donne : attribut joueur « VIP » (lu par TOUS les clients : titre au lobby, tag du chat), luck
-- x2 (E.luckComplete), pièces x2 et XP x2 en match. Rien qui aide en combat. À la fin : le badge « VIP SEASON n » (plus bas).
---------------------------------------------------------------------------
function E.estVIP(joueur)
	if E.vipTest[joueur] ~= nil then return E.vipTest[joueur] == true end
	local d = donnees(joueur)
	local s = d and type(d.vipSaisons) == "table" and C.saisonActuelle() or nil
	return s ~= nil and d.vipSaisons[tostring(s.n)] == true
end
-- heure unix de fin de son VIP ; nil s'il n'est pas VIP
local finVipTest = setmetatable({}, { __mode = "k" })
function E.finVIP(joueur)
	if not E.estVIP(joueur) then return nil end
	local s = C.saisonActuelle()
	return s and s.fin or finVipTest[joueur] -- (VIP de test hors saison)
end
function E.majVIP(joueur)
	if not joueur or not joueur.Parent then return end
	local d = donnees(joueur)
	joueur:SetAttribute("VIP", E.estVIP(joueur))
	joueur:SetAttribute("BadgeSaison", d and tonumber(d.badge) or nil) -- le badge qu'il montre au lobby (nil = aucun)
	-- (2026-12-23) les titres qu'il a retirés (C.titresMontres : au-dessus de la tête, chat)
	local off = {}
	for _, id in ipairs(C.TITRES) do
		if d and type(d.titresOff) == "table" and d.titresOff[id] == true then table.insert(off, id) end
	end
	joueur:SetAttribute("TitresCaches", #off > 0 and table.concat(off, ",") or nil)
	E.publier(joueur)
end
-- (admin, tests) true = VIP forcé, false = non-VIP forcé, nil = le vrai VIP de la saison (jamais touché). Texte en français.
function E.basculerVIPTest(joueur, oui)
	if oui ~= nil and type(oui) ~= "boolean" then return false, "?" end
	E.vipTest[joueur] = oui
	finVipTest[joueur] = os.time() + 60 * 86400
	E.majVIP(joueur)
	if oui == nil then return true, "VIP : retour au vrai VIP" end
	return true, oui and "VIP de test activé" or "VIP de test coupé"
end
-- donne le VIP d'une saison (achat, ancien game pass) ; false s'il l'a déjà. Saison déjà finie (reçu arrivé trop tard) :
-- il aura son badge, comme les autres.
function E.donnerVIP(joueur, d, n)
	local cle = tostring(n)
	if d.vipSaisons[cle] == true then return false end
	d.vipSaisons[cle] = true
	E.majBadges(joueur, d)
	E.majVIP(joueur)
	return true
end
---------------------------------------------------------------------------
-- (2026-12-23) BADGES « VIP SEASON n » : donnés à la fin de la saison à tous ceux qui l'ont eue (à leur prochaine visite s'ils
-- n'étaient pas là), gardés à vie, ni vendus ni échangés. d.badgeNeuf = le nouveau, que le lobby fête une fois (A.BadgeVu).
---------------------------------------------------------------------------
function E.majBadges(joueur, d)
	local nouveau = false
	for _, s in ipairs(C.saisonsFinies()) do
		local cle = tostring(s.n)
		if d.vipSaisons[cle] == true and d.badges[cle] ~= true then
			d.badges[cle] = true
			d.badgeNeuf = s.n
			nouveau = true
		end
	end
	return nouveau
end
-- à l'arrivée : badges des saisons finies, puis l'ancien game pass VIP (plus en vente) = le VIP de la saison 1. Le créateur
-- du jeu possède d'office tous ses game pass. Studio : attribut ServerStorage « TestVIP » = true (tout le monde VIP), false
-- (personne), ou un UserId (lui seul, ex. -1 = Player1 dans un test à 2 joueurs) ; absent = les vraies règles.
local function verifierVIP(joueur)
	local d = donnees(joueur)
	if not d then return end
	if E.majBadges(joueur, d) then ctx.sauvegarderAsync(joueur) end
	local test = STUDIO and game:GetService("ServerStorage"):GetAttribute("TestVIP")
	if STUDIO and test ~= nil then
		E.basculerVIPTest(joueur, test == true or (tonumber(test) ~= nil and tonumber(test) == joueur.UserId))
		return
	end
	-- (2026-12-23) le OWNER qui s'est donné le VIP depuis son panneau le retrouve à chaque visite (rôle revérifié ici)
	if d.vipOwner ~= nil and ctx.CONFIG.ADMIN.role(joueur) == "OWNER" then E.basculerVIPTest(joueur, d.vipOwner) end
	E.majVIP(joueur)
	if d.vipSaisons["1"] == true or not C.VIP_ANCIEN or not ctx.chargeOk[joueur] then return end
	for essai = 1, 3 do
		local ok, a = pcall(function() return MarketplaceService:UserOwnsGamePassAsync(joueur.UserId, C.VIP_ANCIEN) end)
		if ok then
			if a == true and joueur.Parent and E.donnerVIP(joueur, d, 1) then ctx.sauvegarderAsync(joueur) end
			return
		end
		task.wait(2 * essai)
	end
end
-- fin (ou début) d'une saison pendant que des joueurs sont là : tout change pour eux dans la seconde
function E.surveillerSaison()
	local s = C.saisonActuelle()
	local n = s and s.n or 0
	if E.saisonVue == nil then E.saisonVue = n end
	if E.saisonVue == n then return end
	E.saisonVue = n
	for _, j in ipairs(Players:GetPlayers()) do
		local d = donnees(j)
		if d then
			if E.majBadges(j, d) then ctx.sauvegarderAsync(j) end
			E.majVIP(j)
		end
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

-- (2026-12-23) minuit (UTC) passe pendant qu'il joue : son cadeau du nouveau jour arrive tout seul, plus besoin de relancer le jeu
function E.surveillerJour()
	local jour = aujourdhui()
	if E.jourVu == nil then E.jourVu = jour end
	if E.jourVu == jour then return end
	E.jourVu = jour
	for _, j in ipairs(Players:GetPlayers()) do
		local d = donnees(j)
		if d and type(d.connexion) == "table" then E.connexion(j, d) end
	end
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
		if produit.type == "premiumPlus" and E.restreint[joueur] then
			-- (pays sans objets aléatoires payants : des paliers donnent des caisses ; le bouton est caché, le supplément est rendu en pièces)
			E.donner(joueur, d, { t = "pieces", n = math.max(produit.robux - C.PRODUIT.PASS_PREMIUM.robux, 0) * C.ECO.PIECES_PAR_ROBUX }, lignes)
		elseif produit.type == "premiumPlus" then
			E.donnerPaliers(joueur, d, produit.n, lignes)
		end
	elseif produit.type == "paliers" and E.restreint[joueur] then
		-- (2026-12-23) des paliers donnent des caisses : cachés dans ces pays (ne devrait pas arriver) -> le prix rendu en pièces
		E.donner(joueur, d, { t = "pieces", n = produit.robux * C.ECO.PIECES_PAR_ROBUX }, lignes)
	elseif produit.type == "paliers" then
		E.donnerPaliers(joueur, d, produit.n, lignes)
	elseif produit.type == "caisse" then
		if E.restreint[joueur] or not E.caisseDisponible(produit.id) then
			-- pays où c'est interdit, ou caisse d'un événement fini (ne devrait pas arriver : le bouton est caché) : le prix en pièces
			-- (LOBBY v4) caisse plus vendue en pièces (STARTER) : ~15 pièces par Robux
			E.donner(joueur, d, { t = "pieces", n = C.CAISSE[produit.id].prix or produit.robux * 15 }, lignes)
		else
			d.caisses[produit.id] = (d.caisses[produit.id] or 0) + 1
			d.caissesPay[produit.id] = entier(d.caissesPay[produit.id]) + 1
			ouverture = produit.id
		end
	elseif produit.type == "pack" then
		-- (2026-12-23) UNE fois par joueur, vérifié ici aussi (le menu seul ne suffit pas) ; déjà eu : le prix rendu en pièces
		if d.offres[produit.cle] then
			E.donner(joueur, d, { t = "pieces", n = produit.robux * C.ECO.PIECES_PAR_ROBUX }, lignes)
		else
			d.offres[produit.cle] = true
			for _, r in ipairs(produit.liste) do
				-- (2026-12-23) pays sans caisses (le pack y est caché, ne devrait pas arriver) : le prix de sa caisse en pièces
				if r.t == "caisse" and E.restreint[joueur] then r = { t = "pieces", n = C.CAISSE[r.id].prix * (r.n or 1) } end
				E.donner(joueur, d, r, lignes, true)
			end
		end
	elseif produit.type == "luck" then
		-- (2026-12-13, LOBBY v5) une luck achetée est un objet aléatoire payant (elle modifie une probabilité) : refusée
		-- dans les pays où c'est interdit (ne devrait pas arriver : le produit y est caché) -> rendue en pièces. (La réponse
		-- de PolicyService est attendue avant, dans traiterRecu, pour tous les produits.)
		if E.restreint[joueur] then
			E.donner(joueur, d, { t = "pieces", n = produit.robux * C.ECO.PIECES_PAR_ROBUX }, lignes)
		else
			E.ajouterLuck(joueur, d, produit, lignes)
		end
	elseif produit.type == "couleur" then
		-- (2026-12-13, LOBBY v5) couleur de skin (10 R$, achat direct, tous pays) : livrée même sans la base (on ne vole
		-- jamais un achat ; le menu et le serveur ne lancent l'achat qu'avec la base) ; déjà à lui -> rendue en pièces
		local id = produit.objet
		if C.OBJET[id] and not E.possede(d, id) then
			d.skins[id] = true
			-- (2026-12-31) pas encore sorti (aucun menu ne le propose : fenêtre ouverte par un tricheur) : gardé, caché jusqu'à la date
			if E.visible(joueur, id) then
				table.insert(lignes, { t = "objet", id = id })
			else
				warn("[LOBBY] " .. joueur.Name .. " a acheté " .. id .. " avant sa sortie : gardé, caché jusqu'à la date")
			end
		else
			E.donner(joueur, d, { t = "pieces", n = produit.robux * C.ECO.PIECES_PAR_ROBUX }, lignes)
		end
	elseif produit.type == "bundle" then
		-- (2027-01-02, demande du user) BUNDLE : le Sheriff ET son couteau, toujours livrés tous les deux ; une moitié déjà à lui arrive
		-- en double, à échanger ou à vendre (l'écran le dit avant l'achat)
		local b = C.BUNDLE[produit.bundle]
		for _, id in ipairs({ b.sheriff, b.couteau }) do
			local ligne = donnerObjet(joueur, d, id)
			if E.visible(joueur, id) then table.insert(lignes, ligne) end -- (pas encore sorti : fenêtre ouverte par un tricheur, gardé et caché)
		end
	elseif produit.type == "vip" then
		-- (2026-12-23) VIP de la saison en cours. Reçu arrivé après la fin (achat de la dernière minute, serveur tombé) : il a
		-- quand même son badge, et le prix rendu en pièces ; déjà VIP cette saison : le prix rendu en pièces.
		local finies = C.saisonsFinies()
		local s = C.saisonActuelle()
		local cible = s or finies[#finies] or C.saisonProchaine()
		-- plus de 3 jours après la fin, ce n'est plus un reçu en retard : le badge ne s'achète plus, tout est rendu en pièces
		if not s and #finies > 0 and os.time() - finies[#finies].fin > 3 * 86400 then cible = nil end
		local donne = cible ~= nil and E.donnerVIP(joueur, d, cible.n)
		if donne then table.insert(lignes, { t = "vip", n = cible.n, fin = cible.fin }) end
		if not donne or (not s and #finies > 0) then
			E.donner(joueur, d, { t = "pieces", n = produit.robux * C.ECO.PIECES_PAR_ROBUX }, lignes)
		end
	elseif produit.type == "streak" then
		-- (2026-12-22) la série de kills perdue revient (+ les kills faits depuis) ; rien à remettre -> rendu en pièces
		local n = ctx.serie and ctx.serie.restaurer(joueur, d) or nil
		if n then
			table.insert(lignes, { t = "streak", n = n })
		else
			E.donner(joueur, d, { t = "pieces", n = produit.robux * C.ECO.PIECES_PAR_ROBUX }, lignes)
		end
	end
	-- (LOBBY v5) une couleur n'est pas notée dans d.offres : c'est la possession (d.skins) qui fait foi
	if produit.unique and produit.type ~= "couleur" then d.offres[produit.cle] = true end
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
		annoncerNiveau(joueur, d.niveau) -- (v2 : retenu pendant une ouverture)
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
	-- (2026-12-23) son pays d'abord : un reçu en attente arrive dès la connexion, quand la réponse n'est pas encore là, et une
	-- caisse payée devenait des pièces. Attendu AVANT le test « déjà donné » : plus rien n'attend entre ce test et le don.
	for _ = 1, 40 do
		if E.politiqueVue[joueur] or not joueur.Parent then break end
		task.wait(0.5)
	end
	if not joueur.Parent or donnees(joueur) ~= d then return Enum.ProductPurchaseDecision.NotProcessedYet end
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
	if ctx.stats then ctx.stats.achat(joueur, produit.cle) end -- (2026-12-24) statistiques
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
	-- (2026-12-31) les chances ont changé entre l'écran d'achat et le reçu (sortie d'un couteau, fin de sa luck) : la caisse reste dans son stock, il
	-- l'ouvrira en voyant les nouvelles. Pareil s'il ne les a pas vues sur ce serveur (reçu rejoué après une reconnexion) ou si elles
	-- ont changé il y a moins de 2 minutes (rechargées derrière la fenêtre d'achat)
	local vues = ouverture and E.cotesVues[joueur] and E.cotesVues[joueur][ouverture]
	local baisse = E.luckVue[joueur] and E.luckVue[joueur].baisse
	local recent = (E.changeA ~= nil and os.clock() - E.changeA < 120) or (baisse ~= nil and os.clock() - baisse < 120)
	if ouverture and (vues ~= E.jetonCotes(joueur, d) or recent) then
		table.insert(lignes, { t = "caisse", id = ouverture, n = 1 })
	elseif ouverture then
		res = E.ouvrir(joueur, d, ouverture)
	end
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
			E.echangePermis[joueur] = info.IsPaidItemTradingAllowed == true -- (2026-12-19) échanges entre joueurs
			E.politiqueVue[joueur] = true -- (2026-12-13, LOBBY v5)
			E.politiqueSure[joueur] = true
			E.publier(joueur)
			return
		end
		task.wait(2 * essai)
	end
	-- politique inconnue : on reste prudent (objets aléatoires payants cachés)
	E.restreint[joueur] = true
	E.politiqueVue[joueur] = true -- (2026-12-13, LOBBY v5)
	E.publier(joueur)
	-- (2026-12-23) on redemande toutes les 30 s : les caisses du passe premium attendent cette réponse
	while joueur.Parent do
		task.wait(30)
		local ok, info = pcall(function() return PolicyService:GetPolicyInfoForPlayerAsync(joueur) end)
		if ok and type(info) == "table" and joueur.Parent then
			E.restreint[joueur] = info.ArePaidRandomItemsRestricted == true
			E.echangePermis[joueur] = info.IsPaidItemTradingAllowed == true
			E.politiqueSure[joueur] = true
			E.publier(joueur)
			return
		end
	end
end

---------------------------------------------------------------------------
-- ACTIONS DES MENUS (RemoteFunction « Lobby »)
---------------------------------------------------------------------------
local A = {}
A.Equiper = function(joueur, d, genre, id)
	if genre == "sheriff" then
		local ok, pourquoi = peutEquiperSheriff(joueur, d, id)
		if not ok then
			-- (2026-12-13, LOBBY v5) une couleur sans son skin de base : on dit lequel il faut
			if pourquoi == "base" then
				local b = C.OBJET[C.baseDe(id) or ""]
				return false, "Get " .. (b and C.nomPrecis(b.id) or "the base skin") .. " first"
			end
			return false, "Not owned"
		end
		d.skin = id
	elseif genre == "couteau" then
		local ok, pourquoi = peutEquiperCouteau(joueur, d, id)
		if not ok then
			local b = pourquoi == "base" and C.OBJET[C.baseDe(id) or ""]
			return false, b and ("Get " .. C.nomPrecis(b.id) .. " first") or "Not owned"
		end
		d.couteau = id
	else
		return false, "?"
	end
	ctx.publier(joueur)
	ctx.sauvegarderAsync(joueur)
	return true, "Equipped"
end
-- (2026-12-16) choix du Sheriff de départ parmi les 5 basiques (offert + équipé immédiatement, une seule fois)
A.ChoisirStarter = function(joueur, d, id)
	if type(id) ~= "string" or not C.estStarter(id) then return false, "?" end
	if not E.installe(id) then return false, "Not available" end
	if type(d.starter) == "string" and C.estStarter(d.starter) then
		return false, "Already chosen"
	end
	if id ~= ctx.CONFIG.SKIN_DEPART and (tonumber(d.kills) or 0) == 0 and (tonumber(d.niveau) or 1) <= 1 then
		d.skins[ctx.CONFIG.SKIN_DEPART] = nil
	end
	d.starter = id
	d.skins[id] = true
	d.skin = id
	if ctx.stats then ctx.stats.starter(joueur) end -- (2026-12-24) statistiques
	ctx.publier(joueur)
	ctx.sauvegarderAsync(joueur)
	return true, id
end
-- (2026-12-18, OUVERTURE v2) l'écran d'ouverture est fermé : le LEVEL UP retenu peut partir
A.FinOuverture = function(joueur, d)
	E.libererNiveau(joueur)
	return true
end
A.Cotes = function(joueur, d, caisseId)
	if not C.CAISSE[caisseId] then return false, "?" end
	E.cotesVues[joueur] = E.cotesVues[joueur] or {}
	E.cotesVues[joueur][caisseId] = E.jetonCotes(joueur, d)
	local vue, m = E.luckVue[joueur], E.luckDe(joueur, d)
	E.luckVue[joueur] = { m = m, baisse = vue and (m < vue.m and os.clock() or vue.baisse) or nil }
	return true, E.cotes(joueur, caisseId)
end
-- (2026-12-31, mission COUTEAUX) ep = le jeton des chances que son écran montre. Elles viennent de changer (un couteau sort, sa luck
-- finit) : on refuse AVANT de prendre quoi que ce soit, son écran les recharge.
local function cotesPerimees(joueur, d, ep)
	return ep ~= nil and ep ~= E.jetonCotes(joueur, d)
end
A.Ouvrir = function(joueur, d, caisseId, mode, ep)
	local c = C.CAISSE[caisseId]
	if not c then return false, "?" end
	if cotesPerimees(joueur, d, ep) then return false, C.COTES_CHANGEES end
	if joueur:GetAttribute("EnArene") then return false, "Finish your match first" end
	if mode == "pieces" then
		if c.gagnable or not c.prix then return false, "This crate can only be won" end
		if E.restreint[joueur] then return false, "Crates can't be bought in your country" end
		if not E.caisseDisponible(caisseId) then return false, "This crate is no longer available" end
		if d.pieces < c.prix then return false, "Not enough coins" end
		d.pieces -= c.prix
		d.caisses[caisseId] = (d.caisses[caisseId] or 0) + 1
		d.caissesPay[caisseId] = entier(d.caissesPay[caisseId]) + 1
	elseif (d.caisses[caisseId] or 0) <= 0 then
		return false, "You don't have this crate"
	end
	local res, msg = E.ouvrir(joueur, d, caisseId)
	if not res then return false, msg end
	return true, res
end
-- (2026-12-12, LOBBY v3) ouvre n caisses d'un coup. Sans mode : des caisses DÉJÀ POSSÉDÉES (les 5 CHRISTMAS CRATE X2 du
-- 10e jour). (2026-12-30, demande du user) mode "pieces" : n caisses payées en pièces d'un coup (OPEN 5), mêmes contrôles
-- que A.Ouvrir ; tout est payé d'avance, une caisse qui n'a pas pu s'ouvrir reste dans son stock (jamais perdue).
-- Renvoie la liste des résultats (même format que Ouvrir), dans l'ordre des tirages.
A.OuvrirLot = function(joueur, d, caisseId, n, mode, ep)
	local c = C.CAISSE[caisseId]
	if not c then return false, "?" end
	if cotesPerimees(joueur, d, ep) then return false, C.COTES_CHANGEES end
	if joueur:GetAttribute("EnArene") then return false, "Finish your match first" end
	n = math.floor(tonumber(n) or 0)
	if not (n >= 1 and n <= 5) then return false, "?" end -- (écrit ainsi, un « NaN » envoyé par un tricheur est refusé aussi)
	if mode == "pieces" then
		if c.gagnable or not c.prix then return false, "This crate can only be won" end
		if E.restreint[joueur] then return false, "Crates can't be bought in your country" end
		if not E.caisseDisponible(caisseId) then return false, "This crate is no longer available" end
		local total = c.prix * n
		if d.pieces < total then return false, "Not enough coins" end
		d.pieces -= total
		d.caisses[caisseId] = (d.caisses[caisseId] or 0) + n
		d.caissesPay[caisseId] = entier(d.caissesPay[caisseId]) + n
	elseif (d.caisses[caisseId] or 0) < n then
		return false, "You don't have this crate"
	end
	local liste = {}
	local photo = E.sortis -- les mêmes chances pour toutes, même si un couteau sort pendant l'ouverture
	for _ = 1, n do
		local res, msg = E.ouvrir(joueur, d, caisseId, nil, photo)
		if not res then
			if #liste == 0 then return false, msg end
			break
		end
		table.insert(liste, res)
	end
	return true, liste
end
-- (2026-12-23) récompense premium du palier n pour CE joueur : dans un pays sans objets aléatoires payants, une caisse devient son
-- prix en pièces. nil = son pays n'est pas encore connu : on ne donne rien et on ne coche rien.
local function recompensePremium(joueur, d, n)
	local r = C.recompensePasse("P", n, d.starter)
	if type(r) == "table" and r.t == "caisse" then
		if not E.politiqueSure[joueur] then return nil end
		return C.recompensePasse("P", n, d.starter, E.restreint[joueur] == true)
	end
	return r
end
A.Reclamer = function(joueur, d, piste, n)
	n = math.floor(tonumber(n) or 0)
	local fait = (piste == "P") and d.passe.rp or d.passe.rf
	local r = C.recompensePasse(piste, n, d.starter)
	if not r then return false, "?" end
	if n > d.niveau then return false, "Reach tier " .. n .. " first" end
	if piste == "P" and not d.passe.premium and n ~= 1 then return false, "Premium Pass needed" end
	if fait[tostring(n)] then return false, "Already claimed" end
	if piste == "P" then
		r = recompensePremium(joueur, d, n)
		if not r then return false, "Try again in a moment" end
	end
	fait[tostring(n)] = true
	local lignes = E.donner(joueur, d, r, nil, piste == "P")
	ctx.publier(joueur)
	ctx.sauvegarderAsync(joueur)
	return true, lignes
end
A.ReclamerTout = function(joueur, d)
	local lignes = {}
	for n = 1, d.niveau do
		if not d.passe.rf[tostring(n)] then
			d.passe.rf[tostring(n)] = true
			E.donner(joueur, d, C.recompensePasse("F", n, d.starter), lignes)
		end
		if (d.passe.premium or n == 1) and not d.passe.rp[tostring(n)] then
			local r = recompensePremium(joueur, d, n)
			if r then
				d.passe.rp[tostring(n)] = true
				E.donner(joueur, d, r, lignes, true)
			end
		end
	end
	ctx.publier(joueur)
	ctx.sauvegarderAsync(joueur)
	return true, lignes
end
-- (2026-12-23) STAND « FREE CRATE » : une étape est faite. like et favori : dits par le joueur (son client connaît la réponse de la
-- fenêtre de Roblox, le serveur ne peut rien vérifier). match (2027-01-02) : compté ici, jamais dit par le joueur.
-- Toutes faites (C.etapesSoutien) : UNE caisse par compte.
function E.etapeSoutien(joueur, d, quoi)
	local s = d.soutien
	if quoi then s[quoi] = true end
	s.match = entier(d.parties) >= C.SOUTIEN.PARTIES_MIN or nil
	local toutes = true
	for _, x in ipairs(C.etapesSoutien()) do toutes = toutes and s[x] == true end
	if toutes and not s.recu then
		s.recu = true
		E.donner(joueur, d, { t = "caisse", id = C.SOUTIEN.CAISSE, n = 1 })
		evt(joueur, { t = "soutien" })
	end
	ctx.publier(joueur)
	ctx.sauvegarderAsync(joueur)
end
A.Soutien = function(joueur, d, quoi)
	if quoi ~= "like" and quoi ~= "favori" then return false, "?" end
	if d.soutien[quoi] ~= true then E.etapeSoutien(joueur, d, quoi) end
	return true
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
	-- (2026-12-23) politiqueSure : « restreint » est vrai pour TOUT LE MONDE tant que Roblox n'a pas donné le pays
	if not E.restreint[joueur] or not E.politiqueSure[joueur] then return false, "Open crates to get skins" end
	local o = C.OBJET[id]
	if not o or not E.installe(id) then return false, "?" end
	if not E.sorti(id) then return false, "Not for sale" end -- (2026-12-31) avant sa date
	if o.source ~= "caisse" and not (o.source == "noel" and not o.limite and C.noelActif()) then return false, "Not for sale" end
	if E.possede(d, id) then return false, "Already owned" end
	local prix = C.RARETE[o.rarete].direct
	if not prix or d.pieces < prix then return false, "Not enough coins" end
	d.pieces -= prix
	E.ajouterUn(d, C.partiePrincipale(id), id) -- (2026-12-19) un bundle : son Sheriff et son couteau
	-- (2026-12-23) lié à ce compte : sinon un joueur d'un autre pays prendrait un VPN, choisirait ses MYTHIC ici et les échangerait
	d.lies[id] = entier(d.lies[id]) + 1
	if C.partiePrincipale(id) == "S" and C.partieExiste("K", id) then E.ajouterUn(d, "K", id) end
	ctx.publier(joueur)
	ctx.sauvegarderAsync(joueur)
	return true, { t = "objet", id = id }
end
-- (2026-12-13, LOBBY v5) COULEUR DE SKIN (10 Robux) : le serveur vérifie qu'il a le skin de BASE et pas déjà la couleur,
-- puis ouvre lui-même la fenêtre d'achat Roblox (le reçu passe ensuite par ProcessReceipt comme tous les achats).
-- Achat direct, rien d'aléatoire : permis dans tous les pays.
A.AcheterCouleur = function(joueur, d, id)
	local o = type(id) == "string" and C.OBJET[id] or nil
	if not o or not C.estCouleur(id) or not o.produit then return false, "?" end
	if not E.installe(id) or not E.visible(joueur, id) then return false, "Not available" end
	local ok, pourquoi = C.peutAcheterCouleur(function(x) return E.possede(d, x) end, id)
	if not ok then
		if pourquoi == "possede" then return false, "Already owned" end
		if pourquoi == "base" then
			local b = C.OBJET[o.base]
			return false, "Get " .. (b and C.nomPrecis(b.id) or "the base skin") .. " first"
		end
		return false, "?"
	end
	local pid = C.ID_PRODUITS[o.produit]
	if not pid or pid == 0 then return false, "Coming soon" end
	local okP = pcall(function() MarketplaceService:PromptProductPurchase(joueur, pid) end)
	if not okP then return false, "Connection problem" end
	return true, "Prompt"
end
-- (2027-01-02, demande du user) BUNDLE EN ROBUX (stand du lobby et boutique) : le serveur vérifie qu'il est sorti, installé, et qu'il
-- manque au moins une moitié, puis ouvre la fenêtre d'achat Roblox. Rien d'aléatoire : permis dans tous les pays.
A.AcheterBundle = function(joueur, d, id)
	local b = type(id) == "string" and C.BUNDLE[id] or nil
	if not b then return false, "?" end
	for _, x in ipairs({ b.sheriff, b.couteau }) do
		if not E.installe(x) or not E.visible(joueur, x) then return false, "Not available" end
	end
	if E.possede(d, b.sheriff) and E.possede(d, b.couteau) then return false, "Already owned" end
	local pid = C.ID_PRODUITS[b.cle]
	if not pid or pid == 0 then return false, "Coming soon" end
	local okP = pcall(function() MarketplaceService:PromptProductPurchase(joueur, pid) end)
	if not okP then return false, "Connection problem" end
	return true, "Prompt"
end
-- (2026-12-22) remettre sa série de kills perdue : la fenêtre d'achat ne s'ouvre que s'il y a une série à remettre
A.RestaurerSerie = function(joueur, d)
	local n = ctx.serie and ctx.serie.offre(d) -- (2026-12-23) une minute après la mort, pas plus
	if not n then return false, "No streak to restore" end
	local pid = C.ID_PRODUITS.RESTORE_STREAK
	if not pid or pid == 0 then return false, "Coming soon" end
	d.serieAchat, d.serieAchatA = n, os.time() -- ce qu'il paie : rendu même si Roblox confirme après la minute (ArenaServer, LOBBY.SK)
	local okP = pcall(function() MarketplaceService:PromptProductPurchase(joueur, pid) end)
	if not okP then return false, "Connection problem" end
	return true, "Prompt"
end
-- (2026-12-19, DOUBLONS ET ÉCHANGES) VENDRE UN DOUBLON : un exemplaire EN PLUS d'une partie qui se vend (LobbyCommun
-- C.prixVente) ; on en garde toujours au moins un ; jamais un exemplaire numéroté ; pas pendant un échange ouvert.
A.VendreDoublon = function(joueur, d, g, id)
	if type(g) ~= "string" or type(id) ~= "string" then return false, "?" end
	local prix = C.prixVente(g, id)
	if not prix or not E.sorti(id) then return false, "This skin can't be sold" end
	if E.echanges and E.echanges.enCours(joueur) then return false, "Finish your trade first" end
	local n = E.nombre(d, g, id)
	if n < 2 then return false, "You need a duplicate to sell" end
	if n - E.nombreLies(d, g, id) < 1 then return false, "This skin can't be sold" end -- (2026-12-23) exemplaire lié
	-- (retirerUn refuse s'il ne reste que des exemplaires numérotés : ceux-là ne se vendent pas)
	if not E.retirerUn(d, g, id, nil) then return false, "This skin can't be sold" end
	d.pieces += prix
	E.verifierEquipement(joueur, d)
	ctx.publier(joueur)
	ctx.sauvegarderAsync(joueur)
	return true, { pieces = prix, n = E.nombre(d, g, id) }
end
-- (2026-12-31, mission COUTEAUX) il a regardé un endroit marqué NEW : l'étiquette part, et ne revient qu'à la sortie suivante
A.VuNouveau = function(joueur, d, lieu)
	if type(lieu) ~= "string" or (lieu ~= "COUTEAUX" and not C.CAISSE[lieu]) then return false, "?" end
	local q = C.sortieRecente(lieu, E.sorti, os.time() + E.decalageSorties())
	if q and (tonumber(d.nouveauxVus[lieu]) or 0) < q then
		d.nouveauxVus[lieu] = q
		ctx.publier(joueur)
	end
	return true
end
A.Classe = function(joueur, d, quoi)
	if not ctx.classe then return false, "Ranked unavailable" end
	if quoi == "rejoindre" then return ctx.classe.rejoindre(joueur) end
	if quoi == "quitter" then return ctx.classe.quitter(joueur) end
	return false, "?"
end
-- (2026-12-23) BADGE DE SAISON montré au lobby : n = numéro d'un badge à lui, false = aucun. Son choix est retenu.
A.Badge = function(joueur, d, n)
	if n ~= false then
		if type(n) ~= "number" or d.badges[tostring(n)] ~= true then return false, "Not owned" end
	end
	d.badge = n
	d.badgeNeuf = nil
	E.majVIP(joueur)
	ctx.sauvegarderAsync(joueur)
	return true
end
-- (2026-12-23, demande du user) TITRES : montrer (true) ou retirer (false) un de ses titres. Rien n'est donné ici : un titre qu'il
-- n'a pas ne s'affiche jamais (C.titresPossedes lit son rôle et son VIP, posés par le serveur).
A.Titre = function(joueur, d, id, montrer)
	if not table.find(C.TITRES, id) or type(montrer) ~= "boolean" then return false, "?" end
	d.titresOff[id] = not montrer or nil
	E.majVIP(joueur)
	ctx.sauvegarderAsync(joueur)
	return true
end
-- (2026-12-23) TABLEAU DES JOUEURS du lobby : sur quoi il joue (icône à côté de son pseudo ; affichage seulement, rien n'en dépend)
A.Appareil = function(joueur, _, genre)
	if genre ~= "pc" and genre ~= "tel" and genre ~= "manette" then return false, "?" end
	joueur:SetAttribute("Appareil", genre)
	return true
end
-- la fête du nouveau badge a été vue : elle ne revient plus
A.BadgeVu = function(joueur, d)
	if d.badgeNeuf == nil then return true end
	d.badgeNeuf = nil
	ctx.publier(joueur)
	ctx.sauvegarderAsync(joueur)
	return true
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
	elseif quoi == "premiere" then
		-- (2026-12-23) comme un compte neuf : aucune partie finie, première caisse pas encore donnée, pas d'invitation
		d.parties, d.premiereCaisse, d.caisses.Premiere = 0, false, nil
		d.parrain, d.parrainFait = nil, nil
	elseif quoi == "parties" then
		d.parties = math.max(0, math.floor(tonumber(valeur) or 0))
		d.premiereCaisse = d.premiereCaisse or d.parties > 0 -- (donnée à la fin de la 1re partie)
	elseif quoi == "soutien" then
		d.soutien = {} -- (2027-01-02) la caisse gratuite (stand FREE CRATE) à refaire
		E.etapeSoutien(joueur, d) -- (un match déjà fini compte)
	elseif quoi == "retirer" then
		d.lies[valeur] = nil
		d.skins[valeur] = nil
		d.exemplaires[valeur] = nil
		-- (2026-12-19) tous ses exemplaires (doublons, couteau du bundle, numéros)
		d.doublons[valeur], d.lames[valeur] = nil, nil
		d.numeros[C.clePartie("S", tostring(valeur))], d.numeros[C.clePartie("K", tostring(valeur))] = nil, nil
		E.verifierEquipement(joueur, d)
	elseif quoi == "doublon" then
		-- (2026-12-19, Studio) un exemplaire de plus de la partie « S:Gaia » / « K:Hollyquill » (tests des échanges)
		-- (2026-12-22) avec un numéro : « S:Hollyquill#12 » (« #0 » = exemplaire d'admin #000)
		local g, id, num = string.match(tostring(valeur), "^(%u):([%w_]+)#?(%d*)$")
		if not (g and C.partieExiste(g, id)) then return false, "bad part" end
		E.ajouterUn(d, g, id, tonumber(num))
	elseif quoi == "serie" then
		-- (2026-12-22) série de kills : valeur = « 12|30 » (série en cours | série perdue à restaurer) ; « 12|30|5 » = il
		-- reste 5 s pour la racheter
		local a, b, reste = string.match(tostring(valeur), "^(%d+)|?(%d*)|?(%d*)$")
		d.seriePersistante = tonumber(a) or 0
		d.seriePerdue = tonumber(b)
		d.seriePerdueFin = d.seriePerdue and workspace:GetServerTimeNow() + (tonumber(reste) or C.SERIE.DUREE_RACHAT) or nil
		if ctx.serie then
			ctx.serie.minuter(joueur, d)
			ctx.serie.montrer(joueur, d)
		end
	elseif quoi == "restreint" then
		E.restreint[joueur] = not E.restreint[joueur]
	elseif quoi == "echanges" then
		-- (2026-12-19) échanges permis ou non (PolicyService IsPaidItemTradingAllowed) : bascule pour tester
		E.echangePermis[joueur] = not E.echangePermis[joueur]
	elseif quoi == "classeResultat" then
		if ctx.classe then ctx.classe.simuler(joueur, tonumber(valeur) or 1) end
	elseif quoi == "rp" then
		d.classe.rp = math.max(0, math.floor(tonumber(valeur) or C.CLASSE.RP_DEPART))
	elseif quoi == "luck" then
		-- (2026-12-13, LOBBY v5) valeur = "2|60" (x2 pendant 60 s), "1.5|perm" (permanente) ou autre chose (tout retirer)
		local m, du = string.match(tostring(valeur), "^([%d%.]+)|(%w+)$")
		if m then
			local okL, msg = E.donnerLuck(joueur, d, tonumber(m), du == "perm" and "perm" or tonumber(du))
			if not okL then return false, msg end
		else
			E.retirerLuck(joueur, d)
		end
	elseif quoi == "vip" then
		-- (2026-12-13, LOBBY v5) VIP de test : valeur = true / false / nil (nil = le vrai VIP de la saison)
		E.basculerVIPTest(joueur, valeur)
	elseif quoi == "x2" then
		E.x2[joueur] = valeur == true -- (2026-12-23) le game pass 2X COINS, pour essayer avec / sans (Studio)
	elseif quoi == "saison" then
		-- (2026-12-23) la saison 1 a commencé il y a « valeur » secondes (60 jours = 5184000 : elle est finie) ; nil = la vraie date
		local s = tonumber(valeur)
		ReplicatedStorage:SetAttribute("TestSaison", s and (os.time() - s) or nil)
	elseif quoi == "vipSaison" then
		-- (2026-12-23) valeur = « 1 » : il a eu le VIP de la saison 1 ; « 0 » : jamais eu de VIP ni de badge
		if valeur == "0" then
			d.vipSaisons, d.badges, d.badge, d.badgeNeuf = {}, {}, false, nil
		else
			E.donnerVIP(joueur, d, valeur)
		end
		E.majVIP(joueur)
	elseif quoi == "quete" then
		-- (2026-12-23) quêtes : « j|2|99 », « a|Frontier|39 », « jours|1 », « zero » (Quetes.test)
		if not E.quetes then return false, "?" end
		local okQ, msgQ = E.quetes.test(joueur, d, valeur)
		if not okQ then return false, msgQ end
	elseif quoi == "resetStarter" then
		d.starter = nil
	elseif quoi == "sorties" then
		-- (2026-12-31) essai de la sortie des couteaux : valeur = secondes avant l'heure du 1er couteau (0 = tout de suite, 30 = dans
		-- 30 s, -86400 = un jour après) ; nil = la vraie heure
		local s, q = tonumber(valeur), math.huge
		for _, o in ipairs(C.OBJETS) do q = math.min(q, C.dateSortie(o.id) or math.huge) end
		ReplicatedStorage:SetAttribute("SortiesTest", s and q < math.huge and (q - os.time() - s) or nil)
		E.surveillerSorties()
		E.publierGlobal()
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
--         dossierModeles, classe (module Classe, optionnel), serie (série de kills cumulée : ArenaServer, LOBBY.SK) }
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
	-- (2026-12-23, demande du user) AUCUN clic d'humain n'est refusé, aussi vite qu'il clique (avant : 8 actions par
	-- seconde et « Slow down »). Reste une réserve invisible contre un programme qui enverrait des centaines de
	-- demandes : 300 d'avance, qui se remplit de 30 par seconde. Le double achat est empêché par chaque action.
	-- (la même réserve sert à l'ancienne remote « Boutique », dans ArenaServer)
	local derniers = {}
	function E.tropVite(joueur)
		local t = os.clock()
		local h = derniers[joueur] or { n = 300, t = t }
		derniers[joueur] = h
		h.n = math.min(300, h.n + (t - h.t) * 30)
		h.t = t
		if h.n < 1 then return true end
		h.n -= 1
		return false
	end
	rf.OnServerInvoke = function(joueur, action, ...)
		local d = donnees(joueur)
		if not d then return false, "Loading..." end
		local f = type(action) == "string" and A[action]
		if not f then return false, "?" end
		if E.tropVite(joueur) then return false, "Try again" end
		local ok, a, b = pcall(f, joueur, d, ...)
		if not ok then
			warn("[LOBBY] action " .. action .. " : " .. tostring(a))
			return false, "Error"
		end
		return a, b
	end
	-- (2026-12-19) PROFILS ET ÉCHANGES ENTRE JOUEURS (ServerScriptService.Echanges) : ses actions s'ajoutent à celles-ci
	local modEch = script.Parent:FindFirstChild("Echanges")
	if modEch then
		local okE, Ech = pcall(require, modEch)
		if okE and type(Ech) == "table" and Ech.init then
			local okI, errI = pcall(Ech.init, ctx, E, A)
			if okI then E.echanges = Ech else warn("[LOBBY] Echanges : " .. tostring(errI)) end
		else
			warn("[LOBBY] Echanges : " .. tostring(Ech))
		end
	end
	-- (2026-12-23) QUÊTES (ServerScriptService.Quetes)
	local modQ = script.Parent:FindFirstChild("Quetes")
	if modQ then
		local okQ, Qt = pcall(require, modQ)
		if okQ then okQ, Qt = pcall(function() Qt.init(ctx, E, A) return Qt end) end
		if okQ then E.quetes = Qt else warn("[LOBBY] Quetes : " .. tostring(Qt)) end
	end
	Players.PlayerRemoving:Connect(function(j)
		derniers[j] = nil
		E.restreint[j] = nil
		E.x2[j] = nil
		E.match[j] = nil
		E.vipTest[j], E.politiqueVue[j], E.politiqueSure[j] = nil, nil, nil -- (2026-12-13, LOBBY v5)
		E.echangePermis[j] = nil -- (2026-12-19)
		E.recusNonEcrits[j] = nil -- ses reçus partent avec la sauvegarde du départ (ArenaServer)
	end)
	MarketplaceService.ProcessReceipt = processReceipt
	MarketplaceService.PromptGamePassPurchaseFinished:Connect(function(joueur, id, achete)
		if achete and id == C.ID_PRODUITS.X2_COINS then
			E.x2[joueur] = true
			if ctx.stats then ctx.stats.achat(joueur, "X2_COINS") end -- (2026-12-24) statistiques
			E.publier(joueur)
		end
		-- (2026-12-23) l'ancien game pass VIP (plus en vente) : acheté quand même = le VIP de la saison 1
		local d = donnees(joueur)
		if achete and id == C.VIP_ANCIEN and d and E.donnerVIP(joueur, d, 1) then
			ctx.sauvegarderAsync(joueur)
			evt(joueur, { t = "achat", cle = "VIP", lignes = { { t = "vip", n = 1 } } })
		end
	end)
	task.spawn(function()
		while true do
			E.lireLimite()
			task.wait(60)
		end
	end)
	-- (2026-12-13, LOBBY v5) fin des lucks temporaires : republiée dans la seconde (chances affichées = chances tirées)
	task.spawn(function()
		while true do
			task.wait(1)
			local okS, errS = pcall(E.surveillerSorties) -- (2026-12-31) un couteau sort : tout s'ouvre dans la seconde
			if not okS then warn("[LOBBY] sorties : " .. tostring(errS)) end
			for _, f in ipairs({ E.surveillerSaison, E.surveillerJour }) do -- (2026-12-23) fin de saison : VIP, luck, badges ; nouveau jour
				local okF, errF = pcall(f)
				if not okF then warn("[LOBBY] surveillance : " .. tostring(errF)) end
			end
			local maintenant = os.time()
			for _, j in ipairs(Players:GetPlayers()) do
				local dj = ctx.donnees[j]
				local L = dj and dj.luck
				if type(L) == "table" and L.fin ~= nil and (tonumber(L.fin) or 0) <= maintenant then
					E.nettoyerLuck(dj)
					ctx.publier(j)
					prevenirLuck(j, dj, "fin")
					ctx.sauvegarderAsync(j)
				end
			end
		end
	end)
	-- (LOBBY v5) contrôle au démarrage : avec la luck MAX, chaque caisse fait 100 %, aucune part négative, et les
	-- raretés LEGENDARY et plus sont bien multipliées (sinon : une caisse a été changée sans revoir C.LUCK.MAX)
	for _, c in ipairs(C.CAISSES) do
		local avant, apres, somme, negatif = 0, 0, 0, false
		for _, r in ipairs(C.chancesParRarete(c.id, nil, 1)) do
			if C.RARETE[r.rarete].rang >= C.LUCK.RANG_MIN then avant += r.pct end
		end
		for _, r in ipairs(C.chancesParRarete(c.id, nil, C.LUCK.MAX)) do
			somme += r.pct
			if r.pct < 0 then negatif = true end
			if C.RARETE[r.rarete].rang >= C.LUCK.RANG_MIN then apres += r.pct end
		end
		if negatif or math.abs(somme - 100) > 0.001 or math.abs(apres - avant * C.LUCK.MAX) > 0.001 then
			warn("[LOBBY] luck x" .. C.LUCK.MAX .. " : chances à revoir pour la caisse " .. c.id .. " (docs/lobby/ECONOMIE.md, v5)")
		end
		-- (2026-12-23) les skins du passe et les couleurs ne sont JAMAIS dans une caisse ; chaque skin des caisses existe
		local vus = {}
		for _, id in ipairs(c.objets) do
			local o = C.OBJET[id]
			-- (2026-12-31) jamais deux fois le même objet (il compterait double), une date par couteau et par Sheriff de bundle.
			-- (2027-01-02, demandes du user) la première caisse : RARE et EPIC seulement, des skins seulement ; et NI PIÈCES NI XP
			-- dans aucune caisse
			if vus[id] or (c.premiere and not (o and (o.rarete == "RARE" or o.rarete == "EPIC"))) or (o and C.dateSortie(id) == math.huge) then
				warn("[LOBBY] caisse " .. c.id .. " : " .. tostring(id) .. " en double, ou sans date de sortie, ou pas à sa place dans la première caisse")
			end
			if C.LOT[id] and C.LOT[id].r.t ~= "caisse" then warn("[LOBBY] caisse " .. c.id .. " : " .. id .. " donne des pièces ou de l'XP") end
			vus[id] = true
			if not C.entree(id) or (o and o.source ~= "caisse" and o.source ~= "noel") then
				warn("[LOBBY] caisse " .. c.id .. " : " .. tostring(id) .. " n'a rien à y faire (source " .. tostring(o and o.source) .. ")")
			end
		end
	end
	-- (2027-01-02) sans pourcentages à l'écran = jamais vendue (règle Roblox des objets aléatoires payants)
	for _, c in ipairs(C.CAISSES) do
		if c.sansPourcent and (c.prix or c.produit) then warn("[LOBBY] caisse " .. c.id .. " : vendue, elle doit montrer ses chances") end
	end
	-- (2027-01-02) chaque bundle en vente : un Sheriff et un couteau du catalogue, de la même rareté
	for _, b in ipairs(C.BUNDLES) do
		local s, k = C.OBJET[b.sheriff], C.OBJET[b.couteau or ""]
		if not (s and k and s.type == "sheriff" and k.type == "couteau" and s.rarete == k.rarete) then warn("[LOBBY] bundle " .. b.id .. " : à revoir") end
	end
	-- (2026-12-23) chances décidées par le user, telles qu'un joueur les voit : RGX 4,5 % et 10 %, HOLLYQUILL 0,2 % et 0,4 %
	for _, x in ipairs({ { "Bounty", "RGX_Green", 4.5 }, { "Vault", "RGX_Green", 10 }, { "Noel", "Hollyquill", 0.2 }, { "NoelX2", "Hollyquill", 0.4 } }) do
		for _, e in ipairs(C.chances(x[1], function(id) return not E.installe(id) end)) do
			if e.id == x[2] and math.abs(e.pct - x[3]) > 0.0001 then
				warn(string.format("[LOBBY] %s : %s à %.4f %% au lieu de %s %% (LobbyCommun C.CAISSES)", x[1], x[2], e.pct, tostring(x[3])))
			end
		end
	end
	-- (2026-12-23) le passe : 5 CHRISTMAS CRATE dans le premium (une par palier), aucune dans le gratuit, rien d'aléatoire au palier 1
	-- premium (offert à tous), et chaque caisse premium a un prix (son remplacement dans les pays sans caisses)
	do
		local noel = 0
		for n, r in ipairs(C.PASSE.PREMIUM) do
			if r.t == "caisse" then
				if r.id == "Noel" and (r.n or 1) == 1 then noel += 1 end
				if n == 1 or not (C.CAISSE[r.id] and C.CAISSE[r.id].prix) then warn("[LOBBY] passe premium, palier " .. n .. " : caisse à revoir") end
			end
		end
		for n, r in ipairs(C.PASSE.GRATUIT) do
			if r.t == "caisse" and r.id == "Noel" then warn("[LOBBY] passe gratuit, palier " .. n .. " : CHRISTMAS CRATE") end
		end
		if noel ~= 5 or #C.PASSE.PREMIUM ~= 50 or #C.PASSE.GRATUIT ~= 50 then warn("[LOBBY] passe : " .. noel .. " CHRISTMAS CRATE dans le premium") end
	end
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
	E.surveillerSorties() -- (2026-12-31) la photo des sorties avant l'arrivée du premier joueur
	E.changeA = nil -- (ce n'est pas un changement : personne n'a vu d'autres chances)
	E.publierGlobal()
end

-- à l'arrivée du joueur (après le chargement de ses données)
function E.surArrivee(joueur)
	local d = donnees(joueur)
	if not d then return end
	if E.restreint[joueur] == nil then E.restreint[joueur] = true end -- prudent tant que PolicyService n'a pas répondu
	E.connexion(joueur, d)
	if E.quetes then E.quetes.surArrivee(joueur, d) end -- (2026-12-23) ses quêtes du jour et de la semaine
	task.spawn(verifierPolitique, joueur)
	task.spawn(verifierX2, joueur)
	task.spawn(verifierVIP, joueur) -- (2026-12-23) VIP de la saison, badges, ancien game pass
	if not d.soutien.recu then E.etapeSoutien(joueur, d) end -- (règle changée entre deux visites : sa caisse peut être due)
	task.spawn(E.rendreNumeros, joueur, d) -- (2026-12-22) admin : ses vrais numéros (passés en #000) reviennent aux joueurs
end

return E
