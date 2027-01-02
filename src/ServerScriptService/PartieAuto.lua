--[[
	SIX SHOTS — PARTIE AUTOMATIQUE + BOTS AU LOBBY (ModuleScript « PartieAuto » dans ServerScriptService)
	2026-12-18, mission FIN DE PARTIE, agent « partie_auto » (docs/fin_de_partie/partie_auto/ : COMPTE_RENDU.md, PATCH.md).

	Ce que fait ce module (branché dans ArenaServer par les patchs de PATCH.md ; ArenaServer garde la main) :
	  1. PARTIE AUTOMATIQUE (serveur normal avec le lobby où l'on marche ; JAMAIS sur un serveur de duel classé) :
	     au lobby, un compte à rebours de 25 s (DUREE_LOBBY) avec le vote de la map (état « Vote »), puis TOUT LE MONDE part sur la map
	     gagnante, joueurs et bots. PLAY NOW = « je suis prêt » : quand tous les joueurs présents le sont, départ dans 5 s.
	     - Un joueur OCCUPÉ (caisse en cours d'ouverture, fenêtre « Are you sure? » d'un achat, choix du 1er Sheriff) n'est
	       pas arraché à ce qu'il fait : il rejoint le match tout seul dès qu'il a fini (s'il reste au moins 20 s).
	     - Un joueur ABSENT (rien touché depuis 90 s) n'est pas envoyé : il reste au lobby (JOIN MATCH / portail possibles).
	     - Le départ attend des joueurs vraiment chargés (Player.Presence == Connected, règle Roblox à jour).
	     - Personne à envoyer à la fin du compte à rebours (tous occupés / absents) : le départ est RETENU (attribut
	       ReplicatedStorage « DepartRetenu ») ; dès que quelqu'un peut partir : 3 s puis départ. Tous occupés depuis 20 s :
	       départ quand même, ils suivront.
	  2. BOTS AU LOBBY : les bots du prochain match se promènent au lobby (pathfinding, pauses, regards, petit salut),
	     partent dans le match avec les joueurs et reviennent au lobby à la fin : mêmes pseudos, même apparence (leur skin
	     de BASE est retiré au sort à chaque match, comme avant). Ils ne se cognent jamais aux joueurs (groupes de
	     collision « LobbyBots » / « LobbyJoueurs »), ne s'arrêtent pas sur les ronds, devant les portails, les caisses, la
	     boutique, le podium, et ne passent pas dans la fontaine ni dans les vitrines.
	  3. FIN DE MATCH : finDeMatch() joue la cinématique de fin (ServerScriptService.CinematiqueFinServeur, autre agent)
	     AVANT le retour au lobby ; sans elle : l'écran de fin actuel (CONFIG.DUREE_FIN), comme avant.
	  4. (2026-12-19, demande du user) ON PART SEULEMENT SI ON A VOTÉ : à la fin du compte à rebours la partie se lance
	     TOUJOURS (avec les bots s'il le faut), mais seuls les joueurs qui ont voté pour une map (ou appuyé sur PLAY NOW)
	     y sont envoyés ; les autres restent au lobby (JOIN MATCH / portail possibles). Les bots du lobby votent aussi.
	     Et les bots du lobby glissent sur le ventre de temps en temps, comme les joueurs (attribut « GlisseLobby »).
	     Réglages : VOTE_POUR_PARTIR, VOTE_BOTS..., GLISSE_BOTS... (false = comme avant).
	  5. (2026-12-24, demande du user) JAMAIS PLUS DE 8 PERSOS SUR LE SERVEUR, bots compris : 1 bot de moins par joueur PRÉSENT
	     SUR LE SERVEUR (même s'il reste au lobby), aussi en plein match : un joueur arrive = un bot s'en va, un joueur quitte
	     le serveur = un bot revient (tickMatch). Seule exception : le OWNER, qui entre même si le serveur est plein. Il lui
	     faut pour ça une 9e place sur Roblox (Creator Dashboard, taille du serveur = 9) ; si quelqu'un d'autre la prend, il
	     est envoyé vers un autre serveur (PA.accueillir). Réglage : PLACES.
	Sans ce module (ou en erreur) : LOBBY.PA = {} dans ArenaServer et tout marche comme avant (PLAY + vote).

	Attributs publiés :
	  ReplicatedStorage : PartieAuto (bool, ce serveur est en partie automatique), DepartRetenu (bool ou nil)
	  joueur : PartirVite (a appuyé sur PLAY NOW), DepartDiffere (occupé au départ : rejoindra dès qu'il a fini),
	    ServeurPlein (pas de place : il part vers un autre serveur)
	(Studio) ServerStorage « TestPlaces » (nombre) : remplace PLACES pour tester sans 8 joueurs
	Remote : ArenaRemotes.PartieAuto (client -> serveur) : ("occupe", bool)
	Dossier : workspace.LobbyBots (les bots qui se promènent au lobby)
]]

local Players = game:GetService("Players")
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local ServerScriptService = game:GetService("ServerScriptService")
local PathfindingService = game:GetService("PathfindingService")
local PhysicsService = game:GetService("PhysicsService")
local RunService = game:GetService("RunService")
local ServerStorage = game:GetService("ServerStorage")
local TeleportService = game:GetService("TeleportService")

local PA = {}

-- RÉGLAGES (le user peut les changer ici)
PA.REGLAGES = {
	ACTIF = true,               -- false = l'ancien déroulé (bouton PLAY puis vote), sans bots au lobby
	PLACES = 8,                 -- joueurs + bots sur le serveur, au plus (le OWNER peut entrer en plus)
	BOT_VU_MAX = 12,            -- (s) en match, le bot qui laisse sa place part hors de vue des joueurs ; après 12 s, tant pis
	BOT_RETOUR = 5,             -- (s) en match, une place libre depuis 5 s est reprise par un bot
	RENVOIS_MAX = 3,            -- serveur plein : envoyé vers un autre au plus 3 fois de suite, puis un message
	DUREE_LOBBY = 25,           -- (s) temps au lobby avant le départ (compte à rebours + vote de la map) ; 45 avant le 2026-12-19 (« mets moins de temps entre chaque game »)
	DUREE_RACCOURCI = 5,        -- (s) tous les joueurs présents ont appuyé sur PLAY NOW : départ dans 5 s
	DUREE_REPRISE = 3,          -- (s) après un départ retenu : départ 3 s après qu'un joueur peut partir
	LOBBY_MIN_ADMIN = 2,        -- (s) map choisie par un admin (F2 / MODE_TESTEUR) : départ après 2 s de lobby au moins
	ATTENTE_OCCUPES_MAX = 20,   -- (s) tout le monde est occupé : on attend au plus 20 s, puis départ (ils suivront)
	ABSENT_APRES = 90,          -- (s) rien touché (clavier, souris, écran, manette) depuis 90 s = absent, pas envoyé
	REJOINDRE_FIN_MIN = 20,     -- (s) un joueur occupé ne rejoint plus le match s'il en reste moins de 20 s
	GEL_BOTS_AVANT_DEPART = 6,  -- (s) pas de bot qui arrive / repart au lobby dans les 6 dernières secondes
	BOTS_LOBBY = true,          -- false = pas de bots au lobby (la partie automatique reste)
	VITESSE_MIN = 8,            -- vitesse de marche des bots au lobby (studs/s ; un joueur court plus vite)
	VITESSE_MAX = 11,
	PAUSE_MIN = 2,              -- (s) pause à chaque arrêt (regarde un joueur, la fontaine, les caisses...)
	PAUSE_MAX = 7,
	SALUT = 0.3,                -- chance de faire coucou à un joueur proche qu'il regarde
	RAYON_MIN = 13,             -- les bots s'arrêtent dans la couronne 13..46 studs du centre (le centre = apparitions)
	RAYON_MAX = 46,
	ECART_BOTS = 9,             -- (studs) deux bots ne s'arrêtent pas plus près que ça l'un de l'autre
	ECART_JOUEURS = 6,          -- (studs) ni juste à côté d'un joueur
	-- (2026-12-19, demande du user) on n'est envoyé dans la partie que si on a voté (ou appuyé sur PLAY NOW) ; la partie
	-- se lance quand même (avec les bots) ; false = l'ancien déroulé (tout le monde part, départ retenu si personne)
	VOTE_POUR_PARTIR = true,
	VOTE_BOTS = true,           -- les bots du lobby votent aussi pour une map
	VOTE_BOTS_CHANCE = 0.85,    -- chance qu'un bot vote pendant le compte à rebours
	VOTE_BOTS_SUIVRE = 0.55,    -- chance qu'il vote pour la map en tête (sinon au hasard)
	-- (2026-12-19, demande du user : « les bots glissent, pas tout le temps mais parfois »)
	GLISSE_BOTS = true,
	GLISSE_ENTRE_MIN = 18,      -- (s) entre deux glissades d'un même bot
	GLISSE_ENTRE_MAX = 45,
	GLISSE_CHANCE = 0.2,        -- chance à chaque tour d'IA (0,2 s) une fois l'attente passée, sur une ligne droite libre
	GLISSE_LIGNE_MIN = 20,      -- (studs) ligne droite libre devant lui (personne, aucun mur, aucune zone interdite)
	GLISSE_VITESSE = 32,        -- vitesse au départ de l'élan, puis elle baisse jusqu'à GLISSE_VITESSE_FIN
	GLISSE_VITESSE_FIN = 11,
	GLISSE_DUREE = 0.8,         -- (s) comme la glissade d'un joueur (ClientLobby/Glisse : GLISSE.DUREE)
	GLISSE_RELEVE = 0.45,       -- (s) il se relève sur place avant de reprendre sa marche
}

-- animations R15 par défaut de Roblox (celles de l'Animate de base, déjà utilisées par les bots du match)
local ANIMS = {
	idle = "rbxassetid://507766666",
	marche = "rbxassetid://507777826",
	salut = "rbxassetid://507770239",
}
local GROUPE_BOTS, GROUPE_JOUEURS = "LobbyBots", "LobbyJoueurs"
local TENUE_DEFAUT = { 144076358, 144076760 } -- même repli que apparaitreBot (ArenaServer)

-- zones du lobby (d'après ses marqueurs) : r = rayon (au moins), traverser = un bot peut y passer sans s'y arrêter
local REGLES_ZONES = {
	{ motif = "^Marqueur_Fontaine_Eau$", r = 10, marge = 3.5, traverser = false },
	{ motif = "^Marqueur_Fontaine_Couronne$", r = 7, traverser = false },
	{ motif = "^Presentoir_", r = 6, traverser = false },          -- vitrines (arme, couteau, collection)
	{ motif = "^Marqueur_Podium_Place_", r = 4.5, traverser = false },
	{ motif = "^Portail_Jouer$", r = 9, traverser = false },
	{ motif = "^Marqueur_Zone_Jouer$", r = 8, traverser = true },
	{ motif = "^Portail_Classe$", r = 7, traverser = false },
	{ motif = "^Marqueur_Zone_Classe$", r = 6, traverser = true },
	{ motif = "^Rond_", r = 6, traverser = true },                 -- ronds au sol (inventaire, caisses, passe, boutique)
	{ motif = "^Marqueur_Boutique_Vedette$", r = 9, traverser = false },
	{ motif = "^Marqueur_Boutique_Balayage$", r = 6, traverser = true },
	{ motif = "^Socle_Caisse_", r = 4.5, traverser = true },
	{ motif = "^Socle_Wyrmfire$", r = 5, traverser = true },
	{ motif = "^Stand_Amis$", r = 6.5, traverser = false },        -- (2026-12-23) le stand « FREE CRATE »
	{ motif = "^Stand_Bundles$", r = 7, traverser = false },       -- (2027-01-02) le stand des bundles (posé chez le joueur : Bundles)
	{ motif = "^Marqueur_Noel_Sapin$", r = 7, traverser = false },
	{ motif = "^Marqueur_Spawn_", r = 3, traverser = true },
	{ motif = "^Tableau_", r = 3, traverser = true },
}
-- ce qu'un bot regarde quand il s'arrête (le plus proche)
local MOTIFS_INTERET = {
	"^Rond_", "^Portail_Jouer$", "^Marqueur_Fontaine_Couronne$", "^Tableau_Serie$", "^Tableau_Kills$", "^Tableau_Victoires$",
	"^Socle_Caisse_", "^Socle_Wyrmfire$", "^Presentoir_Arme$", "^Marqueur_Podium_Place_1$", "^Marqueur_Noel_Sapin$",
	"^Marqueur_Boutique_Vedette$",
}

local ctx = nil
local actifServeur = false
local remote = nil
local activite = {}        -- [joueur] = os.clock() de sa dernière touche
local occupe = {}          -- [joueur] = true : caisse en cours d'ouverture, confirmation d'achat, choix du 1er Sheriff
local compteMsg = {}       -- [joueur] = { s, n } : messages du client par seconde
local differes = {}        -- [joueur] = true : occupé au départ, partira dès qu'il sera libre
local admis = {}           -- [joueur] = true : il a sa place sur ce serveur (les autres sont envoyés ailleurs)
local ecartDepuis = nil    -- os.clock() depuis lequel il y a un bot de trop, ou de moins, dans le match
local nbRemplacants = 0    -- bots arrivés en plein match (pour leur clé de score)
local departEnCours = false
local roster = {}          -- identités des bots (gardées d'un match à l'autre : ce sont LES MÊMES bots)
local botsParId = {}       -- [identité] = bot du lobby { id, modele, hum, hrp, ao, anims, etat... }
local dossierLobbyBots = nil
local base = nil           -- CFrame du centre du lobby (dessus du sol)
local candidats = {}       -- points libres où un bot peut s'arrêter { pos, r, ko }
local zones = {}           -- { pos, r, traverser }
local interets = {}        -- Vector3
local prochainAjustement = 0

---------------------------------------------------------------------------
-- OUTILS
---------------------------------------------------------------------------
local function plat(v) return Vector3.new(v.X, 0, v.Z) end
local function distPlat(a, b) return plat(a - b).Magnitude end

-- Player.Presence (règle Roblox à jour) : Connected = le jeu est chargé chez lui (et la pub d'avant-partie finie)
local function connecte(j)
	local ok, p = pcall(function() return j.Presence end)
	if ok and p ~= nil then return p == Enum.PlayerPresence.Connected end
	return true -- propriété absente (vieux moteur) : on ne bloque personne
end

local function places()
	return RunService:IsStudio() and tonumber(ServerStorage:GetAttribute("TestPlaces")) or PA.REGLAGES.PLACES
end
local function nbCible()
	local n = #Players:GetPlayers()
	if n == 0 or not ctx then return 0 end
	return math.max(0, math.min(places(), ctx.CONFIG.REMPLIR_AVEC_BOTS or 0) - n)
end

-- "ok" = peut partir ; "occupe" / "charge" = partira dès qu'il le peut ; "absent" = n'est pas envoyé
local function statut(j)
	if not j.Parent then return "parti" end
	if not connecte(j) or not j.Character then return "charge" end -- (pas encore de perso : son apparition au lobby est en cours)
	if occupe[j] then return "occupe" end
	if os.clock() - (activite[j] or os.clock()) > PA.REGLAGES.ABSENT_APRES then return "absent" end
	return "ok"
end

-- (2026-12-19) a voté pour une map ou appuyé sur PLAY NOW : il veut partir
local function veutPartir(j)
	if not PA.REGLAGES.VOTE_POUR_PARTIR then return true end
	if j:GetAttribute("PartirVite") == true then return true end
	return ctx ~= nil and ctx.aVote ~= nil and ctx.aVote(j) == true
end

-- joueurs présents au lobby qui peuvent partir (votants ou non)
local function presents()
	local l = {}
	for _, j in ipairs(Players:GetPlayers()) do
		if statut(j) == "ok" then table.insert(l, j) end
	end
	return l
end

local function trier()
	local env, dif = {}, {}
	for _, j in ipairs(Players:GetPlayers()) do
		local s = statut(j)
		if not veutPartir(j) then
			-- (2026-12-19) pas voté : il reste au lobby
		elseif s == "ok" then
			table.insert(env, j)
		elseif s == "occupe" or s == "charge" then
			table.insert(dif, j)
		end
	end
	return env, dif
end

-- tous ceux qui peuvent partir ont appuyé sur PLAY NOW
local function tousPrets(env)
	if #env == 0 then return false end
	for _, j in ipairs(env) do
		if j:GetAttribute("PartirVite") ~= true then return false end
	end
	return true
end

local function dansZone(pos, pourArret)
	for _, z in ipairs(zones) do
		if (pourArret or not z.traverser) and distPlat(pos, z.pos) < z.r then return true end
	end
	return false
end

---------------------------------------------------------------------------
-- GROUPES DE COLLISION : les bots du lobby ne touchent ni les joueurs du lobby ni les autres bots (ils ne bloquent
-- jamais un portail, une caisse, la boutique) ; pour tout le reste ils font comme « Default » (sol, murs...)
---------------------------------------------------------------------------
local function preparerGroupes()
	for _, g in ipairs({ GROUPE_BOTS, GROUPE_JOUEURS }) do
		if not PhysicsService:IsCollisionGroupRegistered(g) then PhysicsService:RegisterCollisionGroup(g) end
	end
	for _, info in ipairs(PhysicsService:GetRegisteredCollisionGroups()) do
		local g = info.name
		if g ~= GROUPE_BOTS and g ~= GROUPE_JOUEURS then
			local commeDefaut = PhysicsService:CollisionGroupsAreCollidable("Default", g)
			PhysicsService:CollisionGroupSetCollidable(GROUPE_BOTS, g, commeDefaut)
			PhysicsService:CollisionGroupSetCollidable(GROUPE_JOUEURS, g, commeDefaut)
		end
	end
	PhysicsService:CollisionGroupSetCollidable(GROUPE_JOUEURS, GROUPE_JOUEURS, PhysicsService:CollisionGroupsAreCollidable("Default", "Default"))
	PhysicsService:CollisionGroupSetCollidable(GROUPE_BOTS, GROUPE_BOTS, false)
	PhysicsService:CollisionGroupSetCollidable(GROUPE_BOTS, GROUPE_JOUEURS, false)
end

-- perso d'un joueur né AU LOBBY (EnArene faux : le serveur le pose avant LoadCharacter) -> groupe « LobbyJoueurs »
-- (seulement ses pièces encore en « Default » ; un perso du match n'y passe jamais)
local function suivrePerso(joueur, perso)
	if joueur:GetAttribute("EnArene") == true then return end
	local function poser(d)
		if d:IsA("BasePart") and d.CollisionGroup == "Default" then d.CollisionGroup = GROUPE_JOUEURS end
	end
	for _, d in ipairs(perso:GetDescendants()) do poser(d) end
	local c = perso.DescendantAdded:Connect(poser)
	perso.Destroying:Connect(function() c:Disconnect() end)
end

---------------------------------------------------------------------------
-- LE LOBBY : points où un bot peut s'arrêter, zones à éviter, choses à regarder (calculés une fois au démarrage)
---------------------------------------------------------------------------
local function pointDansPiece(p, pos)
	local l = p.CFrame:PointToObjectSpace(pos)
	local s = p.Size / 2
	return math.abs(l.X) <= s.X and math.abs(l.Y) <= s.Y and math.abs(l.Z) <= s.Z
end

-- un perso tient-il debout ici sans être dans une pièce solide ? (boîte des pièces, puis test plus fin par points)
local function espaceLibre(sol, op)
	local pieces = workspace:GetPartBoundsInBox(CFrame.new(sol + Vector3.new(0, 3.2, 0)), Vector3.new(4.4, 5, 4.4), op)
	if #pieces == 0 then return true end
	for _, p in ipairs(pieces) do
		for _, dy in ipairs({ 1.2, 3.6 }) do
			for _, dx in ipairs({ -2, 0, 2 }) do
				for _, dz in ipairs({ -2, 0, 2 }) do
					if pointDansPiece(p, sol + Vector3.new(dx, dy, dz)) then return false end
				end
			end
		end
	end
	return true
end

local function lireMarqueurs(lobbyModele)
	zones, interets = {}, {}
	local marqueurs = lobbyModele:FindFirstChild("Marqueurs")
	if not marqueurs then return end
	for _, p in ipairs(marqueurs:GetChildren()) do
		if p:IsA("BasePart") then
			local nom = p.Name
			for _, regle in ipairs(REGLES_ZONES) do
				if string.find(nom, regle.motif) then
					local demi = 0.5 * math.sqrt(p.Size.X * p.Size.X + p.Size.Z * p.Size.Z)
					table.insert(zones, { pos = p.Position, r = math.max(regle.r, demi + (regle.marge or 0)), traverser = regle.traverser })
					break
				end
			end
			for _, motif in ipairs(MOTIFS_INTERET) do
				if string.find(nom, motif) then
					table.insert(interets, p.Position)
					break
				end
			end
		end
	end
end

local function calculerCandidats()
	local lobbyModele = workspace:FindFirstChild("Lobby")
	if not lobbyModele then return end
	base = lobbyModele:GetPivot()
	lireMarqueurs(lobbyModele)
	local params = RaycastParams.new()
	params.FilterType = Enum.RaycastFilterType.Include
	params.FilterDescendantsInstances = { lobbyModele }
	params.RespectCanCollide = true
	local op = OverlapParams.new()
	op.FilterType = Enum.RaycastFilterType.Include
	op.FilterDescendantsInstances = { lobbyModele }
	op.RespectCanCollide = true
	local R = PA.REGLAGES
	local liste = {}
	local n = 0
	local bord = math.ceil(R.RAYON_MAX)
	for x = -bord, bord, 4 do
		for z = -bord, bord, 4 do
			local r = math.sqrt(x * x + z * z)
			if r >= R.RAYON_MIN and r <= R.RAYON_MAX then
				local haut = base:PointToWorldSpace(Vector3.new(x, 8, z))
				local hit = workspace:Raycast(haut, base:VectorToWorldSpace(Vector3.new(0, -14, 0)), params)
				if hit and hit.Normal.Y > 0.9 then
					local yl = base:PointToObjectSpace(hit.Position).Y
					if math.abs(yl) <= 1.2 and espaceLibre(hit.Position, op) and not dansZone(hit.Position, true) then
						table.insert(liste, { pos = hit.Position, r = r, ko = 0 })
					end
				end
			end
			n += 1
			if n % 50 == 0 then task.wait() end
		end
	end
	candidats = liste
	if #candidats < 6 then
		warn("[PARTIE AUTO] lobby : seulement " .. #candidats .. " points libres pour les bots : pas de bots au lobby")
		candidats = {}
	end
end

---------------------------------------------------------------------------
-- BOTS DU LOBBY
---------------------------------------------------------------------------
-- même avatar que le bot du match : on construit (ou recopie) son modèle de départ, gardé dans id.modeleBase
-- (apparaitreBot d'ArenaServer reprend ce même modèle au match : même tête au lobby et en match)
local function construireModele(id)
	if id.modeleBase then return id.modeleBase:Clone() end
	local ok, m = pcall(function()
		local desc = Instance.new("HumanoidDescription")
		desc.HeightScale, desc.WidthScale, desc.DepthScale, desc.HeadScale = 1, 1, 1, 1
		desc.BodyTypeScale, desc.ProportionScale = 0, 0
		desc.HairAccessory = tostring(id.cheveux or 63690008)
		local tenue = id.tenue or TENUE_DEFAUT
		desc.Shirt, desc.Pants = tenue[1], tenue[2]
		if tenue[1] == 0 then -- sans vêtements : les couleurs « noob » d'origine
			desc.HeadColor, desc.LeftArmColor, desc.RightArmColor = Color3.fromRGB(245, 205, 48), Color3.fromRGB(245, 205, 48), Color3.fromRGB(245, 205, 48)
			desc.TorsoColor = Color3.fromRGB(13, 105, 172)
			desc.LeftLegColor, desc.RightLegColor = Color3.fromRGB(75, 151, 75), Color3.fromRGB(75, 151, 75)
		else
			desc.HeadColor, desc.LeftArmColor, desc.RightArmColor = id.peau, id.peau, id.peau
			desc.TorsoColor = id.haut
			desc.LeftLegColor, desc.RightLegColor = id.bas, id.bas
		end
		return Players:CreateHumanoidModelFromDescription(desc, Enum.HumanoidRigType.R15)
	end)
	if not ok or not m then
		warn("[PARTIE AUTO] bot du lobby impossible à créer : " .. tostring(m))
		return nil
	end
	local animate = m:FindFirstChild("Animate")
	if animate then animate:Destroy() end
	if not id.modeleBase then id.modeleBase = m:Clone() end
	return m
end

local function chargerAnim(animator, id, priorite)
	local a = Instance.new("Animation")
	a.AnimationId = id
	local ok, piste = pcall(function() return animator:LoadAnimation(a) end)
	if ok and piste then
		piste.Priority = priorite
		return piste
	end
	return nil
end

local function positionsJoueursLobby()
	local liste = {}
	for _, j in ipairs(Players:GetPlayers()) do
		local hrp = j.Character and j.Character:FindFirstChild("HumanoidRootPart")
		if hrp and j:GetAttribute("EnArene") ~= true then table.insert(liste, hrp.Position) end
	end
	return liste
end

-- point libre : loin des autres bots (positions et destinations) et pas collé à un joueur
local function pointLibre(pos, moi, joueursPos)
	local R = PA.REGLAGES
	for id, b in pairs(botsParId) do
		if b ~= moi and b.hrp then
			if distPlat(pos, b.hrp.Position) < R.ECART_BOTS then return false end
			if b.dest and distPlat(pos, b.dest) < R.ECART_BOTS then return false end
		end
	end
	for _, p in ipairs(joueursPos) do
		if distPlat(pos, p) < R.ECART_JOUEURS then return false end
	end
	return true
end

local function choisirCandidat(depuis, dMin, dMax, rMax, moi, joueursPos)
	local n = #candidats
	if n == 0 then return nil end
	for _ = 1, 16 do
		local c = candidats[math.random(1, n)]
		if c.ko < 3 and (not rMax or c.r <= rMax) then
			local d = depuis and distPlat(c.pos, depuis) or dMin
			if d >= dMin and d <= dMax and pointLibre(c.pos, moi, joueursPos) then return c end
		end
	end
	return nil
end

local function arreterMarche(b)
	b.etat = "pause"
	b.dest, b.points = nil, nil
	if b.hum and b.hum.Parent and b.hrp then b.hum:MoveTo(b.hrp.Position) end
end

local function regarder(b, cible)
	if not (b.ao and b.hrp) then return end
	local pos = b.hrp.Position
	local vers = Vector3.new(cible.X, pos.Y, cible.Z)
	if (vers - pos).Magnitude < 0.5 then return end
	b.hum.AutoRotate = false
	b.ao.CFrame = CFrame.lookAt(pos, vers)
	b.ao.Enabled = true
end

local function arriver(b, now, joueursPos)
	arreterMarche(b)
	local R = PA.REGLAGES
	b.finPause = now + R.PAUSE_MIN + math.random() * (R.PAUSE_MAX - R.PAUSE_MIN)
	b.bloque = 0
	local pos = b.hrp.Position
	-- regarde un joueur proche (souvent), sinon la chose intéressante la plus proche (fontaine, caisses, portail...)
	local proche, dProche = nil, 22
	for _, p in ipairs(joueursPos) do
		local d = distPlat(p, pos)
		if d < dProche then proche, dProche = p, d end
	end
	if proche and math.random() < 0.6 then
		regarder(b, proche)
		if dProche < 15 and math.random() < R.SALUT and b.anims.salut then
			task.delay(0.4, function()
				if b.modele.Parent and b.etat == "pause" then b.anims.salut:Play(0.2) end
			end)
		end
		return
	end
	local mieux, dMieux = nil, 35
	for _, p in ipairs(interets) do
		local d = distPlat(p, pos)
		if d > 3 and d < dMieux then mieux, dMieux = p, d end
	end
	if mieux then regarder(b, mieux) end
end

local AGENT = { AgentRadius = 2, AgentHeight = 5.5, AgentCanJump = false, AgentCanClimb = false, WaypointSpacing = 4 }

-- chemin vers c (yield) : nil si pas de chemin, s'il faut sauter, ou s'il passe par une zone à ne pas traverser
local function calculerChemin(b, dest)
	b.chemin = b.chemin or PathfindingService:CreatePath(AGENT)
	local depart = b.hrp.Position
	local ok = pcall(function() b.chemin:ComputeAsync(depart, dest) end)
	if not ok or b.chemin.Status ~= Enum.PathStatus.Success then return nil end
	local pts = {}
	for _, w in ipairs(b.chemin:GetWaypoints()) do
		if w.Action == Enum.PathWaypointAction.Jump then return nil end
		if distPlat(w.Position, depart) > 3 then
			if dansZone(w.Position, false) then return nil end
			table.insert(pts, w.Position)
		end
	end
	if #pts == 0 then return nil end
	return pts
end

local function partir(b, joueursPos)
	b.calcul = true
	task.spawn(function()
		local trouve = false
		for _ = 1, b.aMarche and 3 or 6 do -- (2026-12-19) à son apparition : plus d'essais, il doit partir tout de suite
			if not (b.modele.Parent and b.hrp.Parent) then break end
			local c = choisirCandidat(b.hrp.Position, 10, 55, nil, b, joueursPos)
			if c then
				b.dest = c.pos -- réservé tout de suite (les autres bots l'évitent)
				local pts = calculerChemin(b, c.pos)
				if pts and b.modele.Parent then
					b.points, b.i = pts, 1
					b.etat = "marche"
					b.ao.Enabled = false
					b.hum.AutoRotate = true
					b.posProgres, b.tProgres, b.tOrdre = b.hrp.Position, os.clock(), os.clock()
					b.hum:MoveTo(pts[1])
					trouve = true
					b.aMarche = true
					break
				end
				b.dest = nil
				c.ko += 1 -- point souvent injoignable : on finit par l'oublier
			end
		end
		-- pas de chemin : il réessaie dans 1 à 2 s (à son apparition : tout de suite, il ne reste pas planté là)
		if not trouve then b.finPause = os.clock() + (b.aMarche and (1 + math.random()) or 0.15) end
		b.calcul = false
	end)
end

local function teleporter(b, joueursPos)
	local c = choisirCandidat(nil, 0, math.huge, nil, b, joueursPos) or candidats[math.random(1, math.max(1, #candidats))]
	if not c then return end
	arreterMarche(b)
	b.modele:PivotTo(CFrame.new(c.pos + Vector3.new(0, 3, 0)) * CFrame.Angles(0, math.random() * 2 * math.pi, 0))
	b.finPause = os.clock() + 1 + math.random() * 2
	b.bloque = 0
end

---------------------------------------------------------------------------
-- (2026-12-19) GLISSADE D'UN BOT : de temps en temps, sur une ligne droite libre de son chemin, il plonge et glisse
-- sur le ventre comme un joueur. Le serveur ne fait que le mouvement et l'attribut « GlisseLobby » ; chaque client
-- dessine la pose, la traînée et les sons (ClientLobby/Glisse, comme pour les autres joueurs).
---------------------------------------------------------------------------
local paramsGlisse = RaycastParams.new()
paramsGlisse.FilterType = Enum.RaycastFilterType.Exclude

-- longueur de chemin presque droite devant lui (depuis sa position), et sa direction
local function ligneDroite(b, pos)
	local pts = b.points
	local dir = plat(pts[b.i] - pos)
	if dir.Magnitude < 1 then return 0, nil end
	dir = dir.Unit
	local long, prec = 0, pos
	for k = b.i, #pts do
		local seg = plat(pts[k] - prec)
		local l = seg.Magnitude
		if l > 0.01 then
			if seg.Unit:Dot(dir) < 0.94 then break end -- le chemin tourne (~20°)
			long += l
		end
		prec = pts[k]
	end
	return long, dir
end

local function peutGlisser(b, now, joueursPos)
	local R = PA.REGLAGES
	if not R.GLISSE_BOTS or b.glisse or b.etat ~= "marche" or not b.points then return nil end
	if not b.prochaineGlisse then
		b.prochaineGlisse = now + 4 + math.random() * R.GLISSE_ENTRE_MAX -- pas tous en même temps
		return nil
	end
	if now < b.prochaineGlisse or math.random() > R.GLISSE_CHANCE then return nil end
	local pos = b.hrp.Position
	if plat(b.hrp.AssemblyLinearVelocity).Magnitude < 5 then return nil end -- il doit déjà marcher
	local long, dir = ligneDroite(b, pos)
	local L = R.GLISSE_LIGNE_MIN
	if not dir or long < L then return nil end
	-- personne dans le couloir (joueurs, autres bots)
	local function gene(p)
		local rel = plat(p - pos)
		local avant = rel:Dot(dir)
		if avant < -2 or avant > L + 4 then return false end
		return (rel - dir * avant).Magnitude < 4.5
	end
	for _, p in ipairs(joueursPos) do
		if gene(p) then return nil end
	end
	for _, autre in pairs(botsParId) do
		if autre ~= b and autre.hrp and autre.hrp.Parent and gene(autre.hrp.Position) then return nil end
	end
	-- ni zone à ne pas traverser (fontaine, vitrines...), ni obstacle (au ras du sol et à hauteur de buste)
	for d = 3, L, 3 do
		if dansZone(pos + dir * d, false) then return nil end
	end
	local exclus = { dossierLobbyBots }
	for _, j in ipairs(Players:GetPlayers()) do
		if j.Character then table.insert(exclus, j.Character) end
	end
	paramsGlisse.FilterDescendantsInstances = exclus
	for _, h in ipairs({ -1.6, 0.5 }) do
		if workspace:Raycast(pos + Vector3.new(0, h, 0), dir * (L + 2), paramsGlisse) then return nil end
	end
	return dir
end

local function glisserBot(b, dir)
	local R = PA.REGLAGES
	local m, hum, hrp = b.modele, b.hum, b.hrp
	local vitesse = hum.WalkSpeed
	b.glisse = true
	m:SetAttribute("GlisseLobby", "glisse")
	task.spawn(function()
		local t0 = os.clock()
		while m.Parent and hum.Health > 0 do
			local t = os.clock() - t0
			if t >= R.GLISSE_DUREE then break end
			hum.WalkSpeed = R.GLISSE_VITESSE + (R.GLISSE_VITESSE_FIN - R.GLISSE_VITESSE) * (t / R.GLISSE_DUREE)
			hum:MoveTo(hrp.Position + dir * 30)
			-- arrêté net par quelque chose (très rare : le couloir était libre) : on écourte
			if t > 0.3 and plat(hrp.AssemblyLinearVelocity).Magnitude < 2 then break end
			task.wait(0.05)
		end
		if not m.Parent then return end
		m:SetAttribute("GlisseLobby", nil) -- il se relève (dessiné par les clients)
		hum.WalkSpeed = 0
		hum:MoveTo(hrp.Position)
		task.wait(R.GLISSE_RELEVE)
		if not m.Parent then return end
		hum.WalkSpeed = vitesse
		b.prochaineGlisse = os.clock() + R.GLISSE_ENTRE_MIN + math.random() * (R.GLISSE_ENTRE_MAX - R.GLISSE_ENTRE_MIN)
		-- reprend son chemin au point le plus proche (et au suivant s'il est déjà dessus)
		if b.etat == "marche" and b.points then
			local pos = hrp.Position
			local kMin, dMin = b.i, math.huge
			for k = b.i, #b.points do
				local d = distPlat(b.points[k], pos)
				if d < dMin then kMin, dMin = k, d end
			end
			if dMin < 3 and kMin < #b.points then kMin += 1 end
			b.i = kMin
			local now = os.clock()
			b.posProgres, b.tProgres, b.tOrdre = pos, now, now
			hum:MoveTo(b.points[b.i])
		end
		b.glisse = nil
	end)
end

-- un tour d'IA (toutes les 0,2 s)
local function majBot(b, now, joueursPos)
	local hrp, hum = b.hrp, b.hum
	local pos = hrp.Position
	local loc = base:PointToObjectSpace(pos)
	if loc.Y < -6 or loc.Y > 14 or (loc.X * loc.X + loc.Z * loc.Z) > 54 * 54 then
		teleporter(b, joueursPos) -- sorti du lobby (bug de physique) : on le remet sur un point libre
		return
	end
	if b.glisse then return end -- (2026-12-19) en pleine glissade : elle se termine toute seule
	local dirGlisse = peutGlisser(b, now, joueursPos)
	if dirGlisse then
		glisserBot(b, dirGlisse)
		return
	end
	if b.etat == "marche" and b.points then
		if (pos - b.posProgres).Magnitude > 1.2 then
			b.posProgres, b.tProgres = pos, now
		elseif now - b.tProgres > 2.5 then
			-- coincé : nouvelle destination ; coincé 3 fois de suite : on le replace
			b.bloque = (b.bloque or 0) + 1
			if b.bloque >= 3 then
				teleporter(b, joueursPos)
			else
				arreterMarche(b)
				b.finPause = now + 0.4
			end
			return
		end
		local wp = b.points[b.i]
		if distPlat(wp, pos) < 2.5 then
			b.i += 1
			if b.i > #b.points then
				arriver(b, now, joueursPos)
				return
			end
			wp = b.points[b.i]
			hum:MoveTo(wp)
			b.tOrdre = now
		elseif now - b.tOrdre > 3 then
			hum:MoveTo(wp) -- MoveTo s'arrête tout seul après 8 s : on le relance
			b.tOrdre = now
		end
		-- un joueur juste devant : on le contourne (on ne lui passe jamais au travers)
		local dir = plat(wp - pos)
		if dir.Magnitude > 0.1 then
			dir = dir.Unit
			for _, p in ipairs(joueursPos) do
				local vers = plat(p - pos)
				local d = vers.Magnitude
				if d < 4 and d > 0.1 and vers.Unit:Dot(dir) > 0.45 then
					local cote = Vector3.new(-dir.Z, 0, dir.X)
					if cote:Dot(vers) > 0 then cote = -cote end
					hum:MoveTo(pos + cote * 4 + dir * 2)
					b.tOrdre = now - 2.4 -- reprend son chemin ~0,6 s plus tard
					break
				end
			end
		end
	elseif b.etat == "pause" then
		if now >= (b.finPause or 0) and not b.calcul then partir(b, joueursPos) end
	end
end

local function fondreEtDetruire(modele)
	task.spawn(function()
		local pieces = {}
		for _, d in ipairs(modele:GetDescendants()) do
			if (d:IsA("BasePart") or d:IsA("Decal")) and d.Transparency < 1 then table.insert(pieces, { o = d, t = d.Transparency }) end
		end
		for k = 1, 5 do
			for _, e in ipairs(pieces) do
				if e.o.Parent then e.o.Transparency = e.t + (1 - e.t) * k / 5 end
			end
			task.wait(0.1)
		end
		modele:Destroy()
	end)
end

local function retirerBot(id, fondu)
	local b = botsParId[id]
	botsParId[id] = nil
	if b and b.modele then
		if fondu and b.modele.Parent then fondreEtDetruire(b.modele) else b.modele:Destroy() end
	end
end

local function retirerTousLesBots()
	for id in pairs(botsParId) do retirerBot(id, false) end
end

local function phaseLobby()
	if not ctx or departEnCours then return false end
	local e = ctx.manche.etat
	return e == "Attente" or e == "Vote"
end

local function encoreVoulu(id)
	return phaseLobby() and table.find(roster, id) ~= nil and (table.find(roster, id) or math.huge) <= nbCible()
end

-- fait apparaître le bot de cette identité au lobby (autour des apparitions des joueurs : « il arrive avec toi »)
local function apparaitreAuLobby(id)
	local b = { id = id, enConstruction = true }
	botsParId[id] = b
	task.spawn(function()
		local m = construireModele(id)
		if not m then
			if botsParId[id] == b then botsParId[id] = nil end
			return
		end
		if botsParId[id] ~= b or not encoreVoulu(id) then
			m:Destroy()
			if botsParId[id] == b then botsParId[id] = nil end
			return
		end
		local joueursPos = positionsJoueursLobby()
		local c = choisirCandidat(nil, 0, math.huge, 24, b, joueursPos) or choisirCandidat(nil, 0, math.huge, nil, b, joueursPos)
			or candidats[math.random(1, math.max(1, #candidats))]
		if not c then
			m:Destroy()
			if botsParId[id] == b then botsParId[id] = nil end
			return
		end
		local R = PA.REGLAGES
		m.Name = id.nom
		pcall(function() m.ModelStreamingMode = Enum.ModelStreamingMode.Atomic end)
		local hum = m:FindFirstChildOfClass("Humanoid")
		local hrp = m:FindFirstChild("HumanoidRootPart")
		if not (hum and hrp) then m:Destroy() botsParId[id] = nil return end
		hum.DisplayName = id.nom
		hum.WalkSpeed = R.VITESSE_MIN + math.random() * (R.VITESSE_MAX - R.VITESSE_MIN)
		hum.BreakJointsOnDeath = false
		for _, st in ipairs({ Enum.HumanoidStateType.Seated, Enum.HumanoidStateType.Climbing, Enum.HumanoidStateType.Swimming,
			Enum.HumanoidStateType.FallingDown, Enum.HumanoidStateType.Ragdoll }) do
			pcall(function() hum:SetStateEnabled(st, false) end)
		end
		for _, d in ipairs(m:GetDescendants()) do
			if d:IsA("BasePart") then d.CollisionGroup = GROUPE_BOTS end
		end
		m.DescendantAdded:Connect(function(d)
			if d:IsA("BasePart") then d.CollisionGroup = GROUPE_BOTS end
		end)
		local att = Instance.new("Attachment")
		att.Name = "LobbyRegard"
		att.Parent = hrp
		local ao = Instance.new("AlignOrientation")
		ao.Mode = Enum.OrientationAlignmentMode.OneAttachment
		ao.Attachment0 = att
		ao.MaxTorque = math.huge
		ao.Responsiveness = 10
		ao.Enabled = false
		ao.Parent = hrp
		-- dos au centre (il sort de la zone d'apparition)
		local p = c.pos + Vector3.new(0, 3, 0)
		local dehors = plat(c.pos - base.Position)
		local cf = dehors.Magnitude > 0.5 and CFrame.lookAt(p, p + dehors) or CFrame.new(p)
		m:PivotTo(cf)
		m.Parent = dossierLobbyBots
		pcall(function() hrp:SetNetworkOwner(nil) end)
		local animator = hum:FindFirstChildOfClass("Animator")
		if not animator then
			animator = Instance.new("Animator")
			animator.Parent = hum
		end
		b.anims = {
			idle = chargerAnim(animator, ANIMS.idle, Enum.AnimationPriority.Idle),
			marche = chargerAnim(animator, ANIMS.marche, Enum.AnimationPriority.Movement),
			salut = chargerAnim(animator, ANIMS.salut, Enum.AnimationPriority.Action),
		}
		if b.anims.idle then b.anims.idle:Play() end
		local marcheJoue = false
		hum.Running:Connect(function(v)
			local piste = b.anims.marche
			if not piste then return end
			if v > 0.6 then
				if not marcheJoue then
					marcheJoue = true
					piste:Play(0.2)
				end
				piste:AdjustSpeed(math.clamp(v / 9, 0.7, 1.4))
			elseif marcheJoue then
				marcheJoue = false
				piste:Stop(0.25)
			end
		end)
		b.modele, b.hum, b.hrp, b.ao = m, hum, hrp, ao
		b.etat = "pause"
		-- (2026-12-19, demande du user : « dès le respawn ils bougent ») il se met en marche tout de suite (avant : 0,3 à
		-- 2,8 s planté là à son apparition)
		b.finPause = os.clock()
		b.bloque = 0
		b.enConstruction = nil
	end)
end

-- une identité de plus (pseudo jamais pris par un joueur présent ni par un autre bot)
local function nouvelleIdentite()
	local pris = {}
	for _, j in ipairs(Players:GetPlayers()) do
		pris[string.lower(j.Name)] = true
		pris[string.lower(j.DisplayName)] = true
	end
	for _, id in ipairs(roster) do pris[string.lower(id.nom)] = true end
	return ctx.creerIdentiteBot(#roster + 1, pris, {})
end

-- (2026-12-23) pseudos des bots du moment, au lobby comme en match (attribut « BotsServeur », lu par LobbyCommun.botsServeur) :
-- tableau des joueurs du lobby et profil des bots
local nomsPublies = ""
local function publierNoms()
	local noms = {}
	for i, id in ipairs(roster) do noms[i] = id.nom end
	local t = table.concat(noms, ",")
	if t == nomsPublies then return end
	nomsPublies = t
	ReplicatedStorage:SetAttribute("BotsServeur", t)
end

-- marcher compte comme une activité (tenir une seule touche ou le joystick n'envoie qu'un « Actif » au début)
local function noterMouvements(now)
	for _, j in ipairs(Players:GetPlayers()) do
		local perso = j.Character
		local hum = perso and perso:FindFirstChildOfClass("Humanoid")
		local hrp = perso and perso:FindFirstChild("HumanoidRootPart")
		if hum and hrp and (hum.MoveDirection.Magnitude > 0.1 or plat(hrp.AssemblyLinearVelocity).Magnitude > 3) then
			activite[j] = now
		end
	end
end

local function tickBots()
	local R = PA.REGLAGES
	local now = os.clock()
	noterMouvements(now)
	local pretsLobby = base ~= nil and #candidats > 0 and R.BOTS_LOBBY and phaseLobby()
	local cible = pretsLobby and nbCible() or 0
	if cible == 0 then
		if next(botsParId) ~= nil then retirerTousLesBots() end
		if pretsLobby then table.clear(roster) end -- (2026-12-24) que de vrais joueurs : plus aucun pseudo de bot au tableau
		return
	end
	-- pas d'arrivée / de départ de bot dans les dernières secondes avant le départ
	local fin = tonumber(ReplicatedStorage:GetAttribute("Fin")) or 0
	local gele = ctx.manche.etat == "Vote" and fin > 0 and (fin - workspace:GetServerTimeNow()) < R.GEL_BOTS_AVANT_DEPART
	local joueursPos = positionsJoueursLobby()
	if not gele and now >= prochainAjustement then
		if #roster > cible then
			-- un joueur est arrivé : le bot le plus loin des joueurs s'en va (et ne revient pas)
			local pire, dPire, iPire = nil, -1, nil
			for i, id in ipairs(roster) do
				local b = botsParId[id]
				local d = math.huge
				if b and b.hrp then
					d = math.huge
					for _, p in ipairs(joueursPos) do d = math.min(d, distPlat(p, b.hrp.Position)) end
				end
				if d > dPire then pire, dPire, iPire = id, d, i end
			end
			if iPire then
				table.remove(roster, iPire)
				retirerBot(pire, true)
			end
			prochainAjustement = now + 0.5
		else
			while #roster < cible do table.insert(roster, nouvelleIdentite()) end
			for i = 1, cible do
				local id = roster[i]
				if not botsParId[id] then
					apparaitreAuLobby(id)
					prochainAjustement = now + 0.2
					break
				end
			end
		end
	end
	for id, b in pairs(botsParId) do
		if not b.enConstruction then
			if not (b.modele and b.modele.Parent and b.hrp and b.hrp.Parent and b.hum and b.hum.Health > 0) then
				retirerBot(id, false)
			else
				majBot(b, now, joueursPos)
			end
		end
	end
end

---------------------------------------------------------------------------
-- 8 PLACES, BOTS COMPRIS (2026-12-24, demande du user)
---------------------------------------------------------------------------
-- numéro (dans roster) du bot qui laisse sa place en plein match, ou nil (attendre un peu) : d'abord un bot mort (il ne
-- réapparaît pas), sinon un bot qu'aucun joueur ne voit ; à égalité, celui qui a le moins de kills
local function choisirPartant(attente)
	local scores, tetes, yeux = ctx.scores() or {}, {}, {}
	for m, f in pairs(ctx.combattants()) do
		local tete = not f.mort and m:FindFirstChild("Head")
		if tete and f.bot then
			tetes[f.bot] = tete.Position
		elseif tete and f.joueur then
			table.insert(yeux, tete.Position)
		end
	end
	local choix, note = nil, math.huge
	for i, id in ipairs(roster) do
		local s, tete, vu = scores[id.cle], tetes[id], false
		if tete then
			for _, p in ipairs(yeux) do vu = vu or ctx.ligneLibre(p, tete) end
		end
		if not vu or attente >= PA.REGLAGES.BOT_VU_MAX then
			local n = (s and s.kills or 0) + (tete and 100 or 0) + (vu and 1000 or 0)
			if n < note then choix, note = i, n end
		end
	end
	return choix
end

-- pendant un match : joueurs du serveur + bots = 8 (un seul bot à la fois, à chaque passage)
local function tickMatch()
	local ecart = ctx.manche.etat == "Match" and #roster - nbCible() or 0
	if ecart == 0 then
		ecartDepuis = nil
		return
	end
	local now = os.clock()
	ecartDepuis = ecartDepuis or now
	if ecart > 0 then
		local i = choisirPartant(now - ecartDepuis)
		if not i then return end
		ctx.retirerBotMatch(table.remove(roster, i))
	else
		local fin = tonumber(ReplicatedStorage:GetAttribute("Fin")) or 0
		if now - ecartDepuis < PA.REGLAGES.BOT_RETOUR then return end
		if fin > 0 and fin - workspace:GetServerTimeNow() < PA.REGLAGES.REJOINDRE_FIN_MIN then return end
		local id = nouvelleIdentite()
		nbRemplacants += 1
		id.cle = "R" .. nbRemplacants -- (jamais la clé « B1 »... d'un bot du départ)
		table.insert(roster, id)
		task.spawn(ctx.apparaitreBot, id)
	end
	ecartDepuis = nil
end

-- pas de place pour lui : vers un autre serveur public (au plus RENVOIS_MAX fois de suite), sinon un message clair
local function renvoyer(joueur)
	joueur:SetAttribute("ServeurPlein", true) -- (statistiques : il n'a pas quitté le jeu)
	local ok, infos = pcall(function() return joueur:GetJoinData().TeleportData end)
	local n = ok and type(infos) == "table" and tonumber(infos.serveurPlein) or 0
	if n < PA.REGLAGES.RENVOIS_MAX then
		local options = Instance.new("TeleportOptions")
		options:SetTeleportData({ serveurPlein = n + 1 })
		for _ = 1, 2 do
			local parti, err = pcall(function() TeleportService:TeleportAsync(game.PlaceId, { joueur }, options) end)
			if not parti then warn("[PARTIE AUTO] serveur plein, envoi raté : " .. tostring(err)) end
			for _ = 1, parti and 20 or 3 do
				if not joueur.Parent then return end
				task.wait(1)
			end
		end
	end
	if joueur.Parent then joueur:Kick("This server is full (" .. places() .. " / " .. places() .. "). Join again to get another server!") end
end

-- appelé par ArenaServer à l'arrivée d'un joueur, avant tout le reste : true = pas de place, il est envoyé ailleurs
function PA.accueillir(joueur)
	if not actifServeur then return false end
	local n = 0
	for j in pairs(admis) do
		if j.Parent then n += 1 end
	end
	if n < places() or ctx.CONFIG.ADMIN.role(joueur) == "OWNER" then
		admis[joueur] = true
		return false
	end
	task.spawn(renvoyer, joueur)
	return true
end

---------------------------------------------------------------------------
-- DÉROULÉ (appelé par la boucle des parties d'ArenaServer)
---------------------------------------------------------------------------
function PA.actif()
	return actifServeur
end

-- nombre de bots du match qui commence (nil = pas de partie automatique ici : ArenaServer compte lui-même)
function PA.nbBots()
	return actifServeur and nbCible() or nil
end

-- attend au moins `minimumPrets()` joueurs vraiment chargés (Presence == Connected) avec un perso
function PA.attendreJoueurs()
	departEnCours = false
	local mini = math.max(1, ctx.minimumPrets())
	while true do
		local n = 0
		for _, j in ipairs(Players:GetPlayers()) do
			if connecte(j) and j.Character then n += 1 end
		end
		if n >= mini then return end
		if ctx.manche.etat ~= "Attente" then ctx.definirEtat("Attente") end
		task.wait(0.5)
	end
end

-- surveille les joueurs différés : chacun part dès qu'il est libre (match de ce départ seulement)
local function surveillerDifferes()
	local manche = ctx.manche
	local t0 = os.clock()
	while manche.etat ~= "Match" and os.clock() - t0 < 15 do task.wait(0.1) end
	local numero = manche.numero
	while manche.etat == "Match" and manche.numero == numero and next(differes) ~= nil do
		task.wait(0.5)
		local fin = tonumber(ReplicatedStorage:GetAttribute("Fin")) or 0
		local reste = (fin > 0) and (fin - workspace:GetServerTimeNow()) or math.huge
		for j in pairs(differes) do
			local fini = false
			if not j.Parent or j:GetAttribute("EnArene") == true or j:GetAttribute("Pret") == true then
				fini = true -- parti, ou déjà entré tout seul (JOIN MATCH / portail)
			elseif reste < PA.REGLAGES.REJOINDRE_FIN_MIN then
				fini = true -- trop tard : il partira au prochain match
			elseif statut(j) == "ok" then
				fini = true
				j:SetAttribute("Pret", true)
				ctx.joueursPrets()
				task.spawn(ctx.faireApparaitre, j)
			end
			if fini then
				differes[j] = nil
				if j.Parent then j:SetAttribute("DepartDiffere", nil) end
			end
		end
	end
	for j in pairs(differes) do
		if j.Parent then j:SetAttribute("DepartDiffere", nil) end
	end
	differes = {}
end

-- le départ : les joueurs libres sont inscrits (Pret = true : demarrerMatch les envoie), les occupés suivront
function PA.depart()
	departEnCours = true
	retirerTousLesBots()
	while #roster > nbCible() do table.remove(roster) end -- (un joueur arrivé dans les dernières secondes)
	local env, dif = trier()
	differes = {}
	for _, j in ipairs(dif) do
		differes[j] = true
		j:SetAttribute("DepartDiffere", true)
	end
	for _, j in ipairs(env) do
		j:SetAttribute("PartirVite", nil)
		j:SetAttribute("Pret", true)
	end
	ctx.joueursPrets()
	task.spawn(surveillerDifferes)
end

-- temps au lobby (état « Vote ») : compte à rebours + vote ; rend true au moment du départ (false = plus personne)
function PA.phaseLobby()
	local R = PA.REGLAGES
	local manche = ctx.manche
	departEnCours = false
	for _, j in ipairs(Players:GetPlayers()) do j:SetAttribute("PartirVite", nil) end
	ReplicatedStorage:SetAttribute("DepartRetenu", nil)
	ctx.definirEtat("Vote", R.DUREE_LOBBY)
	local debut = os.clock()
	local fin = debut + R.DUREE_LOBBY
	local retenueDepuis = nil
	local function publierFin(duree)
		ReplicatedStorage:SetAttribute("Fin", workspace:GetServerTimeNow() + duree)
	end
	-- (2026-12-19) les bots du lobby votent, chacun à un moment au hasard du compte à rebours
	local planVotes = {} -- [identité du bot] = os.clock() de son vote, ou false (ne vote pas / a voté)
	local function voterBots()
		if not (R.VOTE_BOTS and ctx.voterBot and fin) then return end
		local now = os.clock()
		for id, b in pairs(botsParId) do
			if planVotes[id] == nil and not b.enConstruction then
				if math.random() < R.VOTE_BOTS_CHANCE then
					local reste = fin - now
					planVotes[id] = now + 1.5 + math.random() * math.max(0.5, reste - 6)
				else
					planVotes[id] = false
				end
			elseif planVotes[id] and now >= planVotes[id] then
				planVotes[id] = false
				local c = ctx.comptesVotes and ctx.comptesVotes() or { 0, 0 }
				local a, b2 = tonumber(c[1]) or 0, tonumber(c[2]) or 0
				local choix = math.random(1, 2)
				if a ~= b2 and math.random() < R.VOTE_BOTS_SUIVRE then choix = (a > b2) and 1 or 2 end
				pcall(ctx.voterBot, id, choix)
			end
		end
	end
	while true do
		task.wait(0.25)
		if #Players:GetPlayers() == 0 then
			ReplicatedStorage:SetAttribute("DepartRetenu", nil)
			return false
		end
		-- (panneau admin F2, rangée admin du vote, MODE_TESTEUR) map choisie : on y va (après 2 s de lobby au moins)
		if manche.choixAdmin and os.clock() - debut >= R.LOBBY_MIN_ADMIN then break end
		voterBots()
		local env, dif = trier()
		if fin then
			-- (2026-12-19) raccourci : tous les joueurs PRÉSENTS ont appuyé sur PLAY NOW (voter ne suffit pas)
			if fin - os.clock() > R.DUREE_RACCOURCI + 0.5 and tousPrets(R.VOTE_POUR_PARTIR and presents() or env) then
				fin = os.clock() + R.DUREE_RACCOURCI
				publierFin(R.DUREE_RACCOURCI)
			end
			if os.clock() >= fin then
				-- (2026-12-19) la partie se lance même si personne n'a voté (ceux qui n'ont pas voté restent au lobby)
				if #env > 0 or R.VOTE_POUR_PARTIR then break end
				-- personne ne peut partir (tous occupés, absents ou en chargement) : départ retenu
				fin, retenueDepuis = nil, os.clock()
				ReplicatedStorage:SetAttribute("DepartRetenu", true)
				ReplicatedStorage:SetAttribute("Fin", 0)
			end
		elseif #env > 0 then
			fin, retenueDepuis = os.clock() + R.DUREE_REPRISE, nil
			ReplicatedStorage:SetAttribute("DepartRetenu", nil)
			publierFin(R.DUREE_REPRISE)
		elseif #dif > 0 and os.clock() - retenueDepuis >= R.ATTENTE_OCCUPES_MAX then
			break -- ils suivront dès qu'ils auront fini
		end
	end
	ReplicatedStorage:SetAttribute("DepartRetenu", nil)
	PA.depart()
	return true
end

-- identité du i-ème bot du match (appelé par demarrerMatch) : LES MÊMES bots que ceux du lobby
function PA.identiteBot(i, pris, avatarsPris)
	if not actifServeur then return ctx.creerIdentiteBot(i, pris, avatarsPris) end
	local id = roster[i]
	if not id then
		id = ctx.creerIdentiteBot(i, pris, avatarsPris)
		roster[i] = id
	else
		if pris[string.lower(id.nom)] then
			-- un joueur arrivé entre-temps porte ce pseudo : le bot en change (très rare)
			id.nom = ctx.creerIdentiteBot(i, pris, avatarsPris).nom
		end
		-- skin de BASE retiré au sort à chaque partie (comme avant : jamais de skin de caisse / Hollyquill / Wyrmfire / couleur)
		id.skin = ctx.creerIdentiteBot(i, {}, {}).skin
	end
	id.cle = "B" .. i
	return id
end

-- après retourMenu (boucle des parties) : tout le monde est au lobby, plus personne n'est inscrit ; les bots reviennent
function PA.retourLobby()
	if not actifServeur then return end
	departEnCours = false
	for j in pairs(differes) do
		if j.Parent then j:SetAttribute("DepartDiffere", nil) end
	end
	differes = {}
	for _, j in ipairs(Players:GetPlayers()) do
		j:SetAttribute("PartirVite", nil)
		if j:GetAttribute("Pret") == true then j:SetAttribute("Pret", false) end
	end
	ctx.joueursPrets()
	local cible = nbCible()
	while #roster > cible do table.remove(roster) end
	prochainAjustement = 0
end

-- PLAY / LOBBY (remote Jouer) : true = traité ici (ArenaServer n'en fait rien de plus)
function PA.surJouer(joueur, pret)
	local manche = ctx and ctx.manche
	if not manche then return false end
	activite[joueur] = os.clock()
	if manche.etat == "Fin" then
		-- pendant la fin (cinématique) personne ne quitte l'arène ni n'y entre
		if actifServeur then return true end
		return (not pret) and joueur:GetAttribute("EnArene") == true
	end
	if not actifServeur then return false end
	if manche.etat == "Match" then
		if pret and differes[joueur] then
			differes[joueur] = nil
			joueur:SetAttribute("DepartDiffere", nil)
		end
		return false -- JOIN MATCH / portail / bouton LOBBY : comme avant
	end
	-- au lobby (compte à rebours) : PLAY NOW = prêt à partir (pas d'annulation : le départ est automatique)
	if pret and manche.etat == "Vote" and joueur:GetAttribute("PartirVite") ~= true then
		joueur:SetAttribute("PartirVite", true)
	end
	return true
end

-- le podium du lobby ne montre que les VRAIS joueurs (les bots se promènent au lobby : pas deux fois le même)
function PA.sansBots(liste)
	if type(liste) ~= "table" then return liste end
	local l = {}
	for _, e in ipairs(liste) do
		if not e.bot then table.insert(l, e) end
	end
	return l
end

---------------------------------------------------------------------------
-- FIN DE MATCH : cinématique (autre agent) puis retour au lobby (voir INTERFACE_FIN.md)
---------------------------------------------------------------------------
local function construireInfos(manche, classement)
	local carte = manche.carte
	local scores = ctx.scores() or {}
	local persos = {}
	for _, m in ipairs(ctx.dossierBots:GetChildren()) do
		if m:IsA("Model") then persos[m.Name] = m end
	end
	local joueursParCle = {}
	for _, j in ipairs(Players:GetPlayers()) do
		joueursParCle["J" .. j.UserId] = j
		if j:GetAttribute("EnArene") == true and j.Character then persos[j.DisplayName] = j.Character end
	end
	local liste = {}
	for i, e in ipairs(classement) do
		local s = scores[e.cle] or {}
		local j = joueursParCle[e.cle]
		local idBot = s.idBot
		table.insert(liste, {
			place = i, cle = e.cle, nom = e.nom, estBot = e.bot == true,
			joueur = (not e.bot) and j or nil, userId = e.userId,
			bot = e.bot and persos[e.nom] or nil,
			modeleBase = (e.bot and idBot) and idBot.modeleBase or nil,
			kills = e.kills or 0, morts = e.morts or 0,
			meilleureSerie = s.meilleure or 0, serieEnCours = s.serie or 0,
		})
	end
	local egalite
	local a, b = classement[1], classement[2]
	if a and b and (a.kills or 0) > 0 and a.kills == b.kills then
		egalite = (a.morts ~= b.morts) and "morts" or "premier"
	end
	return {
		carte = carte and carte.dossier or nil, nomCarte = carte and carte.nom or "", idCarte = carte and carte.id or nil,
		origine = carte and carte.origine or nil, demi = carte and carte.demi or nil, spawns = carte and carte.spawns or nil,
		classement = liste, personnages = persos, egalite = egalite,
		duel = (ctx.classe and ctx.classe.estServeurClasse) and true or nil,
	}
end

-- appelé juste après finirMatch() (état « Fin ») ; rend la main quand la scène est finie (ou CONFIG.DUREE_FIN)
function PA.finDeMatch(m)
	local manche = m or ctx.manche
	local dureeFin = ctx.CONFIG.DUREE_FIN
	local classement = manche.classement
	manche.classement = nil
	local mod = ServerScriptService:FindFirstChild("CinematiqueFinServeur")
	if not (classement and mod and mod:IsA("ModuleScript")) then
		task.wait(dureeFin)
		return
	end
	local okC, C = pcall(require, mod)
	if not okC or type(C) ~= "table" or type(C.jouer) ~= "function" then
		if not okC then warn("[PARTIE AUTO] CinematiqueFinServeur : " .. tostring(C)) end
		task.wait(dureeFin)
		return
	end
	local okI, infos = pcall(construireInfos, manche, classement)
	if not okI then
		warn("[PARTIE AUTO] infos de fin : " .. tostring(infos))
		task.wait(dureeFin)
		return
	end
	local ok2, duree = pcall(C.jouer, infos)
	if not ok2 then warn("[PARTIE AUTO] CinematiqueFinServeur.jouer : " .. tostring(duree)) end
	duree = ok2 and tonumber(duree) or 0
	if not duree or duree <= 0 then
		task.wait(dureeFin)
		return
	end
	-- le chrono « Fin » suit la scène
	ReplicatedStorage:SetAttribute("Fin", workspace:GetServerTimeNow() + duree)
	local t0 = os.clock()
	if type(C.attendreFin) ~= "function" then
		task.wait(duree)
		return
	end
	local fini = false
	task.spawn(function()
		local ok3, err = pcall(C.attendreFin, duree)
		if not ok3 then
			warn("[PARTIE AUTO] CinematiqueFinServeur.attendreFin : " .. tostring(err))
			local reste = duree - (os.clock() - t0)
			if reste > 0 then task.wait(reste) end
		end
		fini = true
	end)
	-- garde-fou : jamais plus de duree + 5 s
	while not fini and os.clock() - t0 < duree + 5 do task.wait(0.1) end
end

---------------------------------------------------------------------------
-- BRANCHEMENT (depuis le bloc des modules du lobby d'ArenaServer, après LobbyMonde.init)
---------------------------------------------------------------------------
local function initInterne()
	local estClasse = ctx.classe and ctx.classe.estServeurClasse
	actifServeur = PA.REGLAGES.ACTIF == true and not estClasse and ctx.monde ~= nil and ctx.monde.installe == true
	ReplicatedStorage:SetAttribute("PartieAuto", actifServeur)
	if not actifServeur then return end

	remote = ctx.dossierRemotes:FindFirstChild("PartieAuto")
	if not remote then
		remote = Instance.new("RemoteEvent")
		remote.Name = "PartieAuto"
		remote.Parent = ctx.dossierRemotes
	end
	remote.OnServerEvent:Connect(function(joueur, action, valeur)
		local s = math.floor(os.clock())
		local c = compteMsg[joueur]
		if not c or c.s ~= s then
			c = { s = s, n = 0 }
			compteMsg[joueur] = c
		end
		c.n += 1
		if c.n > 10 then return end
		if action == "occupe" then occupe[joueur] = (valeur == true) or nil end
	end)
	-- activité (AFK) : le client envoie déjà « Actif » à chaque touche, au lobby comme en match
	ctx.R.Actif.OnServerEvent:Connect(function(joueur) activite[joueur] = os.clock() end)

	pcall(preparerGroupes)
	local function surJoueur(joueur)
		activite[joueur] = os.clock()
		joueur.CharacterAdded:Connect(function(perso) pcall(suivrePerso, joueur, perso) end)
		if joueur.Character then pcall(suivrePerso, joueur, joueur.Character) end
	end
	Players.PlayerAdded:Connect(surJoueur)
	for _, j in ipairs(Players:GetPlayers()) do surJoueur(j) end
	Players.PlayerRemoving:Connect(function(joueur)
		activite[joueur], occupe[joueur], compteMsg[joueur], differes[joueur], admis[joueur] = nil, nil, nil, nil, nil
	end)

	dossierLobbyBots = workspace:FindFirstChild("LobbyBots") or Instance.new("Folder")
	dossierLobbyBots.Name = "LobbyBots"
	dossierLobbyBots.Parent = workspace
	task.spawn(function()
		task.wait(1) -- le lobby vient d'être posé dans le monde (LobbyMonde.init)
		local ok, err = pcall(calculerCandidats)
		if not ok then warn("[PARTIE AUTO] points du lobby : " .. tostring(err)) end
		while true do
			task.wait(0.2)
			local ok2, err2 = pcall(tickBots)
			local ok3, err3 = pcall(tickMatch)
			publierNoms()
			if not (ok2 and ok3) then
				warn("[PARTIE AUTO] bots : " .. tostring(not ok2 and err2 or err3))
				task.wait(1)
			end
		end
	end)
end

-- contexte donné par ArenaServer : CONFIG, R, dossierRemotes, manche, dossierBots, classe, monde, scores(), combattants(),
-- creerIdentiteBot, faireApparaitre, joueursPrets, definirEtat, minimumPrets. Une erreur ici = l'ancien déroulé.
function PA.init(contexte)
	ctx = contexte
	local ok, err = pcall(initInterne)
	if not ok then
		warn("[PARTIE AUTO] init en erreur, déroulé d'avant (PLAY + vote) : " .. tostring(err))
		actifServeur = false
		ReplicatedStorage:SetAttribute("PartieAuto", false)
	end
end

-- (Studio, barre de commande) état rapide : require(game.ServerScriptService.PartieAuto).etat()
function PA.etat()
	local n = 0
	for _ in pairs(botsParId) do n += 1 end
	local occ, dif = {}, {}
	for j in pairs(occupe) do table.insert(occ, j.Name) end
	for j in pairs(differes) do table.insert(dif, j.Name) end
	return {
		actif = actifServeur, etat = ctx and ctx.manche.etat, botsLobby = n, roster = #roster, cible = nbCible(),
		candidats = #candidats, zones = #zones, occupes = occ, differes = dif, departEnCours = departEnCours,
	}
end

return PA
