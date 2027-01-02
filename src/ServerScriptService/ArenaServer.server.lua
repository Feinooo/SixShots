--[[
	SIX SHOTS — SERVEUR
	Script à mettre dans ServerScriptService.

	Match à mort en chacun pour soi (Sheriff = revolver 6 coups + couteau).
	- 6 petites maps construites par ce script ; avant chaque match, 2 maps sont
	  tirées au hasard et les joueurs votent.
	- Les joueurs restent dans le menu tant qu'ils n'ont pas cliqué sur JOUER.
	- Pièces, XP, niveaux, skins, réglages et touches sauvegardés.
	- Top 100 : kills, meilleure série de kills, meilleure série de victoires.
	Tous les réglages sont en haut (CONFIG, SKINS).
]]

local Players = game:GetService("Players")
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local DataStoreService = game:GetService("DataStoreService")
local HttpService = game:GetService("HttpService")
local Lighting = game:GetService("Lighting")
local RunService = game:GetService("RunService")
local Debris = game:GetService("Debris")
local TweenService = game:GetService("TweenService")
local UserService = game:GetService("UserService")
local StarterPlayer = game:GetService("StarterPlayer")
local ServerStorage = game:GetService("ServerStorage")
local CollectionService = game:GetService("CollectionService")

-- pas de régénération de vie : un Script VIDE nommé « Health » dans StarterCharacterScripts
-- remplace celui de Roblox (qui rend 1 % de vie par seconde)
do
	local scs = StarterPlayer:FindFirstChildOfClass("StarterCharacterScripts")
	if scs and not scs:FindFirstChild("Health") then
		local vide = Instance.new("Script")
		vide.Name = "Health"
		vide.Parent = scs
	end
end

---------------------------------------------------------------------------
-- RÉGLAGES
---------------------------------------------------------------------------
local CONFIG = {
	NOM_JEU = "SIXSHOT REVOLVERS", -- (2026-12-11) même nom que la page Roblox « SixShot Revolvers » (avant : SIX SHOTS)
	DATASTORE = "SixShots_Joueurs_v2",
	NETTOYER = true,             -- supprime la Baseplate et la SpawnLocation du modèle de base

	JOUEURS_MIN = 2,             -- joueurs prêts nécessaires SANS bots
	REMPLIR_AVEC_BOTS = 8,       -- complète avec des bots jusqu'à ce nombre de combattants (0 = pas de bots) ; 8 par game depuis le 2026-12-05
	DUREE_VOTE = 15,
	DUREE_MATCH = 240,           -- 2026-12-09 (demande du user) : une game dure EXACTEMENT 4 minutes (0 = pas de chrono)
	DUREE_FIN = 10,
	KILLS_VICTOIRE = 0,          -- 0 = pas de fin aux kills (12-05 -> 12-09 : le 1er à 40 gagnait) ; au bout du chrono, le plus de kills gagne

	PV = 100,
	VITESSE = 21,                -- vitesse de marche (19 -> 21 : plus nerveux, façon Arène des revolvers) (pas de course ; le client gère visée, accroupi, glissade)
	REAPPARITION = 10,           -- secondes de spectateur après la mort, puis on RÉAPPARAÎT dans le match (2026-12-07 ; avant : retour au lobby). Espace = tout de suite
	AFK = 30,                    -- 30 s sans toucher une touche (clavier, souris, écran tactile, manette) en match = retour au lobby
	SPAWN_LIBRE = 25,            -- un spawn est « libre » si aucun perso (joueur, bot, mort récent) n'est à moins de 25 studs
	REAPPARITION_BOT = 3,
	PROTECTION = 2,              -- invincible à l'apparition (annulé dès qu'on tire)
	IMAGE_BOUCLIER = "rbxassetid://132117145942717", -- icône du bouclier d'apparition : CARTOON bleu uni = même bleu que le contour d'apparition (40,150,255), gros contour noir, plus de rebord gris (decal 128482489229241)
	SOIN_KILL = 20,

	-- Arène des revolvers (clips du 2026-12-04) : un tir au corps ou au bras = 100 = kill en UN tir, comme la tête
	SHERIFF = { TETE = 667, CORPS = 100, MEMBRE = 100, BALLES = 6, CADENCE = 0.42, RECHARGE = 2.0, PORTEE = 600 },
	-- COUTEAU (refait le 2026-12-09 soir, le user : « la portée est un peu bizarre », « toucher exactement à la distance
	-- où il devrait toucher », « ne pas manquer un coup alors que la lame traverse son personnage »).
	-- Avant : le serveur jugeait au CLIC, d'un centre de perso à l'autre, avec 3 zones de formes différentes (360° à
	-- 2,6, arc ±56° jusqu'à 7, bande de 2,8 jusqu'à 12,5), 9,5 studs de tolérance en hauteur et la MEILLEURE de 5
	-- positions de la cible (dont sa position serveur, en avance sur ce qu'on voit) : on tuait des gens trop loin et on
	-- en ratait d'autres que la lame traversait à l'écran (elle passe ~0,1 s APRÈS le clic).
	-- Maintenant (comme le Sheriff) : c'est le CLIENT qui décide, pendant que la lame traverse l'écran (FENETRES), contre
	-- la silhouette qu'il voit ; le serveur vérifie (R.CouteauTouche). UNE seule zone, mesurée de l'ŒIL jusqu'au
	-- point le plus proche du CORPS (pas d'un centre à l'autre) :
	--  PORTEE     : distance max œil -> corps (studs). 8 = ~9 studs d'un centre à l'autre (Arène des revolvers : 9,5)
	--  RAYON      : bots : demi-largeur de la bande autour de leur regard ; joueurs : tolérance de la vérification
	--  PRES / ANGLE_PRES : corps collé (moins de PRES studs) : touché dans un cône de ±ANGLE_PRES° autour du regard
	--  LAME / FENETRES : (2026-12-10, clips du user : « la range du couteau est bizarre ») le touché suit la LAME À
	--               L'ÉCRAN : chaque image, des rayons partent de l'œil à travers la lame (pointe, milieu, garde, et
	--               entre deux images), épaisseur LAME studs, jusqu'à PORTEE. Avant : un couloir de 1,5 stud autour du
	--               viseur, testé de 0,04 à 0,17 s : le 2e coup balaie la moitié DROITE de l'écran de 0,17 à 0,44 s
	--               (mesuré en jeu) et ne touchait jamais là, ni sur les côtés, même quand la lame traversait le perso.
	--               FENETRES[n] = moments du coup n (s après le clic) où la lame balaie l'écran (mesurés en jeu,
	--               coup figé pas à pas) : coup 1 haut-droite -> bas-gauche, coup 2 bas-gauche -> bas-droite.
	--  VERIF_VUE  : (serveur) écart max entre la position vue par l'attaquant et l'historique de la cible (studs)
	--  VERIF_ANGLE: (serveur) écart max entre le rayon du touché et le regard au clic (degrés : la lame va jusqu'à ~55°
	--               du viseur, plus ce qu'on tourne pendant le coup)
	--  BARIL_*    : coup de couteau sur un baril (barrel-jump) : réglages d'avant, inchangés
	--  CADENCE    : délai minimal entre deux coups (s)
	--  JOUEUR     : (2026-12-10, 3e clip du user : « règle la range du couteau ») zone des JOUEURS. Relevé sur son clip :
	--               la lame seule ratait un adversaire pile dans le viseur à 5-9 studs (lame passée juste sous lui à
	--               l'écran), celui qui saute sur nous / nous passe par-dessus, et celui qui arrive au contact juste
	--               après la lame. En plus de la lame, le client touche donc ce qu'on VISE, comme un FPS compétitif :
	--               PORTEE = distance max œil -> corps ; VISEE = rayon du couloir autour du viseur ; PRES / ANGLE_PRES =
	--               cône large de près ; COLLE = tout autour (sauf dans le dos) ; DUREE = le viseur compte de 0 à DUREE s
	--               après le clic. Les BOTS gardent PORTEE / RAYON / PRES / ANGLE_PRES ci-dessous (difficulté inchangée).
	COUTEAU = {
		DEGATS = 50, CADENCE = 0.48,
		PORTEE = 8.0, RAYON = 1.5, PRES = 3.5, ANGLE_PRES = 40,
		JOUEUR = { PORTEE = 10.5, VISEE = 1.8, PRES = 5.5, ANGLE_PRES = 70, COLLE = 2.5, DUREE = 0.30 }, -- (2026-12-10 nuit, le user : « augmente un peu la range du couteau » : PORTEE avant 9.0 ; les bots gardent 8.0)
		LAME = 0.6, FENETRES = { { 0.00, 0.19 }, { 0.06, 0.45 } }, VERIF_VUE = 5, VERIF_ANGLE = 110,
		BARIL_PORTEE = 13.5, BARIL_HAUTEUR = 16, BARIL_LARGEUR = 2.8,
		-- BOT : (2026-12-10 nuit, le user : « que les bots sortent le couteau de temps en temps au corps à corps »)
		--   SORTIR = distance (centre à centre) sous laquelle il peut sortir le couteau ; CHANCE = probabilité à chaque
		--   essai, un essai toutes les REESSAI s ; il le garde DUREE[1] à DUREE[2] s, ou le range si la cible passe
		--   au-delà de RANGER studs ; DELAI = temps pour le sortir avant le 1er coup ; FRAPPE = distance (centre à
		--   centre) d'un coup ; CADENCE = entre deux coups (s)
		BOT = { SORTIR = 9, CHANCE = 0.45, REESSAI = 1.5, DUREE = { 2.5, 4.0 }, RANGER = 14, DELAI = 0.35, FRAPPE = 6.5, CADENCE = 0.95 },
	},
	-- balles physiques (voir « BALLES PHYSIQUES ») : vitesse en studs/s, GRAVITE = part de workspace.Gravity, DUREE en s,
	-- RICOCHET_ANGLE en degrés (angle rasant max), PENETRATION = épaisseur × dureté que la balle peut traverser,
	-- FROLEMENT = distance (studs) à la tête sous laquelle une balle qui passe « frôle » un joueur
	BALLE = {
		VITESSE = 2500, GRAVITE = 0.15, DUREE = 0.5,
		RICOCHET_ANGLE = 12, RICOCHET_DURETE = 5, RICOCHETS_MAX = 2, PERTE_RICOCHET = 0.25,
		PENETRATION = 3, FROLEMENT = 5,
		-- BARILS (2026-12-09, synchro du son) : le baril saute BARIL_MECHE s après l'arrivée de la balle (« ting… BOUM » :
		-- l'impact et l'explosion s'entendent séparément, sans retard perçu) ; BARIL_CHAINE = délai entre deux barils
		-- voisins. Envoyés aux clients (CFG.balle) : la prédiction du tireur (ReplicatedStorage.ExplosionBaril) suit les mêmes.
		BARIL_MECHE = 0.07, BARIL_CHAINE = 0.16,
		DURETES = {
			Default = 5, Glass = 1, Fabric = 1, Cardboard = 1, Wood = 2, WoodPlanks = 2, Plywood = 2, Ice = 3,
			Plastic = 5, SmoothPlastic = 5, Neon = 5, Foil = 6, Concrete = 8, Brick = 8, Cobblestone = 8, Pavement = 8,
			Granite = 9, Marble = 9, Slate = 9, Rock = 9, Basalt = 9, CorrodedMetal = 9, Metal = 10, DiamondPlate = 10,
		},
	},

	PIECES_KILL = 10, PIECES_TETE = 5, PIECES_MATCH = 10, PIECES_VICTOIRE = 60, PIECES_NIVEAU = 25,
	XP_KILL = 20, XP_TETE = 10, XP_MATCH = 20, XP_VICTOIRE = 80,

	-- bots un peu plus faciles (2026-12-04) : visent moins bien, tirent moins vite, temps de réaction avant le 1er tir
	BOT = { VITESSE = 18, CADENCE = 2.4, PRECISION = 0.12, VUE = 120, TETE = 0.01, REACTION = 1.2, PORTEE = 60 }, -- 2026-12-11 (le user : « réaugmente un poil ») : avant 2.6 / 0.11 / 1.3 ; 2026-12-11 (le user : « un poil plus forts ») : avant 2.8 / 0.10 / 1.4 ; 2026-12-10 soir (le user : « un poil meilleurs ») : avant 3.0 / 0.09 / 1.5 ; 2026-12-07 réaugmenté encore un peu (avant 3.15 / 0.085 / 1.58) ; RÉGLAGE FINAL (le user : « réaugmente un petit et là c'est bon ») : entre 3.0 / 0.09 / 1.5 et 3.3 / 0.08 / 1.65 ; (5e fois, « niveau d'un joueur sur mobile » : avant 2.5 / 0.125 / vue 160 / 0.02 / 1.2 / portée 75) ; (4e fois : avant 2.3 / 0.14 / 0.025 / 1.1) ; (3e fois : avant 2.15 / 0.155 / 0.03 / 1.0) ; 2026-12-07 (2e fois, « encore un tout petit poil » : avant 2.0 / 0.17 / 0.95) ; 2026-12-07 (« trop abusé ») : bien plus faciles (avant 1.75 / 0.21 / 0.03 / 0.78) et PORTEE = au-delà de 75 studs le bot ne tire plus (il s'approche d'abord) ; 2026-12-06 nuit : avant 1.65 / 0.23 / 0.05 / 0.7 ; plus tôt le 2026-12-06 (avant 1.55 / 0.26 / 0.6) ; le 2026-12-05 (« trop de flicks ») : avant 0.3 / 0.07 / 0.45
	-- (2026-12-27, demande du user) BOTS PLUS DOUX PENDANT LE TOUT PREMIER MATCH d'un joueur, et SEULEMENT lui (LOBBY.DB). Tout
	-- est décidé par la CIBLE : ce que les bots font aux autres joueurs et entre eux reste réglé par BOT, juste au-dessus.
	-- (2026-12-28) PUIS ILS DURCISSENT PETIT À PETIT aux matchs 2 et 3 (avant : d'un coup, dès le 2e match). Une ligne par match :
	-- [1] il n'en a fini aucun, [2] il en a fini un, [3] deux ; à partir de trois matchs finis : BOT, comme tout le monde.
	--   TOUCHE     : chance qu'une balle de bot le touche de tout près (baisse avec la distance et ses mouvements)
	--   MONTEE     : (s) à chaque vie, cette chance monte doucement de 0 à TOUCHE
	--   APRES_MORT : elle est multipliée par ça à chacune de ses morts dans ce match, sans descendre sous x MINI
	--   CALME      : (s) après son bouclier d'apparition : les bots le voient, bougent, mais ne tirent pas encore sur lui
	--   ENTRE_TIRS : (s) au moins entre deux balles vers lui, TOUS les bots réunis (jamais 3 bots qui tirent ensemble)
	--   REACTION   : (s) au lieu de BOT.REACTION
	--   KILLS_MAX  : déjà plus de kills que ça à vie : il sait jouer, il passe tout de suite à la ligne d'après
	--   COUTEAU    : true = les bots peuvent sortir leur couteau contre lui
	BOT_DEBUTANT = {
		{ TOUCHE = 0.08, MONTEE = 20, APRES_MORT = 0.7, MINI = 0.4, CALME = 3, ENTRE_TIRS = 1.8, REACTION = 2, KILLS_MAX = 25 },
		{ TOUCHE = 0.14, MONTEE = 12, APRES_MORT = 0.8, MINI = 0.5, CALME = 2, ENTRE_TIRS = 1.3, REACTION = 1.7, KILLS_MAX = 50 },
		{ TOUCHE = 0.22, MONTEE = 6, APRES_MORT = 0.9, MINI = 0.65, CALME = 1, ENTRE_TIRS = 0.8, REACTION = 1.4, KILLS_MAX = 80, COUTEAU = true },
		ECART = { 3.6, 5.6 },  -- une balle ratée passe à côté (studs) : il l'entend siffler, elle ne le touche pas par hasard
	},

	PARC = Vector3.new(0, 400, -3000),   -- là où attendent les persos des joueurs qui sont dans le menu
	ESPACEMENT_CARTES = 1200,
	TEXTURE_GRILLE = "rbxassetid://104218525823534", -- quadrillage des maps arcade, traits fins ("" = pas de quadrillage)
	TAILLE_CARREAU = 4,                  -- taille d'un carré du quadrillage, en studs (traits ~0.16 stud)
	-- SURFACES façon Arène des revolvers (2026-12-08) : à la place du quadrillage, calques transparents faits à partir des
	-- vraies surfaces de Roblox (studs sur les dessus, treillis en losanges sur les côtés) ; voir quadriller.
	-- (nil = retour au quadrillage TEXTURE_GRILLE)
	SURFACES = { studs = "rbxassetid://90519024377885", losanges = "rbxassetid://90602027965186", transStuds = 0.42, transLosanges = 0.54 },
	CARTE_TEST = nil,                    -- map toujours proposée au vote (pour la tester) ; nil = vote normal
	                                     -- (2026-12-10, le user : « enlève Gridlock forcée au vote » -> nil)
	MAJ_CLASSEMENTS = 120,               -- secondes entre deux mises à jour des top 100

	-- MODE ADMIN (pour tester tranquillement) : en Studio tout le monde est admin, en jeu publié seulement ces UserId.
	-- Admin invincible = ne prend aucun dégât. Le bouton GOD MODE du panneau admin (F2) l'active / le coupe.
	-- TOUT_DEBLOQUE : les admins (Studio + IDS) peuvent équiper TOUS les skins gratuitement (rien n'est sauvegardé comme acheté)
	ADMIN = { IDS = { 1582569757 }, INVINCIBLE_EN_STUDIO = true, TOUT_DEBLOQUE = true },
	-- (2026-12-11) MODE TESTEUR (le user publie le jeu pour des testeurs : « mets tous les skins gratuits pour qu'ils
	-- puissent les tester, et la sélection de maps, n'importe laquelle ») : TOUS les joueurs peuvent équiper tous les
	-- skins du LOADOUT (rien n'est sauvegardé comme acheté : à false, chacun retrouve ses skins à lui) et ont les
	-- boutons de choix de map au-dessus du vote. Les autres outils admin (panneau F2, mannequins, pause des bots) restent admin.
	-- (2026-12-23) false : SORTIE DU JEU. À true, tout le monde a tous les skins gratuitement : ne plus le remettre en ligne.
	MODE_TESTEUR = false,

	-- (2026-12-10) SKIN DE DÉPART : celui des nouveaux joueurs et des bots, et le repli quand un skin est inconnu.
	-- Doit être une entrée de SKINS à prix 0 et niveau 1, en PREMIER dans SKINS.
	SKIN_DEPART = "Service",
	-- COUTEAU DE BASE (« Classic ») : l'apparence du couteau des skins qui n'ont pas de couteau à eux (tous sauf le
	-- bundle Hollyquill). (2026-12-12, LOBBY v4) c'était la fiche du camo « Stock », supprimé : ses valeurs sont
	-- recopiées ici À L'IDENTIQUE (le Classic ne doit pas changer d'un pixel : ne pas y toucher sans le user).
	COUTEAU_BASE = { id = "Classic", nom = "Classic", prix = 0, niveau = 1, corps = Color3.fromRGB(42, 44, 48), matCorps = "Metal",
		crosse = Color3.fromRGB(24, 24, 26), matCrosse = "SmoothPlastic", detail = Color3.fromRGB(140, 142, 148) },
}

-- (2026-12-11, mission LOBBY) LE LOBBY : catalogue commun (ReplicatedStorage.LobbyCommun : raretés, caisses, passe,
-- connexion, produits Robux, rangs) + modules serveur ServerScriptService.Economie (sauvegarde à verrou de session,
-- pièces, passe, caisses, limite des 100 Hollyquill, achats Robux) et ServerScriptService.Classe (mode classé),
-- + ServerScriptService.LobbyMonde (le lobby où l'on marche). UNE seule variable locale (le script est près de la
-- limite des 200 locales). Docs : docs/lobby/.
local LOBBY = {
	C = require(ReplicatedStorage:WaitForChild("LobbyCommun")),
	E = require(script.Parent:WaitForChild("Economie")),
	CL = require(script.Parent:WaitForChild("Classe")),
	M = require(script.Parent:WaitForChild("LobbyMonde")),
	A = require(script.Parent:WaitForChild("AdminLobby")), -- (2026-12-12, LOBBY v3) panneau admin
}
-- serveur de DUEL classé : pas de bots, premier à 7 kills (règles du jeu inchangées)
LOBBY.CL.configurer(CONFIG)
-- (2026-12-13, LOBBY v5, agent PODIUM) podium du lobby = les 3 meilleurs du dernier match (module facultatif
-- ServerScriptService.LobbyPodiumServeur ; absent ou en erreur : LOBBY.P = {} et rien ne change). Pas de local ici.
LOBBY.P = (function()
	local m = script.Parent:FindFirstChild("LobbyPodiumServeur")
	local ok, r = pcall(function() return m and require(m) end)
	return (ok and type(r) == "table") and r or {}
end)()
-- (2026-12-18, FIN DE PARTIE, agent partie_auto) PARTIE AUTOMATIQUE + BOTS AU LOBBY + appel de la cinématique de fin
-- (module ServerScriptService.PartieAuto ; absent ou en erreur : LOBBY.PA = {} et tout marche comme avant). Pas de local ici.
LOBBY.PA = (function()
	local m = script.Parent:FindFirstChild("PartieAuto")
	local ok, r = pcall(function() return m and require(m) end)
	if not ok then warn("[SIX SHOTS] PartieAuto : " .. tostring(r)) end
	return (ok and type(r) == "table") and r or {}
end)()
-- (2026-12-23, demande du user) ENTRÉE DANS UN MATCH : la map et les bots chargent AVANT que le joueur soit placé (module
-- ServerScriptService.EntreeMatch ; absent ou en erreur : LOBBY.EM = {} et l'entrée se fait comme avant). Pas de local ici.
LOBBY.EM = (function()
	local m = script.Parent:FindFirstChild("EntreeMatch")
	local ok, r = pcall(function() return m and require(m) end)
	if not ok then warn("[SIX SHOTS] EntreeMatch : " .. tostring(r)) end
	return (ok and type(r) == "table") and r or {}
end)()
-- (2026-12-24, demande du user) STATISTIQUES : étapes des joueurs (funnels) et endroit où ils quittent (module
-- ServerScriptService.Statistiques ; absent ou en erreur : chaque appel LOBBY.ST.xxx ne fait rien). Pas de local ici.
LOBBY.ST = (function()
	local m = script.Parent:FindFirstChild("Statistiques")
	local ok, r = pcall(function() return m and require(m) end)
	if not ok then warn("[SIX SHOTS] Statistiques : " .. tostring(r)) end
	return (ok and type(r) == "table") and r or setmetatable({}, { __index = function() return function() end end })
end)()

-- Skins (le couteau prend les mêmes couleurs). mat* = nom d'un Enum.Material.
-- Champs en plus des SKINS SIMPLES (2026-12-10, voir docs/skins_simples/CONTRAT.md et AJOUTER_UN_SKIN.md) :
-- finisher = "Ragdoll" ; textures = nom du dossier ReplicatedStorage.SkinsSA.<nom> (SurfaceAppearance « Arme »
-- = atlas du RGX, « Lame » = lame du couteau, posées en mode Edit) ; neonMat = matière des néons éteints ;
-- verre / transVerre = verre teinté ; couteau = { garde, matGarde, manche, matManche, stries, plaquettes, vis... }.
-- (2026-12-10) RANGEMENT (pour plus tard : lobby, passe de combat, caisses, échanges ; rien de tout ça n'existe encore) :
--   famille    = le modèle 3D : "RGX", "Gaia", "WaterGun", ou l'id d'un skin de base ("Service"...). Ce n'est PAS la clé
--                du compteur de kills à vie (familleSkin, inchangée : chaque camo garde son compteur).
--   camo       = true : CAMOUFLAGE (même modèle qu'un skin visible, autre habillage), CACHÉ du LOADOUT. Achat refusé par
--                le serveur ; un joueur qui le possède le garde, et s'il l'a équipé il continue de marcher.
--   provenance = d'où il viendra : nil = boutique, "passe" = futur passe de combat (décision du user, 2026-12-10).
--   profil     = "Basique" : les skins de base (docs/skins_basiques) ont TOUS les mêmes animations, sons et finisher ;
--                attribut « Profil » de l'outil, lu par le client (ClientJeu, AnimsSkins). Un 6e skin de base = une ligne
--                ici + un modèle (docs/skins_basiques/AJOUTER_UN_SKIN_BASIQUE.md).
--   modele     = nom du modèle dans ReplicatedStorage (sans : SheriffMesh = le RGX).
--   La rareté vient du prix (RARETES dans ArenaMenu). LOADOUT = les entrées sans camo, dans l'ordre de cette table.
-- (2026-12-10) BUNDLES (Sheriff + couteau à lui) :
--   modeleCouteau = nom du modèle du couteau dans ReplicatedStorage (sans : KnifeMesh = le couteau de base) ; le touché
--                   du couteau ne change pas (même lame, mêmes repères : docs/hollyquill/CONTRAT_COUTEAU.md).
--   rarete        = rareté écrite (« Exclusive » : au-dessus de toutes, quel que soit le prix).
--   exclusif      = true : PAS EN VENTE dans la boutique (le prix, la vente et l'obtention seront décidés plus tard
--                   par le user) ; les admins (TOUT_DEBLOQUE) peuvent l'équiper ; les bots ne l'ont jamais.
--   gratuit       = true : OFFERT À TOUS (2026-12-10, le user : « mets-les juste gratuits dans le LOADOUT pour que je
--                   puisse les équiper ») : possédé d'office par chaque joueur, bouton EQUIP direct.
local SKINS = {
	-- SKINS DE BASE (COMMON gris, 5 vrais modèles différents, même profil ; couteau = celui de base).
	{ id = "Service",  nom = "Service",  prix = 0, niveau = 1, famille = "Service",  profil = "Basique", finisher = "Ragdoll", modele = "SheriffMesh_Service",  corps = Color3.fromRGB(78, 88, 108),   matCorps = "Metal", crosse = Color3.fromRGB(50, 51, 55),   matCrosse = "SmoothPlastic", detail = Color3.fromRGB(128, 131, 138), accent = Color3.fromRGB(156, 162, 172) },
	{ id = "Frontier", nom = "Frontier", prix = 0, niveau = 2, famille = "Frontier", profil = "Basique", finisher = "Ragdoll", modele = "SheriffMesh_Frontier", corps = Color3.fromRGB(96, 106, 122),  matCorps = "Metal", crosse = Color3.fromRGB(112, 64, 32),  matCrosse = "Wood",          detail = Color3.fromRGB(170, 135, 70),  accent = Color3.fromRGB(170, 135, 70) },
	{ id = "Marshal",  nom = "Marshal",  prix = 0, niveau = 3, famille = "Marshal",  profil = "Basique", finisher = "Ragdoll", modele = "SheriffMesh_Marshal",  corps = Color3.fromRGB(88, 82, 92),    matCorps = "Metal", crosse = Color3.fromRGB(60, 38, 33),   matCrosse = "Wood",          detail = Color3.fromRGB(198, 158, 86),  accent = Color3.fromRGB(198, 158, 86) },
	{ id = "Ironclad", nom = "Ironclad", prix = 0, niveau = 4, famille = "Ironclad", profil = "Basique", finisher = "Ragdoll", modele = "SheriffMesh_Ironclad", corps = Color3.fromRGB(172, 175, 180), matCorps = "Metal", crosse = Color3.fromRGB(50, 50, 53),   matCrosse = "SmoothPlastic", detail = Color3.fromRGB(58, 60, 64),    accent = Color3.fromRGB(178, 181, 186) },
	{ id = "Tactical", nom = "Tactical", prix = 0, niveau = 5, famille = "Tactical", profil = "Basique", finisher = "Ragdoll", modele = "SheriffMesh_Tactical", corps = Color3.fromRGB(64, 66, 70),    matCorps = "SmoothPlastic", crosse = Color3.fromRGB(160, 128, 88), matCrosse = "SmoothPlastic", detail = Color3.fromRGB(160, 128, 88), accent = Color3.fromRGB(160, 128, 88) },
	-- (2026-12-14 -> 2026-12-15) Lot de 10 Sheriffs PEU COMMUN sculptés (UNCOMMON vert, profil Basique, finisher Ragdoll).
	{ id = "Sovereign",  nom = "Sovereign",  prix = 500, niveau = 1, famille = "Sovereign",  profil = "Basique", finisher = "Ragdoll", couteauBase = true, modele = "SheriffMesh_Sovereign",  corps = Color3.fromRGB(86, 98, 138),   matCorps = "Metal",         crosse = Color3.fromRGB(70, 40, 92),   matCrosse = "SmoothPlastic", detail = Color3.fromRGB(224, 178, 82),  accent = Color3.fromRGB(168, 72, 255) },
	{ id = "Glacier",    nom = "Glacier",    prix = 500, niveau = 1, famille = "Glacier",    profil = "Basique", finisher = "Ragdoll", couteauBase = true, modele = "SheriffMesh_Glacier",    corps = Color3.fromRGB(184, 206, 226), matCorps = "Metal",         crosse = Color3.fromRGB(64, 86, 114),  matCrosse = "SmoothPlastic", detail = Color3.fromRGB(82, 134, 184),  accent = Color3.fromRGB(72, 226, 255) },
	{ id = "Venom",      nom = "Venom",      prix = 500, niveau = 1, famille = "Venom",      profil = "Basique", finisher = "Ragdoll", couteauBase = true, modele = "SheriffMesh_Venom",      corps = Color3.fromRGB(76, 92, 80),    matCorps = "Metal",         crosse = Color3.fromRGB(58, 66, 60),   matCrosse = "SmoothPlastic", detail = Color3.fromRGB(102, 108, 104), accent = Color3.fromRGB(96, 255, 64) },
	{ id = "Solaris",    nom = "Solaris",    prix = 500, niveau = 1, famille = "Solaris",    profil = "Basique", finisher = "Ragdoll", couteauBase = true, modele = "SheriffMesh_Solaris",    corps = Color3.fromRGB(174, 106, 68),  matCorps = "Metal",         crosse = Color3.fromRGB(214, 198, 172),matCrosse = "SmoothPlastic", detail = Color3.fromRGB(234, 188, 76),  accent = Color3.fromRGB(255, 178, 42) },
	{ id = "Crimsonite", nom = "Crimsonite", prix = 500, niveau = 1, famille = "Crimsonite", profil = "Basique", finisher = "Ragdoll", couteauBase = true, modele = "SheriffMesh_Crimsonite", corps = Color3.fromRGB(84, 82, 92),    matCorps = "Metal",         crosse = Color3.fromRGB(58, 56, 66),   matCrosse = "SmoothPlastic", detail = Color3.fromRGB(174, 46, 60),   accent = Color3.fromRGB(255, 48, 76) },
	{ id = "Sakura",     nom = "Sakura",     prix = 500, niveau = 1, famille = "Sakura",     profil = "Basique", finisher = "Ragdoll", couteauBase = true, modele = "SheriffMesh_Sakura",     corps = Color3.fromRGB(226, 194, 208), matCorps = "SmoothPlastic", crosse = Color3.fromRGB(76, 44, 62),   matCrosse = "Wood",          detail = Color3.fromRGB(218, 154, 148), accent = Color3.fromRGB(255, 112, 196) },
	{ id = "Cobalt",     nom = "Cobalt",     prix = 500, niveau = 1, famille = "Cobalt",     profil = "Basique", finisher = "Ragdoll", couteauBase = true, modele = "SheriffMesh_Cobalt",     corps = Color3.fromRGB(74, 114, 192),  matCorps = "Metal",         crosse = Color3.fromRGB(54, 66, 94),   matCrosse = "SmoothPlastic", detail = Color3.fromRGB(186, 196, 212), accent = Color3.fromRGB(48, 178, 255) },
	{ id = "Viper",      nom = "Viper",      prix = 500, niveau = 1, famille = "Viper",      profil = "Basique", finisher = "Ragdoll", couteauBase = true, modele = "SheriffMesh_Viper",      corps = Color3.fromRGB(76, 80, 90),    matCorps = "Metal",         crosse = Color3.fromRGB(58, 66, 62),   matCrosse = "SmoothPlastic", detail = Color3.fromRGB(188, 156, 98),  accent = Color3.fromRGB(36, 245, 182) },
	{ id = "Nebula",     nom = "Nebula",     prix = 500, niveau = 1, famille = "Nebula",     profil = "Basique", finisher = "Ragdoll", couteauBase = true, modele = "SheriffMesh_Nebula",     corps = Color3.fromRGB(98, 76, 152),   matCorps = "Metal",         crosse = Color3.fromRGB(54, 48, 92),   matCrosse = "SmoothPlastic", detail = Color3.fromRGB(184, 178, 214), accent = Color3.fromRGB(226, 78, 255) },
	{ id = "Aegis",      nom = "Aegis",      prix = 500, niveau = 1, famille = "Aegis",      profil = "Basique", finisher = "Ragdoll", couteauBase = true, modele = "SheriffMesh_Aegis",      corps = Color3.fromRGB(176, 184, 198), matCorps = "Metal",         crosse = Color3.fromRGB(46, 92, 86),   matCrosse = "SmoothPlastic", detail = Color3.fromRGB(220, 176, 84),  accent = Color3.fromRGB(64, 248, 212) },
	-- (2026-12-15) Lot de 10 Sheriffs RARE Tier 3 Bleu (cinétiques : ailes/volets + glissière animés, néons réactifs, finisher Rare).
	{ id = "Valkyrie", nom = "Valkyrie", prix = 1000, niveau = 1, famille = "Valkyrie", profil = "Rare", finisher = "Rare", couteauBase = true, modele = "SheriffMesh_Valkyrie", corps = Color3.fromRGB(214, 218, 228), matCorps = "SmoothPlastic", crosse = Color3.fromRGB(74, 82, 98),    matCrosse = "SmoothPlastic", detail = Color3.fromRGB(214, 184, 118), accent = Color3.fromRGB(64, 214, 255) },
	{ id = "Tempest",  nom = "Tempest",  prix = 1000, niveau = 1, famille = "Tempest",  profil = "Rare", finisher = "Rare", couteauBase = true, modele = "SheriffMesh_Tempest",  corps = Color3.fromRGB(116, 134, 158), matCorps = "Metal",         crosse = Color3.fromRGB(64, 76, 98),    matCrosse = "SmoothPlastic", detail = Color3.fromRGB(198, 128, 76),  accent = Color3.fromRGB(56, 156, 255) },
	{ id = "Phantom",  nom = "Phantom",  prix = 1000, niveau = 1, famille = "Phantom",  profil = "Rare", finisher = "Rare", couteauBase = true, modele = "SheriffMesh_Phantom",  corps = Color3.fromRGB(104, 108, 122), matCorps = "Metal",         crosse = Color3.fromRGB(72, 74, 88),    matCrosse = "SmoothPlastic", detail = Color3.fromRGB(108, 98, 178),  accent = Color3.fromRGB(148, 82, 255) },
	{ id = "Inferno",  nom = "Inferno",  prix = 1000, niveau = 1, famille = "Inferno",  profil = "Rare", finisher = "Rare", couteauBase = true, modele = "SheriffMesh_Inferno",  corps = Color3.fromRGB(96, 92, 94),    matCorps = "Metal",         crosse = Color3.fromRGB(76, 68, 66),    matCrosse = "SmoothPlastic", detail = Color3.fromRGB(190, 120, 72),  accent = Color3.fromRGB(255, 118, 28) },
	{ id = "Chronos",  nom = "Chronos",  prix = 1000, niveau = 1, famille = "Chronos",  profil = "Rare", finisher = "Rare", couteauBase = true, modele = "SheriffMesh_Chronos",  corps = Color3.fromRGB(84, 118, 128),  matCorps = "Metal",         crosse = Color3.fromRGB(196, 190, 176), matCrosse = "SmoothPlastic", detail = Color3.fromRGB(216, 178, 92),  accent = Color3.fromRGB(46, 244, 208) },
	{ id = "Ronin",    nom = "Ronin",    prix = 1000, niveau = 1, famille = "Ronin",    profil = "Rare", finisher = "Rare", couteauBase = true, modele = "SheriffMesh_Ronin",    corps = Color3.fromRGB(186, 56, 66),   matCorps = "SmoothPlastic", crosse = Color3.fromRGB(74, 70, 76),    matCrosse = "SmoothPlastic", detail = Color3.fromRGB(192, 198, 208), accent = Color3.fromRGB(255, 62, 94) },
	{ id = "Pulse",    nom = "Pulse",    prix = 1000, niveau = 1, famille = "Pulse",    profil = "Rare", finisher = "Rare", couteauBase = true, modele = "SheriffMesh_Pulse",    corps = Color3.fromRGB(220, 224, 232), matCorps = "SmoothPlastic", crosse = Color3.fromRGB(74, 80, 90),    matCrosse = "SmoothPlastic", detail = Color3.fromRGB(92, 98, 110),   accent = Color3.fromRGB(142, 255, 44) },
	{ id = "Eclipse",  nom = "Eclipse",  prix = 1000, niveau = 1, famille = "Eclipse",  profil = "Rare", finisher = "Rare", couteauBase = true, modele = "SheriffMesh_Eclipse",  corps = Color3.fromRGB(84, 82, 108),   matCorps = "Metal",         crosse = Color3.fromRGB(68, 66, 94),    matCrosse = "SmoothPlastic", detail = Color3.fromRGB(216, 154, 140), accent = Color3.fromRGB(255, 92, 214) },
	{ id = "Zenith",   nom = "Zenith",   prix = 1000, niveau = 1, famille = "Zenith",   profil = "Rare", finisher = "Rare", couteauBase = true, modele = "SheriffMesh_Zenith",   corps = Color3.fromRGB(76, 80, 92),    matCorps = "Metal",         crosse = Color3.fromRGB(66, 68, 78),    matCrosse = "SmoothPlastic", detail = Color3.fromRGB(228, 186, 88),  accent = Color3.fromRGB(255, 204, 46) },
	{ id = "Vortex",   nom = "Vortex",   prix = 1000, niveau = 1, famille = "Vortex",   profil = "Rare", finisher = "Rare", couteauBase = true, modele = "SheriffMesh_Vortex",   corps = Color3.fromRGB(126, 144, 146), matCorps = "Metal",         crosse = Color3.fromRGB(62, 74, 74),    matCrosse = "SmoothPlastic", detail = Color3.fromRGB(66, 94, 92),    accent = Color3.fromRGB(34, 248, 138) },
	-- (2026-12-15) Lot de 10 Sheriffs ÉPIQUES v2 Tier 4 Violet (10 modèles, gestes, sons & finishers 100 % sur mesure).
	{ id = "Astral",    nom = "Astral",    prix = 3000, niveau = 1, famille = "Astral",    profil = "Epic", finisher = "Epic_Astral",    couteauBase = true, modele = "SheriffMesh_Astral",    corps = Color3.fromRGB(54, 70, 128),   matCorps = "Metal",         crosse = Color3.fromRGB(44, 52, 86),   matCrosse = "SmoothPlastic", detail = Color3.fromRGB(228, 190, 102), accent = Color3.fromRGB(110, 232, 255) },
	{ id = "Obsidian",  nom = "Obsidian",  prix = 3000, niveau = 1, famille = "Obsidian",  profil = "Epic", finisher = "Epic_Obsidian",  couteauBase = true, modele = "SheriffMesh_Obsidian",  corps = Color3.fromRGB(72, 68, 78),    matCorps = "Slate",         crosse = Color3.fromRGB(54, 50, 56),   matCrosse = "SmoothPlastic", detail = Color3.fromRGB(186, 110, 68),  accent = Color3.fromRGB(255, 96, 26) },
	{ id = "Seraph",    nom = "Seraph",    prix = 3000, niveau = 1, famille = "Seraph",    profil = "Epic", finisher = "Epic_Seraph",    couteauBase = true, modele = "SheriffMesh_Seraph",    corps = Color3.fromRGB(236, 230, 218), matCorps = "SmoothPlastic", crosse = Color3.fromRGB(52, 76, 138),  matCrosse = "SmoothPlastic", detail = Color3.fromRGB(234, 202, 116), accent = Color3.fromRGB(255, 224, 118) },
	{ id = "Specter",   nom = "Specter",   prix = 3000, niveau = 1, famille = "Specter",   profil = "Epic", finisher = "Epic_Specter",   couteauBase = true, modele = "SheriffMesh_Specter",   corps = Color3.fromRGB(78, 88, 96),    matCorps = "Metal",         crosse = Color3.fromRGB(54, 58, 66),   matCrosse = "SmoothPlastic", detail = Color3.fromRGB(174, 184, 192), accent = Color3.fromRGB(48, 255, 202) },
	{ id = "Plasma",    nom = "Plasma",    prix = 3000, niveau = 1, famille = "Plasma",    profil = "Epic", finisher = "Epic_Plasma",    couteauBase = true, modele = "SheriffMesh_Plasma",    corps = Color3.fromRGB(226, 230, 240), matCorps = "SmoothPlastic", crosse = Color3.fromRGB(68, 72, 98),   matCrosse = "SmoothPlastic", detail = Color3.fromRGB(214, 136, 74),  accent = Color3.fromRGB(196, 74, 255) },
	{ id = "Kitsune",   nom = "Kitsune",   prix = 3000, niveau = 1, famille = "Kitsune",   profil = "Epic", finisher = "Epic_Kitsune",   couteauBase = true, modele = "SheriffMesh_Kitsune",   corps = Color3.fromRGB(238, 232, 224), matCorps = "SmoothPlastic", crosse = Color3.fromRGB(80, 40, 50),   matCrosse = "Wood",          detail = Color3.fromRGB(198, 46, 56),   accent = Color3.fromRGB(255, 76, 148) },
	{ id = "Kraken",    nom = "Kraken",    prix = 3000, niveau = 1, famille = "Kraken",    profil = "Epic", finisher = "Epic_Kraken",    couteauBase = true, modele = "SheriffMesh_Kraken",    corps = Color3.fromRGB(70, 116, 122),  matCorps = "Metal",         crosse = Color3.fromRGB(52, 68, 72),   matCrosse = "Wood",          detail = Color3.fromRGB(202, 152, 84),  accent = Color3.fromRGB(28, 238, 224) },
	{ id = "Titan",     nom = "Titan",     prix = 3000, niveau = 1, famille = "Titan",     profil = "Epic", finisher = "Epic_Titan",     couteauBase = true, modele = "SheriffMesh_Titan",     corps = Color3.fromRGB(96, 100, 108),  matCorps = "Metal",         crosse = Color3.fromRGB(58, 60, 66),   matCrosse = "SmoothPlastic", detail = Color3.fromRGB(234, 170, 44),  accent = Color3.fromRGB(255, 174, 34) },
	{ id = "Nova",      nom = "Nova",      prix = 3000, niveau = 1, famille = "Nova",      profil = "Epic", finisher = "Epic_Nova",      couteauBase = true, modele = "SheriffMesh_Nova",      corps = Color3.fromRGB(112, 76, 168),  matCorps = "Metal",         crosse = Color3.fromRGB(58, 48, 96),   matCrosse = "SmoothPlastic", detail = Color3.fromRGB(216, 222, 234), accent = Color3.fromRGB(255, 76, 224) },
	{ id = "Frostwyrm", nom = "Frostwyrm", prix = 3000, niveau = 1, famille = "Frostwyrm", profil = "Epic", finisher = "Epic_Frostwyrm", couteauBase = true, modele = "SheriffMesh_Frostwyrm", corps = Color3.fromRGB(172, 202, 230), matCorps = "Metal",         crosse = Color3.fromRGB(58, 84, 122),  matCrosse = "SmoothPlastic", detail = Color3.fromRGB(194, 208, 222), accent = Color3.fromRGB(92, 208, 255) },
	-- (2026-12-12, LOBBY v4) les camos du RGX, les skins simples et les camos de Noël sont SUPPRIMÉS (demande du user,
	-- « pour l'instant » : fiches dans l'historique git, sources dans blender/skins_simples). Restent Gaia, le RGX et
	-- ses 4 couleurs (camo = true : une seule carte « RGX Cyber » dans le LOADOUT) et le Water Gun.
	-- couteauBase = true : leur couteau = le Classic (leurs couteaux assortis sont supprimés).
	{ id = "Gaia",        nom = "Gaia",        prix = 10000, niveau = 1,  famille = "Gaia", couteauBase = true, corps = Color3.fromRGB(235, 232, 224), matCorps = "SmoothPlastic", crosse = Color3.fromRGB(28, 28, 32), matCrosse = "SmoothPlastic", detail = Color3.fromRGB(255, 20, 40), accent = Color3.fromRGB(255, 8, 24), modele = "SheriffMesh_Gaia" },
	-- (2026-12-16) « REQUIEM » : Sheriff MYTHIQUE gothique sépulcral (reliquaire maudit, linceuls flottants,
	-- couronne avant, barillet télékinétique, 15 sons dédiés, FinisherRequiem normal « Verdict des Âmes » & 5+ « Cathédrale du Requiem »)
	{ id = "Requiem",     nom = "Requiem",     prix = 12000, niveau = 1,  famille = "Requiem", profil = "Requiem", finisher = "Requiem", couteauBase = true, modele = "SheriffMesh_Requiem", corps = Color3.fromRGB(44, 42, 54), matCorps = "Metal", crosse = Color3.fromRGB(38, 34, 46), matCrosse = "Fabric", detail = Color3.fromRGB(162, 166, 184), accent = Color3.fromRGB(122, 36, 255) },
	{ id = "RGX_Green",   nom = "RGX Cyber",   prix = 10000, niveau = 1,  famille = "RGX", couteauBase = true, corps = Color3.fromRGB(24, 28, 36),    matCorps = "Metal",  crosse = Color3.fromRGB(16, 18, 22),  matCrosse = "SmoothPlastic", detail = Color3.fromRGB(43, 255, 110),  accent = Color3.fromRGB(43, 255, 110) },
	{ id = "RGX_Crimson", nom = "RGX Crimson", prix = 10000, niveau = 1,  famille = "RGX", couteauBase = true, camo = true, corps = Color3.fromRGB(24, 28, 36),    matCorps = "Metal",  crosse = Color3.fromRGB(16, 18, 22),  matCrosse = "SmoothPlastic", detail = Color3.fromRGB(255, 36, 66),   accent = Color3.fromRGB(255, 36, 66) },
	{ id = "RGX_Cobalt",  nom = "RGX Cobalt",  prix = 10000, niveau = 1,  famille = "RGX", couteauBase = true, camo = true, corps = Color3.fromRGB(24, 28, 36),    matCorps = "Metal",  crosse = Color3.fromRGB(16, 18, 22),  matCrosse = "SmoothPlastic", detail = Color3.fromRGB(30, 144, 255),  accent = Color3.fromRGB(30, 144, 255) },
	{ id = "RGX_Gold",    nom = "RGX Gold",    prix = 10000, niveau = 1,  famille = "RGX", couteauBase = true, camo = true, corps = Color3.fromRGB(24, 28, 36),    matCorps = "Metal",  crosse = Color3.fromRGB(16, 18, 22),  matCrosse = "SmoothPlastic", detail = Color3.fromRGB(255, 208, 38),  accent = Color3.fromRGB(255, 208, 38) },
	{ id = "RGX_Violet",  nom = "RGX Violet",  prix = 10000, niveau = 1,  famille = "RGX", couteauBase = true, camo = true, corps = Color3.fromRGB(24, 28, 36),    matCorps = "Metal",  crosse = Color3.fromRGB(16, 18, 22),  matCrosse = "SmoothPlastic", detail = Color3.fromRGB(184, 51, 255),  accent = Color3.fromRGB(184, 51, 255) },
	-- Water Gun : pistolet à eau (modèle SheriffMesh_WaterGun, attribut « CouleursFixes » : ses pièces gardent leurs matières).
	-- Les couleurs ci-dessous ne servent qu'à l'interface (couteauBase = true : son couteau = le Classic).
	{ id = "WaterGun",    nom = "Water Gun",   prix = 10000, niveau = 1,  famille = "WaterGun", couteauBase = true, corps = Color3.fromRGB(238, 242, 247), matCorps = "SmoothPlastic", crosse = Color3.fromRGB(20, 32, 66), matCrosse = "SmoothPlastic", detail = Color3.fromRGB(40, 224, 255), accent = Color3.fromRGB(40, 224, 255), modele = "SheriffMesh_WaterGun" },
	-- (2026-12-11) « WYRMFIRE » : le revolver dragon (docs/wyrmfire), 10e revolver du LOADOUT, MYTHIC (le plus cher de la
	-- boutique ; le bundle Hollyquill reste au-dessus de tout). Revolver seul : le couteau reste celui de base. Profil
	-- « Wyrmfire » : ses gestes, ses sons, sa mâchoire, sa lave, ses yeux (ClientJeu, AnimsWyrmfire), son finisher
	-- (FinisherWyrmfire : « INCINÉRATION », « WYRM'S MAW » à 5 kills). Modèle « CouleursFixes » (ses textures).
	-- couteauBase = true : son couteau = le couteau de base (CONFIG.COUTEAU_BASE), il ne prend pas les couleurs du skin.
	-- Les couleurs ci-dessous ne servent qu'à l'interface.
	-- (2026-12-12, LOBBY v3) rareté écrite « Season1 » : SEASON 1 (récompense finale du passe), cartes d'arme en dégradé
	{ id = "Wyrmfire", nom = "Wyrmfire", prix = 15000, niveau = 1, famille = "Wyrmfire", profil = "Wyrmfire", finisher = "Wyrmfire", couteauBase = true, rarete = "Season1",
		modele = "SheriffMesh_Wyrmfire", corps = Color3.fromRGB(104, 62, 50), matCorps = "Slate", crosse = Color3.fromRGB(128, 30, 26),
		matCrosse = "Fabric", detail = Color3.fromRGB(206, 134, 58), accent = Color3.fromRGB(255, 110, 24) },
	-- (2026-12-22) « DAWNLOTUS » (MYTHIC, docs/dawnlotus) : lotus de laque prune et d'or rose. Profil et finisher = la clé du
	-- registre SkinsPremium (AnimsDawnlotus, FinisherDawnlotus : « MIRROR POND », « KOI ASCENSION » à 5 kills). Modèle
	-- « CouleursFixes », couteau de base ; les couleurs ci-dessous ne servent qu'à l'interface.
	{ id = "Dawnlotus", nom = "Dawnlotus", prix = 12000, niveau = 1, famille = "Dawnlotus", profil = "Dawnlotus", finisher = "Dawnlotus", couteauBase = true,
		modele = "SheriffMesh_Dawnlotus", corps = Color3.fromRGB(74, 30, 58), matCorps = "SmoothPlastic", crosse = Color3.fromRGB(232, 146, 172),
		matCrosse = "SmoothPlastic", detail = Color3.fromRGB(226, 160, 134), accent = Color3.fromRGB(255, 120, 172) },
	-- (2026-12-22) « RECKONING » (MYTHIC, docs/reckoning) : le Juge du Jugement Dernier, un tribunal céleste imaginaire (marbre
	-- noir veiné d'or, balance qui pèse vraiment, œil qui s'ouvre avec la série). AnimsReckoning, FinisherReckoning : « LA PESÉE »,
	-- « LE JOUR DU JUGEMENT » à 5 kills.
	{ id = "Reckoning", nom = "Reckoning", prix = 12000, niveau = 1, famille = "Reckoning", profil = "Reckoning", finisher = "Reckoning", couteauBase = true,
		modele = "SheriffMesh_Reckoning", corps = Color3.fromRGB(56, 53, 62), matCorps = "Marble", crosse = Color3.fromRGB(140, 19, 35),
		matCrosse = "Fabric", detail = Color3.fromRGB(207, 141, 52), accent = Color3.fromRGB(255, 236, 196) },
	-- (2026-12-23) « MOSQUITO » (MYTHIC, docs/moustique) : revolver laqué noir à 6 chambres de sérum, ailes de verre qui frémissent,
	-- trompe sous le canon. AnimsMosquito, FinisherMosquito : « LAST BITE », « THE QUEEN » à 5 kills. Revolver seul.
	{ id = "Mosquito", nom = "Mosquito", prix = 12000, niveau = 1, famille = "Mosquito", profil = "Mosquito", finisher = "Mosquito", couteauBase = true,
		modele = "SheriffMesh_Mosquito", corps = Color3.fromRGB(34, 32, 42), matCorps = "SmoothPlastic", crosse = Color3.fromRGB(34, 32, 42),
		matCrosse = "SmoothPlastic", detail = Color3.fromRGB(206, 212, 224), accent = Color3.fromRGB(255, 34, 58) },
	-- (2026-12-23) « CURSED TREASURE » (LEGENDARY, docs/pirate) : le revolver d'un capitaine maudit, fonte noire, or ancien et bois
	-- précieux, six doublons sur le barillet, sabords qui s'ouvrent à chaque kill. AnimsPirate, FinisherPirate : « THE CAPTAIN'S DUE »
	-- (un seul finisher : LEGENDARY). Revolver seul.
	{ id = "Pirate", nom = "Cursed Treasure", prix = 10000, niveau = 1, famille = "Pirate", profil = "Pirate", finisher = "Pirate", couteauBase = true,
		modele = "SheriffMesh_Pirate", corps = Color3.fromRGB(58, 54, 56), matCorps = "SmoothPlastic", crosse = Color3.fromRGB(74, 40, 26),
		matCrosse = "SmoothPlastic", detail = Color3.fromRGB(196, 146, 62), accent = Color3.fromRGB(38, 214, 190) },
	-- (2027-01-01, demande du user) LES SHERIFFS ASSORTIS AUX COUTEAUX (docs/bundles) : mêmes couleurs, mêmes matières, même histoire. Le
	-- couteau s'obtient à part (LobbyCommun : champ `paire`), d'où couteauBase = true. Cachés jusqu'à leur date (SORTIE_BUNDLES).
	-- (2027-01-02, demande du user, docs/skins_v2) SWITCHBACK (LEGENDARY : acier usiné, un finisher, FANNED OUT) et ANDROMEDA (MYTHIC : galaxie,
	-- CONSTELLATION, et NEW PLANET à 5 kills d'affilée) remplacent WINGBEAT et BIG CATCH. BLACKTHORN (EPIC, docs/skins_v3 : un seul
	-- finisher, ROPED IN) remplace LAST TRAIN.
	{ id = "Switchback", nom = "Switchback", prix = 8000, niveau = 1, famille = "Switchback", profil = "Switchback", finisher = "Switchback", couteauBase = true,
		modele = "SheriffMesh_Switchback", corps = Color3.fromRGB(92, 104, 108), matCorps = "Metal", crosse = Color3.fromRGB(92, 104, 108),
		matCrosse = "Metal", detail = Color3.fromRGB(198, 164, 104), accent = Color3.fromRGB(214, 226, 232) },
	{ id = "Andromeda", nom = "Andromeda", prix = 12000, niveau = 1, famille = "Andromeda", profil = "Andromeda", finisher = "Andromeda", couteauBase = true,
		modele = "SheriffMesh_Andromeda", corps = Color3.fromRGB(26, 28, 48), matCorps = "SmoothPlastic", crosse = Color3.fromRGB(22, 26, 70),
		matCrosse = "SmoothPlastic", detail = Color3.fromRGB(212, 162, 74), accent = Color3.fromRGB(96, 168, 226) },
	{ id = "Blackthorn", nom = "Blackthorn", prix = 5000, niveau = 1, famille = "Blackthorn", profil = "Blackthorn", finisher = "Blackthorn", couteauBase = true,
		modele = "SheriffMesh_Blackthorn", corps = Color3.fromRGB(44, 46, 50), matCorps = "Metal", crosse = Color3.fromRGB(40, 32, 28),
		matCrosse = "SmoothPlastic", detail = Color3.fromRGB(176, 180, 186), accent = Color3.fromRGB(206, 210, 216) },
	-- BUNDLE EXCLUSIF « HOLLYQUILL » (Noël 2026, le « hérisson de Noël » : docs/hollyquill) : Sheriff ET couteau à lui,
	-- le skin le plus rare du jeu. Profil « Hollyquill » : ses gestes, ses sons, ses piquants et ses ampoules (ClientJeu,
	-- AnimsHollyquill), son finisher (FinisherHollyquill ; « YULE STORM » à 5 kills). Le couteau garde le finisher et le
	-- touché du couteau de base. Modèles « CouleursFixes » (leurs matières et textures). Pas en vente ; OFFERT À TOUS pour
	-- l'instant (gratuit = true, 2026-12-10, le user) : prix et obtention décidés plus tard.
	-- (2026-12-11, mission LOBBY) PLUS OFFERT : seulement dans la CHRISTMAS CRATE, 100 exemplaires numérotés dans tout
	-- le jeu (LobbyCommun.NOEL ; le MODE_TESTEUR permet encore de l'essayer sans le posséder).
	{ id = "Hollyquill", nom = "Hollyquill", prix = 0, niveau = 1, famille = "Hollyquill", rarete = "Exclusive",
		profil = "Hollyquill", finisher = "Hollyquill", modele = "SheriffMesh_Hollyquill", modeleCouteau = "KnifeMesh_Hollyquill",
		corps = Color3.fromRGB(176, 22, 38), matCorps = "SmoothPlastic", crosse = Color3.fromRGB(110, 70, 44), matCrosse = "Wood",
		detail = Color3.fromRGB(226, 172, 62), accent = Color3.fromRGB(226, 172, 62), couteau = {} },
}


---------------------------------------------------------------------------
-- OUTILS
---------------------------------------------------------------------------
local SKIN_PAR_ID = {}
for _, s in ipairs(SKINS) do SKIN_PAR_ID[s.id] = s end
-- (2026-12-23) COULEURS À 10 ROBUX (CouleursSkins) : la fiche de leur skin de base, à leur nom. Pas dans SKINS : leur arme n'est
-- pas fabriquée au démarrage ni envoyée aux clients (72 modèles), elle est montée quand on la donne (cloneArme).
LOBBY.Couleurs = require(ReplicatedStorage:WaitForChild("CouleursSkins"))
LOBBY.Couteaux = require(ReplicatedStorage:WaitForChild("Couteaux")) -- (2026-12-31) registre des couteaux à eux
for _, p in ipairs(LOBBY.Couleurs.LISTE) do
	local base = SKIN_PAR_ID[p.base]
	if base then
		local s = table.clone(base)
		s.id, s.nom, s.camo, s.gratuit = p.id, p.nom, true, nil
		s.corps, s.crosse, s.detail, s.accent = p.corps, p.crosse, p.detail, p.accent
		SKIN_PAR_ID[p.id] = s
	end
end
-- (2026-12-09) « famille » d'un skin pour ses KILLS À VIE (compteur de l'écran du RGX) : les chromas RGX (RGX_Green,
-- RGX_Crimson...) sont UNE même arme, donc un seul compteur ; les autres skins ont chacun le leur
-- (2026-12-13, LOBBY v5) règle générique de LobbyCommun (familleKills) : une COULEUR de skin compte avec son skin de
-- base, le RGX garde sa clé « RGX » ; même résultat qu'avant pour tous les skins d'aujourd'hui (plus de « RGX_ » en dur)
local function familleSkin(id)
	return LOBBY.C.familleKills(tostring(id or CONFIG.SKIN_DEPART))
end
local CYL = Enum.PartType.Cylinder
local Y90 = CFrame.Angles(0, math.rad(90), 0)

local function nouveau(classe, props, parent)
	local o = Instance.new(classe)
	for k, v in pairs(props) do o[k] = v end
	if parent then o.Parent = parent end
	return o
end

local function bloc(parent, taille, cf, couleur, materiau, nom, forme)
	local p = Instance.new("Part")
	p.Name = nom or "Bloc"
	p.Anchored = true
	if forme then p.Shape = forme end
	p.Size = taille
	p.CFrame = cf
	p.Color = couleur
	p.Material = materiau or Enum.Material.SmoothPlastic
	p.TopSurface = Enum.SurfaceType.Smooth
	p.BottomSurface = Enum.SurfaceType.Smooth
	p.Parent = parent
	return p
end

local function panneau(partie, texte, face, couleur, police)
	local g = nouveau("SurfaceGui", { Face = face or Enum.NormalId.Front, SizingMode = Enum.SurfaceGuiSizingMode.PixelsPerStud, PixelsPerStud = 40, LightInfluence = 0 }, partie)
	nouveau("TextLabel", {
		Size = UDim2.fromScale(1, 1), BackgroundTransparency = 1, Text = texte, TextScaled = true,
		Font = police or Enum.Font.GothamBlack, TextColor3 = couleur or Color3.new(1, 1, 1),
	}, g)
	return g
end

if CONFIG.NETTOYER then
	for _, nom in ipairs({ "Baseplate", "SpawnLocation" }) do
		local o = workspace:FindFirstChild(nom)
		if o then o:Destroy() end
	end
end

Players.CharacterAutoLoads = false
StarterPlayer.EnableMouseLockOption = false
StarterPlayer.CameraMaxZoomDistance = 20

---------------------------------------------------------------------------
-- REMOTES + INFOS POUR LES CLIENTS
---------------------------------------------------------------------------
local dossierRemotes = nouveau("Folder", { Name = "ArenaRemotes" }, ReplicatedStorage)
local function remote(nom, estFonction)
	return nouveau(estFonction and "RemoteFunction" or "RemoteEvent", { Name = nom }, dossierRemotes)
end
local R = {
	Tir = remote("Tir"), Recharger = remote("Recharger"), Couteau = remote("Couteau"),
	Effet = remote("Effet"), Touche = remote("Touche"), Degat = remote("Degat"),
	KillFeed = remote("KillFeed"), Kill = remote("Kill"), Mort = remote("Mort"),
	Fin = remote("Fin"), Message = remote("Message"), Niveau = remote("Niveau"),
	Jouer = remote("Jouer"), Voter = remote("Voter"), Reglages = remote("Reglages"), Reapparaitre = remote("Reapparaitre"),
	Boutique = remote("Boutique", true), Classements = remote("Classements", true),
	Admin = remote("Admin"), AdminTest = remote("AdminTest"),
	Actif = remote("Actif"), -- le client prévient quand on touche une touche / l'écran (détection AFK)
	Glisse = remote("Glisse"), -- le client dit quand il glisse : les AUTRES clients dessinent sa pose de glissade
	GlisseLobby = remote("GlisseLobby"), -- (LOBBY v3) glissade « pingouin » du lobby : les autres clients la dessinent
	Finisher = remote("Finisher"), -- effet de kill du skin du Sheriff (Gaia) : chaque client le dessine (script Finishers)
	CouteauTouche = remote("CouteauTouche"), -- (2026-12-09 soir) le client a vu sa lame traverser un adversaire : le serveur vérifie
}

-- MODE ADMIN : attributs joueur « Admin » et « Invincible » (le client affiche l'état ; le bouton GOD MODE du panneau admin envoie R.Admin)
-- (2026-12-23, demande du user) RÔLES : « OWNER » = CONFIG.ADMIN.IDS (le user, écrit dans le code : personne ne peut le lui
-- enlever) ; « ADMIN » = ceux qu'il nomme depuis son panneau (CONFIG.ADMIN.NOMMES[userId], tenue par AdminLobby et sauvée).
-- Le rôle n'est JAMAIS lu dans un attribut d'un vrai serveur : toujours recalculé ici. L'attribut « Titre » ne sert qu'à
-- l'affichage (ClientLobby.TitreVIP, chat). Studio : tout le monde est ADMIN pour tester, sauf attribut ServerStorage
-- « TestPasAdmin » = true (vrai joueur normal), ou attribut du joueur « TestRole » = "joueur" | "admin" | "owner".
CONFIG.ADMIN.NOMMES = {}
function CONFIG.ADMIN.role(joueur)
	if RunService:IsStudio() then
		local t = joueur:GetAttribute("TestRole")
		if t == nil and game:GetService("ServerStorage"):GetAttribute("TestPasAdmin") == true then t = "joueur" end
		if t == "owner" or t == "admin" then return string.upper(t) end
		if t == "joueur" then return CONFIG.ADMIN.NOMMES[joueur.UserId] and "ADMIN" or nil end
	end
	if table.find(CONFIG.ADMIN.IDS, joueur.UserId) then return "OWNER" end
	return (RunService:IsStudio() or CONFIG.ADMIN.NOMMES[joueur.UserId]) and "ADMIN" or nil
end
local function estAdmin(joueur)
	return CONFIG.ADMIN.role(joueur) ~= nil
end
-- aussi rappelée par AdminLobby quand le user nomme ou retire un admin : titre, panneau et invincibilité suivent tout de suite
local function preparerAdmin(joueur)
	local role, avant = CONFIG.ADMIN.role(joueur), joueur:GetAttribute("Admin") == true
	joueur:SetAttribute("Titre", role)
	joueur:SetAttribute("Admin", role ~= nil or nil)
	if role and not avant then
		joueur:SetAttribute("Invincible", RunService:IsStudio() and CONFIG.ADMIN.INVINCIBLE_EN_STUDIO or false)
	elseif not role and avant then
		joueur:SetAttribute("Invincible", false)
		joueur:SetAttribute("VueNormale", nil)
	end
end
CONFIG.ADMIN.preparer = preparerAdmin
Players.PlayerAdded:Connect(preparerAdmin)
for _, j in ipairs(Players:GetPlayers()) do preparerAdmin(j) end
R.Admin.OnServerEvent:Connect(function(joueur, actif)
	if not estAdmin(joueur) then return end
	joueur:SetAttribute("Invincible", actif == true)
end)

ReplicatedStorage:SetAttribute("NomJeu", CONFIG.NOM_JEU)
ReplicatedStorage:SetAttribute("Config", HttpService:JSONEncode({
	cadence = CONFIG.SHERIFF.CADENCE, recharge = CONFIG.SHERIFF.RECHARGE, balles = CONFIG.SHERIFF.BALLES,
	portee = CONFIG.SHERIFF.PORTEE, couteau = CONFIG.COUTEAU.CADENCE, killsVictoire = CONFIG.KILLS_VICTOIRE,
	-- (2026-12-09 soir) zone du couteau : le client décide du touché avec les mêmes valeurs que la vérification serveur
	-- (2026-12-10) zone des joueurs : CONFIG.COUTEAU.JOUEUR (les bots gardent la leur)
	couteauZone = { portee = CONFIG.COUTEAU.JOUEUR.PORTEE, lame = CONFIG.COUTEAU.LAME, pres = CONFIG.COUTEAU.JOUEUR.PRES,
		anglePres = CONFIG.COUTEAU.JOUEUR.ANGLE_PRES, fenetres = CONFIG.COUTEAU.FENETRES, visee = CONFIG.COUTEAU.JOUEUR.VISEE,
		colle = CONFIG.COUTEAU.JOUEUR.COLLE, duree = CONFIG.COUTEAU.JOUEUR.DUREE },
	dureeMatch = CONFIG.DUREE_MATCH, -- (2026-12-09) jauge du chrono en haut de l'écran
	-- (2026-12-18, FIN DE PARTIE / kills) dégâts du serveur : l'écran du tireur sait d'avance si son coup tue (le kill
	-- est joué tout de suite chez lui, voir S.killProbable dans ClientJeu)
	degats = { tete = CONFIG.SHERIFF.TETE, corps = CONFIG.SHERIFF.CORPS, membre = CONFIG.SHERIFF.MEMBRE, couteau = CONFIG.COUTEAU.DEGATS },
	reapparition = CONFIG.REAPPARITION, vitesse = CONFIG.VITESSE,
	balle = CONFIG.BALLE,
}))
do
	local liste = {}
	-- (2026-12-10) camo = true : le LOADOUT ne l'affiche pas (la carte d'arme du HUD garde son nom s'il est équipé)
	-- (2026-12-10) bundles : rareté écrite, « exclusif » (pas en vente), « bundle » (il a son propre couteau)
	for _, s in ipairs(SKINS) do
		-- (2026-12-11, mission LOBBY) prix = celui de la rareté du catalogue (la carte d'arme du HUD colore par prix)
		local o = LOBBY.C.OBJET[s.id]
		local prix = o and LOBBY.C.RARETE[o.rarete].prixEq or s.prix
		table.insert(liste, { id = s.id, nom = s.nom, prix = prix, niveau = s.niveau, camo = s.camo == true or nil,
			rarete = s.rarete, exclusif = s.exclusif == true or nil, bundle = s.modeleCouteau ~= nil or nil })
	end
	ReplicatedStorage:SetAttribute("Skins", HttpService:JSONEncode(liste))
	ReplicatedStorage:SetAttribute("SkinDepart", CONFIG.SKIN_DEPART) -- (2026-12-10) repli du menu et d'AnimsSkins
	ReplicatedStorage:SetAttribute("ModeTesteur", CONFIG.MODE_TESTEUR == true) -- (2026-12-11) le menu montre le choix de map à tous
end
for nom, valeur in pairs({ Etat = "Attente", Fin = 0, Carte = "", VoteChoix = "[]", Votes = "[0,0]", Scores = "[]", NbPrets = 0 }) do
	ReplicatedStorage:SetAttribute(nom, valeur)
end

---------------------------------------------------------------------------
-- ARMES : SHERIFF (revolver moderne) + COUTEAU DE COMBAT
-- Le canon pointe vers l'avant de la Handle (-Z), le haut est +Y.
-- La ligne de visée (hausse + guidon) est à Y = 1.03 : le client s'en sert pour viser.
---------------------------------------------------------------------------
local dossierModeles = nouveau("Folder", { Name = "ArenaModeles" }, ReplicatedStorage)

local function pieceArme(parent, nom, taille, cf, couleur, materiau, forme)
	local p = Instance.new("Part")
	p.Name = nom
	if forme then p.Shape = forme end
	p.Size = taille
	p.CFrame = cf
	p.Color = couleur
	p.Material = materiau
	p.Anchored = false
	p.CanCollide = false
	p.CanQuery = false
	p.CanTouch = false
	p.Massless = true
	p.CastShadow = false
	p.TopSurface = Enum.SurfaceType.Smooth
	p.BottomSurface = Enum.SurfaceType.Smooth
	p.Parent = parent
	return p
end

local function souder(modele, racine)
	for _, p in ipairs(modele:GetDescendants()) do
		if p:IsA("BasePart") and p ~= racine then
			nouveau("Weld", { Part0 = racine, Part1 = p, C0 = racine.CFrame:ToObjectSpace(p.CFrame) }, p)
		end
	end
end

-- couleur des bordures : argent par défaut ; une fiche peut avoir bordure = Color3. (2026-12-12, LOBBY v4) l'ancienne
-- table BORDURES ne servait qu'aux camos supprimés : retirée (une variable locale de moins).

local function construireSheriff(skin)
	local outil = nouveau("Tool", { Name = "Sheriff", CanBeDropped = false, RequiresHandle = true, ManualActivationOnly = true, ToolTip = "Sheriff" })
	outil:SetAttribute("Skin", skin.id)
	local c, mc = skin.corps, Enum.Material[skin.matCorps]          -- couleur principale
	local g, mg = skin.crosse, Enum.Material[skin.matCrosse]        -- insert de la crosse
	local b = skin.bordure or Color3.fromRGB(196, 198, 204)    -- bordures / métal
	local M = Enum.Material.Metal
	local fonce = Color3.fromRGB(28, 29, 33)
	local trou = Color3.fromRGB(10, 10, 12)
	local lueur = skin.accent
	local X90 = CFrame.Angles(0, 0, math.pi / 2)
	local function incl(deg) return CFrame.Angles(math.rad(deg), 0, 0) end
	local CENTRE = Vector3.new(0, 0.5, -0.42)

	local h = pieceArme(outil, "Handle", Vector3.new(0.25, 0.25, 0.25), CFrame.new(), g, mg)
	h.Transparency = 1

	-- CROSSE : panneau couleur + insert foncé avec creux pour les doigts + dos métal + vis
	pieceArme(outil, "Crosse1", Vector3.new(0.24, 0.52, 0.38), CFrame.new(0, 0.07, 0.1) * incl(-8), c, mc)
	pieceArme(outil, "Crosse2", Vector3.new(0.24, 0.44, 0.38), CFrame.new(0, -0.31, 0.2) * incl(-24), c, mc)
	pieceArme(outil, "Insert", Vector3.new(0.255, 0.78, 0.14), CFrame.new(0, -0.14, 0.0) * incl(-16), g, mg)
	for i = 0, 2 do
		pieceArme(outil, "Doigt", Vector3.new(0.255, 0.12, 0.12), CFrame.new(0, 0.12 - i * 0.22, -0.06 + i * 0.06) * X90, g, mg, CYL)
	end
	pieceArme(outil, "DosCrosse", Vector3.new(0.25, 0.8, 0.07), CFrame.new(0, -0.12, 0.33) * incl(-20), b, M)
	pieceArme(outil, "Calotte", Vector3.new(0.26, 0.12, 0.42), CFrame.new(0, -0.6, 0.3) * incl(-24), b, M)
	pieceArme(outil, "Vis", Vector3.new(0.27, 0.07, 0.07), CFrame.new(0, -0.12, 0.17) * X90, b, M, CYL)
	pieceArme(outil, "Vis", Vector3.new(0.27, 0.05, 0.05), CFrame.new(0, -0.48, 0.28) * X90, b, M, CYL)

	-- CARCASSE : couleur principale, plaque latérale métal, vis
	pieceArme(outil, "Carcasse", Vector3.new(0.26, 0.38, 0.66), CFrame.new(0, 0.47, -0.2), c, mc)
	pieceArme(outil, "CarcasseArriere", Vector3.new(0.26, 0.34, 0.34), CFrame.new(0, 0.58, 0.03) * X90, c, mc, CYL)
	pieceArme(outil, "Plaque", Vector3.new(0.27, 0.2, 0.3), CFrame.new(0, 0.42, -0.08), b, M)
	pieceArme(outil, "Bande", Vector3.new(0.18, 0.1, 0.95), CFrame.new(0, 0.75, -0.4), c, mc)
	for _, sx in ipairs({ -1, 1 }) do
		pieceArme(outil, "Vis", Vector3.new(0.02, 0.06, 0.06), CFrame.new(sx * 0.14, 0.55, 0.04) * X90, fonce, M, CYL)
		pieceArme(outil, "Vis", Vector3.new(0.02, 0.05, 0.05), CFrame.new(sx * 0.14, 0.32, -0.38) * X90, fonce, M, CYL)
	end

	-- BARILLET : métal clair, cannelures foncées (ou néon), 6 chambres devant
	pieceArme(outil, "Barillet", Vector3.new(0.56, 0.56, 0.56), CFrame.new(CENTRE) * Y90, b, M, CYL)
	pieceArme(outil, "BarilletAvant", Vector3.new(0.05, 0.5, 0.5), CFrame.new(CENTRE + Vector3.new(0, 0, -0.3)) * Y90, b:Lerp(Color3.new(0, 0, 0), 0.15), M, CYL)
	pieceArme(outil, "BarilletArriere", Vector3.new(0.05, 0.5, 0.5), CFrame.new(CENTRE + Vector3.new(0, 0, 0.3)) * Y90, b:Lerp(Color3.new(0, 0, 0), 0.15), M, CYL)
	for i = 0, 5 do
		local a = math.rad(i * 60 + 30)
		pieceArme(outil, "BarilletCannelure", Vector3.new(0.08, 0.06, 0.38), CFrame.new(CENTRE) * CFrame.Angles(0, 0, a) * CFrame.new(0, 0.26, 0),
			lueur or fonce, lueur and Enum.Material.Neon or M)
		pieceArme(outil, "BarilletChambre", Vector3.new(0.03, 0.1, 0.1), CFrame.new(CENTRE) * CFrame.Angles(0, 0, math.rad(i * 60)) * CFrame.new(0, 0.15, -0.33) * Y90, trou, M, CYL)
	end
	pieceArme(outil, "BarilletAxe", Vector3.new(0.05, 0.08, 0.08), CFrame.new(CENTRE + Vector3.new(0, 0, -0.34)) * Y90, fonce, M, CYL)

	-- CANON : carré et anguleux, nervure dessus, rainure sur les côtés, dessous foncé, bout carré
	pieceArme(outil, "Canon", Vector3.new(0.2, 0.26, 1.45), CFrame.new(0, 0.66, -1.48), c, mc)
	pieceArme(outil, "Nervure", Vector3.new(0.1, 0.05, 1.45), CFrame.new(0, 0.815, -1.48), b, M)
	pieceArme(outil, "Rainure", Vector3.new(0.21, 0.06, 1.0), CFrame.new(0, 0.66, -1.55), lueur or fonce, lueur and Enum.Material.Neon or M)
	pieceArme(outil, "FiletCanon", Vector3.new(0.21, 0.025, 1.4), CFrame.new(0, 0.54, -1.48), b, M)
	pieceArme(outil, "DessousCanon", Vector3.new(0.16, 0.15, 1.05), CFrame.new(0, 0.455, -1.28), fonce, M)
	pieceArme(outil, "BoutCanon", Vector3.new(0.24, 0.32, 0.14), CFrame.new(0, 0.64, -2.19), b, M)
	pieceArme(outil, "Ame", Vector3.new(0.02, 0.11, 0.11), CFrame.new(0, 0.66, -2.265) * Y90, trou, M, CYL)

	-- VISÉE : guidon coloré devant, cran derrière (ligne de visée à Y = 0.87)
	pieceArme(outil, "Guidon", Vector3.new(0.04, 0.08, 0.1), CFrame.new(0, 0.87, -2.12), lueur or Color3.fromRGB(255, 70, 50), Enum.Material.Neon)
	for _, sx in ipairs({ -1, 1 }) do
		pieceArme(outil, "Cran", Vector3.new(0.04, 0.08, 0.08), CFrame.new(sx * 0.05, 0.84, 0.02), fonce, M)
	end

	-- CHIEN : métal, ergot strié
	pieceArme(outil, "Chien", Vector3.new(0.08, 0.22, 0.12), CFrame.new(0, 0.66, 0.13), b, M)
	pieceArme(outil, "Ergot", Vector3.new(0.09, 0.08, 0.26), CFrame.new(0, 0.78, 0.25) * incl(-35), b, M)
	for i = 0, 2 do
		pieceArme(outil, "Strie", Vector3.new(0.1, 0.02, 0.03), CFrame.new(0, 0.83 + i * 0.03, 0.21 + i * 0.05) * incl(-35), fonce, M)
	end

	-- PONTET arrondi en métal + détente courbée
	local cy, cz, r = 0.24, -0.33, 0.15
	for t = -40, 170, 30 do
		local a = math.rad(t)
		local pos = Vector3.new(0, cy - r * math.cos(a), cz - r * math.sin(a))
		local tangente = Vector3.new(0, r * math.sin(a), -r * math.cos(a))
		pieceArme(outil, "Pontet", Vector3.new(0.05, 0.05, 0.1), CFrame.lookAt(pos, pos + tangente), b, M)
	end
	pieceArme(outil, "Detente", Vector3.new(0.04, 0.1, 0.04), CFrame.new(0, 0.3, -0.29) * incl(5), fonce, M)
	pieceArme(outil, "DetenteBas", Vector3.new(0.04, 0.08, 0.04), CFrame.new(0, 0.22, -0.27) * incl(30), fonce, M)

	if lueur then
		pieceArme(outil, "LueurCrosse", Vector3.new(0.265, 0.5, 0.03), CFrame.new(0, -0.12, 0.25) * incl(-20), lueur, Enum.Material.Neon)
	end

	outil:SetAttribute("LigneVisee", 0.87)
	outil:SetAttribute("CentreBarillet", CENTRE)
	local bout = Instance.new("Attachment")
	bout.Name = "Bout"
	bout.Position = Vector3.new(0, 0.66, -2.3)
	bout.Parent = h
	souder(outil, h)
	return outil
end

local function construireCouteau(skin)
	local outil = nouveau("Tool", { Name = "Knife", CanBeDropped = false, RequiresHandle = true, ManualActivationOnly = true, ToolTip = "Knife" })
	outil:SetAttribute("Skin", skin.id)
	local c, mc = skin.corps, Enum.Material[skin.matCorps]
	local g, mg = skin.crosse, Enum.Material[skin.matCrosse]
	-- COUTEAU BAÏONNETTE (comme la capture) : lame large et brillante avec pointe, dents sur le dos,
	-- trou ovale, garde avec anneau côté dos, manche noir strié. Lame vers -Z, dos vers +Y, fil vers -Y.
	local acier = Color3.fromRGB(214, 218, 224)
	local filClair = Color3.fromRGB(245, 247, 250)
	local creux = Color3.fromRGB(34, 36, 40)
	local M = Enum.Material.Metal
	local function brillant(p) p.Reflectance = 0.25 return p end
	local function coin(nom, taille, cf, couleur, mat)
		local w = Instance.new("WedgePart")
		w.Name = nom
		w.Size = taille
		w.CFrame = cf
		w.Color = couleur
		w.Material = mat
		w.CanCollide = false
		w.CanQuery = false
		w.CanTouch = false
		w.Massless = true
		w.CastShadow = false
		w.Parent = outil
		return w
	end
	local h = pieceArme(outil, "Handle", Vector3.new(0.25, 0.25, 0.25), CFrame.new(), g, mg)
	h.Transparency = 1

	-- MANCHE : noir (couleur crosse du skin) avec anneaux, pommeau métal
	pieceArme(outil, "Manche", Vector3.new(0.24, 0.3, 0.9), CFrame.new(0, 0, 0.2), g, mg)
	for i = 0, 3 do
		pieceArme(outil, "Strie", Vector3.new(0.26, 0.32, 0.05), CFrame.new(0, 0, -0.1 + i * 0.2), g:Lerp(Color3.new(0, 0, 0), 0.4), mg)
	end
	pieceArme(outil, "Pommeau", Vector3.new(0.26, 0.34, 0.12), CFrame.new(0, 0, 0.7), c, mc)

	-- GARDE + ANNEAU (côté dos de la lame)
	pieceArme(outil, "Garde", Vector3.new(0.14, 0.62, 0.09), CFrame.new(0, 0.1, -0.3), c, mc)
	local centreAnneau, r = Vector3.new(0, 0.5, -0.14), 0.15
	for k = 0, 9 do
		local a = math.rad(k * 36)
		local pos = centreAnneau + Vector3.new(0, r * math.cos(a), r * math.sin(a))
		local tangente = Vector3.new(0, -math.sin(a), math.cos(a))
		pieceArme(outil, "Anneau", Vector3.new(0.07, 0.07, 0.11), CFrame.lookAt(pos, pos + tangente, Vector3.new(1, 0, 0)), c, mc)
	end

	-- LAME : corps + fil clair + gouttière + pointe (le dos descend vers la pointe)
	brillant(pieceArme(outil, "Lame", Vector3.new(0.05, 0.4, 1.3), CFrame.new(0, 0, -1.0), acier, M))
	brillant(pieceArme(outil, "Fil", Vector3.new(0.056, 0.07, 1.3), CFrame.new(0, -0.17, -1.0), filClair, M))
	brillant(pieceArme(outil, "FilPointe", Vector3.new(0.056, 0.07, 0.42), CFrame.new(0, -0.17, -1.85), filClair, M))
	brillant(coin("Pointe", Vector3.new(0.05, 0.4, 0.55), CFrame.new(0, 0, -1.925), acier, M))
	pieceArme(outil, "Gouttiere", Vector3.new(0.058, 0.035, 0.85), CFrame.new(0, 0.07, -0.95), acier:Lerp(Color3.new(0, 0, 0), 0.35), M)
	-- trou ovale près de la garde
	pieceArme(outil, "Trou", Vector3.new(0.06, 0.09, 0.12), CFrame.new(0, 0.08, -0.56), creux, M)
	for _, dz in ipairs({ -0.06, 0.06 }) do
		pieceArme(outil, "Trou", Vector3.new(0.06, 0.09, 0.09), CFrame.new(0, 0.08, -0.56 + dz), creux, M, CYL) -- axe du cylindre = X = face de la lame
	end
	-- dents sur le dos de la lame
	for i = 0, 6 do
		brillant(coin("Dent", Vector3.new(0.05, 0.06, 0.075), CFrame.new(0, 0.23, -0.5 - i * 0.075), acier, M))
	end
	if skin.accent then
		pieceArme(outil, "Lueur", Vector3.new(0.06, 0.03, 0.8), CFrame.new(0, 0.07, -0.97), skin.accent, Enum.Material.Neon)
	end
	souder(outil, h)
	return outil
end

-- Sheriff en vrai modèle 3D (fait dans Blender) : un Model « SheriffMesh » dans ReplicatedStorage.
-- Les pièces « Marqueur_* » donnent le bout du canon, la prise, le haut, le centre du barillet et la visée.
-- Chaque pièce a sa zone dans le nom (Corps, Bordure, Crosse, Neon, Fonce) pour les couleurs des skins.
-- Pareil pour le couteau : « KnifeMesh » (blender/couteau.py), zones en plus : Acier (lame), Clair (fil).
local LONGUEUR_SHERIFF = 2.3 -- distance prise → bout du canon en studs (même taille qu'avant)
local LONGUEUR_COUTEAU = 2.3 -- distance prise → pointe de la lame en studs
local sourceMesh = ReplicatedStorage:FindFirstChild("SheriffMesh")
local sourceCouteau = ReplicatedStorage:FindFirstChild("KnifeMesh")

local function construireArmeMesh(nomOutil, skin, source, longueur)
	local function trouver(nom)
		for _, o in ipairs(source:GetDescendants()) do
			if o:IsA("BasePart") and string.find(o.Name, nom, 1, true) then return o end
		end
		return nil
	end
	local mBout, mPrise, mHaut = trouver("Marqueur_Bout"), trouver("Marqueur_Prise"), trouver("Marqueur_Haut")
	if not (mBout and mPrise and mHaut) then
		warn("[SIX SHOTS] " .. source.Name .. " : marqueurs introuvables, on garde l'arme en blocs.")
		return nil
	end
	local prise = mPrise.Position
	local haut = (mHaut.Position - prise).Unit
	local avant = mBout.Position - prise
	avant = (avant - haut * avant:Dot(haut)).Unit
	local droite = avant:Cross(haut)
	local repere = CFrame.fromMatrix(prise, droite, haut, -avant)
	local k = longueur / math.max(0.01, repere:PointToObjectSpace(mBout.Position).Magnitude)

	local outil = nouveau("Tool", { Name = nomOutil, CanBeDropped = false, RequiresHandle = true, ManualActivationOnly = true, ToolTip = nomOutil })
	outil:SetAttribute("Skin", skin.id)
	-- (2026-12-10) SKINS SIMPLES (docs/skins_simples/CONTRAT.md) : le finisher vient de la fiche (attribut lu par
	-- lancerFinisher) ; les textures PBR sont des SurfaceAppearance « modèles » rangées en mode Edit dans
	-- ReplicatedStorage.SkinsSA.<textures> (« Arme » = atlas des 11 pièces texturées du RGX, « Lame » = plat de la
	-- lame du couteau) : un script en jeu ne peut pas régler les cartes d'une SurfaceAppearance, il peut la cloner.
	local ck = (nomOutil == "Knife") and type(skin.couteau) == "table" and skin.couteau or nil
	if nomOutil == "Sheriff" and type(skin.finisher) == "string" then outil:SetAttribute("Finisher", skin.finisher) end
	-- (2026-12-10) PROFIL des skins de base (docs/skins_basiques) : « Basique » = animations des pièces et sons communs,
	-- lus par le client (ClientJeu : vue.profil ; AnimsSkins : offsetsBasique, killBasique)
	if nomOutil == "Sheriff" and type(skin.profil) == "string" then outil:SetAttribute("Profil", skin.profil) end
	-- (2026-12-10) bundle (couteau à lui) : le couteau a aussi le profil (gestes et sons du bundle, AnimsHollyquill)
	if nomOutil == "Knife" and skin.modeleCouteau and type(skin.profil) == "string" then outil:SetAttribute("Profil", skin.profil) end
	if type(skin.rarete) == "string" then outil:SetAttribute("RareteSkin", skin.rarete) end
	if ck then
		-- couteau assorti : la carte d'arme du HUD affiche « KNIFE » + le nom du skin (voir majCarteArme)
		outil:SetAttribute("NomSkin", skin.nom)
		outil:SetAttribute("PrixSkin", skin.prix)
	end
	local dossierSA = type(skin.textures) == "string" and ReplicatedStorage:FindFirstChild("SkinsSA")
	dossierSA = dossierSA and dossierSA:FindFirstChild(skin.textures)
	local saEntier = nomOutil == "Knife" and dossierSA and dossierSA:FindFirstChild("Couteau") -- (camouflage : tout le couteau)
	local saSkin = saEntier or (dossierSA and dossierSA:FindFirstChild(nomOutil == "Knife" and "Lame" or "Arme"))
	if type(skin.textures) == "string" and not saSkin and (nomOutil == "Sheriff" or skin.modeleCouteau) then
		warn("[SIX SHOTS] skin " .. skin.id .. " : ReplicatedStorage.SkinsSA." .. skin.textures .. (nomOutil == "Sheriff" and ".Arme" or ".Couteau")
			.. " introuvable (textures de base gardées).")
	end
	local h = pieceArme(outil, "Handle", Vector3.new(0.25, 0.25, 0.25), CFrame.new(), skin.crosse, Enum.Material.SmoothPlastic)
	h.Transparency = 1
	local b = skin.bordure or Color3.fromRGB(196, 198, 204)
	for _, p in ipairs(source:GetDescendants()) do
		if p:IsA("BasePart") and not string.find(p.Name, "Marqueur", 1, true) then
			local c = p:Clone()
			for _, enfant in ipairs(c:GetChildren()) do
				if enfant:IsA("JointInstance") or enfant:IsA("WeldConstraint") then enfant:Destroy() end
			end
			-- textures du skin simple : remplace la SurfaceAppearance des pièces texturées (Sheriff : toutes celles
			-- qui en ont une = l'atlas ; couteau : seulement le plat de la lame « Teinte_Lame »)
			if saSkin and c:FindFirstChildOfClass("SurfaceAppearance") and (nomOutil ~= "Knife" or saEntier or string.find(c.Name, "Teinte", 1, true)) then
				for _, enfant in ipairs(c:GetChildren()) do
					if enfant:IsA("SurfaceAppearance") then enfant:Destroy() end
				end
				saSkin:Clone().Parent = c
			end
			local loc = repere:ToObjectSpace(p.CFrame)
			c.Size = p.Size * k
			c.CFrame = CFrame.new(loc.Position * k) * loc.Rotation
			c.Anchored = false
			c.CanCollide = false
			c.CanQuery = false
			c.CanTouch = false
			c.Massless = true
			c.CastShadow = false
			local n = c.Name
			-- la lame « Teinte » garde sa texture (dégradé rose / violet importé avec le .fbx)
			if c:IsA("MeshPart") and not string.find(n, "Teinte", 1, true) then c.TextureID = "" end
			if source:GetAttribute("CouleursFixes") == true then
				-- modèle « tout fait » (Water Gun) : couleurs, matières, transparences et textures viennent du modèle
				-- (verre du réservoir, eau peinte dans les sommets, néons, SurfaceAppearance) : on ne touche à rien
				-- (2026-12-10) sauf les ampoules de guirlande du Hollyquill : allumées (néon) vues de loin et au lobby ;
				-- en vue FPS le client les éteint une par une avec les balles (AnimsHollyquill)
				if string.sub(n, 1, 8) == "Ampoule_" then c.Material = Enum.Material.Neon end
				-- (2026-12-11) et la lave et les yeux du Wyrmfire : rougeoyants (néon) vus de loin et au lobby ; en vue FPS
				-- le client fait varier leur chaleur (AnimsWyrmfire)
				if string.sub(n, 1, 5) == "Lave_" or string.sub(n, 1, 13) == "Barillet_Lave" or string.sub(n, 1, 4) == "Yeux" then
					c.Material = Enum.Material.Neon
				end
			elseif string.find(n, "Teinte", 1, true) then
				c.Color = Color3.fromRGB(205, 45, 135) -- couleur de secours si la texture n'a pas été importée
				c.Material = Enum.Material.Metal
				c.Reflectance = 0.3 -- acier poli : renvoie le ciel et le soleil
			elseif string.find(n, "Bordeaux", 1, true) then
				c.Color = Color3.fromRGB(112, 22, 58) -- garde, anneau et capot
				c.Material = Enum.Material.Metal
				c.Reflectance = 0.12
			elseif string.find(n, "Noir", 1, true) then
				-- manche : caoutchouc noir, parties striées en relief
				c.Color = Color3.fromRGB(24, 24, 27)
				c.Material = string.find(n, "Strie", 1, true) and Enum.Material.DiamondPlate or Enum.Material.SmoothPlastic
			elseif string.find(n, "Verre", 1, true) then
				-- coque translucide fumée (polycarbonate / verre trempé RGX)
				c.Color = Color3.fromRGB(16, 26, 32)
				c.Material = Enum.Material.Glass
				c.Transparency = 0.62
				c.Reflectance = 0.25
			elseif string.find(n, "Neon", 1, true) then
				if skin.accent then
					c.Color = skin.accent
					c.Material = Enum.Material.Neon
				elseif p.Material == Enum.Material.Neon then
					c.Color = p.Color
					c.Material = Enum.Material.Neon
				else
					c.Color = b
					c.Material = Enum.Material.Metal
				end
			elseif string.find(n, "Reflet", 1, true) then
				-- reflet du soleil sur la lame : invisible ici, allumé par le client selon l'angle du soleil
				c.Color = Color3.fromRGB(255, 255, 255)
				c.Material = Enum.Material.Neon
				c.Transparency = 1
			elseif string.find(n, "Clair", 1, true) then
				c.Color = Color3.fromRGB(236, 239, 243) -- fil affûté, très brillant
				c.Material = Enum.Material.Metal
				c.Reflectance = 0.55
			elseif string.find(n, "Poli", 1, true) then
				c.Color = Color3.fromRGB(196, 201, 209) -- grand biseau poli miroir
				c.Material = Enum.Material.Metal
				c.Reflectance = 0.45
			elseif string.find(n, "Acier", 1, true) then
				c.Color = Color3.fromRGB(138, 143, 151) -- acier satiné (haut de la lame), même couleur pour tous les skins
				c.Material = Enum.Material.Metal
				c.Reflectance = 0.18
			elseif string.find(n, "Bordure", 1, true) then
				c.Color = b
				c.Material = Enum.Material.Metal
			elseif string.find(n, "Rouge", 1, true) then
				c.Color = Color3.fromRGB(158, 52, 34) -- manche rouge du couteau (comme la capture)
				c.Material = Enum.Material.SmoothPlastic
			elseif string.find(n, "Crosse", 1, true) then
				c.Color = skin.crosse
				c.Material = Enum.Material[skin.matCrosse]
			elseif string.find(n, "Fonce", 1, true) then
				c.Color = Color3.fromRGB(26, 27, 31)
				c.Material = Enum.Material.Metal
			else
				c.Color = skin.corps
				c.Material = Enum.Material[skin.matCorps]
			end
			-- (2026-12-10) SKINS SIMPLES (CONTRAT.md) : couteau assorti, néons « mats » et verre teinté
			if source:GetAttribute("CouleursFixes") ~= true then
				local function matiere(nomMat)
					local okM, m = pcall(function() return Enum.Material[nomMat] end)
					return (okM and typeof(m) == "EnumItem") and m or nil
				end
				local zone = ck and ((string.find(n, "Bordeaux", 1, true) and "Garde") or (string.find(n, "Noir_Strie", 1, true) and "Stries")
					or (string.find(n, "Noir", 1, true) and "Manche") or (string.find(n, "Fonce", 1, true) and "Plaquettes")
					or (string.find(n, "Acier_Vis", 1, true) and "Vis")) or nil
				if zone then
					local cle = string.lower(string.sub(zone, 1, 1)) .. string.sub(zone, 2)
					local couleur = ck[cle] or (zone == "Stries" and ck.manche) or nil
					if typeof(couleur) == "Color3" then c.Color = couleur end
					local m = type(ck["mat" .. zone]) == "string" and matiere(ck["mat" .. zone])
					if m then c.Material = m end
					if type(ck["reflet" .. zone]) == "number" then c.Reflectance = ck["reflet" .. zone] end
				end
				-- (2026-12-11, mission LOBBY) COUTEAUX SEULS : lame (plat « Teinte ») de couleur unie au lieu du dégradé
				if ck and typeof(ck.lame) == "Color3" and string.find(n, "Teinte", 1, true) then
					if c:IsA("MeshPart") then c.TextureID = "" end
					for _, e in ipairs(c:GetChildren()) do
						if e:IsA("SurfaceAppearance") then e:Destroy() end
					end
					c.Color = ck.lame
					c.Material = (type(ck.matLame) == "string" and matiere(ck.matLame)) or Enum.Material.Metal
					c.Reflectance = type(ck.refletLame) == "number" and ck.refletLame or 0.2
					if type(ck.transLame) == "number" then c.Transparency = ck.transLame end
				end
				if type(skin.neonMat) == "string" and string.find(n, "Neon", 1, true) and matiere(skin.neonMat) then
					-- néons éteints : incrustation de la couleur d'accent dans la matière choisie (le client ne les anime pas)
					c.Material = matiere(skin.neonMat)
					c.Color = skin.accent or b
					c:SetAttribute("NeonMat", true)
				end
				if typeof(skin.verre) == "Color3" and string.find(n, "Verre", 1, true) then
					c.Color = skin.verre
					if type(skin.transVerre) == "number" then c.Transparency = skin.transVerre end
					c:SetAttribute("VerreSkin", true)
				end
			end
			c.Parent = outil
		end
	end
	local mCentre, mVisee = trouver("Marqueur_Centre"), trouver("Marqueur_Visee")
	outil:SetAttribute("CentreBarillet", mCentre and repere:PointToObjectSpace(mCentre.Position) * k or Vector3.new(0, 0.5, -0.42))
	outil:SetAttribute("LigneVisee", mVisee and (repere:PointToObjectSpace(mVisee.Position) * k).Y or 0.87)
	local mChien = trouver("Marqueur_AxeChien")
	if mChien then outil:SetAttribute("AxeChien", repere:PointToObjectSpace(mChien.Position) * k) end
	-- (2026-12-10) skins de base : axe de la détente et axe de bascule de la grue (le barillet s'ouvre autour)
	local mDetente, mGrue = trouver("Marqueur_AxeDetente"), trouver("Marqueur_AxeGrue")
	if mDetente then outil:SetAttribute("AxeDetente", repere:PointToObjectSpace(mDetente.Position) * k) end
	if mGrue then outil:SetAttribute("AxeGrue", repere:PointToObjectSpace(mGrue.Position) * k) end
	-- (2026-12-10) Hollyquill : axes des crêtes de piquants (Marqueur_AxeEpines_i, + leur angle « dressé » et leur angle
	-- max en attributs AngleDresse / AngleMax du repère, en degrés) et axe du grelot du couteau (Marqueur_AxeGrelot)
	for _, o in ipairs(source:GetDescendants()) do
		if o:IsA("BasePart") then
			local i = string.match(o.Name, "^Marqueur_AxeEpines_(%d+)")
			if i then
				outil:SetAttribute("AxeEpines_" .. i, repere:PointToObjectSpace(o.Position) * k)
				if type(o:GetAttribute("AngleDresse")) == "number" then outil:SetAttribute("AngleEpines_" .. i, o:GetAttribute("AngleDresse")) end
				if type(o:GetAttribute("AngleMax")) == "number" then outil:SetAttribute("AngleMaxEpines_" .. i, o:GetAttribute("AngleMax")) end
			elseif string.find(o.Name, "Marqueur_AxeGrelot", 1, true) then
				outil:SetAttribute("AxeGrelot", repere:PointToObjectSpace(o.Position) * k)
			elseif string.find(o.Name, "Marqueur_AxeMachoire", 1, true) then
				-- (2026-12-11) Wyrmfire : axe de la mâchoire du dragon (+ son angle « ouvert » et son angle max, attributs
				-- AngleOuvert / AngleMax du repère, en degrés) ; lus par AnimsWyrmfire
				outil:SetAttribute("AxeMachoire", repere:PointToObjectSpace(o.Position) * k)
				if type(o:GetAttribute("AngleOuvert")) == "number" then outil:SetAttribute("AngleMachoire", o:GetAttribute("AngleOuvert")) end
				if type(o:GetAttribute("AngleMax")) == "number" then outil:SetAttribute("AngleMaxMachoire", o:GetAttribute("AngleMax")) end
			elseif string.find(o.Name, "Marqueur_Naseaux", 1, true) then
				outil:SetAttribute("Naseaux", repere:PointToObjectSpace(o.Position) * k)
			elseif string.find(o.Name, "Marqueur_AxeMobile_G", 1, true) then
				outil:SetAttribute("AxeMobileG", repere:PointToObjectSpace(o.Position) * k)
			elseif string.find(o.Name, "Marqueur_AxeMobile_D", 1, true) then
				outil:SetAttribute("AxeMobileD", repere:PointToObjectSpace(o.Position) * k)
			elseif string.find(o.Name, "Marqueur_AxeNoyau", 1, true) then
				outil:SetAttribute("AxeNoyau", repere:PointToObjectSpace(o.Position) * k)
			else
				-- (2026-12-15) Export générique de tout marqueur d'axe personnalisé « Marqueur_Axe<Nom> » (skins Épiques v2)
				local suffixe = string.match(o.Name, "^Marqueur_Axe([%w_]+)$")
				if suffixe and suffixe ~= "Chien" and suffixe ~= "Detente" and suffixe ~= "Grue" then
					outil:SetAttribute("Axe" .. suffixe, repere:PointToObjectSpace(o.Position) * k)
				end
			end
		end
	end
	local bout = Instance.new("Attachment")
	bout.Name = "Bout"
	bout.Position = repere:PointToObjectSpace(mBout.Position) * k
	bout.Parent = h
	-- Sheriff RGX : ajoute le module écran OLED (masque définitivement le « 06 » statique et porte le compteur de kill streak)
	if nomOutil == "Sheriff" and source:FindFirstChild("Aile_Gauche", true) ~= nil and source:FindFirstChild("Shroud_Haut", true) ~= nil then
		local accentRGX = skin.accent or Color3.fromRGB(43, 255, 110)
		outil:SetAttribute("EstRGX", true)
		outil:SetAttribute("AccentRGX", accentRGX)
		local sr = k / 8.4192
		local norm = Vector3.new(-0.9745, 0, -0.2243).Unit
		local tang = Vector3.new(-0.2243, 0, 0.9745).Unit
		local upV = Vector3.new(0, 1, 0)
		local posEcran = (Vector3.new(-0.1680, 0.6761, -0.0258) + tang * (-0.004) + upV * (-0.002) + norm * 0.0165) * sr
		local ecran = pieceArme(
			outil,
			"Compteur_Ecran",
			Vector3.new(0.194, 0.126, 0.026) * sr,
			CFrame.fromMatrix(posEcran, tang, upV, norm),
			Color3.fromRGB(6, 10, 13),
			Enum.Material.SmoothPlastic
		)
		ecran.Reflectance = 0.06
	elseif nomOutil == "Sheriff" and (skin.profil == "Rare" or skin.profil == "Epic" or skin.profil == "Requiem") then
		outil:SetAttribute("AccentRGX", skin.accent or Color3.fromRGB(64, 214, 255))
	end
	souder(outil, h)
	return outil
end

if sourceMesh then
	print("[SIX SHOTS] SheriffMesh trouvé : le Sheriff utilise le modèle 3D.")
end
if sourceCouteau then
	print("[SIX SHOTS] KnifeMesh trouvé : le couteau utilise le modèle 3D.")
end

for _, s in ipairs(SKINS) do
	local srcSheriff = (s.modele and ReplicatedStorage:FindFirstChild(s.modele)) or sourceMesh
	local a = (srcSheriff and construireArmeMesh("Sheriff", s, srcSheriff, LONGUEUR_SHERIFF)) or construireSheriff(s)
	a.Name = "Sheriff_" .. s.id
	a.Parent = dossierModeles
	-- (2026-12-10) skin sans couteau à lui (skins de base) : l'apparence du couteau de base (CONFIG.COUTEAU_BASE) ; l'outil
	-- garde l'attribut Skin du skin (le client retrouve Knife_<skin>) et la carte du HUD affiche « KNIFE » seul
	local sCouteau = s
	-- (2026-12-11) idem pour un skin « revolver seul » (couteauBase = true : le Wyrmfire ; LOBBY v4 : aussi Gaia, le RGX
	-- et ses couleurs, le Water Gun). CONFIG.COUTEAU_BASE = la fiche du Classic.
	if (s.profil == "Basique" or s.couteauBase == true) and s.couteau == nil then sCouteau = CONFIG.COUTEAU_BASE end
	-- (2026-12-10) bundle : son propre modèle de couteau (même lame et mêmes repères que celui de base)
	local srcCouteau = (s.modeleCouteau and ReplicatedStorage:FindFirstChild(s.modeleCouteau)) or sourceCouteau
	if s.modeleCouteau and not ReplicatedStorage:FindFirstChild(s.modeleCouteau) then
		warn("[SIX SHOTS] skin " .. s.id .. " : ReplicatedStorage." .. s.modeleCouteau .. " introuvable (couteau de base).")
	end
	local k = (srcCouteau and construireArmeMesh("Knife", sCouteau, srcCouteau, LONGUEUR_COUTEAU)) or construireCouteau(sCouteau)
	k:SetAttribute("Skin", s.id)
	k.Name = "Knife_" .. s.id
	k.Parent = dossierModeles
end
-- (2026-12-11, mission LOBBY) COUTEAUX SEULS (LobbyCommun, type « couteau ») : le couteau de base recoloré (look = zones
-- garde / manche / stries / plaquettes / vis / lame) ; mêmes animations, même portée, même touché
for _, o in ipairs(LOBBY.C.OBJETS) do
	local base = CONFIG.COUTEAU_BASE -- la fiche du Classic
	-- (2026-12-31, mission COUTEAUX) ou un couteau à lui : `modele` = son modèle dans ReplicatedStorage (mêmes repères de prise
	-- que le Classic), `profil` = sa fiche du registre Couteaux (gestes, sons, finisher), `textures` = son dossier SkinsSA (un
	-- camouflage : la SurfaceAppearance « Couteau » habille toutes les pièces texturées). Modèle absent : pas fabriqué, donc
	-- jamais montré ni équipé (Economie.installe)
	local source = o.modele and ReplicatedStorage:FindFirstChild(o.modele) or (type(o.look) == "table" and sourceCouteau) or nil
	if o.type == "couteau" and base and source then
		local s = table.clone(base)
		s.id, s.nom, s.prix, s.couteau, s.accent = o.id, o.nom, LOBBY.C.RARETE[o.rarete].prixEq, o.look or {}, nil
		s.rarete, s.modeleCouteau, s.profil, s.textures = o.rarete, o.modele, o.profil, o.textures
		local k = construireArmeMesh("Knife", s, source, LONGUEUR_COUTEAU)
		if k then
			k:SetAttribute("Skin", o.id)
			k.Name = "Knife_" .. o.id
			k.Parent = dossierModeles
		end
	end
end

local function cloneArme(type, skinId)
	local modele = LOBBY.Couleurs.modele(type, skinId) or dossierModeles:FindFirstChild(type .. "_" .. CONFIG.SKIN_DEPART)
	local o = modele:Clone()
	o.Name = type
	-- (2026-12-31, équité) dans la main, vu par les autres, un couteau à lui n'est pas plus lumineux que le Classic. Celui de son
	-- porteur est fabriqué chez lui (ArenaModeles) : il garde ses lueurs
	if type == "Knife" and LOBBY.Couteaux.FICHES[o:GetAttribute("Profil") or ""] then
		for _, d in ipairs(o:GetDescendants()) do
			if d.Name == "Corps_Foyer" then d.Material = Enum.Material.SmoothPlastic end
			if d:IsA("SurfaceAppearance") then pcall(function() d.EmissiveStrength = 0 end) end
		end
	end
	return o
end

---------------------------------------------------------------------------
-- LES 6 MAPS (petites, faciles à lire)
---------------------------------------------------------------------------
local dossierCartes = nouveau("Folder", { Name = "ArenaCartes" }, workspace)
local dossierBots = nouveau("Folder", { Name = "ArenaBots" }, workspace)
local dossierParc = nouveau("Folder", { Name = "ArenaParc" }, workspace)
pcall(function()
	local PS = game:GetService("PhysicsService")
	PS:RegisterCollisionGroup("ArenaGrillage")
	PS:RegisterCollisionGroup("ArenaRayonTir")
	PS:CollisionGroupSetCollidable("ArenaGrillage", "ArenaRayonTir", false)
	PS:CollisionGroupSetCollidable("ArenaGrillage", "Default", true)
end)
local rng = Random.new(2026)
local M = Enum.Material

local function outilsCarte(dossier, O)
	local t = {}
	function t.b(sx, sy, sz, x, y, z, couleur, mat, ry, forme, nom)
		return bloc(dossier, Vector3.new(sx, sy, sz), CFrame.new(O + Vector3.new(x, y, z)) * CFrame.Angles(0, ry or 0, 0), couleur, mat, nom, forme)
	end
	-- bloc posé au sol (ou sur une hauteur "base")
	function t.pose(sx, sy, sz, x, z, couleur, mat, ry, base, nom)
		return t.b(sx, sy, sz, x, (base or 0) + sy / 2, z, couleur, mat, ry, nil, nom)
	end
	-- cylindre vertical (y = centre)
	function t.cyl(h, d, x, y, z, couleur, mat, nom)
		return bloc(dossier, Vector3.new(h, d, d), CFrame.new(O + Vector3.new(x, y, z)) * CFrame.Angles(0, 0, math.pi / 2), couleur, mat, nom, CYL)
	end
	function t.boule(d, x, y, z, couleur, mat)
		return bloc(dossier, Vector3.new(d, d, d), CFrame.new(O + Vector3.new(x, y, z)), couleur, mat, "Boule", Enum.PartType.Ball)
	end
	function t.echelle(x, z, h, base)
		local th = math.ceil(h / 2) * 2
		local tr = Instance.new("TrussPart")
		tr.Anchored = true
		tr.Size = Vector3.new(2, th, 2)
		tr.CFrame = CFrame.new(O + Vector3.new(x, (base or 0) + th / 2, z))
		tr.Color = Color3.fromRGB(70, 72, 78)
		tr.Material = M.Metal
		tr.Parent = dossier
		return tr
	end
	-- rampe : monte vers -Z local (ry = 0 → vers -Z, math.pi → +Z, -math.pi/2 → +X, math.pi/2 → -X)
	function t.rampe(x, z, largeur, h, longueur, ry, couleur, mat)
		local a = math.atan2(h, longueur)
		local L = math.sqrt(h * h + longueur * longueur)
		return bloc(dossier, Vector3.new(largeur, 1, L), CFrame.new(O + Vector3.new(x, h / 2, z)) * CFrame.Angles(0, ry or 0, 0) * CFrame.Angles(a, 0, 0), couleur, mat, "Rampe")
	end
	function t.sol(taille, couleur, mat)
		return t.b(taille, 4, taille, 0, -2, 0, couleur, mat, 0, nil, "Sol")
	end
	function t.murs(demi, h, couleur, mat)
		for _, m in ipairs({ { 0, -demi, demi * 2 + 2, 2 }, { 0, demi, demi * 2 + 2, 2 }, { -demi, 0, 2, demi * 2 + 2 }, { demi, 0, 2, demi * 2 + 2 } }) do
			if h > 0 then t.b(m[3], h, m[4], m[1], h / 2, m[2], couleur, mat, 0, nil, "Mur") end
			local inv = t.b(m[3], 300, m[4], m[1], 150, m[2], Color3.new(1, 1, 1), nil, 0, nil, "MurInvisible")
			inv.Transparency = 1
			inv.CanQuery = false
			inv.CastShadow = false
		end
	end
	function t.caisse(x, z, taille, base, ry, couleur)
		return t.pose(taille, taille, taille, x, z, couleur or Color3.fromRGB(150, 112, 72), M.WoodPlanks, ry, base, "Caisse")
	end
	function t.tonneau(x, z, couleur)
		return t.cyl(3.4, 2.6, x, 1.7, z, couleur or Color3.fromRGB(60, 90, 140), M.Metal, "Tonneau")
	end
	function t.lumiere(x, y, z, couleur, portee, intensite)
		local p = t.b(1.2, 0.4, 1.2, x, y, z, couleur, M.Neon, 0, nil, "Lampe")
		nouveau("PointLight", { Color = couleur, Range = portee or 30, Brightness = intensite or 1.5, Shadows = true }, p)
		return p
	end
	t.dossier = dossier
	t.O = O
	return t
end

-- surfaces mates : MaterialVariant avec une carte de rugosité blanche (MaterialService.ArenaMat)
local MATERIAU_MAT = "ArenaMat"
if not game:GetService("MaterialService"):FindFirstChild(MATERIAU_MAT) then
	warn("[SIX SHOTS] MaterialService." .. MATERIAU_MAT .. " manquant : surfaces non mates")
	MATERIAU_MAT = ""
end

-- (2026-12-10) MAPS FAITES DANS BLENDER (SANDBAR, VERTEX, SNOWGLOBE) : même chaîne que GRIDLOCK. Le modèle
-- ServerStorage.<nomModele> (posé par blender/maps/<id>/<id>_installer.lua) est cloné au centre de la map, puis on
-- ajoute les murs invisibles de l'enceinte (jusqu'à Y = 300) et les barils explosifs (même baril que GRIDLOCK).
-- Sans le modèle : erreur -> la map est marquée indisponible et n'est jamais proposée au vote.
local function construireCarteModele(t, nomModele, demi, barils)
	local dossier, O = t.dossier, t.O
	local src = game:GetService("ServerStorage"):FindFirstChild(nomModele)
	assert(src, "ServerStorage." .. nomModele .. " manquant (lancer son installeur en Edit)")
	local m = src:Clone()
	m:PivotTo(CFrame.new(O))
	m.Parent = dossier
	local ep = 4
	for _, w in ipairs({
		{ 0, -(demi + ep / 2), demi * 2 + ep * 2, ep }, { 0, demi + ep / 2, demi * 2 + ep * 2, ep },
		{ -(demi + ep / 2), 0, ep, demi * 2 + ep * 2 }, { demi + ep / 2, 0, ep, demi * 2 + ep * 2 },
	}) do
		local inv = t.b(w[3], 300, w[4], w[1], 150, w[2], Color3.new(1, 1, 1), nil, 0, nil, "MurInvisible")
		inv.Transparency = 1
		inv.CanQuery = false
		inv.CastShadow = false
	end
	local rouge, blanc = Color3.fromRGB(220, 43, 43), Color3.fromRGB(240, 244, 248)
	local function cyl(diam, haut, x, baseY, z, couleur, parent, nom, opts)
		opts = opts or {}
		local p = Instance.new("Part")
		p.Name = nom
		p.Anchored = true
		p.Shape = Enum.PartType.Cylinder
		p.Size = Vector3.new(haut, diam, diam)
		p.CFrame = CFrame.new(O + Vector3.new(x, baseY + haut / 2, z)) * CFrame.Angles(0, 0, math.pi / 2)
		p.Color = couleur
		p.Material = opts.mat or Enum.Material.SmoothPlastic
		if p.Material == Enum.Material.SmoothPlastic then p.MaterialVariant = MATERIAU_MAT end
		p.CanCollide = opts.col ~= false
		p.CanQuery = opts.col ~= false
		p.CanTouch = false
		p.CastShadow = opts.col ~= false
		p.EnableFluidForces = false
		p.Parent = parent
		return p
	end
	-- barils : { x, z } (posés au sol en Y = 0) ou { x, y, z } (posés sur une plateforme à la hauteur y)
	for i, pos in ipairs(barils) do
		local x, y, z = pos[1], (#pos >= 3) and pos[2] or 0, (#pos >= 3) and pos[3] or pos[2]
		local mdl = nouveau("Model", { Name = "BarilExplosif_" .. i }, dossier)
		mdl:SetAttribute("BarilExplosif", true)
		mdl:SetAttribute("Explose", false)
		local bord, cercle = Color3.fromRGB(162, 24, 26), Color3.fromRGB(186, 30, 32)
		local pieces = {
			cyl(2.90, 0.18, x, y + 0.08, z, bord, mdl, "BarilRebordBas"),
			cyl(2.68, 1.16, x, y + 0.26, z, rouge, mdl, "BarilBas"),
			cyl(2.92, 0.18, x, y + 1.42, z, cercle, mdl, "BarilCerclage1"),
			cyl(2.70, 1.14, x, y + 1.60, z, blanc, mdl, "BarilBande"),
			cyl(2.92, 0.18, x, y + 2.74, z, cercle, mdl, "BarilCerclage2"),
			cyl(2.68, 1.16, x, y + 2.92, z, rouge, mdl, "BarilHaut"),
			cyl(2.90, 0.18, x, y + 4.08, z, bord, mdl, "BarilRebordHaut"),
		}
		cyl(2.46, 0.04, x, y + 4.26, z, Color3.fromRGB(190, 34, 36), mdl, "BarilCouvercle", { col = false })
		cyl(0.50, 0.16, x + 0.62, y + 4.30, z, Color3.fromRGB(42, 51, 66), mdl, "BarilBouchon", { col = false, mat = Enum.Material.Metal })
		for _, p in ipairs(pieces) do p:SetAttribute("BarilExplosif", true) end
		mdl.PrimaryPart = pieces[4]
	end
end

-- Chaque map : nom, petite description, couleur (pour les cartes du vote), lumière, et fonction qui la construit.
local CARTES = {
	{
		id = "Toybox", nom = "TOYBOX", desc = "Retro brick fortress", couleur = "#26E85F",
		image = "rbxassetid://136500333611302", -- (2026-12-10) aperçu du vote : vue aérienne en plongée (même cadrage pour toutes les maps)
		demi = 120,
		-- DA "Pixel / Classic LEGO / Retro Toybox modernisé" : ciel aqua-cyan lumineux, ombres bleu-lavande fraîches
		-- et lumineuses (jamais noires ni grises), éclat discret sur les créneaux blancs, zéro reflet éblouissant.
		lumiere = {
			surMesure = true,
			heure = 14.1, latitude = 34, eclat = 2.55,
			ambiance = Color3.fromRGB(124, 148, 224),
			dehors = Color3.fromRGB(138, 162, 234),
			shiftHaut = Color3.fromRGB(255, 250, 236),
			shiftBas = Color3.new(0, 0, 0),
			envDiff = 0.08, envSpec = 0,
			ombres = true, ombre = 0.22,
			densite = 0.15, offset = 0.26,
			atm = Color3.fromRGB(64, 244, 252),
			decay = Color3.fromRGB(18, 226, 250),
			brume = 0.22, glare = 0,
			saturation = 0.24, contraste = 0.10, luminosite = 0.01,
			teinte = Color3.new(1, 1, 1), expo = 0.02,
			nuages = 0.50, nuagesCouleur = Color3.fromRGB(250, 254, 255),
			bloom = { 0.08, 16, 1.85 }, rayons = 0.015,
			ciel = {
				cote = "rbxassetid://85911128924353",
				haut = "rbxassetid://83578194614529",
				bas = "rbxassetid://79287996394018",
			},
		},
		-- 16 spawns équilibrés en périphérie à l'abri des lignes directes (zéro spawn-kill, zéro clipping)
		spawnsPerso = {
			-- Flancs & cour du Château Nord
			Vector3.new(-100, 3.2, -106), Vector3.new(100, 3.2, -106),
			Vector3.new(-108, 3.2, -62),  Vector3.new(102, 3.2, -74),
			Vector3.new(-32, 15.2, -84),  Vector3.new(32, 15.2, -84),
			-- Flanc Est & Tour Squelette
			Vector3.new(108, 3.2, 8),     Vector3.new(76, 13.2, 8),
			-- Sud-Est, Pont Arqué & Canyon Mesa
			Vector3.new(102, 3.2, 98),    Vector3.new(48, 3.2, 106),
			Vector3.new(-8, 3.2, 106),
			-- Flanc & plateaux Mesa Sud-Ouest
			Vector3.new(-108, 3.2, 46),   Vector3.new(-98, 15.2, 76),
			Vector3.new(-66, 21.2, 96),
			-- Colline Voxel Verte & Ruine Rouge Ouest
			Vector3.new(-101, 15.2, -18), Vector3.new(-72, 3.2, 26),
		},
		construire = function(t)
			local dossier, O = t.dossier, t.O
			local S = CONFIG.SURFACES
			local TEX_STUDS = S and S.studs or "rbxassetid://90519024377885"
			local TEX_LOS = S and S.losanges or "rbxassetid://90602027965186"
			local TRANS_STUDS = S and S.transStuds or 0.42
			local TRANS_LOS = S and S.transLosanges or 0.54

			-- Palette codée par quartier (exactement celle de la DA LEGO / Pixel Retro Toybox)
			local C = {
				herbe     = Color3.fromRGB(38, 232, 95),   -- #26E85F pelouse électrique
				herbe2    = Color3.fromRGB(48, 208, 88),   -- #30D058 strates colline verte
				creme     = Color3.fromRGB(242, 233, 200), -- #F2E9C8 place centrale & chemins
				lavande   = Color3.fromRGB(165, 175, 205), -- #A5AFCD bordures dalles & pieds trampolines
				cobalt    = Color3.fromRGB(25, 85, 195),   -- #1955C3 sols & grands escaliers château
				murCh     = Color3.fromRGB(152, 164, 208), -- #98A4D0 murs château & enceinte
				blanc     = Color3.fromRGB(246, 249, 255), -- #F6F9FF créneaux blancs & cadres écrans
				blancSoc  = Color3.fromRGB(220, 228, 246), -- #DCE4F6 socles écrans rétro
				brique    = Color3.fromRGB(218, 112, 54),  -- #DA7036 chemins de ronde château
				orange    = Color3.fromRGB(245, 128, 32),  -- #F58020 strate haute mesa
				terre     = Color3.fromRGB(205, 88, 52),   -- #CD5834 strate moyenne mesa
				ocre      = Color3.fromRGB(168, 102, 72),  -- #A86648 strate basse mesa
				ruine     = Color3.fromRGB(198, 69, 58),   -- #C6453A ruine briques rouges ouest
				bleuRoi   = Color3.fromRGB(18, 72, 180),   -- #1248B4 ossature tour squelette
				bleuCiel  = Color3.fromRGB(45, 155, 235),  -- #2D9BEB piliers & poutres tour/passerelles
				dalleTour = Color3.fromRGB(242, 242, 246), -- #F2F2F6 plateformes claires tour
				jaune     = Color3.fromRGB(255, 210, 28),  -- #FFD21C rampes, escaliers, pont & passerelles
				bandeJ    = Color3.fromRGB(250, 205, 30),  -- #FACD1E bande jaune continue mur périmétrique
				tronc     = Color3.fromRGB(142, 87, 54),   -- #8E5736 tronc arbres LEGO
				feuille   = Color3.fromRGB(88, 224, 60),   -- #58E03C feuillage vert pomme
				feuille2  = Color3.fromRGB(62, 196, 56),   -- #3EC438 feuillage vert pomme haut
				ecran     = Color3.fromRGB(20, 42, 82),    -- #142A52 écran bleu-nuit ardoise
				trampOr   = Color3.fromRGB(255, 165, 20),  -- #FFA514 anneau extérieur trampoline
				trampBleu = Color3.fromRGB(18, 78, 175),   -- #124EAF centre trampoline bleu nuit saturé
				trampCyan = Color3.fromRGB(60, 210, 255),  -- #3CD2FF liseré cyan trampoline
				skyline   = Color3.fromRGB(16, 70, 182),   -- #1046B6 méga-château & tours hors-map
				skyline2  = Color3.fromRGB(24, 88, 204),   -- #1858CC second plan tours hors-map
			}

			local function ajouterTex(p, face, texId, trans, tile)
				nouveau("Texture", {
					Name = "ArenaSurface", Face = face, Texture = texId,
					StudsPerTileU = tile or 2, StudsPerTileV = tile or 2,
					Color3 = Color3.new(1, 1, 1), Transparency = trans,
				}, p)
			end

			-- Brique LEGO générique : faces verticales lisses & mates, dessus à studs (ou losanges pour chemins de ronde)
			local function brique(sx, sy, sz, x, baseY, z, couleur, opts)
				opts = opts or {}
				local p = Instance.new("Part")
				p.Name = opts.nom or "Brique"
				p.Anchored = true
				p.Size = Vector3.new(sx, sy, sz)
				local cf = CFrame.new(O + Vector3.new(x, baseY + sy / 2, z))
				if opts.ry and opts.ry ~= 0 then cf = cf * CFrame.Angles(0, opts.ry, 0) end
				p.CFrame = cf
				p.Color = couleur
				p.Material = M.SmoothPlastic
				p.MaterialVariant = MATERIAU_MAT
				p.TopSurface = Enum.SurfaceType.Smooth
				p.BottomSurface = Enum.SurfaceType.Smooth
				p.CanCollide = opts.col ~= false
				p.CanQuery = opts.query ~= false
				p.CanTouch = opts.touch == true
				p.CastShadow = opts.ombre ~= false
				p.EnableFluidForces = false
				local motif = opts.motif or "studs"
				if motif == "studs" then
					ajouterTex(p, Enum.NormalId.Top, TEX_STUDS, TRANS_STUDS, 2)
				elseif motif == "losanges" then
					ajouterTex(p, Enum.NormalId.Top, TEX_LOS, TRANS_LOS, 2)
				end
				if opts.losFace then
					ajouterTex(p, opts.losFace, TEX_LOS, 0.68, 2)
				end
				p.Parent = dossier
				return p
			end

			-- Rampe de collision invisible ultra-fluide pour glisser sur tous les escaliers sans jamais bloquer
			local function coinGlisse(x, baseY, z, largeur, hauteur, longueur, dir)
				local w = Instance.new("WedgePart")
				w.Name = "RampeGlisse"
				w.Anchored = true
				w.Transparency = 1
				w.CanCollide = true
				w.CanQuery = false
				w.CanTouch = false
				w.CastShadow = false
				w.EnableFluidForces = false
				local ry = 0
				if dir == "-Z" then ry = math.pi
				elseif dir == "+X" then ry = math.pi / 2
				elseif dir == "-X" then ry = -math.pi / 2 end
				w.Size = Vector3.new(largeur, hauteur, longueur)
				w.CFrame = CFrame.new(O + Vector3.new(x, baseY + hauteur / 2, z)) * CFrame.Angles(0, ry, 0)
				w.Parent = dossier
				return w
			end

			-- Escalier LEGO à marches FINES (1 stud de haut) : zéro accroc en glissade, zéro Z-fighting, zéro trou
			-- ouvert = true : marches aériennes fines + dalle inclinée fine (passage libre dessous : pont arqué & tour)
			local function escalier(x0, baseY, z0, largeur, nb, hMarche, profMarche, dir, couleur, motif, ouvert)
				local dx, dz = 0, 0
				if dir == "-Z" then dz = -1
				elseif dir == "+Z" then dz = 1
				elseif dir == "+X" then dx = 1
				elseif dir == "-X" then dx = -1 end
				local longTot = nb * profMarche
				local hautTot = nb * hMarche
				for i = 1, nb do
					local d = (i - 0.5) * profMarche
					local cx = x0 + dx * d
					local cz = z0 + dz * d
					local sx = (dx ~= 0) and profMarche or largeur
					local sz = (dz ~= 0) and profMarche or largeur
					if ouvert then
						local epM = hMarche + 0.55
						local yBas = baseY + i * hMarche - epM
						brique(sx, epM, sz, cx, yBas, cz, couleur, { col = false, query = true, motif = motif or "studs", nom = "Marche" })
					else
						brique(sx, i * hMarche, sz, cx, baseY, cz, couleur, { col = false, query = true, motif = motif or "studs", nom = "Marche" })
					end
				end
				local mx = x0 + dx * (longTot / 2)
				local mz = z0 + dz * (longTot / 2)
				if ouvert then
					local L = math.sqrt(longTot * longTot + hautTot * hautTot)
					local a = math.atan2(hautTot, longTot)
					local ry = 0
					if dir == "-Z" then ry = math.pi
					elseif dir == "+X" then ry = math.pi / 2
					elseif dir == "-X" then ry = -math.pi / 2 end
					local slab = Instance.new("Part")
					slab.Name = "RampeGlisse"
					slab.Anchored = true
					slab.Transparency = 1
					slab.CanCollide = true
					slab.CanQuery = false
					slab.CanTouch = false
					slab.CastShadow = false
					slab.EnableFluidForces = false
					slab.Size = Vector3.new(largeur, 0.7, L)
					slab.CFrame = CFrame.new(O + Vector3.new(mx, baseY + hautTot / 2 - 0.1, mz)) * CFrame.Angles(0, ry, 0) * CFrame.Angles(-a, 0, 0)
					slab.Parent = dossier
				else
					coinGlisse(mx, baseY, mz, largeur, hautTot, longTot, dir)
				end
			end

			-- Rangée de créneaux blancs purs (jamais de chevauchement d'angle, hauteur calibrée pour tirer entre merlons)
			local function creneaux(x1, z1, x2, z2, baseY, ep, pas)
				local lenX, lenZ = math.abs(x2 - x1), math.abs(z2 - z1)
				local estX = lenX >= lenZ
				local L = math.max(lenX, lenZ)
				if L < 1 then return end
				local mx, mz = (x1 + x2) / 2, (z1 + z2) / 2
				brique(estX and L or ep, 1.6, estX and ep or L, mx, baseY, mz, C.blanc, { nom = "Parapet" })
				pas = pas or 8
				local n = math.floor(L / pas)
				for i = 0, n do
					local u = -L / 2 + 2 + i * pas
					if u <= L / 2 - 2 then
						local px = estX and (mx + u) or mx
						local pz = estX and mz or (mz + u)
						brique(estX and 4 or ep, 2.4, estX and ep or 4, px, baseY + 1.6, pz, C.blanc, { nom = "Creneau" })
					end
				end
			end

			-------------------------------------------------------------------
			-- 1. TERRAIN DE BASE & PLACE CENTRALE CRÈME (ZÉRO Z-FIGHTING AU SOL)
			-------------------------------------------------------------------
			brique(240, 4, 240, 0, -4, 0, C.herbe, { nom = "SolPelouse", ombre = false })
			-- Jupes de pelouse hors-arène (aucun vide autour du diorama, zéro chevauchement)
			brique(560, 4, 160, 0, -4.1, -200, C.herbe2, { col = false, query = false, ombre = false, nom = "SolHorizon" })
			brique(560, 4, 160, 0, -4.1, 200, C.herbe2, { col = false, query = false, ombre = false, nom = "SolHorizon" })
			brique(160, 4, 240, -200, -4.1, 0, C.herbe2, { col = false, query = false, ombre = false, nom = "SolHorizon" })
			brique(160, 4, 240, 200, -4.1, 0, C.herbe2, { col = false, query = false, ombre = false, nom = "SolHorizon" })

			-- Place centrale crème (#F2E9C8) bordée de dalles gris-lavande (#A5AFCD) découpées proprement autour des 3 chemins
			brique(96, 0.14, 92, 0, 0, 0, C.creme, { col = false, query = false, ombre = false, nom = "PlaceCreme" })
			-- Bordures Sud (coupées autour de CheminSud X = -12..+8)
			brique(40, 0.10, 4, -32, 0, 48, C.lavande, { col = false, query = false, ombre = false, nom = "BordPlace" })
			brique(44, 0.10, 4, 30, 0, 48, C.lavande, { col = false, query = false, ombre = false, nom = "BordPlace" })
			-- Bordures Ouest (coupées autour de CheminOuest Z = -7..+11)
			brique(4, 0.10, 39, -50, 0, -26.5, C.lavande, { col = false, query = false, ombre = false, nom = "BordPlace" })
			brique(4, 0.10, 35, -50, 0, 28.5, C.lavande, { col = false, query = false, ombre = false, nom = "BordPlace" })
			-- Bordures Est (coupées autour de CheminEst Z = -7..+11)
			brique(4, 0.10, 39, 50, 0, -26.5, C.lavande, { col = false, query = false, ombre = false, nom = "BordPlace" })
			brique(4, 0.10, 35, 50, 0, 28.5, C.lavande, { col = false, query = false, ombre = false, nom = "BordPlace" })

			-- 3 chemins crème rayonnants (bord à bord avec PlaceCreme, zéro chevauchement !)
			brique(16, 0.14, 18, 56, 0, 2, C.creme, { col = false, query = false, ombre = false, nom = "CheminEst" })
			brique(12, 0.10, 2, 58, 0, -8, C.lavande, { col = false, query = false, ombre = false, nom = "BordChemin" })
			brique(12, 0.10, 2, 58, 0, 12, C.lavande, { col = false, query = false, ombre = false, nom = "BordChemin" })

			brique(28, 0.14, 18, -62, 0, 2, C.creme, { col = false, query = false, ombre = false, nom = "CheminOuest" })
			brique(24, 0.10, 2, -64, 0, -8, C.lavande, { col = false, query = false, ombre = false, nom = "BordChemin" })
			brique(24, 0.10, 2, -64, 0, 12, C.lavande, { col = false, query = false, ombre = false, nom = "BordChemin" })

			brique(20, 0.14, 74, -2, 0, 83, C.creme, { col = false, query = false, ombre = false, nom = "CheminSud" })
			brique(2, 0.10, 70, -13, 0, 85, C.lavande, { col = false, query = false, ombre = false, nom = "BordChemin" })
			brique(2, 0.10, 70, 9, 0, 85, C.lavande, { col = false, query = false, ombre = false, nom = "BordChemin" })

			-- Micro-covers bas tactiques posés PILE sur Y = 0.14 (zéro chevauchement avec PlaceCreme !)
			brique(10, 1.4, 10, 0, 0.14, 2, C.lavande, { nom = "SocleMid" })
			brique(6, 1.4, 6, 0, 1.54, 2, C.creme, { nom = "SocleMid2" })
			brique(3, 1.4, 3, 0, 2.94, 2, C.jaune, { nom = "SocleMidCap" })
			for _, mc in ipairs({
				{ -18, -14, C.cobalt, C.blanc }, { 18, -14, C.cobalt, C.blanc },
				{ -18, 18, C.orange, C.jaune },  { 18, 18, C.orange, C.jaune },
			}) do
				local sx = mc[1] > 0 and -1 or 1
				brique(10, 3.5, 3, mc[1], 0.14, mc[2], C.creme, { nom = "MicroCover" })
				brique(10, 0.9, 3, mc[1], 3.64, mc[2], mc[3], { nom = "MicroCoverCap" })
				-- Bloc d'angle accolé bord à bord (X = mc[1] + sx*7, zéro overlap avec MicroCover !)
				brique(4, 2.4, 4, mc[1] + sx * 7, 0.14, mc[2] + (mc[2] > 0 and -0.5 or 0.5), mc[4], { nom = "MicroCoverBloc" })
			end

			-- Plaques & briques LEGO décoratives posées sur Y = 0.14 (CanCollide=false : glissades 100% libres)
			for _, pl in ipairs({
				{ -10, -28, 6, 4, C.lavande }, { -16, -24, 4, 4, C.cobalt }, { 12, -30, 8, 4, C.lavande },
				{ 18, -24, 4, 4, C.cobalt },   { -4, -36, 4, 6, C.cobalt },  { 8, -18, 4, 4, C.jaune },
				{ -26, -6, 6, 4, C.lavande },  { -28, 4, 4, 4, C.orange },   { -24, 10, 4, 6, C.lavande },
				{ 26, -6, 6, 4, C.lavande },   { 30, 6, 4, 4, C.bleuCiel },  { 24, 14, 6, 4, C.jaune },
				{ -8, 28, 8, 4, C.lavande },   { -14, 34, 4, 4, C.orange },  { 6, 32, 6, 4, C.lavande },
				{ 14, 28, 4, 4, C.jaune },     { -38, -8, 4, 4, C.cobalt },  { 38, -8, 4, 4, C.cobalt },
				{ -42, 16, 6, 4, C.lavande },  { 42, 14, 4, 4, C.jaune },    { 0, -20, 4, 4, C.lavande },
				{ -8, 12, 4, 4, C.cobalt },    { 10, 8, 4, 4, C.orange },    { -44, -38, 6, 4, C.cobalt },
				{ 44, -38, 6, 4, C.cobalt },   { -6, 42, 6, 4, C.orange },
			}) do
				brique(pl[3], 0.34, pl[4], pl[1], 0.14, pl[2], pl[5], { col = false, query = false, ombre = false, nom = "PlaqueLego" })
			end

			-------------------------------------------------------------------
			-- 2. TRAMPOLINES LIBRES DIRECTIONNELS (ZÉRO Z-FIGHTING, VRAI CONTRÔLE EN VOL)
			-------------------------------------------------------------------
			local function trampoline(x, z, rebond, idx)
				-- 4 pieds gris-lavande posés pile entre Y = 0.14 et Y = 1.60 (zéro chevauchement !)
				for _, f in ipairs({ { -5.6, -5.6 }, { 5.6, -5.6 }, { -5.6, 5.6 }, { 5.6, 5.6 } }) do
					brique(2.2, 1.46, 2.2, x + f[1], 0.14, z + f[2], C.lavande, { col = false, query = false, motif = "aucun", nom = "PiedTrampoline" })
				end
				-- Anneau extérieur orange-or en 12 briques LEGO pixelisées à studs (Y = 1.60..2.60)
				for i = 0, 11 do
					local a = i * (math.pi * 2 / 12)
					local rx = x + math.cos(a) * 7.8
					local rz = z + math.sin(a) * 7.8
					brique(3.5, 1.0, 2.2, rx, 1.60, rz, C.trampOr, {
						ry = -a + math.pi / 2, col = false, query = true, nom = "AnneauTrampoline",
					})
				end
				-- Toile centrale bleu nuit saturé : un seul cylindre propre (Y = 1.60..2.40 -> zéro Z-fighting !)
				local baseBleu = Instance.new("Part")
				baseBleu.Name = "CentreTrampoline_" .. idx
				baseBleu.Anchored = true
				baseBleu.Shape = Enum.PartType.Cylinder
				baseBleu.Size = Vector3.new(0.8, 13.4, 13.4)
				baseBleu.CFrame = CFrame.new(O + Vector3.new(x, 2.00, z)) * CFrame.Angles(0, 0, math.pi / 2)
				baseBleu.Color = C.trampBleu
				baseBleu.Material = M.SmoothPlastic
				baseBleu.MaterialVariant = MATERIAU_MAT
				baseBleu.CanCollide = false
				baseBleu.CanQuery = true
				baseBleu.CanTouch = false
				baseBleu.CastShadow = true
				baseBleu.Parent = dossier
				-- Liseré cyan lumineux strictement AU-DESSUS de la base bleue (Y = 2.40..2.54)
				local lisere = Instance.new("Part")
				lisere.Name = "TrampolineCyan_" .. idx
				lisere.Anchored = true
				lisere.Shape = Enum.PartType.Cylinder
				lisere.Size = Vector3.new(0.14, 13.0, 13.0)
				lisere.CFrame = CFrame.new(O + Vector3.new(x, 2.47, z)) * CFrame.Angles(0, 0, math.pi / 2)
				lisere.Color = C.trampCyan
				lisere.Material = M.Neon
				lisere.CanCollide = false
				lisere.CanQuery = false
				lisere.CanTouch = false
				lisere.CastShadow = false
				lisere.Parent = dossier
				-- Disque bleu nuit interne strictement AU-DESSUS du cyan (Y = 2.54..2.66 -> zéro Z-fighting !)
				local coeur = Instance.new("Part")
				coeur.Name = "TrampolineCoeur_" .. idx
				coeur.Anchored = true
				coeur.Shape = Enum.PartType.Cylinder
				coeur.Size = Vector3.new(0.12, 11.4, 11.4)
				coeur.CFrame = CFrame.new(O + Vector3.new(x, 2.60, z)) * CFrame.Angles(0, 0, math.pi / 2)
				coeur.Color = C.trampBleu
				coeur.Material = M.SmoothPlastic
				coeur.MaterialVariant = MATERIAU_MAT
				coeur.CanCollide = false
				coeur.CanQuery = false
				coeur.CanTouch = false
				coeur.CastShadow = false
				coeur.Parent = dossier

				-- Zone déclencheur ArenaPad : propulsion libre directionnelle (attribut Rebond = vitesse verticale)
				local pad = Instance.new("Part")
				pad.Name = "Pad_" .. idx
				pad.Anchored = true
				pad.Size = Vector3.new(14, 0.8, 14)
				pad.CFrame = CFrame.new(O + Vector3.new(x, 2.25, z))
				pad.Transparency = 1
				pad.CanCollide = true
				pad.CanQuery = false
				pad.CanTouch = true
				pad.CastShadow = false
				pad.EnableFluidForces = false
				pad:SetAttribute("Rebond", rebond or 108)
				pad.Parent = dossier
				CollectionService:AddTag(pad, "ArenaPad")

				nouveau("ParticleEmitter", {
					Color = ColorSequence.new(C.trampCyan, C.trampOr),
					LightEmission = 0.85, LightInfluence = 0,
					Size = NumberSequence.new({ NumberSequenceKeypoint.new(0, 0.35), NumberSequenceKeypoint.new(1, 0) }),
					Transparency = NumberSequence.new({ NumberSequenceKeypoint.new(0, 0.2), NumberSequenceKeypoint.new(1, 1) }),
					Lifetime = NumberRange.new(0.55, 0.9), Rate = 10, Speed = NumberRange.new(7, 11),
					EmissionDirection = Enum.NormalId.Top, SpreadAngle = Vector2.new(8, 8),
				}, pad)
				nouveau("Sound", {
					Name = "SonRebond", SoundId = "rbxassetid://6075441854",
					Volume = 0.55, PlaybackSpeed = 1.12, RollOffMaxDistance = 80,
				}, pad)
			end

			trampoline(-34, -26, 108, 1)
			trampoline(34, -26,  108, 2)
			trampoline(34, 30,   108, 3)
			trampoline(-34, 32,  108, 4)

			-------------------------------------------------------------------
			-- 3. NORD : LA FORTERESSE LEGO (COLLÉE AU MUR NORD Z = -120, MARCHES FINES 1 STUD)
			-------------------------------------------------------------------
			-- Grand escalier bleu cobalt : 8 marches fines de 1 stud (Z = -46 -> -66, Y = 0 -> 8)
			escalier(0, 0, -46, 104, 8, 1, 2.5, "-Z", C.cobalt)
			brique(104, 8, 10, 0, 0, -71, C.cobalt, { nom = "EsplanadeChateau" })
			brique(4, 8, 19, -54, 0, -55.5, C.cobalt, { nom = "JoueEscalier" })
			brique(4, 8, 19, 54, 0, -55.5, C.cobalt, { nom = "JoueEscalier" })

			-- Escalier central gris-lavande (4 marches fines de 1 stud, Y = 8 -> 12, posé sur EsplanadeChateau)
			escalier(0, 8, -66, 24, 4, 1, 2.5, "-Z", C.murCh)

			-- Cour intérieure surélevée bleu cobalt (X = -44..+44, Z = -110..-76, Y = 0..12)
			brique(88, 12, 34, 0, 0, -93, C.cobalt, { nom = "CourChateau" })
			brique(14, 3.6, 6, 0, 12, -92, C.murCh, { nom = "BastionCour" })
			brique(14, 1.0, 6, 0, 15.6, -92, C.blanc, { nom = "BastionCourCap" })
			brique(48, 2, 8, 0, 12, -106, C.cobalt, { nom = "GalerieArriere" })
			brique(18, 2.4, 3, 0, 14, -108, C.brique, { nom = "BancBrique", motif = "losanges" })

			-- 2 escaliers intérieurs (8 marches fines de 1 stud, Z = -94 -> -110 : COLLÉS PILE AU REMPART ARRIÈRE, ZÉRO TROU !)
			escalier(-34, 12, -94, 8, 8, 1, 2.0, "-Z", C.murCh)
			escalier(34, 12, -94, 8, 8, 1, 2.0, "-Z", C.murCh)

			for _, s in ipairs({ -1, 1 }) do
				local fx = s * 32 -- X de ±12 à ±52 (largeur 40)
				brique(40, 11, 8, fx, 8, -72, C.murCh, { nom = "MurFacadeChateau" })
				for _, px in ipairs({ 14, 26, 38, 50 }) do
					brique(2.5, 11, 1, s * px, 8, -67.5, C.blancSoc, { motif = "aucun", nom = "PilastreChateau" })
				end
				brique(40, 1, 8, fx, 19, -72, C.brique, { motif = "losanges", nom = "RempartBrique" })
				creneaux(s * 12, -68.8, s * 50.4, -68.8, 20, 1.6, 8)
				brique(32, 0.8, 1.2, s * 28, 20, -75.4, C.blanc, { nom = "RebordInterne" })

				-- Murs latéraux (X = ±44..±52, Z = -110..-76) avec LARGE PORTE D'ARCHE OUVERTE (Z = -98..-86, Y = 12..17.6)
				local wx = s * 48
				brique(8, 19, 10, wx, 0, -81, C.murCh, { nom = "MurLatChateau" })
				brique(8, 19, 12, wx, 0, -104, C.murCh, { nom = "MurLatChateau" })
				brique(8, 12, 12, wx, 0, -92, C.cobalt, { nom = "SolPorteLat" })
				brique(8, 1.4, 12, wx, 17.6, -92, C.murCh, { nom = "LinteauPorte" })
				brique(8, 1, 34, wx, 19, -93, C.brique, { motif = "losanges", nom = "RempartLatBrique" })
				creneaux(s * 51.2, -76, s * 51.2, -108.4, 20, 1.6, 8)
				brique(1.2, 0.8, 34, s * 44.6, 20, -93, C.blanc, { nom = "RebordInterne" })

				-- Rampes latérales extérieures (12 marches fines de 1 stud, X = ±70 -> ±52, collées pile à la porte !)
				escalier(s * 70, 0, -92, 12, 12, 1, 1.5, s > 0 and "-X" or "+X", C.cobalt)

				-- Tours d'angle avant accessibles (X = ±52..±66, Z = -79..-65 : bord à bord sans chevauchement !)
				local tx = s * 59
				brique(14, 16, 14, tx, 0, -72, C.murCh, { nom = "TourAvant" })
				brique(14.4, 2, 14.4, tx, 16, -72, C.cobalt, { motif = "aucun", nom = "BandeTour" })
				brique(14, 5, 14, tx, 18, -72, C.murCh, { nom = "TourAvantHaut" })
				brique(14, 1, 14, tx, 23, -72, C.brique, { motif = "losanges", nom = "SolTourAvant" })
				-- Créneaux de tour sans chevauchement aux coins
				creneaux(tx - 7, -65.8, tx + 7, -65.8, 24, 1.6, 7)
				creneaux(tx - 7, -78.2, tx + 7, -78.2, 24, 1.6, 7)
				local extX = s > 0 and (tx + 6.2) or (tx - 6.2)
				creneaux(extX, -77.4, extX, -66.6, 24, 1.6, 6)
				-- 4 marches fines de 1 stud reliant le rempart (Y=20) au sommet de la tour (Y=24), X = ±46 -> ±52
				escalier(s * 46, 20, -72, 4.6, 4, 1, 1.5, s > 0 and "+X" or "-X", C.brique, "losanges")

				-- Tourelles d'angle arrière monumentales (X = ±52..±66, Z = -120..-106 : COLLÉES AU MUR NORD Z = -120 !)
				local bx = s * 59
				brique(14, 18, 14, bx, 0, -113, C.murCh, { nom = "TourArriere" })
				brique(14.4, 2.4, 14.4, bx, 18, -113, C.cobalt, { motif = "aucun", nom = "BandeTour" })
				brique(14, 7.6, 14, bx, 20.4, -113, C.murCh, { nom = "TourArriereHaut" })
				creneaux(bx - 7, -106.8, bx + 7, -106.8, 28, 1.6, 7)
				creneaux(bx - 7, -119.2, bx + 7, -119.2, 28, 1.6, 7)
				creneaux(bx - 6.2, -118.4, bx - 6.2, -107.6, 28, 1.6, 6)
				creneaux(bx + 6.2, -118.4, bx + 6.2, -107.6, 28, 1.6, 6)
			end

			-- Rempart arrière continu (Z = -120..-110 : COLLÉ PILE AU MUR NORD, ZÉRO MINI-PASSAGE !)
			brique(104, 19, 10, 0, 0, -115, C.murCh, { nom = "MurArriereChateau" })
			brique(104, 1, 10, 0, 19, -115, C.brique, { motif = "losanges", nom = "RempartArriereBrique" })
			creneaux(-52, -119.2, 52, -119.2, 20, 1.6, 8)
			-- Rebord interne coupé proprement autour des 2 escaliers intérieurs (X = ±30..±38)
			brique(60, 0.8, 1.2, 0, 20, -110.6, C.blanc, { nom = "RebordInterne" })
			brique(6, 0.8, 1.2, -41, 20, -110.6, C.blanc, { nom = "RebordInterne" })
			brique(6, 0.8, 1.2, 41, 20, -110.6, C.blanc, { nom = "RebordInterne" })

			-------------------------------------------------------------------
			-- 4. SUD : LA MESA COLLÉE AUX BORDS (X = -120, Z = +120), PASSERELLES & PONT ARQUÉ
			-------------------------------------------------------------------
			-- Strate 1 : Ocre argile (Y = 0..6, collée au coin Sud-Ouest X=-120, Z=+120)
			brique(104, 6, 56, -68, 0, 92, C.ocre, { nom = "MesaOcre" })
			brique(30, 6, 10, -105, 0, 59, C.ocre, { nom = "MesaOcreAvancee" })
			-- Strate 2 : Terre cuite (Y = 6..12)
			brique(98, 6, 48, -71, 6, 96, C.terre, { nom = "MesaTerre" })
			brique(26, 6, 8, -107, 6, 68, C.terre, { nom = "MesaTerreAvancee" })
			-- Strate 3 : Orange vif (Y = 12..18)
			brique(92, 6, 40, -74, 12, 100, C.orange, { nom = "MesaOrange" })
			-- Strate 4 : Sommets voxel crénelés collés au bord Sud Z = +120
			brique(56, 5, 16, -92, 18, 112, C.terre, { nom = "MesaSommet1" })
			brique(38, 5, 12, -101, 23, 114, C.orange, { nom = "MesaSommet2" })
			brique(22, 6, 14, -45, 18, 113, C.orange, { nom = "MesaPicEst" })

			-- Montées fines (6 marches de 1 stud) strictement à l'extérieur de chaque falaise, dégagement ciel libre !
			escalier(-7, 0.14, 72, 10, 6, 5.86 / 6, 1.5, "-X", C.ocre)
			escalier(-28, 6, 64, 8, 6, 1, 8 / 6, "+Z", C.terre)
			escalier(-34, 12, 72, 8, 6, 1, 8 / 6, "+Z", C.orange)
			escalier(-83, 0, 55, 10, 6, 1, 1.5, "+Z", C.ocre)
			escalier(-83, 6, 64, 10, 6, 1, 8 / 6, "+Z", C.terre)
			escalier(-83, 12, 72, 10, 6, 1, 8 / 6, "+Z", C.orange)

			-- Contrefort Mesa Est (X = 12..36, Z = 72..120 : COLLÉ AU MUR SUD Z = +120 !)
			brique(24, 6, 48, 24, 0, 96, C.ocre, { nom = "MesaEstOcre" })
			brique(24, 6, 48, 24, 6, 96, C.terre, { nom = "MesaEstTerre" })
			brique(20, 6, 30, 22, 12, 105, C.orange, { nom = "MesaEstOrange" })
			-- Rochers de cover dans le canyon Sud posés sur Y = 0.14 (zéro overlap, coupe la ligne directe Mid->Spawn)
			brique(7, 4.36, 6, -8, 0.14, 84, C.ocre, { nom = "RocherCanyon" })
			brique(5, 2.3, 4.5, -8, 4.5, 84, C.terre, { nom = "RocherCanyonCap" })
			brique(6, 3.36, 5, 4, 0.14, 92, C.terre, { nom = "RocherCanyon2" })

			-- Passerelle jaune canari (X = -68..+24, Z = 56..64, Y = 10.6..12) + poutres STRICTEMENT dessous (Y = 9.8..10.6)
			brique(92, 1.4, 8, -22, 10.6, 60, C.jaune, { nom = "PasserelleJauneMesa" })
			brique(92, 0.8, 0.8, -22, 9.8, 56.4, C.bleuCiel, { motif = "aucun", nom = "PoutrePasserelle" })
			brique(92, 0.8, 0.8, -22, 9.8, 63.6, C.bleuCiel, { motif = "aucun", nom = "PoutrePasserelle" })
			for _, px in ipairs({ -64, -46, -24, 13, 22 }) do
				brique(4.4, 2.0, 4.4, px, 0, 60, C.bleuRoi, { nom = "SoclePilier" })
				brique(3.4, 8.6, 3.4, px, 2.0, 60, C.bleuCiel, { motif = "aucun", nom = "PilierBleuCiel" })
			end
			-- Jonctions bord à bord (Z = 64..72, zéro overlap avec Passerelle Z=56..64 ni Mesa Z=72..120 !)
			brique(12, 1.4, 8, -48, 10.6, 68, C.jaune, { nom = "JonctionMesa" })
			brique(12, 1.4, 8, 18, 10.6, 68, C.jaune, { nom = "JonctionMesaEst" })

			-- GRAND PONT ARQUÉ JAUNE AÉRIEN À MARCHES FINES 1 STUD (X = +24 -> +92, Z = +60..+72, passage libre dessous)
			escalier(24, 12, 66, 12, 8, 1, 3.0, "+X", C.jaune, "studs", true)
			brique(12, 1.6, 12, 54, 18.4, 66, C.jaune, { nom = "SommetPontJaune" })
			escalier(92, 0, 66, 12, 20, 1, 1.6, "-X", C.jaune, "studs", true)
			-- Liseré d'arche orange-or proprement sous la voûte (zéro overlap avec les marches)
			brique(12, 1.4, 10.6, 54, 17.0, 66, C.trampOr, { motif = "aucun", nom = "ArcheDessous" })
			brique(4, 1.4, 10.6, 46, 15.6, 66, C.trampOr, { motif = "aucun", nom = "ArcheDessous" })
			brique(4, 1.4, 10.6, 62, 15.0, 66, C.trampOr, { motif = "aucun", nom = "ArcheDessous" })
			-- Piliers d'appui aux extrémités du pont (strictement hors MesaEstTerre Z>=72)
			brique(3.6, 11.4, 3.6, 26, 0, 62, C.bleuCiel, { motif = "aucun", nom = "PilierPont" })
			brique(3.6, 11.4, 3.6, 26, 0, 69.5, C.bleuCiel, { motif = "aucun", nom = "PilierPont" })
			brique(3.6, 7.6, 3.6, 78, 0, 62, C.bleuCiel, { motif = "aucun", nom = "PilierPont" })
			brique(3.6, 7.6, 3.6, 78, 0, 69.5, C.bleuCiel, { motif = "aucun", nom = "PilierPont" })

			-- Passerelle jaune reliant le Pont Arqué (Z=60, Y=10) au Niveau 1 Tour Squelette (Z=18, Y=10) — X = 70..78
			brique(8, 1.4, 42, 74, 8.6, 39, C.jaune, { nom = "PasserelleTourPont" })
			for _, pz in ipairs({ 30, 48 }) do
				brique(4.2, 1.8, 4.2, 74, 0, pz, C.bleuRoi, { nom = "SoclePilier" })
				brique(3.2, 6.8, 3.2, 74, 1.8, pz, C.bleuCiel, { motif = "aucun", nom = "PilierLiaison" })
			end

			-------------------------------------------------------------------
			-- 5. EST : LA TOUR SQUELETTE OUVERTE (ZÉRO Z-FIGHTING, 3 VOLÉES FINES 1 STUD, ZÉRO TROU)
			-------------------------------------------------------------------
			brique(32, 0.14, 32, 80, 0, 2, C.creme, { col = false, query = false, ombre = false, nom = "SolTour" })
			-- 8 piliers fins bleu roi strictement À L'EXTÉRIEUR des dalles [64..96] x [-14..+18] (zéro overlap !)
			for _, p in ipairs({
				{ 62.8, -15.2 }, { 80, -15.2 }, { 97.2, -15.2 },
				{ 62.8, 2 },                    { 97.2, 2 },
				{ 62.8, 19.2 },  { 80, 19.2 },  { 97.2, 19.2 },
			}) do
				brique(3.2, 1.46, 3.2, p[1], 0.14, p[2], C.bleuCiel, { nom = "PiedPilierTour" })
				brique(2.4, 32.4, 2.4, p[1], 1.6, p[2], C.bleuRoi, { motif = "aucun", nom = "PilierTour" })
				brique(3.0, 1.2, 3.0, p[1], 34.0, p[2], C.jaune, { nom = "ChapeauPilierTour" })
			end
			-- Poutres bleu ciel strictement ENTRE les piliers et SOUS les dalles (zéro Z-fighting !)
			for _, hy in ipairs({ 7.6, 17.6, 27.6 }) do
				for _, zB in ipairs({ -15.2, 19.2 }) do
					brique(14.8, 1.2, 1.4, 71.4, hy, zB, C.bleuCiel, { motif = "aucun", nom = "PoutreTour" })
					brique(14.8, 1.2, 1.4, 88.6, hy, zB, C.bleuCiel, { motif = "aucun", nom = "PoutreTour" })
				end
				for _, xB in ipairs({ 62.8, 97.2 }) do
					brique(1.4, 1.2, 14.8, xB, hy, -6.6, C.bleuCiel, { motif = "aucun", nom = "PoutreTour" })
					brique(1.4, 1.2, 14.8, xB, hy, 10.6, C.bleuCiel, { motif = "aucun", nom = "PoutreTour" })
				end
			end

			-- Niveau 1 (Y = 8.8..10.0) : trémie exacte pour Volée 1 (X = 66..82, Z = -12..-4.4)
			brique(32, 1.2, 22.4, 80, 8.8, 6.8, C.dalleTour, { nom = "DalleTourN1" })
			brique(14, 1.2, 9.6, 89, 8.8, -9.2, C.dalleTour, { nom = "DalleTourN1Palier" })
			escalier(66, 0.14, -8.2, 7.6, 10, 0.986, 1.6, "+X", C.jaune, "studs", true)

			-- Niveau 2 (Y = 18.8..20.0) : trémie exacte pour Volée 2 (X = 86.4..96, Z = -8..+8) + balcon Mid (Z = 3.5..16.5)
			brique(22.4, 1.2, 32, 75.2, 18.8, 2, C.dalleTour, { nom = "DalleTourN2" })
			brique(9.6, 1.2, 10, 91.2, 18.8, 13, C.dalleTour, { nom = "DalleTourN2Palier" })
			brique(9.6, 1.2, 6, 91.2, 18.8, -11, C.dalleTour, { nom = "DalleTourN2Nord" })
			brique(10, 1.2, 13, 59, 18.8, 10, C.dalleTour, { nom = "BalconTourMid" })
			brique(10, 0.8, 1.2, 59, 20, 4.1, C.jaune, { nom = "RebordBalcon" })
			brique(10, 0.8, 1.2, 59, 20, 15.9, C.jaune, { nom = "RebordBalcon" })
			escalier(90.2, 10, -8, 7.6, 10, 1.0, 1.6, "+Z", C.jaune, "studs", true)

			-- Niveau 3 / Sommet (Y = 28.8..30.0) : trémie exacte Volée 3 (X = 70..86, Z = 9..16.6) -> ZERO TROU À L'ARRIVÉE !
			brique(32, 1.2, 23, 80, 28.8, -2.5, C.dalleTour, { nom = "DalleTourN3" })
			brique(6, 1.2, 9, 67, 28.8, 13.5, C.dalleTour, { nom = "DalleTourN3Ouest" })
			brique(10, 1.2, 9, 91, 28.8, 13.5, C.dalleTour, { nom = "DalleTourN3Est" })
			-- Rebords jaune canari au sommet sans aucun chevauchement d'angle
			brique(32, 1.2, 1.4, 80, 30, -13.3, C.jaune, { nom = "BordSommetTour" })
			brique(1.4, 1.2, 30.6, 64.7, 30, 2.7, C.jaune, { nom = "BordSommetTour" })
			brique(1.4, 1.2, 30.6, 95.3, 30, 2.7, C.jaune, { nom = "BordSommetTour" })
			escalier(86, 20, 12.8, 7.6, 10, 1.0, 1.6, "-X", C.jaune, "studs", true)

			-------------------------------------------------------------------
			-- 6. OUEST : COLLINE VOXEL VERTE (COLLÉE À X = -120), RUINE ROUGE, ARBRES & ÉCRANS
			-------------------------------------------------------------------
			brique(44, 4, 76, -98, 0, -2, C.herbe2, { nom = "CollineN1" })
			brique(34, 4, 60, -103, 4, -2, C.herbe, { nom = "CollineN2" })
			brique(24, 4, 42, -108, 8, -2, C.herbe2, { nom = "CollineN3" })
			brique(14, 4, 24, -113, 12, -2, C.herbe, { nom = "CollineSommet" })
			-- Montées fines (4 marches de 1 stud) strictement à l'extérieur de chaque gradin (zéro chevauchement !)
			escalier(-68.8, 0, -18, 10, 4, 1, 1.8, "-X", C.herbe2)
			escalier(-78.8, 4, -18, 10, 4, 1, 1.8, "-X", C.herbe)
			escalier(-88.8, 8, -14, 10, 4, 1, 1.8, "-X", C.herbe2)
			escalier(-96, 0, -47.2, 12, 4, 1, 1.8, "+Z", C.herbe2)
			escalier(-96, 0, 43.2, 12, 4, 1, 1.8, "-Z", C.herbe2)

			-- Petite ruine / arche en briques rouges (strictement en dehors de BordCheminOuest Z = -9..+13)
			brique(6, 10, 6, -62, 0, -12, C.ruine, { nom = "PilierRuineN" })
			brique(6, 10, 6, -62, 0, 16, C.ruine, { nom = "PilierRuineS" })
			brique(6, 2.4, 34, -62, 10, 2, C.ruine, { nom = "LinteauRuine" })
			brique(6, 2, 8, -62, 12.4, -10, C.terre, { nom = "RuineCrete" })
			brique(6.4, 2.2, 6, -62, 12.4, 2, C.lavande, { nom = "CleRuine" })
			brique(6, 1.8, 6, -62, 12.4, 14, C.ruine, { nom = "RuineCrete2" })
			brique(4, 5, 10, -64, 0, 24, C.ruine, { nom = "MuretRuine" })
			brique(4, 3, 6, -64, 0, 32, C.terre, { nom = "MuretRuineBas" })
			brique(4, 0.5, 2, -57, 0.14, 20, C.ruine, { col = false, query = false, ombre = false, nom = "BriqueRuine" })
			brique(2, 0.5, 4, -55, 0.14, 24, C.terre, { col = false, query = false, ombre = false, nom = "BriqueRuine" })

			-- 6 arbres LEGO minimalistes dégagés de tout obstacle
			local function arbreLego(x, baseY, z, hTronc)
				hTronc = hTronc or 8
				brique(2.4, hTronc, 2.4, x, baseY, z, C.tronc, { motif = "aucun", nom = "TroncLego" })
				brique(8, 5, 8, x, baseY + hTronc, z, C.feuille, { nom = "FeuillageLego" })
				brique(5, 3, 5, x, baseY + hTronc + 5, z, C.feuille2, { nom = "FeuillageLegoHaut" })
			end
			arbreLego(-100, 8, -27, 7)
			arbreLego(-104, 8, 23, 8)
			arbreLego(-70, 0, 42, 9)
			arbreLego(-78, 0, -54, 9)
			arbreLego(84, 0, -54, 9)
			arbreLego(106, 0, 44, 8)

			-- Écrans / moniteurs rétro géants inclinés (collés aux murs ±120 sans mini-passage derrière !)
			local function moniteurRetro(x, baseY, z, yawDeg, hSocle, larg, haut)
				hSocle = hSocle or 14
				larg = larg or 26
				haut = haut or 15
				local ry = math.rad(yawDeg)
				local baseCF = CFrame.new(O + Vector3.new(x, baseY, z)) * CFrame.Angles(0, ry, 0)
				local function pLoc(sx, sy, sz, lx, ly, lz, rxDeg, couleur, nom, avecStuds)
					local p = Instance.new("Part")
					p.Name = nom or "MoniteurRetro"
					p.Anchored = true
					p.Size = Vector3.new(sx, sy, sz)
					p.CFrame = baseCF * CFrame.new(lx, ly, lz) * CFrame.Angles(math.rad(rxDeg or 0), 0, 0)
					p.Color = couleur
					p.Material = M.SmoothPlastic
					p.MaterialVariant = MATERIAU_MAT
					p.CanCollide = true
					p.CanQuery = true
					p.CastShadow = true
					p.EnableFluidForces = false
					if avecStuds then ajouterTex(p, Enum.NormalId.Top, TEX_STUDS, TRANS_STUDS, 2) end
					p.Parent = dossier
					return p
				end
				pLoc(larg + 4, hSocle, 8, 0, hSocle / 2, 0, 0, C.blancSoc, "SocleMoniteur", true)
				pLoc(3.2, 4, 3.2, -larg * 0.32, hSocle + 2, 0, 0, C.blanc, "PiedMoniteur", false)
				pLoc(3.2, 4, 3.2, larg * 0.32, hSocle + 2, 0, 0, C.blanc, "PiedMoniteur", false)
				local cy = hSocle + 4 + haut / 2
				pLoc(larg, haut, 2.6, 0, cy, 0, 12, C.blanc, "CadreMoniteur", true)
				local ecranCF = baseCF * CFrame.new(0, cy, 0) * CFrame.Angles(math.rad(12), 0, 0) * CFrame.new(0, 0, 1.35)
				local ec = Instance.new("Part")
				ec.Name = "EcranMoniteur"
				ec.Anchored = true
				ec.Size = Vector3.new(larg - 3.6, haut - 3.2, 0.2)
				ec.CFrame = ecranCF
				ec.Color = C.ecran
				ec.Material = M.SmoothPlastic
				ec.MaterialVariant = MATERIAU_MAT
				ec.CanCollide = false
				ec.CanQuery = false
				ec.CastShadow = false
				ec.Parent = dossier
			end

			moniteurRetro(-116, 16, -2, 90, 6, 22, 13)    -- collé au mur Ouest X=-120 sur CollineSommet
			moniteurRetro(-101, 28, 116, 180, 5, 24, 14)  -- perché sur MesaSommet2 collé au mur Sud Z=+120 (escaliers 100% libres)
			moniteurRetro(116, 0, -48, -90, 14, 26, 15)   -- collé au mur Est X=+120 entre Château et Tour

			-------------------------------------------------------------------
			-- 7. MUR PÉRIMÉTRIQUE GRIS-LAVANDE + BANDE JAUNE CONTINUE & LIMITES
			-------------------------------------------------------------------
			local function murPerimetre(sx, sz, x, z, faceInt)
				brique(sx, 12, sz, x, 0, z, C.murCh, { motif = "aucun", losFace = faceInt, nom = "MurPerimetre" })
				brique(sx, 4, sz, x, 12, z, C.bandeJ, { motif = "aucun", nom = "BandeJauneMur" })
				brique(sx, 1, sz, x, 16, z, C.blanc, { nom = "RebordMur" })
			end
			-- Murs périmétriques entourant l'arène à ±122 (face intérieure à ±120)
			murPerimetre(248, 4, 0, -122, Enum.NormalId.Back)
			murPerimetre(248, 4, 0, 122, Enum.NormalId.Front)
			murPerimetre(4, 240, -122, 0, Enum.NormalId.Right)
			murPerimetre(4, 240, 122, 0, Enum.NormalId.Left)

			-- Murs invisibles collés à ±120 montant jusqu'à Y = 400 (aucun plafond bas pour les trampolines !)
			local demi, ep = 120, 4
			for _, m in ipairs({
				{ 0, -(demi + ep / 2), demi * 2 + ep * 2, ep },
				{ 0, demi + ep / 2, demi * 2 + ep * 2, ep },
				{ -(demi + ep / 2), 0, ep, demi * 2 + ep * 2 },
				{ demi + ep / 2, 0, ep, demi * 2 + ep * 2 },
			}) do
				local inv = t.b(m[3], 400, m[4], m[1], 200, m[2], Color3.new(1, 1, 1), nil, 0, nil, "MurInvisible")
				inv.Transparency = 1
				inv.CanQuery = false
				inv.CastShadow = false
			end

			-------------------------------------------------------------------
			-- 8. ARRIÈRE-PLAN HORS-MAP : MÉGA-CHÂTEAU & SKYLINE BLEU OUTREMER (#1046B6)
			-------------------------------------------------------------------
			local function blocSky(sx, sy, sz, x, baseY, z, c)
				brique(sx, sy, sz, x, baseY, z, c or C.skyline, {
					motif = "aucun", col = false, query = false, ombre = false, nom = "Horizon",
				})
			end
			-- Méga-Château géant derrière le Château Nord (Z = -155..-225) : silhouette diorama iconique
			blocSky(70, 128, 42, 0, 0, -195, C.skyline)        -- donjon central colossal
			blocSky(46, 162, 34, -8, 0, -210, C.skyline)       -- flèche géante du donjon
			blocSky(48, 96, 36, -68, 0, -178, C.skyline)       -- aile ouest méga-château
			blocSky(48, 102, 36, 70, 0, -178, C.skyline)       -- aile est méga-château
			blocSky(32, 124, 32, -108, 0, -168, C.skyline)     -- tour nord-ouest géante
			blocSky(34, 132, 32, 112, 0, -172, C.skyline)      -- tour nord-est géante
			blocSky(160, 58, 22, 0, 0, -158, C.skyline)        -- grande courtine outremer
			-- Créneaux monumentaux sur le méga-château
			for x = -72, 72, 16 do blocSky(8, 12, 10, x, 58, -158, C.skyline) end
			for x = -30, 30, 14 do blocSky(7, 12, 10, x, 128, -195, C.skyline) end
			for _, sx in ipairs({ -108, 112 }) do
				for dx = -12, 12, 12 do blocSky(6, 10, 10, sx + dx, 124, -168, C.skyline) end
			end

			-- Skyline monumentale sur les 3 autres horizons (Est, Sud, Ouest) — tours en escalier & ponts
			for _, sk in ipairs({
				-- Horizon Est
				{ 38, 118, 44, 178, -90, C.skyline }, { 42, 142, 42, 192, -25, C.skyline },
				{ 34, 92, 40, 174, 42, C.skyline2 },  { 44, 126, 44, 186, 108, C.skyline },
				{ 28, 76, 36, 164, 156, C.skyline2 },
				-- Horizon Sud
				{ 46, 110, 36, 108, 184, C.skyline }, { 54, 134, 38, 36, 194, C.skyline },
				{ 40, 88, 34, -34, 180, C.skyline2 }, { 52, 122, 40, -102, 188, C.skyline },
				-- Horizon Ouest
				{ 40, 132, 42, -184, 110, C.skyline }, { 36, 98, 42, -178, 38, C.skyline2 },
				{ 44, 146, 44, -192, -32, C.skyline }, { 38, 112, 40, -176, -104, C.skyline },
			}) do
				blocSky(sk[1], sk[2], sk[3], sk[4], 0, sk[5], sk[6])
				-- Second étage en retrait (style briques empilées)
				blocSky(sk[1] * 0.65, sk[2] * 0.22, sk[3] * 0.65, sk[4], sk[2], sk[5], sk[6])
			end
			-- Ponts aériens lointains reliant deux tours d'horizon (Est et Ouest)
			blocSky(16, 14, 72, 185, 68, -56, C.skyline)
			blocSky(16, 14, 72, -185, 72, -66, C.skyline)
		end,
	},
	-- =========================================================================
	-- MAP 2 : PORT CARGO — QUAI CARGO STYLISÉ ULTRA-CLEAN (8 JOUEURS FFA / 4v4)
	-- DA inspirée d'Arène des Revolvers (Containers & Grue) : béton clair gris-bleu,
	-- bandes bleu roi, arches couvertes à plafonniers orange chauds, grue jaune géante
	-- tenant un container bleu suspendu, chariots élévateurs, barils explosifs interactifs.
	-- =========================================================================
	{
		id = "Cargo", nom = "PORT CARGO", desc = "Stylized shipping port", couleur = "#1D63D8",
		image = "rbxassetid://96949750879792", -- (2026-12-10) aperçu du vote : vue aérienne en plongée (même cadrage pour toutes les maps)
		demi = 100,
		lumiere = {
			surMesure = true,
			heure = 14.15, latitude = 34, eclat = 1.95,
			ambiance = Color3.fromRGB(118, 142, 212),  -- ombres bleu-acier / lavande lumineuses (zéro noir !)
			dehors = Color3.fromRGB(130, 154, 222),
			shiftHaut = Color3.fromRGB(248, 246, 242),
			shiftBas = Color3.fromRGB(110, 146, 220),
			ombres = true, ombre = 0.40,
			envDiff = 0.06, envSpec = 0,
			densite = 0.16, offset = 0.24,
			atm = Color3.fromRGB(72, 238, 252),
			decay = Color3.fromRGB(16, 228, 248),
			brume = 0.24, glare = 0,
			saturation = 0.22, contraste = 0.10, teinte = Color3.new(1, 1, 1), expo = -0.18,
			nuages = 0.48, nuagesCouleur = Color3.fromRGB(250, 254, 255),
			bloom = { 0.03, 10, 2.40 }, rayons = 0.01,
			ciel = {
				cote = "rbxassetid://85911128924353",
				haut = "rbxassetid://83578194614529",
				bas = "rbxassetid://79287996394018",
			},
		},
		-- 16 spawns équilibrés en périphérie et sous couvert (zéro clipping, zéro spawn-kill direct)
		spawnsPerso = {
			-- Quais Nord & Sud (derrière containers et socle grue)
			Vector3.new(-84, 3.2, -72), Vector3.new(84, 3.2, -72),
			Vector3.new(-84, 3.2,  72), Vector3.new(84, 3.2,  72),
			Vector3.new(-42, 3.2, -92), Vector3.new(16, 3.2, -92),
			Vector3.new( 42, 3.2,  92), Vector3.new(-16, 3.2, 92),
			-- Couloirs couverts Ouest & Est (séparés par palette centrale)
			Vector3.new(-82, 3.2, -18), Vector3.new(-82, 3.2, 18),
			Vector3.new( 82, 3.2, -18), Vector3.new( 82, 3.2, 18),
			-- Passerelles hautes en caillebotis (Est & Ouest)
			Vector3.new(-74, 19.2, 0),  Vector3.new(74, 19.2, 0),
			-- Flancs diagonaux Mid derrière pyramides de caisses
			Vector3.new(-46, 3.2, 46),  Vector3.new(46, 3.2, -46),
		},
		construire = function(t)
			local dossier, O = t.dossier, t.O
			local S = CONFIG.SURFACES
			local TEX_LOS = S and S.losanges or "rbxassetid://90602027965186"

			-- Palette exacte "Port / Quai Cargo Stylisé Ultra-Clean" (calibrée anti-éblouissement en plein jour)
			local C = {
				sol        = Color3.fromRGB(190, 202, 220), -- béton quai gris-bleu clair, zéro éblouissement
				bandeB     = Color3.fromRGB(45, 98, 196),   -- #2D62C4 bandes peintes bleu roi
				blanc      = Color3.fromRGB(232, 238, 246), -- marquages blancs propres
				beton      = Color3.fromRGB(152, 168, 200), -- béton architectural gris-bleu
				betonClair = Color3.fromRGB(174, 188, 216), -- chanfreins & corniches
				caille     = Color3.fromRGB(98, 115, 143),  -- #62738F caillebotis métallique passerelles
				rouge      = Color3.fromRGB(163, 34, 52),   -- #A32234 containers & bâches rouge bordeaux
				rougeF     = Color3.fromRGB(114, 21, 36),   -- #721524 cadre container rouge foncé
				bleu       = Color3.fromRGB(29, 99, 216),   -- #1D63D8 containers & bâches bleu cobalt
				bleuF      = Color3.fromRGB(19, 68, 156),   -- #13449C cadre container bleu foncé
				grueJ      = Color3.fromRGB(240, 184, 35),  -- #F0B823 grue tour jaune industriel
				forkJ      = Color3.fromRGB(245, 196, 40),  -- #F5C428 chariots élévateurs jaunes
				acier      = Color3.fromRGB(42, 51, 66),    -- #2A3342 arceaux, câbles, roues, cadres lampes
				bois       = Color3.fromRGB(150, 102, 68),  -- #966644 panneaux caisses bois
				boisCadre  = Color3.fromRGB(176, 124, 84),  -- #B07C54 bordures & traverses diagonales
				parpaing   = Color3.fromRGB(178, 192, 214), -- parpaings empilés
				barilR     = Color3.fromRGB(220, 43, 43),   -- #DC2B2B barils explosifs rouge vif
				barilB     = Color3.fromRGB(240, 244, 248), -- bande blanche barils
				benneV     = Color3.fromRGB(31, 196, 75),   -- #1FC44B bennes à ordures vert vif
				casier     = Color3.fromRGB(92, 117, 150),  -- #5C7596 casiers métalliques
				cloture    = Color3.fromRGB(122, 139, 168), -- #7A8BA8 cadres grillages & garde-corps
				lampeO     = Color3.fromRGB(240, 100, 14),  -- plafonniers industriels ambre-orange profond (rendu Néon #FF9B26)
				lumO       = Color3.fromRGB(255, 138, 36),  -- lueur chaude douce sous les arches
				vitre      = Color3.fromRGB(76, 175, 232),  -- #4CAFE8 vitre cabine grue & pad cargo
				sky1       = Color3.fromRGB(78, 116, 184),  -- #4E74B8 skyline portuaire bleu-gris
				sky2       = Color3.fromRGB(45, 88, 168),   -- #2D58A8 skyline second plan bleu cobalt
				mer        = Color3.fromRGB(46, 178, 224),  -- #2EB2E0 mer cyan hors-map
			}

			local function ajouterTex(p, face, texId, trans, tile)
				nouveau("Texture", {
					Name = "CargoSurface", Face = face, Texture = texId,
					StudsPerTileU = tile or 2, StudsPerTileV = tile or 2,
					Color3 = Color3.new(1, 1, 1), Transparency = trans,
				}, p)
			end

			-- Bloc propre (zéro grain sale : SmoothPlastic mat, sauf Neon / Metal demandés)
			local function brique(sx, sy, sz, x, baseY, z, couleur, opts)
				opts = opts or {}
				local p = Instance.new("Part")
				p.Name = opts.nom or "BlocCargo"
				p.Anchored = true
				p.Size = Vector3.new(sx, sy, sz)
				local cf = opts.cf or (CFrame.new(O + Vector3.new(x, baseY + sy / 2, z)) * CFrame.Angles(math.rad(opts.rx or 0), math.rad(opts.ry or 0), math.rad(opts.rz or 0)))
				p.CFrame = cf
				p.Color = couleur
				p.Material = opts.mat or M.SmoothPlastic
				if p.Material == M.SmoothPlastic then p.MaterialVariant = MATERIAU_MAT end
				p.Transparency = opts.trans or 0
				p.CanCollide = opts.col ~= false
				p.CanQuery = opts.query ~= false
				p.CanTouch = opts.touch == true
				p.CastShadow = opts.ombre ~= false
				p.EnableFluidForces = false
				if opts.grillage then p.CollisionGroup = "ArenaGrillage" end
				if opts.caille then
					ajouterTex(p, Enum.NormalId.Top, TEX_LOS, 0.42, 1.8)
					ajouterTex(p, Enum.NormalId.Bottom, TEX_LOS, 0.52, 1.8)
				end
				if opts.grille then
					ajouterTex(p, Enum.NormalId.Front, TEX_LOS, 0.18, 1.6)
					ajouterTex(p, Enum.NormalId.Back, TEX_LOS, 0.18, 1.6)
				end
				p.Parent = opts.parent or dossier
				return p
			end

			-- Poutre / câble 3D entre deux points locaux (repère map O)
			local function poutreEntre(p1, p2, ep, couleur, nom, opts)
				opts = opts or {}
				local a, b = O + p1, O + p2
				local d = b - a
				local L = d.Magnitude
				if L < 0.05 then return nil end
				local p = Instance.new("Part")
				p.Name = nom or "PoutreGrue"
				p.Anchored = true
				p.Size = Vector3.new(ep, ep, L)
				p.CFrame = CFrame.lookAt((a + b) * 0.5, b)
				p.Color = couleur
				p.Material = M.SmoothPlastic
				p.MaterialVariant = MATERIAU_MAT
				p.CanCollide = opts.col == true
				p.CanQuery = opts.query == true
				p.CanTouch = false
				p.CastShadow = opts.ombre ~= false
				p.EnableFluidForces = false
				if opts.grillage then p.CollisionGroup = "ArenaGrillage" end
				p.Parent = opts.parent or dossier
				return p
			end

			-- Cylindre vertical ou horizontal propre
			local function cyl(diam, haut, x, baseY, z, couleur, opts)
				opts = opts or {}
				local p = Instance.new("Part")
				p.Name = opts.nom or "CylCargo"
				p.Anchored = true
				p.Shape = Enum.PartType.Cylinder
				p.Size = Vector3.new(haut, diam, diam)
				local cf = opts.cf or (CFrame.new(O + Vector3.new(x, baseY + haut / 2, z)) * CFrame.Angles(0, 0, math.pi / 2))
				p.CFrame = cf
				p.Color = couleur
				p.Material = opts.mat or M.SmoothPlastic
				if p.Material == M.SmoothPlastic then p.MaterialVariant = MATERIAU_MAT end
				p.CanCollide = opts.col ~= false
				p.CanQuery = opts.query ~= false
				p.CanTouch = opts.touch == true
				p.CastShadow = opts.ombre ~= false
				p.EnableFluidForces = false
				p.Parent = opts.parent or dossier
				return p
			end

			-- Rampe béton lisse WedgePart (100% slide-friendly, zéro marche !)
			local function rampeLisse(x, baseY, z, largeur, haut, longueur, dirZ, couleur, nom)
				local w = Instance.new("WedgePart")
				w.Name = nom or "RampeBeton"
				w.Anchored = true
				w.Size = Vector3.new(largeur, haut, longueur)
				-- WedgePart Roblox monte vers +Z local ; ry = 0 -> monte vers +Z, ry = pi -> monte vers -Z
				local ry = (dirZ > 0) and 0 or math.pi
				w.CFrame = CFrame.new(O + Vector3.new(x, baseY + haut / 2, z)) * CFrame.Angles(0, ry, 0)
				w.Color = couleur
				w.Material = M.SmoothPlastic
				w.MaterialVariant = MATERIAU_MAT
				w.CanCollide = true
				w.CanQuery = true
				w.CastShadow = true
				w.EnableFluidForces = false
				w.Parent = dossier
				return w
			end

			-------------------------------------------------------------------
			-- 1. SOL QUAI BÉTON CLAIR (200x200) + BANDES BLEU ROI & MARQUAGES BLANCS
			-------------------------------------------------------------------
			brique(200, 4, 200, 0, -4, 0, C.sol, { nom = "SolQuaiBeton", ombre = false })

			-- Bandes peintes bleu roi strictement bord à bord (zéro overlap, Y = 0..0.08, CanCollide=false)
			local optSol = { col = false, query = false, ombre = false }
			local function bandeSol(sx, sz, x, z, c, nom)
				brique(sx, 0.08, sz, x, 0, z, c, { col = false, query = false, ombre = false, nom = nom })
			end
			-- Cadre Mid (±50) : bandes Nord/Sud couvrent X=-52..+52 ; Est/Ouest entre Z=-48.5..+48.5
			bandeSol(104, 3.0, 0, -50, C.bandeB, "BandeBleuMid")
			bandeSol(104, 3.0, 0,  50, C.bandeB, "BandeBleuMid")
			bandeSol(3.0, 97.0, -50.5, 0, C.bandeB, "BandeBleuMid")
			bandeSol(3.0, 97.0,  50.5, 0, C.bandeB, "BandeBleuMid")
			-- Sous-cadre intérieur Mid (±26)
			bandeSol(52, 2.2, 0, -26, C.bandeB, "BandeBleuInt")
			bandeSol(52, 2.2, 0,  26, C.bandeB, "BandeBleuInt")
			bandeSol(2.2, 49.8, -24.9, 0, C.bandeB, "BandeBleuInt")
			bandeSol(2.2, 49.8,  24.9, 0, C.bandeB, "BandeBleuInt")
			-- Axes vers Quais Nord & Sud (strictement entre ±51.5 et ±97.5)
			bandeSol(3.0, 46.0, 0, -74.5, C.bandeB, "BandeBleuQuai")
			bandeSol(3.0, 46.0, 0,  74.5, C.bandeB, "BandeBleuQuai")
			-- Marquages blancs de circulation (zéro croisement)
			for _, z in ipairs({ -38, 38 }) do bandeSol(44, 1.0, 0, z, C.blanc, "MarqueBlanc") end
			for _, x in ipairs({ -38, 38 }) do bandeSol(1.0, 44, x, 0, C.blanc, "MarqueBlanc") end
			-- Croix centrale sous le container suspendu
			bandeSol(14, 1.2, 0, 0, C.blanc, "MarqueCentre")
			bandeSol(1.2, 6.4, 0, -3.8, C.blanc, "MarqueCentre")
			bandeSol(1.2, 6.4, 0,  3.8, C.blanc, "MarqueCentre")

			-- Murs périmétriques de quai soudés à ±100 (zéro mini-passage) + pilastres architecturaux sobres
			for _, s in ipairs({ -1, 1 }) do
				brique(208, 14, 4, 0, 0, s * 102, C.beton, { nom = "MurQuai" })
				brique(208, 2.2, 4, 0, 14, s * 102, C.bandeB, { nom = "BandeMurQuai" })
				brique(208, 1.4, 4, 0, 16.2, s * 102, C.betonClair, { nom = "CornicheMurQuai" })
				brique(4, 14, 200, s * 102, 0, 0, C.beton, { nom = "MurQuai" })
				brique(4, 2.2, 200, s * 102, 14, 0, C.bandeB, { nom = "BandeMurQuai" })
				brique(4, 1.4, 200, s * 102, 16.2, 0, C.betonClair, { nom = "CornicheMurQuai" })
				-- Pilastres sobres espacés sur les longs murs Nord/Sud (strictement en retrait dans ±100, zéro gêne)
				for _, px in ipairs({ -64, -32, 0, 32, 64 }) do
					brique(3.6, 14.0, 1.2, px, 0, s * 99.4, C.betonClair, { nom = "PilastreQuai" })
				end
			end
			-- Murs invisibles jusqu'à Y = 400 (aucun plafond bas pour les sauts / pads !)
			local demi, epM = 100, 4
			for _, m in ipairs({
				{ 0, -(demi + epM / 2), demi * 2 + epM * 2, epM },
				{ 0,  (demi + epM / 2), demi * 2 + epM * 2, epM },
				{ -(demi + epM / 2), 0, epM, demi * 2 + epM * 2 },
				{  (demi + epM / 2), 0, epM, demi * 2 + epM * 2 },
			}) do
				local inv = t.b(m[3], 400, m[4], m[1], 200, m[2], Color3.new(1, 1, 1), nil, 0, nil, "MurInvisible")
				inv.Transparency = 1
				inv.CanQuery = false
				inv.CastShadow = false
			end

			-------------------------------------------------------------------
			-- 2. FLANCS COUVERTS : ARCHES D'ENTREPÔT, PASSERELLES CAILLEBOTIS,
			--    LARGES RAMPES LISSES & 24 PLAFONNIERS ORANGE-AMBRE LUMINEUX
			-------------------------------------------------------------------
			for _, s in ipairs({ -1, 1 }) do
				local cBache = (s < 0) and C.rouge or C.bleu
				local cBacheF = (s < 0) and C.rougeF or C.bleuF

				-- Corbeau / gousset d'arche incliné (WedgePart inversé propre sous les poutres d'arches)
				local function corbeauArche(cx, yTop, cz, dirVersZ)
					local w = Instance.new("WedgePart")
					w.Name = "CorbeauArche"
					w.Anchored = true
					w.Size = Vector3.new(4.6, 2.4, 2.8)
					-- dirVersZ = +1 : dos vertical collé côté -Z (contre pilier), pointe vers +Z ; -1 : inverse
					local rot = (dirVersZ > 0) and CFrame.Angles(math.pi, 0, 0) or CFrame.Angles(0, 0, math.pi)
					w.CFrame = CFrame.new(O + Vector3.new(cx, yTop - 1.2, cz)) * rot
					w.Color = C.betonClair
					w.Material = M.SmoothPlastic
					w.MaterialVariant = MATERIAU_MAT
					w.CanCollide = false
					w.CanQuery = false
					w.CastShadow = true
					w.EnableFluidForces = false
					w.Parent = dossier
				end

				-- 5 piliers monumentaux côté Mid (X = ±59) + contreforts soudés au mur (±96..±100)
				for _, pz in ipairs({ -56, -28, 0, 28, 56 }) do
					local px = s * 59
					brique(7.6, 2.2, 7.6, px, 0, pz, C.betonClair, { nom = "PilierBase" })
					brique(6.4, 0.5, 6.4, px, 2.2, pz, cBache, { nom = "PilierBande" })
					brique(5.8, 10.9, 5.8, px, 2.7, pz, C.beton, { nom = "PilierFut" })
					brique(7.6, 1.4, 7.6, px, 13.6, pz, C.betonClair, { nom = "PilierChap" })
					brique(4.6, 14.0, 4.6, px, 16.0, pz, C.beton, { nom = "PilierHaut" })
					brique(5.8, 1.2, 5.8, px, 31.2, pz, C.betonClair, { nom = "PilierCoiffe" })

					-- Corbeaux d'arche géométriques sobres sous les poutres (zéro overlap avec PilierFut ni ArchePoutre)
					if pz < 56 then corbeauArche(px, 13.0, pz + 4.3,  1) end
					if pz > -56 then corbeauArche(px, 13.0, pz - 4.3, -1) end

					-- Contrefort soudé au mur périmétrique (X = ±96..±100)
					brique(4.0, 30.0, 5.8, s * 98, 0, pz, C.beton, { nom = "Contrefort" })

					-- Poutre transversale basse UNIQUEMENT sous la passerelle (pz = -28, 0, +28 : jamais au-dessus des rampes !)
					if math.abs(pz) <= 28 then
						brique(33.2, 1.2, 4.4, s * 79.4, 13.8, pz, C.beton, { nom = "PoutreTransBasse" })
					end
					brique(34.7, 2.2, 4.4, s * 78.65, 27.8, pz, C.beton, { nom = "PoutreTransHaute" })
				end

				-- Poutres longitudinales d'arches + plafonniers UNIQUEMENT sous les plafonds réels (ZÉRO lampe dans les rampes !)
				for _, az in ipairs({ -42, -14, 14, 42 }) do
					brique(5.2, 2.0, 20.4, s * 59, 13.0, az, C.beton, { nom = "ArchePoutre" })
					brique(4.6, 2.2, 23.4, s * 59, 27.8, az, C.beton, { nom = "ArcheHaute" })

					-- Plafonnier orange sous la passerelle STRICTEMENT dans la zone couverte (az = ±14, jamais dans les rampes ±42 !)
					if math.abs(az) <= 14 then
						brique(5.4, 0.45, 7.6, s * 74, 14.55, az, C.acier, { col = false, query = false, ombre = false, nom = "CadreLampe" })
						local lBas = brique(4.6, 0.55, 6.8, s * 74, 14.0, az, C.lampeO, { mat = M.Neon, col = false, query = false, ombre = false, nom = "LampeOrange" })
						nouveau("PointLight", { Color = C.lumO, Range = 15, Brightness = 0.28, Shadows = false }, lBas)
					end

					-- Plafonnier d'arche côté Mid (fixé sous ArchePoutre X = ±59, totalement hors trajectoire des rampes)
					brique(3.8, 0.40, 7.2, s * 59, 12.60, az, C.acier, { col = false, query = false, ombre = false, nom = "CadreLampe" })
					brique(3.0, 0.55, 6.4, s * 59, 12.05, az, C.lampeO, { mat = M.Neon, col = false, query = false, ombre = false, nom = "LampeOrangeMid" })

					-- Plafonnier niveau supérieur tout en haut sous la toiture d'entrepôt (Y = 28.90, +13 studs au-dessus de la passerelle)
					brique(4.8, 0.45, 8.2, s * 68, 29.55, az, C.acier, { col = false, query = false, ombre = false, nom = "CadreLampeHaut" })
					local lHaut = brique(4.0, 0.65, 7.2, s * 68, 28.90, az, C.lampeO, { mat = M.Neon, col = false, query = false, ombre = false, nom = "LampeOrangeHaut" })
					nouveau("PointLight", { Color = C.lumO, Range = 14, Brightness = 0.18, Shadows = false }, lHaut)
				end

				-- Passerelle supérieure en caillebotis métallique (Y = 15..16, X = ±62..±96, Z = -34..+34)
				brique(34.0, 1.0, 68.0, s * 79, 15.0, 0, C.caille, { caille = true, nom = "PasserelleCaille" })
				-- Balcon central surplombant Mid (X = ±54..±62, Z = -10..+10, bord à bord avec Passerelle)
				brique(8.0, 1.0, 20.0, s * 58, 15.0, 0, C.caille, { caille = true, nom = "BalconMid" })
				-- Murets de cover mi-hauteur côté Mid + chaperon sombre sobre
				brique(1.4, 3.2, 18.0, s * 62.7, 16.0, -21, C.betonClair, { nom = "MuretPasserelle" })
				brique(1.6, 0.35, 18.0, s * 62.7, 19.2, -21, C.acier, { nom = "MuretCap" })
				brique(1.4, 3.2, 18.0, s * 62.7, 16.0,  21, C.betonClair, { nom = "MuretPasserelle" })
				brique(1.6, 0.35, 18.0, s * 62.7, 19.2,  21, C.acier, { nom = "MuretCap" })
				-- Garde-corps ouvert du balcon (double lisse + 3 poteaux, 100% traversable par balles)
				brique(0.45, 0.40, 19.6, s * 54.3, 18.8, 0, C.cloture, { grillage = true, nom = "GardeCorpsBalcon" })
				brique(0.32, 0.28, 19.6, s * 54.3, 17.4, 0, C.cloture, { grillage = true, nom = "GardeCorpsBalcon" })
				for _, gz in ipairs({ -9.5, 0, 9.5 }) do
					brique(0.45, 2.8, 0.45, s * 54.3, 16.0, gz, C.cloture, { grillage = true, nom = "PoteauBalcon" })
				end

				-- Garde-corps propres aux extrémités Nord/Sud de la passerelle (coupés pile autour de l'ouverture des rampes X = ±72..±86 !)
				for _, ez in ipairs({ -33.7, 33.7 }) do
					-- Segment côté Mid (X = ±63.4..±71.8)
					brique(8.4, 0.38, 0.38, s * 67.6, 18.8, ez, C.cloture, { grillage = true, nom = "GardeCorpsPass" })
					brique(8.4, 0.28, 0.28, s * 67.6, 17.4, ez, C.cloture, { grillage = true, nom = "GardeCorpsPass" })
					brique(0.42, 2.8, 0.42, s * 71.7, 16.0, ez, C.cloture, { grillage = true, nom = "PoteauPass" })
					-- Segment côté mur (X = ±86.2..±95.8)
					brique(9.6, 0.38, 0.38, s * 91.0, 18.8, ez, C.cloture, { grillage = true, nom = "GardeCorpsPass" })
					brique(9.6, 0.28, 0.28, s * 91.0, 17.4, ez, C.cloture, { grillage = true, nom = "GardeCorpsPass" })
					brique(0.42, 2.8, 0.42, s * 86.3, 16.0, ez, C.cloture, { grillage = true, nom = "PoteauPass" })
				end

				-- 2 larges rampes béton lisses (14 studs de large, Y = 0 -> 16, Z = ±62 -> ±34) avec raccordement parfait haut & bas
				rampeLisse(s * 79, 0, -48, 14.0, 16.0, 28.0,  1, C.betonClair, "RampeNord")
				rampeLisse(s * 79, 0,  48, 14.0, 16.0, 28.0, -1, C.betonClair, "RampeSud")
				-- Seuils peints au sol devant le bas de chaque rampe (CanCollide=false : glissades 100% fluides)
				bandeSol(14.0, 1.6, s * 79, -63.0, C.bandeB, "SeuilRampe")
				bandeSol(14.0, 1.6, s * 79,  63.0, C.bandeB, "SeuilRampe")
				-- Garde-corps inclinés suivant EXACTEMENT la pente des rampes (zéro rebord plat qui dépasse !)
				for _, rDir in ipairs({ { -62, -34 }, { 62, 34 } }) do
					local zBas, zHaut = rDir[1], rDir[2]
					for _, rxOff in ipairs({ 71.7, 86.3 }) do
						local rx = s * rxOff
						-- Main courante inclinée + lisse basse de Y=2.8 à Y=18.8 (traversable par balles)
						poutreEntre(Vector3.new(rx, 2.8, zBas), Vector3.new(rx, 18.8, zHaut), 0.38, C.cloture, "RampeMainCourante", { col = true, grillage = true })
						poutreEntre(Vector3.new(rx, 1.4, zBas), Vector3.new(rx, 17.4, zHaut), 0.28, C.cloture, "RampeLisse", { col = true, grillage = true })
						-- Potelets verticaux posés proprement sur la pente (bas, 1/3, 2/3)
						for _, frac in ipairs({ 0.0, 0.34, 0.67 }) do
							local pzR = zBas + (zHaut - zBas) * frac
							local pyR = 16.0 * frac
							brique(0.40, 2.8, 0.40, rx, pyR, pzR, C.cloture, { grillage = true, nom = "RampePoteau" })
						end
					end
				end

				-- Toiture d'entrepôt soudée jusqu'au mur ±100 (Y = 30.0..31.2)
				brique(43.0, 1.2, 118.0, s * 78.5, 30.0, 0, C.beton, { nom = "ToitEntrepot" })

				-- Bâches colorées tendues en hauteur (Rouge bordeaux Ouest / Bleu cobalt Est)
				for _, bz in ipairs({ -42, 42 }) do
					brique(0.8, 7.6, 18.0, s * 59, 20.0, bz, cBache, { nom = "BacheHaute" })
					brique(1.2, 0.7, 19.0, s * 59, 19.3, bz, cBacheF, { nom = "BacheBarre" })
				end

				-- Casiers métalliques bleu-gris collés au mur intérieur sous la passerelle (X = ±96.8..±100)
				for _, cz in ipairs({ -18, -10, 10, 18 }) do
					brique(3.2, 7.2, 6.0, s * 98.4, 0, cz, C.casier, { nom = "CasierMetal" })
					brique(3.2, 0.45, 6.0, s * 98.4, 7.2, cz, C.acier, { nom = "CasierTop" })
				end
			end

			-------------------------------------------------------------------
			-- 3. CONTAINERS MARITIMES NERVURÉS (2 OUVERTS TRAVERSABLES + 1 SUSPENDU + 6 QUAIS)
			-------------------------------------------------------------------
			local function container(x, baseY, z, yawDeg, cMain, cFrame, long, larg, haut, ouvert, pitchDeg, nomBase)
				long, larg, haut = long or 24, larg or 10.4, haut or 10.4
				local rootCF = CFrame.new(O + Vector3.new(x, baseY, z)) * CFrame.Angles(0, math.rad(yawDeg or 0), 0) * CFrame.Angles(math.rad(pitchDeg or 0), 0, 0)
				local hw, hl, post = larg * 0.5, long * 0.5, 1.0
				local function pLoc(sx, sy, sz, lx, lyBas, lz, col, n, extra)
					local cf = rootCF * CFrame.new(lx, lyBas + sy * 0.5, lz)
					local o = extra or {}
					o.cf = cf
					o.nom = (nomBase or "Container") .. "_" .. n
					return brique(sx, sy, sz, 0, 0, 0, col, o)
				end
				-- 4 poteaux d'angle sombres
				for _, sx in ipairs({ -1, 1 }) do
					for _, sz in ipairs({ -1, 1 }) do
						pLoc(post, haut, post, sx * (hw - post * 0.5), 0, sz * (hl - post * 0.5), cFrame, "Post")
					end
					-- Rails bas/haut strictement entre poteaux
					pLoc(post, 0.9, long - 2 * post, sx * (hw - post * 0.5), 0, 0, cFrame, "RailB")
					pLoc(post, 0.9, long - 2 * post, sx * (hw - post * 0.5), haut - 0.9, 0, cFrame, "RailH")
				end
				-- Traverses d'extrémités
				for _, sz in ipairs({ -1, 1 }) do
					if not ouvert then
						pLoc(larg - 2 * post, 0.9, post, 0, 0, sz * (hl - post * 0.5), cFrame, "TravB")
					end
					pLoc(larg - 2 * post, 0.9, post, 0, haut - 0.9, sz * (hl - post * 0.5), cFrame, "TravH")
				end
				-- Toit + plancher (ras et CanCollide=false si ouvert : glissades 100% fluides sans seuil !)
				pLoc(larg - 2 * post, 0.7, long - 2 * post, 0, haut - 0.85, 0, cMain, "Toit")
				if ouvert then
					pLoc(larg - 2 * post, 0.12, long, 0, 0.08, 0, cFrame, "SolRas", { col = false, query = false, ombre = false })
				else
					pLoc(larg - 2 * post, 0.7, long - 2 * post, 0, 0.1, 0, cFrame, "Fond")
				end
				-- Parois latérales + vraies nervures 3D verticales + marquage cargo blanc discret
				for _, sx in ipairs({ -1, 1 }) do
					pLoc(0.5, haut - 1.8, long - 2 * post, sx * (hw - 0.75), 0.9, 0, cMain, "Paroi")
					local nbRib = math.floor((long - 3.0) / 2.2)
					for i = 0, nbRib - 1 do
						local rz = -hl + 2.2 + i * ((long - 4.4) / math.max(1, nbRib - 1))
						pLoc(0.42, haut - 2.0, 0.72, sx * (hw - 0.29), 1.0, rz, cMain, "Rib", { col = false, query = false })
					end
					-- Cartouche blanc sobre d'identification cargo en haut de flanc
					pLoc(0.08, 1.1, 4.2, sx * (hw - 0.02), haut - 2.6, hl - 4.8, C.blanc, "Marque", { col = false, query = false, ombre = false })
				end
				if not ouvert then
					for _, sz in ipairs({ -1, 1 }) do
						pLoc(larg - 2 * post, haut - 1.8, 0.6, 0, 0.9, sz * (hl - 0.70), cMain, "Porte")
						pLoc(0.38, haut - 2.2, 0.30, -1.6, 1.1, sz * (hl - 0.25), cFrame, "Barre", { col = false, query = false })
						pLoc(0.38, haut - 2.2, 0.30,  1.6, 1.1, sz * (hl - 0.25), cFrame, "Barre", { col = false, query = false })
						-- Poignées / loquets de fermeture métalliques sobres
						pLoc(1.0, 0.34, 0.24, -1.0, 3.8, sz * (hl - 0.08), C.acier, "Loquet", { col = false, query = false, ombre = false })
						pLoc(1.0, 0.34, 0.24,  1.0, 3.8, sz * (hl - 0.08), C.acier, "Loquet", { col = false, query = false, ombre = false })
					end
				end
				return rootCF
			end

			-- 2 containers ouverts traversables en Mid (posés sur Y = 0.08 pour éviter les bandes bleues au sol)
			container(-22, 0.08,  10, 0, C.rouge, C.rougeF, 24, 10.4, 10.4, true, 0, "ContMidRouge")
			container( 22, 0.08, -10, 0, C.bleu,  C.bleuF,  24, 10.4, 10.4, true, 0, "ContMidBleu")

			-- Container BLEU COBALT SUSPENDU en plein air au centre (incliné, point focal iconique !)
			local contSuspCF = container(0, 18.5, -2, 16, C.bleu, C.bleuF, 24, 10.4, 10.4, false, 6, "ContSuspendu")

			-- Containers fermés & empilés sur les quais Nord & Sud
			container(-36, 0,    -80, 90, C.rouge, C.rougeF, 24, 10.4, 10.4, false, 0, "ContNordR1")
			container(-38, 10.4, -82, 82, C.rouge, C.rougeF, 22, 10.4, 10.4, false, 0, "ContNordR2")
			container( 66, 0,    -82, 90, C.bleu,  C.bleuF,  24, 10.4, 10.4, false, 0, "ContNordB1")
			container( 36, 0,     80, 90, C.bleu,  C.bleuF,  24, 10.4, 10.4, false, 0, "ContSudB1")
			container( 38, 10.4,  82, 98, C.bleu,  C.bleuF,  22, 10.4, 10.4, false, 0, "ContSudB2")
			container(-66, 0,     82, 90, C.rouge, C.rougeF, 24, 10.4, 10.4, false, 0, "ContSudR1")

			-------------------------------------------------------------------
			-- 4. LA GRUE TOUR GÉANTE JAUNE INDUSTRIEL (#F0B823) — ESCALADABLE !
			--    Rampe de socle + échelle industrielle TrussPart -> Poste jouable à Y = 38
			-------------------------------------------------------------------
			local gx, gz = 32, -76
			brique(13.0, 3.2, 13.0, gx, 0, gz, C.beton, { nom = "GrueSocle" })
			brique(13.0, 0.8, 13.0, gx, 3.2, gz, C.betonClair, { nom = "GrueSocleCap" })
			-- Rampe béton lisse d'accès au socle côté Mid (Z = -63.5 -> -69.5, Y = 0 -> 4.0)
			rampeLisse(gx, 0, gz + 9.5, 6.4, 4.0, 6.0, -1, C.betonClair, "RampeSocleGrue")
			bandeSol(6.4, 1.2, gx, gz + 13.1, C.grueJ, "SeuilGrue")

			-- Mât scindé proprement autour de la plateforme jouable Y = 37..38 (zéro Z-fighting !)
			local hwm, nSeg = 3.2, 12
			local segH = 81.8 / nSeg
			for _, sx in ipairs({ -1, 1 }) do
				for _, sz in ipairs({ -1, 1 }) do
					brique(0.9, 33.0, 0.9, gx + sx * hwm, 4.0, gz + sz * hwm, C.grueJ, { nom = "GrueMontant" })
					brique(0.9, 47.8, 0.9, gx + sx * hwm, 38.0, gz + sz * hwm, C.grueJ, { nom = "GrueMontantHaut" })
				end
			end
			for i = 0, nSeg - 1 do
				local y = 4.0 + i * segH
				if math.abs(y - 37.5) > 1.2 then
					brique(2 * hwm - 0.9, 0.55, 0.55, gx, y, gz - hwm, C.grueJ, { col = false, query = false, nom = "GrueCadre" })
					brique(2 * hwm - 0.9, 0.55, 0.55, gx, y, gz + hwm, C.grueJ, { col = false, query = false, nom = "GrueCadre" })
					brique(0.55, 0.55, 2 * hwm - 0.9, gx - hwm, y, gz, C.grueJ, { col = false, query = false, nom = "GrueCadre" })
					brique(0.55, 0.55, 2 * hwm - 0.9, gx + hwm, y, gz, C.grueJ, { col = false, query = false, nom = "GrueCadre" })
				end
				-- Ne pas mettre de croisillons diagonaux à hauteur des yeux sur la plateforme jouable de la grue (i == 5, Y = 38..45)
				if i ~= 5 then
					local y2, alt = y + segH, (i % 2 == 0) and 1 or -1
					poutreEntre(Vector3.new(gx - alt * hwm, y + 0.3, gz - hwm), Vector3.new(gx + alt * hwm, y2, gz - hwm), 0.42, C.grueJ, "GrueDiag")
					poutreEntre(Vector3.new(gx + alt * hwm, y + 0.3, gz + hwm), Vector3.new(gx - alt * hwm, y2, gz + hwm), 0.42, C.grueJ, "GrueDiag")
					poutreEntre(Vector3.new(gx - hwm, y + 0.3, gz - alt * hwm), Vector3.new(gx - hwm, y2, gz + alt * hwm), 0.42, C.grueJ, "GrueDiag")
					poutreEntre(Vector3.new(gx + hwm, y + 0.3, gz + alt * hwm), Vector3.new(gx + hwm, y2, gz - alt * hwm), 0.42, C.grueJ, "GrueDiag")
				end
			end
			brique(8.6, 2.2, 8.6, gx, 85.8, gz, C.acier, { col = false, query = false, nom = "GrueCouronne" })

			-- ÉCHELLE INDUSTRIELLE ESCALADABLE (TrussPart natif Roblox : montée fluide Y = 4 -> 38 !)
			local ech = Instance.new("TrussPart")
			ech.Name = "EchelleGrue"
			ech.Anchored = true
			ech.Size = Vector3.new(2.2, 34.0, 2.0)
			ech.CFrame = CFrame.new(O + Vector3.new(gx, 21.0, gz + hwm + 1.4))
			ech.Color = C.acier
			ech.Material = M.SmoothPlastic
			ech.MaterialVariant = MATERIAU_MAT
			ech.CanCollide = true
			ech.CanQuery = true
			ech.CastShadow = true
			ech.Parent = dossier
			-- Arceaux de sécurité stylisés derrière l'échelle (CanCollide=false pour ne jamais gêner)
			for hy = 10, 34, 6 do
				brique(3.0, 0.28, 0.28, gx, hy, gz + hwm + 3.0, C.grueJ, { col = false, query = false, nom = "ArceauEchelle" })
				brique(0.28, 0.28, 1.8, gx - 1.36, hy, gz + hwm + 2.0, C.grueJ, { col = false, query = false, nom = "ArceauEchelle" })
				brique(0.28, 0.28, 1.8, gx + 1.36, hy, gz + hwm + 2.0, C.grueJ, { col = false, query = false, nom = "ArceauEchelle" })
			end

			-- PLATEFORME D'OBSERVATION JOUABLE SUR LA GRUE (Y = 37..38) avec trémie exacte pour l'échelle + garde-corps ouverts
			-- Dalle principale (Z = -81.8..-72.6, X = 26.2..37.8) + ailes Ouest & Est encadrant l'échelle (Z = -72.6..-70.2)
			brique(11.6, 1.0, 9.2, gx, 37.0, gz - 1.2, C.caille, { caille = true, nom = "PlateformeGrue" })
			brique(4.4, 1.0, 2.4, gx - 3.6, 37.0, gz + 4.6, C.caille, { caille = true, nom = "PlateformeGrue" })
			brique(4.4, 1.0, 2.4, gx + 3.6, 37.0, gz + 4.6, C.caille, { caille = true, nom = "PlateformeGrue" })
			-- Liseré jaune industriel autour de la plateforme (Y = 37.0..38.0, strictement en bord extérieur)
			brique(12.2, 1.0, 0.35, gx, 37.0, gz - 5.98, C.grueJ, { col = false, query = false, nom = "BordPlateformeGrue" })
			brique(0.35, 1.0, 11.6, gx - 5.98, 37.0, gz, C.grueJ, { col = false, query = false, nom = "BordPlateformeGrue" })
			brique(0.35, 1.0, 11.6, gx + 5.98, 37.0, gz, C.grueJ, { col = false, query = false, nom = "BordPlateformeGrue" })
			-- Garde-corps bas sur 3 côtés (Y = 38..41.0, sans chevauchement d'angle et traversables par balles)
			brique(11.4, 0.36, 0.36, gx, 40.7, gz - 5.6, C.grueJ, { grillage = true, nom = "GardeCorpsGrue" })
			brique(11.4, 0.26, 0.26, gx, 39.4, gz - 5.6, C.grueJ, { grillage = true, nom = "GardeCorpsGrue" })
			for _, sx in ipairs({ -1, 1 }) do
				brique(0.36, 0.36, 10.8, gx + sx * 5.6, 40.7, gz + 0.18, C.grueJ, { grillage = true, nom = "GardeCorpsGrue" })
				brique(0.26, 0.26, 10.8, gx + sx * 5.6, 39.4, gz + 0.18, C.grueJ, { grillage = true, nom = "GardeCorpsGrue" })
				for _, pzG in ipairs({ -5.6, 0, 5.6 }) do
					brique(0.38, 2.7, 0.38, gx + sx * 5.6, 38.0, gz + pzG, C.grueJ, { grillage = true, nom = "PoteauGruePlat" })
				end
			end
			-- Petit coffret de commande industriel (dégagé des montants du mât) + collier d'arrêt haut à Y = 45
			brique(1.6, 3.0, 2.2, gx - 4.5, 38.0, gz - 1.2, C.acier, { nom = "CoffretGrue" })
			brique(0.14, 0.9, 1.5, gx - 3.63, 39.8, gz - 1.2, C.grueJ, { col = false, query = false, nom = "CoffretGruePanneau" })
			brique(7.4, 0.6, 7.4, gx, 45.2, gz, C.acier, { col = true, query = false, nom = "ArretGrueHaut" })

			-- Flèche orientée depuis (32, -76) droit au-dessus du container suspendu (0, -2)
			local dMid = Vector3.new(0 - gx, 0, -2 - gz)
			local distMid = dMid.Magnitude
			local jibCF = CFrame.lookAt(O + Vector3.new(gx, 88.0, gz), O + Vector3.new(0, 88.0, -2))
			local function pJib(sx, sy, sz, lx, lyBas, lz, col, n)
				-- LookAt : -Z local pointe vers Mid -> avancer de u le long de la flèche = lz = -u
				brique(sx, sy, sz, 0, 0, 0, col, {
					cf = jibCF * CFrame.new(lx, lyBas + sy * 0.5, -lz),
					col = false, query = false, nom = n or "GrueFleche",
				})
			end
			local function ptJib(lx, ly, lz)
				return (jibCF * Vector3.new(lx, ly, -lz)) - O
			end
			-- Cabine opérateur vitrée
			pJib(5.4, 6.2, 6.5, 5.2, -7.2, 2.0, C.grueJ, "GrueCabine")
			pJib(5.6, 3.6, 4.8, 5.2, -5.8, 2.8, C.vitre, "GrueCabineVitre")
			-- 3 membrures triangulaires de flèche (L = 130 : de -34 arrière à +96 avant)
			for _, sx in ipairs({ -2.4, 2.4 }) do pJib(0.85, 0.85, 130, sx, 0, 31, C.grueJ, "GrueFlecheBas") end
			pJib(0.85, 0.85, 124, 0, 5.2, 29, C.grueJ, "GrueFlecheHaut")
			for u = -32, 96, 8 do
				pJib(4.8, 0.55, 0.55, 0, 0, u, C.grueJ, "GrueFTrav")
				poutreEntre(ptJib(-2.4, 0.4, u), ptJib(0, 5.4, u), 0.42, C.grueJ, "GrueFMont")
				poutreEntre(ptJib( 2.4, 0.4, u), ptJib(0, 5.4, u), 0.42, C.grueJ, "GrueFMont")
			end
			-- Pointe porte-flèche + haubans tendus noirs + contrepoids + chariot
			poutreEntre(ptJib(-2.4, 0.4, -3), ptJib(0, 17, 0), 0.85, C.grueJ, "GruePic")
			poutreEntre(ptJib( 2.4, 0.4, -3), ptJib(0, 17, 0), 0.85, C.grueJ, "GruePic")
			poutreEntre(ptJib(0, 0.4, 3),     ptJib(0, 17, 0), 0.85, C.grueJ, "GruePic")
			poutreEntre(ptJib(0, 16.6, 0), ptJib(0, 5.6, 62), 0.38, C.acier, "GrueHauban")
			poutreEntre(ptJib(0, 16.6, 0), ptJib(0, 5.6, 92), 0.35, C.acier, "GrueHauban")
			poutreEntre(ptJib(0, 16.6, 0), ptJib(0, 5.6, -30), 0.42, C.acier, "GrueHauban")
			pJib(6.2, 6.0, 11.0, 0, -1.8, -26, C.beton, "GrueContrepoids")
			pJib(6.4, 1.4, 11.2, 0,  1.8, -26, C.grueJ, "GrueContrepoidsBande")
			pJib(5.6, 1.8, 5.6,  0, -1.8, distMid, C.acier, "GrueChariot")

			-- Câbles verticaux + moufle/crochet + 4 élingues EXACTES aux 4 coins du container suspendu
			poutreEntre(Vector3.new(-0.8, 86.2, -2), Vector3.new(-0.8, 37.0, -2), 0.34, C.acier, "GrueCable")
			poutreEntre(Vector3.new( 0.8, 86.2, -2), Vector3.new( 0.8, 37.0, -2), 0.34, C.acier, "GrueCable")
			brique(3.6, 3.6, 2.2, 0, 34.4, -2, C.grueJ, { col = false, query = false, nom = "GrueMoufle" })
			brique(1.2, 2.2, 1.2, 0, 32.4, -2, C.acier, { col = false, query = false, nom = "GrueCrochet" })
			local hookPt = Vector3.new(0, 33.2, -2)
			for _, cLoc in ipairs({
				Vector3.new(-4.7, 10.2, -11.5), Vector3.new(4.7, 10.2, -11.5),
				Vector3.new(-4.7, 10.2,  11.5), Vector3.new(4.7, 10.2,  11.5),
			}) do
				local wPt = (contSuspCF * cLoc) - O
				poutreEntre(hookPt, wPt, 0.28, C.acier, "GrueElingue")
			end

			-------------------------------------------------------------------
			-- 5. PROPS DE FRET : CAISSES BOIS, PARPAINGS, FORKLIFTS, BARILS EXPLOSIFS,
			--    BENNES VERTES, CLÔTURES GRILLAGÉES & 2 PADS CARGO LIBRES
			-------------------------------------------------------------------
			-- Caisse en bois stylisée (cœur mat + arêtes épaisses + traverses diagonales)
			local function caisseBois(x, baseY, z, sz, yawDeg)
				local rootCF = CFrame.new(O + Vector3.new(x, baseY, z)) * CFrame.Angles(0, math.rad(yawDeg or 0), 0)
				local hs, th = sz * 0.5, 0.50
				-- Cœur de collision solide
				brique(sz - 0.24, sz - 0.24, sz - 0.24, 0, 0, 0, C.bois, {
					cf = rootCF * CFrame.new(0, sz * 0.5, 0), nom = "CaisseBois",
				})
				-- 4 arêtes verticales + 4 horizontales haut/bas (non-overlapping, CanCollide=false)
				for _, sx in ipairs({ -1, 1 }) do
					for _, szi in ipairs({ -1, 1 }) do
						brique(th, sz, th, 0, 0, 0, C.boisCadre, {
							cf = rootCF * CFrame.new(sx * (hs - th * 0.5), sz * 0.5, szi * (hs - th * 0.5)),
							col = false, query = false, nom = "CaisseCadre",
						})
					end
				end
				for _, yb in ipairs({ th * 0.5, sz - th * 0.5 }) do
					for _, szi in ipairs({ -1, 1 }) do
						brique(sz - 2 * th, th, th, 0, 0, 0, C.boisCadre, {
							cf = rootCF * CFrame.new(0, yb, szi * (hs - th * 0.5)),
							col = false, query = false, nom = "CaisseCadre",
						})
					end
					for _, sx in ipairs({ -1, 1 }) do
						brique(th, th, sz - 2 * th, 0, 0, 0, C.boisCadre, {
							cf = rootCF * CFrame.new(sx * (hs - th * 0.5), yb, 0),
							col = false, query = false, nom = "CaisseCadre",
						})
					end
				end
				-- Traverses diagonales propres en léger relief (zéro Z-fighting)
				local dl = (sz - 1.0) * 1.28
				for _, szi in ipairs({ -1, 1 }) do
					brique(dl, 0.42, 0.18, 0, 0, 0, C.boisCadre, {
						cf = rootCF * CFrame.new(0, sz * 0.5, szi * (hs - 0.08)) * CFrame.Angles(0, 0, math.rad(45)),
						col = false, query = false, ombre = false, nom = "CaisseDiag",
					})
				end
				for _, sx in ipairs({ -1, 1 }) do
					brique(0.18, 0.42, dl, 0, 0, 0, C.boisCadre, {
						cf = rootCF * CFrame.new(sx * (hs - 0.08), sz * 0.5, 0) * CFrame.Angles(math.rad(45), 0, 0),
						col = false, query = false, ombre = false, nom = "CaisseDiag",
					})
				end
			end

			for _, c in ipairs({
				{ -36, 0, 30, 4.8, 0 },   { -31.1, 0, 30, 4.8, 0 }, { -33.5, 4.8, 30, 4.6, 8 },
				{  36, 0, -30, 4.8, 0 },  {  31.1, 0, -30, 4.8, 0 },{  33.5, 4.8, -30, 4.6, -8 },
				{ 0, 0, 18, 4.4, 4 },     { 4.6, 0, 18.2, 4.4, -3 },
				{ 0, 0, -18, 4.4, -4 },   { -4.6, 0, -18.2, 4.4, 3 },
				{ 0, 0.08, -72, 4.8, 0 }, { 4.9, 0.08, -72, 4.8, 0 }, { 2.4, 4.88, -72, 4.4, 6 },
				-- Caisses cover sur passerelles hautes + diviseurs couloirs bas (±82, 0)
				{ -76, 16, -24, 4.2, 5 }, { -76, 16, 24, 4.2, -5 },
				{  76, 16, -24, 4.2, -5 },{  76, 16, 24, 4.2, 5 },
				{ -82, 0, 0, 4.8, 0 },    { -82, 4.8, 0, 4.2, 10 },
				{  82, 0, 0, 4.8, 0 },    {  82, 4.8, 0, 4.2, -10 },
			}) do
				caisseBois(c[1], c[2], c[3], c[4], c[5])
			end

			-- Palettes en bois chargées de parpaings gris-bleu (#B8C4D8)
			local function paletteParpaings(x, baseY, z, yawDeg)
				local rootCF = CFrame.new(O + Vector3.new(x, baseY, z)) * CFrame.Angles(0, math.rad(yawDeg or 0), 0)
				for _, sx in ipairs({ -3.6, 0, 3.6 }) do
					brique(0.9, 0.75, 5.4, 0, 0, 0, C.bois, { cf = rootCF * CFrame.new(sx, 0.375, 0), col = false, query = false, nom = "PalettePlot" })
				end
				brique(8.4, 0.35, 5.6, 0, 0, 0, C.boisCadre, { cf = rootCF * CFrame.new(0, 0.925, 0), nom = "PalettePlateau" })
				for _, cx in ipairs({ -2.0, 2.0 }) do
					for r = 0, 2 do
						local y = 1.10 + r * 1.55
						brique(3.6, 1.45, 2.3, 0, 0, 0, C.parpaing, { cf = rootCF * CFrame.new(cx, y + 0.725, -1.25), nom = "Parpaing" })
						brique(3.6, 1.45, 2.3, 0, 0, 0, C.parpaing, { cf = rootCF * CFrame.new(cx, y + 0.725,  1.25), nom = "Parpaing" })
					end
				end
			end
			paletteParpaings( 38, 0.08,  14, 0)
			paletteParpaings(-38, 0.08, -14, 0)
			paletteParpaings( -8, 0.08, -40, 90)
			paletteParpaings(  8, 0.08,  40, 90)

			-- Palettes bâchées rouge / bleu avec sangles noires
			local function paletteBache(x, baseY, z, cBache, yawDeg)
				local rootCF = CFrame.new(O + Vector3.new(x, baseY, z)) * CFrame.Angles(0, math.rad(yawDeg or 0), 0)
				brique(7.6, 0.9, 5.4, 0, 0, 0, C.bois, { cf = rootCF * CFrame.new(0, 0.45, 0), nom = "PaletteBois" })
				brique(7.2, 4.2, 5.0, 0, 0, 0, cBache, { cf = rootCF * CFrame.new(0, 3.0, 0), nom = "PaletteBache" })
				for _, sx in ipairs({ -2.1, 2.1 }) do
					brique(0.32, 4.26, 5.18, 0, 0, 0, C.acier, { cf = rootCF * CFrame.new(sx, 3.07, 0), col = false, query = false, nom = "SangleBache" })
				end
			end
			paletteBache(-32, 0.08,  8, C.rouge, 90)
			paletteBache( 32, 0.08, -8, C.bleu,  90)
			paletteBache(  0, 0.08, 72, C.rouge, 0)

			-- 2 chariots élévateurs jaunes détaillés (Forklifts)
			local function forklift(x, baseY, z, yawDeg)
				local rootCF = CFrame.new(O + Vector3.new(x, baseY, z)) * CFrame.Angles(0, math.rad(yawDeg or 0), 0)
				local function pF(sx, sy, sz, lx, lyBas, lz, col, n, ccol)
					brique(sx, sy, sz, 0, 0, 0, col, {
						cf = rootCF * CFrame.new(lx, lyBas + sy * 0.5, lz),
						col = ccol ~= false, nom = "Forklift_" .. n,
					})
				end
				for _, sx in ipairs({ -2.4, 2.4 }) do
					for _, sz in ipairs({ -2.4, 2.4 }) do
						cyl(2.2, 0.85, 0, 0, 0, C.acier, {
							cf = rootCF * CFrame.new(sx, 1.1, sz),
							col = false, query = false, nom = "Forklift_Roue",
						})
					end
				end
				pF(4.4, 2.3, 4.4, 0, 0.9,  0.2, C.forkJ, "Chassis")
				pF(4.4, 3.1, 2.4, 0, 0.9, -3.2, C.forkJ, "Contrepoids")
				pF(4.56, 0.5, 2.56, 0, 1.8, -3.2, C.acier, "Bande", false)
				pF(2.0, 1.6, 1.8, 0, 3.2, -1.0, C.acier, "Siege", false)
				for _, sx in ipairs({ -1.9, 1.9 }) do
					for _, sz in ipairs({ -2.2, 1.4 }) do
						pF(0.38, 4.3, 0.38, sx, 3.2, sz, C.acier, "Arceau", false)
					end
				end
				pF(4.2, 0.38, 4.0, 0, 7.5, -0.4, C.acier, "Toit")
				for _, sx in ipairs({ -1.3, 1.3 }) do
					pF(0.55, 8.4, 0.55, sx, 0.9, 3.0, C.acier, "Mat")
					pF(0.45, 0.24, 3.8, sx, 1.1, 5.2, C.cloture, "Fourche", false)
				end
				pF(3.2, 0.55, 0.55, 0, 8.75, 3.0, C.acier, "MatTrav", false)
				-- Charge sur fourches (parpaings sur palette)
				pF(4.8, 0.5, 3.8, 0, 1.34, 5.3, C.bois, "LoadPal")
				pF(4.4, 3.0, 3.4, 0, 1.84, 5.3, C.parpaing, "LoadBox")
			end
			forklift( 18, 0.08,  22, -32)
			forklift(-18, 0.08, -22, 148)

			-- 6 BARILS EXPLOSIFS INTERACTIFS — Fût métallique industriel stylisé (bourrelets en relief, rebords sertis, couvercle, bouchons métal & bande blanche nette)
			local function barilExplosif(idx, x, z)
				local mdl = nouveau("Model", { Name = "BarilExplosif_" .. idx }, dossier)
				mdl:SetAttribute("BarilExplosif", true)
				mdl:SetAttribute("Explose", false)
				local cRougeBord = Color3.fromRGB(162, 24, 26)
				local cRougeCercle = Color3.fromRGB(186, 30, 32)
				local cCouvercle = Color3.fromRGB(190, 34, 36)
				local rBas  = cyl(2.90, 0.18, x, 0.08, z, cRougeBord,   { parent = mdl, nom = "BarilRebordBas" })
				local b1    = cyl(2.68, 1.16, x, 0.26, z, C.barilR,     { parent = mdl, nom = "BarilBas" })
				local c1    = cyl(2.92, 0.18, x, 1.42, z, cRougeCercle, { parent = mdl, nom = "BarilCerclage1" })
				local b2    = cyl(2.70, 1.14, x, 1.60, z, C.barilB,     { parent = mdl, nom = "BarilBande" })
				local c2    = cyl(2.92, 0.18, x, 2.74, z, cRougeCercle, { parent = mdl, nom = "BarilCerclage2" })
				local b3    = cyl(2.68, 1.16, x, 2.92, z, C.barilR,     { parent = mdl, nom = "BarilHaut" })
				local rHaut = cyl(2.90, 0.18, x, 4.08, z, cRougeBord,   { parent = mdl, nom = "BarilRebordHaut" })
				-- Couvercle supérieur serti + bouchons métalliques discrets (CanCollide=false, zéro Z-fighting)
				cyl(2.46, 0.04, x,        4.26, z,        cCouvercle, { parent = mdl, col = false, query = false, ombre = false, nom = "BarilCouvercle" })
				cyl(0.50, 0.16, x + 0.62, 4.30, z,        C.acier,    { parent = mdl, mat = M.Metal, col = false, query = false, ombre = false, nom = "BarilBouchon" })
				cyl(0.28, 0.13, x - 0.64, 4.30, z + 0.24, C.cloture,  { parent = mdl, mat = M.Metal, col = false, query = false, ombre = false, nom = "BarilEvent" })
				for _, p in ipairs({ rBas, b1, c1, b2, c2, b3, rHaut }) do p:SetAttribute("BarilExplosif", true) end
				mdl.PrimaryPart = b2
				return mdl
			end
			for i, pos in ipairs({
				{ -14, -4 }, { 14, 4 }, { -52, 0 }, { 52, 0 }, { -28, -44 }, { 28, 44 },
			}) do
				barilExplosif(i, pos[1], pos[2])
			end

			-- 2 bennes à ordures vert vif (#1FC44B)
			local function benneVerte(x, z, yawDeg)
				local rootCF = CFrame.new(O + Vector3.new(x, 0, z)) * CFrame.Angles(0, math.rad(yawDeg or 0), 0)
				brique(8.0, 4.4, 4.8, 0, 0, 0, C.benneV, { cf = rootCF * CFrame.new(0, 2.8, 0), nom = "BenneCuve" })
				brique(8.5, 0.55, 5.2, 0, 0, 0, C.benneV, { cf = rootCF * CFrame.new(0, 5.275, 0), nom = "BenneRebord" })
				brique(7.8, 0.45, 4.6, 0, 0, 0, C.acier, { cf = rootCF * CFrame.new(0, 5.78, 0) * CFrame.Angles(math.rad(6), 0, 0), nom = "BenneCouvercle" })
				for _, sx in ipairs({ -3.2, 3.2 }) do
					for _, sz in ipairs({ -1.8, 1.8 }) do
						cyl(0.9, 0.35, 0, 0, 0, C.acier, { cf = rootCF * CFrame.new(sx, 0.45, sz), col = false, query = false, nom = "BenneRoue" })
					end
				end
			end
			benneVerte(-76, -86, 12)
			benneVerte( 76,  86, 192)

			-- 4 clôtures grillagées transparentes : BLOQUENT les joueurs (CollisionGroup ArenaGrillage), 100% TRAVERSABLES par les balles (ArenaRayonTir) !
			local function cloture(x, z, long, haut, yawDeg)
				local rootCF = CFrame.new(O + Vector3.new(x, 0.08, z)) * CFrame.Angles(0, math.rad(yawDeg or 0), 0)
				local hl = long * 0.5
				-- Socles d'ancrage au sol discrets + poteaux posés PILE dessus (Y = 0.24..haut : zéro Z-fighting !)
				brique(0.90, 0.24, 0.90, 0, 0, 0, C.acier, { cf = rootCF * CFrame.new(-hl, 0.12, 0), col = false, query = false, ombre = false, nom = "ClotureSocle" })
				brique(0.90, 0.24, 0.90, 0, 0, 0, C.acier, { cf = rootCF * CFrame.new( hl, 0.12, 0), col = false, query = false, ombre = false, nom = "ClotureSocle" })
				brique(0.45, haut - 0.24, 0.45, 0, 0, 0, C.cloture, { cf = rootCF * CFrame.new(-hl, 0.24 + (haut - 0.24) * 0.5, 0), grillage = true, nom = "CloturePoteau" })
				brique(0.45, haut - 0.24, 0.45, 0, 0, 0, C.cloture, { cf = rootCF * CFrame.new( hl, 0.24 + (haut - 0.24) * 0.5, 0), grillage = true, nom = "CloturePoteau" })
				brique(long - 0.45, 0.42, 0.42, 0, 0, 0, C.cloture, { cf = rootCF * CFrame.new(0, haut - 0.21, 0), grillage = true, nom = "ClotureHaut" })
				brique(long - 0.45, 0.42, 0.42, 0, 0, 0, C.cloture, { cf = rootCF * CFrame.new(0, 0.46, 0), grillage = true, nom = "ClotureBas" })
				brique(long - 0.50, haut - 1.1, 0.14, 0, 0, 0, C.cloture, {
					cf = rootCF * CFrame.new(0, 0.67 + (haut - 1.1) * 0.5, 0),
					trans = 0.72, grille = true, grillage = true, ombre = false, nom = "ClotureGrillage",
				})
			end
			cloture(-10.2,  22, 12.0, 7.6, 0)
			cloture( 10.2, -22, 12.0, 7.6, 0)
			cloture(-14,   -64, 14.0, 7.6, 0)
			cloture( 14,    64, 14.0, 7.6, 0)

			-- 2 bumpers / plates-formes pneumatiques portuaires SOBRES (zéro LED flashy, caillebotis bleu-acier mat + cadre jaune chantier)
			for idx, pos in ipairs({ { -34, -34 }, { 34, 34 } }) do
				local px, pz = pos[1], pos[2]
				brique(10.0, 0.48, 10.0, px, 0.08, pz, C.acier, { col = false, query = true, nom = "PadCargoBase" })
				brique(9.0, 0.34, 9.0,   px, 0.56, pz, C.grueJ, { col = false, query = true, nom = "PadCargoCadre" })
				brique(7.4, 0.24, 7.4,   px, 0.90, pz, Color3.fromRGB(54, 108, 186), { caille = true, col = false, query = true, nom = "PadCargoPlateau" })
				-- 4 sabots d'angle industriels acier sombre + marquage flèche/chevron mat sobre au centre
				for _, sx in ipairs({ -4.2, 4.2 }) do
					for _, sz in ipairs({ -4.2, 4.2 }) do
						brique(1.1, 0.14, 1.1, px + sx, 0.90, pz + sz, C.acier, { col = false, query = false, ombre = false, nom = "PadCargoSabot" })
					end
				end
				brique(3.6, 0.06, 0.70, px, 1.14, pz, C.blanc, { col = false, query = false, ombre = false, nom = "PadCargoMarque" })
				brique(0.70, 0.06, 1.45, px, 1.14, pz - 1.075, C.blanc, { col = false, query = false, ombre = false, nom = "PadCargoMarque" })
				brique(0.70, 0.06, 1.45, px, 1.14, pz + 1.075, C.blanc, { col = false, query = false, ombre = false, nom = "PadCargoMarque" })
				local pad = t.b(9.2, 0.8, 9.2, px, 1.35, pz, C.vitre, nil, 0, nil, "Pad_" .. idx)
				pad.Transparency = 1
				pad.CanCollide = false
				pad.CanQuery = false
				pad.CanTouch = true
				pad.CastShadow = false
				pad:SetAttribute("Rebond", 104)
				CollectionService:AddTag(pad, "ArenaPad")
				nouveau("Sound", {
					Name = "SonRebond", SoundId = "rbxassetid://6075441854",
					Volume = 0.55, PlaybackSpeed = 1.15, RollOffMaxDistance = 80,
				}, pad)
			end

			-------------------------------------------------------------------
			-- 6. SKYLINE PORTUAIRE HORS-MAP À 360° (ZERO PHYSIQUE, ZERO OMBRE)
			-------------------------------------------------------------------
			local function blocSky(sx, sy, sz, x, baseY, z, c)
				brique(sx, sy, sz, x, baseY, z, c or C.sky1, {
					col = false, query = false, ombre = false, nom = "Horizon",
				})
			end
			-- Mer cyan plate + quais extérieurs
			blocSky(1400, 4, 1400, 0, -10.5, 0, C.mer)
			blocSky(340, 6, 70, 0, -6.5, -135, C.sky1)
			blocSky(340, 6, 70, 0, -6.5,  135, C.sky1)
			blocSky(70, 6, 200, -135, -6.5, 0, C.sky1)
			blocSky(70, 6, 200,  135, -6.5, 0, C.sky1)

			-- Silhouettes portuaires monumentales (hangars, containers géants, cheminées)
			for _, sk in ipairs({
				{ 82, 54, 44, -95, -180, C.sky1 }, { 64, 72, 40, -15, -195, C.sky2 },
				{ 76, 48, 42,  80, -182, C.sky1 }, { 14, 112, 14, -56, -188, C.sky2 },
				{ 12, 96, 12, -38, -188, C.sky2 }, { 44, 34, 34, 155, -155, C.sky2 },
				{ 46, 62, 74,  185, -80, C.sky1 }, { 42, 86, 56, 196,   10, C.sky2 },
				{ 48, 52, 68,  182,  95, C.sky1 }, { 12, 108, 12, 190, -30, C.sky2 },
				{ 78, 58, 44,   90, 185, C.sky1 }, { 68, 76, 42, -10,  196, C.sky2 },
				{ 72, 46, 42,  -98, 182, C.sky1 }, { 14, 104, 14, 48,  190, C.sky2 },
				{ 46, 68, 72, -186,  78, C.sky1 }, { 42, 92, 54, -196, -16, C.sky2 },
				{ 48, 50, 66, -184, -98, C.sky1 }, { 12, 102, 12, -190, 28, C.sky2 },
			}) do
				blocSky(sk[1], sk[2], sk[3], sk[4], -6, sk[5], sk[6])
			end
			-- 3 portiques / grues portuaires géantes à l'horizon
			for _, sg in ipairs({ { -155, -155, true }, { 168, 145, true }, { -165, 140, false } }) do
				blocSky(8, 118, 8, sg[1] - 12, -6, sg[2], C.sky2)
				blocSky(8, 118, 8, sg[1] + 12, -6, sg[2], C.sky2)
				blocSky(sg[3] and 86 or 10, 8, sg[3] and 10 or 86, sg[1], 94, sg[2], C.sky1)
				blocSky(34, 6, 10, sg[1], 112, sg[2], C.sky2)
			end
		end,
	},
	-- =========================================================================
	-- MAP « GRIDLOCK » (2026-12-09) — famille visuelle des clips Arène du user : sol blanc-lavande quadrillé,
	-- structures bleues, caisses orange, croix à chaque intersection, plein jour très saturé ; architecture
	-- nouvelle (Carrefour en croix au centre, 2 pavillons, 2 remparts, bloc-tour, arche). Modèle Blender
	-- (blender/map_gridlock.py) : décor = MeshParts biseautées + SurfaceAppearance (textures quadrillage),
	-- collisions = boîtes/coins invisibles exacts (ServerStorage.MapGridlock, installé par gridlock_installer.lua).
	-- =========================================================================
	{
		id = "Gridlock", nom = "GRIDLOCK", desc = "Bright grid arena", couleur = "#3196F9",
		image = "rbxassetid://122359550260092", -- (2026-12-10) aperçu du vote : vue aérienne en plongée (même cadrage pour toutes les maps)
		demi = 100,
		lumiere = {
			surMesure = true,
			heure = 13.6, latitude = 30, eclat = 1.7,
			ambiance = Color3.fromRGB(175, 178, 192),
			dehors = Color3.fromRGB(195, 198, 212),
			shiftHaut = Color3.fromRGB(255, 252, 244),
			shiftBas = Color3.fromRGB(120, 150, 230),
			envDiff = 0.10, envSpec = 0,
			ombres = true, ombre = 0.5,
			densite = 0.12, offset = 0.22,
			atm = Color3.fromRGB(64, 244, 252),
			decay = Color3.fromRGB(18, 226, 250),
			brume = 0.18, glare = 0,
			saturation = 0.05, contraste = 0, luminosite = 0.02,
			teinte = Color3.new(1, 1, 1), expo = 0.12,
			nuages = 0.50, nuagesCouleur = Color3.fromRGB(250, 254, 255),
			bloom = { 0.06, 14, 1.9 }, rayons = 0,
			ciel = {
				cote = "rbxassetid://85911128924353",
				haut = "rbxassetid://83578194614529",
				bas = "rbxassetid://79287996394018",
			},
		},
		-- 16 apparitions (8 dessinées + leur rotation de 180°), vérifiées hors de toute collision dans Blender
		spawnsPerso = {
			Vector3.new(-14, 3.2, -80), Vector3.new(14, 3.2, -69), Vector3.new(-44, 3.2, -92), Vector3.new(92, 3.2, -92),
			Vector3.new(60, 11.2, -74), Vector3.new(95, 11.2, 24), Vector3.new(-76, 3.2, -36), Vector3.new(41, 3.2, -50),
			Vector3.new(14, 3.2, 80), Vector3.new(-14, 3.2, 69), Vector3.new(44, 3.2, 92), Vector3.new(-92, 3.2, 92),
			Vector3.new(-60, 11.2, 74), Vector3.new(-95, 11.2, -24), Vector3.new(76, 3.2, 36), Vector3.new(-41, 3.2, 50),
		},
		construire = function(t)
			local dossier, O = t.dossier, t.O
			local src = game:GetService("ServerStorage"):FindFirstChild("MapGridlock")
			assert(src, "ServerStorage.MapGridlock manquant (lancer blender/gridlock/gridlock_installer.lua en Edit)")
			local m = src:Clone()
			m:PivotTo(CFrame.new(O))
			m.Parent = dossier

			-- murs invisibles au ras de l'enceinte, jusqu'à Y = 300 (personne ne sort par le haut)
			local demi, ep = 100, 4
			for _, w in ipairs({
				{ 0, -(demi + ep / 2), demi * 2 + ep * 2, ep }, { 0, demi + ep / 2, demi * 2 + ep * 2, ep },
				{ -(demi + ep / 2), 0, ep, demi * 2 + ep * 2 }, { demi + ep / 2, 0, ep, demi * 2 + ep * 2 },
			}) do
				local inv = t.b(w[3], 300, w[4], w[1], 150, w[2], Color3.new(1, 1, 1), nil, 0, nil, "MurInvisible")
				inv.Transparency = 1
				inv.CanQuery = false
				inv.CastShadow = false
			end

			-- 6 barils explosifs (même modèle et mêmes attributs que Port Cargo : ExplosionBaril s'en occupe)
			local rouge, blanc = Color3.fromRGB(220, 43, 43), Color3.fromRGB(240, 244, 248)
			local function cyl(diam, haut, x, baseY, z, couleur, parent, nom, opts)
				opts = opts or {}
				local p = Instance.new("Part")
				p.Name = nom
				p.Anchored = true
				p.Shape = Enum.PartType.Cylinder
				p.Size = Vector3.new(haut, diam, diam)
				p.CFrame = CFrame.new(O + Vector3.new(x, baseY + haut / 2, z)) * CFrame.Angles(0, 0, math.pi / 2)
				p.Color = couleur
				p.Material = opts.mat or M.SmoothPlastic
				if p.Material == M.SmoothPlastic then p.MaterialVariant = MATERIAU_MAT end
				p.CanCollide = opts.col ~= false
				p.CanQuery = opts.col ~= false
				p.CanTouch = false
				p.CastShadow = opts.col ~= false
				p.EnableFluidForces = false
				p.Parent = parent
				return p
			end
			for i, pos in ipairs({ { 30, 8 }, { 64, -55 }, { -20, -47 }, { -30, -8 }, { -64, 55 }, { 20, 47 } }) do
				local x, z = pos[1], pos[2]
				local mdl = nouveau("Model", { Name = "BarilExplosif_" .. i }, dossier)
				mdl:SetAttribute("BarilExplosif", true)
				mdl:SetAttribute("Explose", false)
				local bord, cercle = Color3.fromRGB(162, 24, 26), Color3.fromRGB(186, 30, 32)
				local pieces = {
					cyl(2.90, 0.18, x, 0.08, z, bord, mdl, "BarilRebordBas"),
					cyl(2.68, 1.16, x, 0.26, z, rouge, mdl, "BarilBas"),
					cyl(2.92, 0.18, x, 1.42, z, cercle, mdl, "BarilCerclage1"),
					cyl(2.70, 1.14, x, 1.60, z, blanc, mdl, "BarilBande"),
					cyl(2.92, 0.18, x, 2.74, z, cercle, mdl, "BarilCerclage2"),
					cyl(2.68, 1.16, x, 2.92, z, rouge, mdl, "BarilHaut"),
					cyl(2.90, 0.18, x, 4.08, z, bord, mdl, "BarilRebordHaut"),
				}
				cyl(2.46, 0.04, x, 4.26, z, Color3.fromRGB(190, 34, 36), mdl, "BarilCouvercle", { col = false })
				cyl(0.50, 0.16, x + 0.62, 4.30, z, Color3.fromRGB(42, 51, 66), mdl, "BarilBouchon", { col = false, mat = M.Metal })
				for _, p in ipairs(pieces) do p:SetAttribute("BarilExplosif", true) end
				mdl.PrimaryPart = pieces[4]
			end
		end,
	},
	-- =========================================================================
	-- MAP « SANDBAR » (2026-12-10, 4e map) — crique de plage en plein soleil : mer et ponton au sud, falaises
	-- calcaire + herbe + palmiers autour ; dedans, place de la tour de maître-nageur (repère), 2 villages de
	-- cabines avec ruelles, promenades en bois, longues dunes basses, 4 formations rocheuses à perchoir.
	-- Modèle Blender (blender/maps/sandbar/map_sandbar.py) -> ServerStorage.MapSandbar (sandbar_installer.lua).
	-- =========================================================================
	{
		id = "Sandbar", nom = "SANDBAR", desc = "Sunny beach cove", couleur = "#F5B53A",
		image = "rbxassetid://119912185095050", -- (2026-12-10) aperçu du vote : vue aérienne en plongée (même cadrage pour toutes les maps)
		demi = 100,
		lumiere = {
			surMesure = true,
			heure = 13.4,
			latitude = 28,
			eclat = 2.2,
			ambiance = Color3.fromRGB(140, 150, 172),
			dehors = Color3.fromRGB(172, 184, 206),
			shiftHaut = Color3.fromRGB(255, 244, 226),
			shiftBas = Color3.fromRGB(120, 165, 185),
			envDiff = 0.12,
			envSpec = 0.0,
			ombres = true,
			ombre = 0.4,
			densite = 0.08,
			offset = 0.2,
			atm = Color3.fromRGB(190, 225, 245),
			decay = Color3.fromRGB(110, 170, 225),
			brume = 0.1,
			glare = 0.0,
			saturation = 0.15,
			contraste = 0.06,
			luminosite = 0.0,
			teinte = Color3.fromRGB(255, 252, 244),
			expo = 0.0,
			nuages = 0.35,
			nuagesCouleur = Color3.fromRGB(255, 255, 255),
			bloom = { 0.05, 14, 1.95 },
			rayons = 0,
			ciel = { cote = "rbxassetid://85911128924353", haut = "rbxassetid://83578194614529", bas = "rbxassetid://79287996394018" },
		},
		-- 16 apparitions vérifiées hors de toute collision dans Blender (blender/maps/sandbar/sandbar_donnees.json)
		spawnsPerso = {
			Vector3.new(-92, 3.2, 76), Vector3.new(-92, 3.2, 36), Vector3.new(-64, 3.2, 92), Vector3.new(24, 7.2, 94),
			Vector3.new(94, 3.2, 82), Vector3.new(92, 3.2, 28), Vector3.new(40, 3.2, 56), Vector3.new(-40, 3.2, 42),
			Vector3.new(92, 3.2, -76), Vector3.new(92, 3.2, -36), Vector3.new(64, 3.2, -92), Vector3.new(-24, 7.2, -94),
			Vector3.new(-94, 3.2, -82), Vector3.new(-92, 3.2, -28), Vector3.new(-40, 3.2, -56), Vector3.new(40, 3.2, -42),
		},
		construire = function(t)
			construireCarteModele(t, "MapSandbar", 100, { { 32, 0, 24 }, { -24, 0, 60 }, { 56, 0, 84 }, { -32, 0, -24 }, { 24, 0, -60 }, { -56, 0, -84 } })
		end,
	},
	-- =========================================================================
	-- MAP « VERTEX » (2026-12-10, 5e map) — même DA que GRIDLOCK (mêmes textures quadrillées, mêmes teintes, même
	-- lumière), plan concentrique nouveau : fosse centrale creusée à -4 avec le Sommet (repère), 4 bastions en
	-- diagonale, 4 gradins au milieu des côtés, tours d'angle, surtout des couverts de 4 et des blocs de 8.
	-- Modèle Blender (blender/maps/vertex/map_vertex.py) -> ServerStorage.MapVertex (vertex_installer.lua).
	-- =========================================================================
	{
		id = "Vertex", nom = "VERTEX", desc = "Grid arena around a sunken pit", couleur = "#FF7A26",
		image = "rbxassetid://124710904085787", -- (2026-12-11) aperçu du vote refait après l'allègement (même cadrage pour toutes les maps)
		demi = 104,
		lumiere = {
			surMesure = true,
			heure = 13.6,
			latitude = 30,
			eclat = 1.7,
			ambiance = Color3.fromRGB(175, 178, 192),
			dehors = Color3.fromRGB(195, 198, 212),
			shiftHaut = Color3.fromRGB(255, 252, 244),
			shiftBas = Color3.fromRGB(120, 150, 230),
			envDiff = 0.1,
			envSpec = 0,
			ombres = true,
			ombre = 0.5,
			densite = 0.12,
			offset = 0.22,
			atm = Color3.fromRGB(64, 244, 252),
			decay = Color3.fromRGB(18, 226, 250),
			brume = 0.18,
			glare = 0,
			saturation = 0.05,
			contraste = 0,
			luminosite = 0.02,
			teinte = Color3.fromRGB(255, 255, 255),
			expo = 0.12,
			nuages = 0.5,
			nuagesCouleur = Color3.fromRGB(250, 254, 255),
			bloom = { 0.06, 14, 1.9 },
			rayons = 0,
			ciel = { cote = "rbxassetid://85911128924353", haut = "rbxassetid://83578194614529", bas = "rbxassetid://79287996394018" },
		},
		-- 16 apparitions vérifiées hors de toute collision dans Blender (blender/maps/vertex/vertex_donnees.json)
		spawnsPerso = {
			Vector3.new(68.0, 3.2, -68.0), Vector3.new(0.0, 3.2, -92.0), Vector3.new(64.0, 3.2, -96.0), Vector3.new(-64.0, 3.2, -96.0),
			Vector3.new(-68.0, 3.2, -68.0), Vector3.new(-92.0, 3.2, 0.0), Vector3.new(-96.0, 3.2, -64.0), Vector3.new(-96.0, 3.2, 64.0),
			Vector3.new(-68.0, 3.2, 68.0), Vector3.new(0.0, 3.2, 92.0), Vector3.new(-64.0, 3.2, 96.0), Vector3.new(64.0, 3.2, 96.0),
			Vector3.new(68.0, 3.2, 68.0), Vector3.new(92.0, 3.2, 0.0), Vector3.new(96.0, 3.2, 64.0), Vector3.new(96.0, 3.2, -64.0),
		},
		construire = function(t)
			construireCarteModele(t, "MapVertex", 104, { { 26.0, 0.0, -50.0 }, { -50.0, 0.0, -26.0 }, { -26.0, 0.0, 50.0 }, { 50.0, 0.0, 26.0 } })
		end,
	},
	-- =========================================================================
	-- MAP « SNOWGLOBE » (2026-12-10, 6e map) — village de Noël : grand sapin sur une patinoire au centre, marché de
	-- Noël en moulinet, atelier du Père Noël (nord) et poste (sud), maisons en pain d'épices, chalets, terrasses de
	-- luge, enceinte de maisons colorées. Modèle Blender (blender/maps/snowglobe/map_snowglobe.py) : décor = MeshParts
	-- + SurfaceAppearance, collisions invisibles exactes (ServerStorage.MapSnowglobe, posé par snowglobe_installer.lua).
	-- =========================================================================
	{
		id = "Snowglobe", nom = "SNOWGLOBE", desc = "Christmas village square", couleur = "#E0293F",
		image = "rbxassetid://116810665145942", -- (2026-12-11) aperçu du vote refait après l'allègement (même cadrage pour toutes les maps)
		demi = 104,
		lumiere = {
			surMesure = true,
			heure = 13.2,
			latitude = 35,
			eclat = 1.5,
			ambiance = Color3.fromRGB(168, 176, 200),
			dehors = Color3.fromRGB(182, 192, 216),
			shiftHaut = Color3.fromRGB(255, 250, 240),
			shiftBas = Color3.fromRGB(130, 160, 225),
			envDiff = 0.12,
			envSpec = 0,
			ombres = true,
			ombre = 0.4,
			densite = 0.1,
			offset = 0.2,
			atm = Color3.fromRGB(220, 236, 255),
			decay = Color3.fromRGB(160, 200, 240),
			brume = 0.15,
			glare = 0,
			saturation = 0.06,
			contraste = 0.04,
			luminosite = -0.02,
			teinte = Color3.fromRGB(250, 252, 255),
			expo = -0.05,
			nuages = 0.45,
			nuagesCouleur = Color3.fromRGB(250, 252, 255),
			bloom = { 0.03, 12, 2.4 },
			rayons = 0,
			ciel = { cote = "rbxassetid://85911128924353", haut = "rbxassetid://83578194614529", bas = "rbxassetid://79287996394018" },
		},
		-- 16 apparitions vérifiées hors de toute collision dans Blender (blender/maps/snowglobe/snowglobe_donnees.json)
		spawnsPerso = {
			Vector3.new(-4, 3.2, -77), Vector3.new(28, 3.2, -77), Vector3.new(-30, 3.2, -98), Vector3.new(92, 3.2, -92),
			Vector3.new(80, 3.2, -44), Vector3.new(85, 3.2, 12), Vector3.new(-74, 3.2, -96), Vector3.new(-96, 3.2, -46),
			Vector3.new(4, 3.2, 77), Vector3.new(-28, 3.2, 77), Vector3.new(30, 3.2, 98), Vector3.new(-92, 3.2, 92),
			Vector3.new(-80, 3.2, 44), Vector3.new(-85, 3.2, -12), Vector3.new(74, 3.2, 96), Vector3.new(96, 3.2, 46),
		},
		construire = function(t)
			construireCarteModele(t, "MapSnowglobe", 104, { { 0, 0, -30 }, { 54, 0, -32 }, { -6, 0, -50 }, { 0, 0, 30 }, { -54, 0, 32 }, { 6, 0, 50 } })
			-- (2026-12-10) flocons qui tombent sur toute la place (un seul émetteur, léger)
			local ciel = Instance.new("Part")
			ciel.Name = "NeigeQuiTombe"
			ciel.Anchored = true
			ciel.CanCollide = false
			ciel.CanQuery = false
			ciel.CanTouch = false
			ciel.CastShadow = false
			ciel.Transparency = 1
			ciel.Size = Vector3.new(216, 1, 216)
			ciel.CFrame = CFrame.new(t.O + Vector3.new(0, 70, 0))
			ciel.Parent = t.dossier
			local pe = Instance.new("ParticleEmitter")
			pe.Name = "Flocons"
			pe.Texture = "rbxasset://textures/particles/sparkles_main.dds"
			pe.EmissionDirection = Enum.NormalId.Bottom
			pe.Shape = Enum.ParticleEmitterShape.Box
			pe.ShapeStyle = Enum.ParticleEmitterShapeStyle.Volume
			pe.Rate = 110
			pe.Lifetime = NumberRange.new(9, 12)
			pe.Speed = NumberRange.new(6, 8.5)
			pe.SpreadAngle = Vector2.new(10, 10)
			pe.Size = NumberSequence.new(0.32)
			pe.Color = ColorSequence.new(Color3.new(1, 1, 1))
			pe.LightEmission = 0.25
			pe.Transparency = NumberSequence.new({ NumberSequenceKeypoint.new(0, 1), NumberSequenceKeypoint.new(0.08, 0.1), NumberSequenceKeypoint.new(0.88, 0.1), NumberSequenceKeypoint.new(1, 1) })
			pe.Rotation = NumberRange.new(0, 360)
			pe.RotSpeed = NumberRange.new(-45, 45)
			pe.Acceleration = Vector3.new(1.2, 0, 0.6)
			pe.Parent = ciel
		end,
	},
}
local CARTE_PAR_ID = {}

local function genererSpawns(carte)
	if carte.spawnsPerso and #carte.spawnsPerso > 0 then
		local liste = {}
		for _, off in ipairs(carte.spawnsPerso) do
			table.insert(liste, carte.origine + off)
		end
		return liste
	end
	local params = OverlapParams.new()
	params.FilterType = Enum.RaycastFilterType.Include
	params.FilterDescendantsInstances = { carte.dossier }
	local candidats = {}
	local m = (carte.demi or 56) - 8
	for x = -m, m, 8 do
		for z = -m, m, 8 do
			local pos = carte.origine + Vector3.new(x, 3.2, z)
			local libre = true
			for _, p in ipairs(workspace:GetPartBoundsInBox(CFrame.new(pos), Vector3.new(4, 5.5, 4), params)) do
				if p.CanCollide then libre = false break end
			end
			if libre then table.insert(candidats, pos) end
		end
	end
	local choisis = {}
	if #candidats == 0 then return { carte.origine + Vector3.new(0, 4, 0) } end
	table.insert(choisis, candidats[1])
	while #choisis < math.min(12, #candidats) do
		local meilleur, md = nil, -1
		for _, c in ipairs(candidats) do
			local d = math.huge
			for _, s in ipairs(choisis) do d = math.min(d, (c - s).Magnitude) end
			if d > md then meilleur, md = c, d end
		end
		table.insert(choisis, meilleur)
	end
	return choisis
end

do
	for i, carte in ipairs(CARTES) do
		carte.origine = Vector3.new((i - 1) * CONFIG.ESPACEMENT_CARTES, 0, 0)
		carte.dossier = nouveau("Folder", { Name = carte.id }, dossierCartes)
		local ok, err = pcall(carte.construire, outilsCarte(carte.dossier, carte.origine))
		if not ok then
			warn("[SIX SHOTS] Map " .. carte.id .. " : " .. tostring(err))
			carte.indisponible = true
		end
		carte.spawns = genererSpawns(carte)
		CARTE_PAR_ID[carte.id] = carte
	end
	-- (2026-12-10) SÉLECTION ADMIN DES MAPS : la liste des maps jouables (le menu des admins en fait une rangée de boutons
	-- au-dessus du vote ; un clic = AdminTest « choisirCarte » -> la partie démarre tout de suite sur cette map)
	local jouables = {}
	for _, carte in ipairs(CARTES) do
		if not carte.indisponible then
			table.insert(jouables, { id = carte.id, nom = carte.nom, couleur = carte.couleur })
		end
	end
	ReplicatedStorage:SetAttribute("CartesAdmin", HttpService:JSONEncode(jouables))
end

-- zone d'attente des persos (invisible pour les joueurs : ils voient le menu)
do
	local P = CONFIG.PARC
	bloc(dossierParc, Vector3.new(80, 2, 80), CFrame.new(P - Vector3.new(0, 1, 0)), Color3.fromRGB(40, 40, 44), M.SmoothPlastic, "Sol")
	local spawn = Instance.new("SpawnLocation")
	spawn.Name = "ArenaSpawn"
	spawn.Anchored = true
	spawn.Size = Vector3.new(6, 0.4, 6)
	spawn.CFrame = CFrame.new(P + Vector3.new(0, 0.2, 0))
	spawn.Duration = 0
	spawn.Neutral = true
	spawn.Transparency = 1
	spawn.CanCollide = false
	spawn.Parent = dossierParc
end

-- ÉTALONNAGE « VIF ET COLORÉ » : appliqué au lancement puis au début de chaque match (selon la map).
-- Champs de chaque map : heure, eclat, ambiance, dehors, densite, atm, decay, brume,
-- saturation, contraste, teinte, expo, nuages (0 = pas de nuages).
local function effet(classe, nom)
	return Lighting:FindFirstChild(nom) or nouveau(classe, { Name = nom }, Lighting)
end

-- STYLE CLAIR ET DOUX (passé sur toutes les maps, 2026-12-04) : plus de lumière ambiante, ombres plus
-- douces, moins de contraste et de brume -> image lisible et « propre » façon shooter cartoon.
-- Pour revenir à l'ancien rendu : STYLE_DOUX = false
local STYLE_DOUX = true
local function eclaircir(c, k)
	return c:Lerp(Color3.new(1, 1, 1), k)
end

-- DA « FULL SATURÉE » (2026-12-07, le user : « une DA full saturée pour la globalité du jeu, prends exemple sur Arène
-- des revolvers, sur tous les clips que je t'ai faits ») : comme sur ses clips, PLEIN JOUR sur toutes les maps, ciel
-- cyan et nuages blancs, ombres bleutées, couleurs très saturées, presque pas de brume (c'est elle qui délavait).
-- Réglé à l'œil en Play sur l'Arcade, comparé à ses clips. Passe APRÈS le style doux et remplace l'ambiance de chaque
-- map (l'Arcade était en coucher de soleil depuis le 2026-12-05 : pour revenir aux anciennes lumières, STYLE_SATURE = false).
local STYLE_SATURE = true
local function saturer(l)
	l = table.clone(l)
	-- (2026-12-08, calibré pixel par pixel sur les clips Medal d'Arène des revolvers : ciel aqua-cyan #12F6FA,
	-- fort contraste net entre faces éclairées chaudes et faces ombrées bleu saturé, zéro reflet blanc éblouissant)
	l.heure = 14.3                            -- soleil incliné : séparation nette entre face éclairée et face à l'ombre
	l.eclat = 2.65                            -- lumière franche et vibrante
	l.ambiance = Color3.fromRGB(132, 134, 152):Lerp(l.ambiance, 0.08) -- neutre-lavande équilibré (les jaunes/oranges ne virent jamais au vert en ombre)
	l.dehors = Color3.fromRGB(142, 144, 162):Lerp(l.dehors, 0.08)
	l.shiftHaut = Color3.fromRGB(255, 248, 232) -- légère chaleur solaire sur les dessus éclairés
	l.shiftBas = Color3.new(0, 0, 0)          -- aucune dominante bleue/verte sur les sous-faces
	l.envDiff = 0                             -- zéro rebond cyan du ciel qui aplatit les faces ou verdit le jaune
	l.envSpec = 0                             -- zéro reflet spéculaire blanc aveuglant sur les sols et blocs
	l.densite = 0.16
	l.offset = 0.25
	l.atm = Color3.fromRGB(76, 246, 252)      -- horizon aqua-cyan pur
	l.decay = Color3.fromRGB(16, 232, 250)    -- ciel turquoise électrique
	l.brume = 0.18
	l.glare = 0
	l.saturation = 0.34                       -- saturation franche façon Arène des revolvers
	l.contraste = 0.14                        -- vrai contraste net entre faces lumineuses et ombrées
	l.teinte = Color3.new(1, 1, 1)
	l.expo = 0                                -- lumineux et propre sans jamais cramer les blancs
	if (l.nuages or 0.5) > 0 then l.nuages = 0.48 end
	l.nuagesCouleur = Color3.fromRGB(248, 254, 255)
	l.bloom = { 0.03, 12, 2.5 }               -- quasi zéro halo : bords nets, jamais éblouissant
	l.rayons = 0.01
	l.ombre = 0.55
	l.ciel = {
		cote = "rbxassetid://85911128924353",
		haut = "rbxassetid://83578194614529",
		bas = "rbxassetid://79287996394018",
	}
	return l
end

local function appliquerLumiere(l)
	if STYLE_SATURE and not l.surMesure then l = saturer(l) end
	if STYLE_DOUX and not STYLE_SATURE and not l.surMesure then
		l = table.clone(l)
		l.ambiance = eclaircir(l.ambiance, 0.18)
		l.dehors = eclaircir(l.dehors, 0.15)
		l.ombre = math.max(l.ombre or 0.25, 0.6)
		l.contraste = (l.contraste or 0.18) * 0.6
		l.brume = (l.brume or 0) * 0.5
		l.densite = (l.densite or 0) * 0.7
		l.expo = (l.expo or 0.15) + 0.1
	end
	Lighting.ClockTime = l.heure
	if l.latitude then Lighting.GeographicLatitude = l.latitude end
	Lighting.Brightness = l.eclat
	Lighting.Ambient = l.ambiance
	Lighting.OutdoorAmbient = l.dehors
	Lighting.ColorShift_Top = l.shiftHaut or Color3.new(0, 0, 0)
	Lighting.ColorShift_Bottom = l.shiftBas or Color3.new(0, 0, 0)
	Lighting.GlobalShadows = l.ombres ~= false
	Lighting.ShadowSoftness = l.ombre or 0.25
	Lighting.EnvironmentDiffuseScale = l.envDiff ~= nil and l.envDiff or 1
	Lighting.EnvironmentSpecularScale = l.envSpec ~= nil and l.envSpec or 1
	Lighting.ExposureCompensation = l.expo or 0.15

	-- moins de brume : c'est elle qui « délavait » l'image
	local atm = Lighting:FindFirstChildOfClass("Atmosphere") or nouveau("Atmosphere", {}, Lighting)
	atm.Density = l.densite
	atm.Offset = l.offset or 0.2
	atm.Color = l.atm
	atm.Decay = l.decay
	atm.Glare = l.glare or 0.25
	atm.Haze = l.brume

	local cc = effet("ColorCorrectionEffect", "ArenaCouleurs")
	cc.Saturation = l.saturation or 0.25
	cc.Contrast = l.contraste or 0.18
	cc.Brightness = l.luminosite or 0
	cc.TintColor = l.teinte or Color3.fromRGB(255, 250, 240)

	-- lueur et rayons plus discrets (c'était trop « flashy »)
	local bloom = effet("BloomEffect", "ArenaBloom")
	local b = l.bloom or { 0.3, 24, 1.7 } -- { intensité, taille, seuil } (la nuit : plus fort pour faire briller les néons)
	bloom.Intensity = b[1]
	bloom.Size = b[2]
	bloom.Threshold = b[3]

	local rayons = effet("SunRaysEffect", "ArenaRayons")
	rayons.Intensity = l.rayons or 0.06
	rayons.Spread = 0.6

	-- ciel + nuages
	local ciel = Lighting:FindFirstChildOfClass("Sky") or nouveau("Sky", { Name = "ArenaCiel" }, Lighting)
	if l.ciel then
		ciel.SkyboxBk = l.ciel.cote
		ciel.SkyboxFt = l.ciel.cote
		ciel.SkyboxLf = l.ciel.cote
		ciel.SkyboxRt = l.ciel.cote
		ciel.SkyboxUp = l.ciel.haut
		ciel.SkyboxDn = l.ciel.bas
	end
	ciel.SunAngularSize = 14
	ciel.MoonAngularSize = 9
	ciel.StarCount = 3000
	ciel.CelestialBodiesShown = true
	local nuages = workspace.Terrain:FindFirstChildOfClass("Clouds") or nouveau("Clouds", {}, workspace.Terrain)
	nuages.Cover = l.nuages or 0.5
	nuages.Density = 0.6
	nuages.Color = l.nuagesCouleur or Color3.new(1, 1, 1)
	nuages.Enabled = (l.nuages or 0.5) > 0
end
appliquerLumiere(CARTES[1].lumiere)

---------------------------------------------------------------------------
-- SAUVEGARDE + CLASSEMENTS
---------------------------------------------------------------------------
local magasin
do
	local ok, res = pcall(function() return DataStoreService:GetDataStore(CONFIG.DATASTORE) end)
	if ok then magasin = res else warn("[SIX SHOTS] DataStore indisponible : " .. tostring(res)) end
end

-- (2026-12-24, demande du user) « _v2 » : les top 100 repartent vides à la sortie (mêmes noms dans AdminLobby, STORES_CLASSEMENTS)
local CLASSEMENTS = {
	kills = { store = "SS_Kills_v2", champ = "kills" },
	serie = { store = "SS_MeilleureSerie_v2", champ = "meilleureSerie" },
	victoires = { store = "SS_MeilleureSuite_v2", champ = "meilleureSuite" },
	-- (2026-12-11, mission LOBBY) victoires au total (mode normal) et RP du mode classé (séparés)
	victoiresTotal = { store = "SS_Victoires_v2", champ = "victoires" },
	classe = { store = "SS_Classe_v2", champ = "rpClasse" },
	-- mode CLASSÉ : mêmes stats que le mode normal, comptées à part (Economie.migrer : d.classe.*)
	classeKills = { store = "SS_ClasseKills_v2", val = function(d) return d.classe and d.classe.kills end },
	classeSerie = { store = "SS_ClasseSerie_v2", val = function(d) return d.classe and d.classe.serieMax end },
	classeVictoires = { store = "SS_ClasseVictoires_v2", val = function(d) return d.classe and d.classe.v end },
	classeSuite = { store = "SS_ClasseSuite_v2", val = function(d) return d.classe and d.classe.suiteMax end },
}
local ordonnes = {}
for cle, def in pairs(CLASSEMENTS) do
	local ok, res = pcall(function() return DataStoreService:GetOrderedDataStore(def.store) end)
	if ok then ordonnes[cle] = res end
end
local cacheClassements = {}
for cle in pairs(CLASSEMENTS) do cacheClassements[cle] = {} end
-- (2026-12-11, mission LOBBY) dernière valeur écrite dans chaque classement ([joueur][cle]) et quand : on n'écrit que
-- ce qui a changé, au plus une fois par minute et par joueur (et toujours au départ). Avant : tous les classements à
-- chaque sauvegarde (toutes les 6,5 s en partie), ce qui dépassait le quota d'écritures avec un serveur plein.
local classementsEcrits, classementsQuand = {}, {}
local classementsDispo = false
local cacheNoms = {}

local donnees = {}
local chargeOk = {}

-- (2026-12-11, mission LOBBY) NIVEAU = PALIER DU PASSE : coût du palier (LobbyCommun) ; au palier 50, la barre de bonus
local function xpMax(n) return (n < LOBBY.C.PASSE.PALIERS_MAX) and LOBBY.C.coutPalier(n) or LOBBY.C.ECO.XP_BONUS end

-- (2026-12-11) peut-il équiper ce skin ? Acheté, offert à tous (gratuit), ou tout débloqué (admins, MODE TESTEUR) ;
-- jamais un camo caché qu'il n'a pas
local function peutEquiper(joueur, d, skin)
	-- (2026-12-11, mission LOBBY) possédé, ou mode testeur / admin « tout débloqué » (camos et Hollyquill compris)
	return LOBBY.E.peutEquiperSheriff(joueur, d, skin.id)
end

local function charger(joueur)
	local d
	-- (2026-12-11, mission LOBBY) même DataStore, même clé, mais VERROU DE SESSION (Economie.chargerDonnees) ; dans
	-- Studio : profil de test à part (copie du vrai la 1re fois)
	do
		local ok, res = LOBBY.E.chargerDonnees(joueur)
		if ok then
			d = res
			chargeOk[joueur] = true
		else
			warn("[SIX SHOTS] Chargement raté (pas de sauvegarde cette session) : " .. joueur.Name)
		end
	end
	if type(d) ~= "table" then d = {} end
	local neuf = d.versionSkins == nil and d.versionLobby == nil and d.kills == nil -- (2026-12-24) jamais venu
	for _, champ in ipairs({ "pieces", "xp", "kills", "morts", "victoires", "meilleureSerie", "suiteVictoires", "meilleureSuite", "seriePersistante" }) do
		d[champ] = tonumber(d[champ]) or 0
	end
	d.seriePersistante = math.max(0, math.floor(d.seriePersistante))
	-- (2026-12-22) série perdue qui peut être restaurée (nil : aucune)
	d.seriePerdue = tonumber(d.seriePerdue) and math.floor(tonumber(d.seriePerdue)) or nil
	LOBBY.SK.charger(joueur, d) -- (2026-12-23) l'offre de rachat dure une minute, même s'il a quitté entre-temps
	d.niveau = math.max(1, tonumber(d.niveau) or 1)
	if type(d.skins) ~= "table" then d.skins = {} end
	LOBBY.E.remplacerAnciens(d) -- (2027-01-02) LAST TRAIN -> BLACKTHORN... : avant tout contrôle, pour garder l'arme équipée
	-- (2026-12-10) MIGRATION vers le nouveau skin de départ (une seule fois, versionSkins 2). (2026-12-12, LOBBY v4) les
	-- camos sont supprimés : un skin équipé qui n'existe plus repasse au skin de départ juste en dessous, et
	-- Economie.migrer (versionSkins 3) enlève les skins supprimés de d.skins
	if (tonumber(d.versionSkins) or 0) < 2 then
		if d.skin == nil then d.skin = CONFIG.SKIN_DEPART end
		d.versionSkins = 2
	end
	local depart = (type(d.starter) == "string" and LOBBY.C.estStarter(d.starter)) and d.starter or CONFIG.SKIN_DEPART
	if type(d.starter) == "string" and LOBBY.C.estStarter(d.starter) then d.skins[d.starter] = true end
	-- (2026-12-11) gardé s'il peut l'équiper (avant : seulement s'il l'avait acheté -> le Hollyquill offert, ou un skin
	-- essayé en mode testeur, repassait au skin de départ à chaque connexion)
	if not SKIN_PAR_ID[d.skin or ""] or not peutEquiper(joueur, d, SKIN_PAR_ID[d.skin]) then d.skin = depart end
	if type(d.reglages) ~= "string" then d.reglages = "" end
	-- kills à vie par arme (2026-12-09) : { [famille de skin] = nombre }, jamais remis à 0
	if type(d.killsArmes) ~= "table" then d.killsArmes = {} end
	for k, v in pairs(d.killsArmes) do
		local n = tonumber(v)
		d.killsArmes[k] = (type(k) == "string" and n) and math.max(0, math.floor(n)) or nil
	end
	-- (2026-12-11, mission LOBBY) champs du lobby (passe, caisses, connexion, classé, reçus...) : ajoutés, rien d'enlevé
	LOBBY.E.migrer(joueur, d)
	-- (2026-12-24, demande du user) SORTIE : les comptes d'avant repartent de zéro, une seule fois (AdminLobby.remiseGenerale)
	local okR, errR = pcall(LOBBY.A.remiseGenerale, joueur, d, neuf)
	if not okR then warn("[REMISE] " .. joueur.Name .. " : " .. tostring(errR)) end
	return d
end

-- (2026-12-11, mission LOBBY) depart = true : le joueur s'en va, on rend sa session (verrou) ; renvoie true si écrit
local function sauvegarder(joueur, depart)
	local d = donnees[joueur]
	if not d or not chargeOk[joueur] then return false end
	local ecrit = LOBBY.E.ecrireDonnees(joueur, d, depart == true)
	-- classements : pas depuis Studio (profil de test à part)
	if not RunService:IsStudio() and (depart == true or os.clock() - (classementsQuand[joueur] or -999) >= 60) then
		classementsQuand[joueur] = os.clock()
		local deja = classementsEcrits[joueur] or {}
		classementsEcrits[joueur] = deja
		for cle, def in pairs(CLASSEMENTS) do
			local store = ordonnes[cle]
			local v = math.floor(tonumber(def.val and def.val(d) or d[def.champ]) or 0)
			if store and v > 0 and deja[cle] ~= v then
				local ok = pcall(function() store:SetAsync(tostring(joueur.UserId), v) end)
				if ok then deja[cle] = v end
			end
		end
	end
	if depart == true then classementsEcrits[joueur], classementsQuand[joueur] = nil, nil end
	return ecrit
end

local dernierSave, saveEnAttente = {}, {}
local function sauvegarderAsync(joueur)
	if not joueur or not joueur.Parent or not chargeOk[joueur] then return end
	local now = os.clock()
	local ecoule = now - (dernierSave[joueur] or -999)
	if ecoule >= 6.5 then
		dernierSave[joueur] = now
		saveEnAttente[joueur] = nil
		task.spawn(sauvegarder, joueur)
	elseif not saveEnAttente[joueur] then
		saveEnAttente[joueur] = true
		task.delay(6.6 - ecoule, function()
			saveEnAttente[joueur] = nil
			if joueur.Parent and donnees[joueur] then
				dernierSave[joueur] = os.clock()
				sauvegarder(joueur)
			end
		end)
	end
end

local function majClassements()
	-- (2026-12-11, mission LOBBY) Studio seulement, attribut ServerStorage « TestClassements » : listes factices pour voir
	-- les tableaux et le panneau LEADERBOARDS remplis (Studio n'a pas accès aux classements)
	if RunService:IsStudio() and ServerStorage:GetAttribute("TestClassements") then
		for cle in pairs(CLASSEMENTS) do
			local liste = {}
			for i = 1, 100 do
				table.insert(liste, { r = i, n = "TestPlayer" .. i, v = (cle == "classe") and (5600 - i * 45) or ((101 - i) * 7), u = -i })
			end
			cacheClassements[cle] = liste
		end
		classementsDispo = true
		return
	end
	local auMoinsUn = false
	for cle in pairs(CLASSEMENTS) do
		local store = ordonnes[cle]
		if store then
			local ok, pages = pcall(function() return store:GetSortedAsync(false, 100) end)
			if ok and pages then
				auMoinsUn = true
				local page = pages:GetCurrentPage()
				local manquants = {}
				for _, e in ipairs(page) do
					local id = tonumber(e.key)
					if id and not cacheNoms[id] then table.insert(manquants, id) end
				end
				if #manquants > 0 then
					local ok2, infos = pcall(function() return UserService:GetUserInfosByUserIdsAsync(manquants) end)
					if ok2 and type(infos) == "table" then
						for _, info in ipairs(infos) do cacheNoms[info.Id] = info.DisplayName end
					end
				end
				local liste = {}
				for i, e in ipairs(page) do
					local id = tonumber(e.key)
					table.insert(liste, { r = i, n = (id and cacheNoms[id]) or ("Player " .. tostring(e.key)), v = e.value, u = id })
				end
				cacheClassements[cle] = liste
			end
		end
	end
	classementsDispo = auMoinsUn
end

R.Classements.OnServerInvoke = function(_, type)
	if not cacheClassements[type] then return { dispo = classementsDispo, liste = {} } end
	return { dispo = classementsDispo, liste = cacheClassements[type] }
end

task.spawn(function()
	while true do
		pcall(majClassements)
		pcall(LOBBY.M.majTableaux, cacheClassements) -- (2026-12-11, mission LOBBY) tableaux du lobby
		if LOBBY.P.classement then pcall(LOBBY.P.classement, cacheClassements) end -- (LOBBY v5) podium : top 3 des kills avant tout match
		task.wait(CONFIG.MAJ_CLASSEMENTS)
	end
end)

local function publier(joueur)
	local d = donnees[joueur]
	if not d then return end
	joueur:SetAttribute("Pieces", d.pieces)
	joueur:SetAttribute("Niveau", d.niveau)
	joueur:SetAttribute("Xp", d.xp)
	joueur:SetAttribute("XpMax", xpMax(d.niveau))
	joueur:SetAttribute("Skin", d.skin)
	local visibles = d.skins
	-- (2026-12-13, LOBBY v5) même règle qu'Economie.estTesteur (MODE_TESTEUR, ou admin TOUT_DEBLOQUE, sauf « Voir comme
	-- un joueur normal » du panneau admin)
	if LOBBY.E.estTesteur(joueur) then
		-- mode admin « tout débloqué » (et MODE TESTEUR, 2026-12-11) : le menu voit tous les skins comme possédés
		-- (d.skins, sauvegardé, ne change pas)
		visibles = table.clone(d.skins)
		for _, s in ipairs(SKINS) do
			if not s.camo then visibles[s.id] = true end -- (2026-12-10) pas les camos cachés
		end
	end
	-- (2026-12-10) skins offerts à tous (gratuit = true) : vus comme possédés par tout le monde
	for _, s in ipairs(SKINS) do
		if s.gratuit and not visibles[s.id] then
			if visibles == d.skins then visibles = table.clone(d.skins) end
			visibles[s.id] = true
		end
	end
	joueur:SetAttribute("Skins", HttpService:JSONEncode(visibles))
	joueur:SetAttribute("Victoires", d.victoires)
	joueur:SetAttribute("KillsTotal", d.kills)
	joueur:SetAttribute("MeilleureSerie", d.meilleureSerie)
	joueur:SetAttribute("MeilleureSuite", d.meilleureSuite)
	joueur:SetAttribute("SuiteVictoires", d.suiteVictoires)
	joueur:SetAttribute("KillStreakPersistant", d.seriePersistante or 0)
	joueur:SetAttribute("SeriePerdueFin", d.seriePerdueFin or 0)
	joueur:SetAttribute("SeriePerdue", d.seriePerdue or 0) -- (2026-12-22) flamme à gauche : série à restaurer
	joueur:SetAttribute("KillsArmes", HttpService:JSONEncode(d.killsArmes or {}))
	local ls = joueur:FindFirstChild("leaderstats")
	local lv = ls and ls:FindFirstChild("Level")
	if lv then lv.Value = d.niveau end
	LOBBY.E.publier(joueur) -- (2026-12-11, mission LOBBY) attribut « Lobby » (menus du lobby)
end

-- (2026-12-11, mission LOBBY) XP = progression du PASSE (paliers, Economie.donnerXp)
local function donnerXp(joueur, montant)
	LOBBY.E.donnerXp(joueur, montant)
end

R.Boutique.OnServerInvoke = function(joueur, action, id)
	local d = donnees[joueur]
	if not d then return false, "Loading..." end
	if LOBBY.E.tropVite(joueur) then return false, "Try again" end -- (2026-12-23) la même réserve que la remote « Lobby »
	local skin = SKIN_PAR_ID[id]
	if not skin then return false, "Unknown skin" end
	if action == "Acheter" then
		-- (2026-12-11, mission LOBBY) plus de boutique de skins : les caisses du lobby
		if true then return false, "Open crates in the lobby to get skins" end
		if d.skins[id] or skin.gratuit then return false, "Already owned" end
		-- (2026-12-10) camo caché du LOADOUT : plus en vente (ceux qui l'ont déjà le gardent)
		if skin.camo then return false, "Not available" end
		-- (2026-12-10) bundle exclusif : pas en vente (prix et obtention décidés plus tard)
		if skin.exclusif then return false, "Exclusive bundle" end
		if d.niveau < skin.niveau then return false, "Level " .. skin.niveau .. " required" end
		if d.pieces < skin.prix then return false, "Not enough coins" end
		d.pieces -= skin.prix
		d.skins[id] = true
		d.skin = id
		publier(joueur)
		return true, skin.nom .. " unlocked!"
	elseif action == "Equiper" then
		if not peutEquiper(joueur, d, skin) then return false, "Not owned" end
		d.skin = id
		publier(joueur)
		return true, skin.nom .. " equipped"
	end
	return false, "?"
end

R.Reglages.OnServerEvent:Connect(function(joueur, json)
	local d = donnees[joueur]
	-- (2026-12-23) utf8.len : un DataStore refuse TOUT le profil si un seul texte n'est pas de l'UTF-8 valide. Un tricheur
	-- pouvait donc bloquer ses sauvegardes exprès, donner ses skins à un 2e compte, puis revenir et les avoir encore
	if not d or type(json) ~= "string" or #json > 6000 or not utf8.len(json) then return end
	local ok = pcall(function() return HttpService:JSONDecode(json) end)
	if ok then d.reglages = json end
end)

---------------------------------------------------------------------------
-- COMBAT
---------------------------------------------------------------------------
local manche = { etat = "Attente", numero = 0, carte = nil }
local combattants = {}  -- [modèle] = fiche
local etatArme = {}     -- [clé] = { balles, rechargeFin, dernierTir, dernierCouteau }
local scores = {}       -- [clé] = { nom, kills, morts, bot, userId }

local surMort, finirMatch, lancerRecharge, apparaitreBot, creerMannequin

local paramsCarte = RaycastParams.new()
paramsCarte.FilterType = Enum.RaycastFilterType.Include
paramsCarte.FilterDescendantsInstances = { dossierCartes }
paramsCarte.CollisionGroup = "ArenaRayonTir"

local function ligneLibre(a, b)
	local d = b - a
	if d.Magnitude < 0.5 then return true end
	local res = workspace:Raycast(a, d, paramsCarte)
	return res == nil or (res.Position - a).Magnitude >= d.Magnitude - 1.5
end

local function trouverFiche(partie)
	local o = partie
	while o and o ~= workspace do
		if combattants[o] then return combattants[o] end
		o = o.Parent
	end
	return nil
end

-- "tete", "membre" ou "corps"
local function zoneTouchee(partie)
	if partie.Name == "Head" then return "tete" end
	local parent = partie.Parent
	if parent and parent:IsA("Accessory") then
		local t = parent.AccessoryType
		if t == Enum.AccessoryType.Hat or t == Enum.AccessoryType.Hair or t == Enum.AccessoryType.Face then return "tete" end
		return "corps"
	end
	local n = partie.Name
	if n:find("Arm") or n:find("Hand") or n:find("Leg") or n:find("Foot") then return "membre" end
	return "corps"
end

local function degatsZone(zone)
	if zone == "tete" then return CONFIG.SHERIFF.TETE end
	if zone == "membre" then return CONFIG.SHERIFF.MEMBRE end
	return CONFIG.SHERIFF.CORPS
end

local function publierScores()
	local liste = {}
	for _, s in pairs(scores) do
		table.insert(liste, { n = s.nom, k = s.kills, m = s.morts, u = s.userId, s = s.serie or 0, t = s.tKill or 0, b = s.meilleure or 0 }) -- s = série de kills en cours (badge sur les portraits) ; b = meilleure série du match (résultats du lobby, 2026-12-19)
	end
	-- même ordre que le classement final (finirMatch) : kills, puis moins de morts, puis le 1er à avoir atteint ce score
	table.sort(liste, function(a, b)
		if a.k ~= b.k then return a.k > b.k end
		if a.m ~= b.m then return a.m < b.m end
		return a.t < b.t
	end)
	for _, e in ipairs(liste) do e.t = nil end
	ReplicatedStorage:SetAttribute("Scores", HttpService:JSONEncode(liste))
end

-- (2026-12-22, demandes du user) SÉRIE DE KILLS CUMULÉE des joueurs : d.seriePersistante continue de partie en partie
-- (tuiles du haut, fil des kills, résultats, meilleure série et grosse flamme à gauche : StarterPlayerScripts.FlammeSerie)
-- et ne s'arrête qu'à une mort EN MATCH. Une série perdue assez longue (LobbyCommun.SERIE) reste dans d.seriePerdue : le
-- produit RESTORE_STREAK la remet là où elle était. (2026-12-23) Pendant UNE MINUTE (d.seriePerdueFin, heure du serveur) :
-- après, elle est vraiment perdue. d.serieAchat = la série montrée quand la fenêtre d'achat s'est ouverte, et
-- d.serieExpiree = la dernière offre finie : un paiement fait à temps mais confirmé plus tard par Roblox (même au
-- retour du joueur : un jour au plus, dix minutes sans fenêtre ouverte) rend la série. La série DE LA VIE (fiche.serie, attribut « Serie ») ne change
-- pas : finishers à 5 kills, sons, chat des bots. En duel classé, la série cumulée ne bouge pas.
LOBBY.SK = {}
function LOBBY.SK.compte() return not LOBBY.CL.estServeurClasse end
-- (2026-12-25, demande du user) un nouveau ne voit jamais l'achat RESTORE : seulement après PARTIES_MIN matchs finis
function LOBBY.SK.rachetable(d) return (tonumber(d.parties) or 0) >= LOBBY.C.SERIE.PARTIES_MIN end
-- série montrée sur la tuile du joueur à son arrivée dans le match
function LOBBY.SK.depart(joueur)
	local d = joueur and donnees[joueur]
	return (d and LOBBY.SK.compte()) and (d.seriePersistante or 0) or 0
end
-- l'offre est finie : plus rien à racheter
function LOBBY.SK.expirer(joueur, d)
	if d.seriePerdue then d.serieExpiree, d.serieExpireeA = d.seriePerdue, os.time() end
	d.seriePerdue, d.seriePerdueFin = nil, nil
	joueur:SetAttribute("SeriePerdue", 0)
	joueur:SetAttribute("SeriePerdueFin", 0)
end
-- lance la minute (ou ce qu'il en reste) ; une offre plus récente remplace l'ancienne
function LOBBY.SK.minuter(joueur, d)
	local fin = d.seriePerdueFin
	if not (d.seriePerdue and fin) then return end
	task.delay(math.max(0, fin - workspace:GetServerTimeNow()) + 0.05, function()
		if joueur.Parent and d.seriePerdueFin == fin then LOBBY.SK.expirer(joueur, d) end
	end)
end
function LOBBY.SK.charger(joueur, d)
	local maintenant = workspace:GetServerTimeNow()
	if not d.seriePerdue then
		d.seriePerdueFin = nil
		return
	end
	-- (série perdue avant cette règle : une minute à partir de maintenant ; jamais plus d'une minute)
	d.seriePerdueFin = math.min(tonumber(d.seriePerdueFin) or math.huge, maintenant + LOBBY.C.SERIE.DUREE_RACHAT)
	if d.seriePerdueFin <= maintenant then
		LOBBY.SK.expirer(joueur, d)
	else
		LOBBY.SK.minuter(joueur, d)
	end
end
-- Economie, au moment d'ouvrir la fenêtre d'achat : la série à racheter, ou nil (rien, ou trop tard)
function LOBBY.SK.offre(d)
	local n = tonumber(d.seriePerdue) or 0
	if not LOBBY.SK.rachetable(d) or n < LOBBY.C.SERIE.MIN_RESTAURER or workspace:GetServerTimeNow() >= (d.seriePerdueFin or 0) then return nil end
	return n
end
function LOBBY.SK.montrer(joueur, d)
	joueur:SetAttribute("KillStreakPersistant", d.seriePersistante or 0)
	joueur:SetAttribute("SeriePerdueFin", d.seriePerdueFin or 0)
	joueur:SetAttribute("SeriePerdue", d.seriePerdue or 0)
	local s = scores["J" .. joueur.UserId]
	if s and LOBBY.SK.compte() then
		s.serie = d.seriePersistante or 0
		publierScores()
	end
end
-- +1 kill ; renvoie la série à montrer (viePrise = série de la vie, montrée en duel classé)
function LOBBY.SK.kill(joueur, viePrise)
	local d = donnees[joueur]
	if not d or not LOBBY.SK.compte() then return viePrise end
	d.seriePersistante = (d.seriePersistante or 0) + 1
	joueur:SetAttribute("KillStreakPersistant", d.seriePersistante)
	return d.seriePersistante
end
-- mort en match (appelé deux fois pour la même mort : sans effet la 2e fois)
function LOBBY.SK.perdre(joueur)
	local d = donnees[joueur]
	if not d or not LOBBY.SK.compte() then return end
	local n = d.seriePersistante or 0
	if n <= 0 then return end
	d.seriePersistante = 0
	-- (une série plus courte n'efface pas la plus longue pas encore restaurée)
	if LOBBY.SK.rachetable(d) and n >= LOBBY.C.SERIE.MIN_RESTAURER and n >= (d.seriePerdue or 0) then
		d.seriePerdue = n
		d.seriePerdueFin = workspace:GetServerTimeNow() + LOBBY.C.SERIE.DUREE_RACHAT
		LOBBY.SK.minuter(joueur, d)
	end
	joueur:SetAttribute("SeriePerdueFin", d.seriePerdueFin or 0)
	joueur:SetAttribute("SeriePerdue", d.seriePerdue or 0)
	joueur:SetAttribute("KillStreakPersistant", 0)
	sauvegarderAsync(joueur)
end
-- achat RESTORE_STREAK : la série perdue + les kills faits depuis ; renvoie la nouvelle série, ou nil (rien à remettre)
function LOBBY.SK.restaurer(joueur, d)
	-- (les séries gardées pour un paiement en retard ont une date : un client modifié ne rachète pas une vieille série des jours après)
	local function encore(v, depuis, delai) return os.time() - (tonumber(depuis) or 0) <= delai and tonumber(v) or 0 end
	local perdue = math.max(d.seriePerdue or 0, encore(d.serieAchat, d.serieAchatA, 86400))
	if perdue <= 0 then perdue = encore(d.serieExpiree, d.serieExpireeA, 600) end
	d.serieAchat, d.serieAchatA, d.serieExpiree, d.serieExpireeA = nil, nil, nil, nil
	if perdue <= 0 then return nil end -- (rien à remettre : Economie rend le prix en pièces)
	d.seriePerdueFin = nil
	d.seriePersistante = perdue + (d.seriePersistante or 0)
	d.seriePerdue = nil
	d.meilleureSerie = math.max(d.meilleureSerie or 0, d.seriePersistante)
	LOBBY.SK.montrer(joueur, d)
	return d.seriePersistante
end

-- (2026-12-27, demande du user) LE TOUT PREMIER MATCH : bots plus doux avec CE joueur (réglages : CONFIG.BOT_DEBUTANT). Pas de
-- local ici (limite des 200).
--   * premier match = il n'en a encore fini aucun (même règle que sa FIRST SHOT CRATE : Economie, E.finMatch).
--   * (2026-12-28) matchs 2 et 3 : une ligne de réglages chacun, de plus en plus proche des bots normaux ; ensuite, plus jamais.
--   * Décidé à son entrée et gardé jusqu'à la fin de ce match (mort, retour par le lobby...).
--   * jamais en duel classé, ni si sa sauvegarde n'a pas pu être lue (il a peut-être déjà joué).
LOBBY.DB = { matchs = {} } -- matchs[joueur] = { numero = match, reglages = sa ligne de BOT_DEBUTANT, ou false = bots normaux }
function LOBBY.DB.reglages(joueur)
	if LOBBY.CL.estServeurClasse then return nil end
	local r = LOBBY.DB.matchs[joueur]
	if r and r.numero == manche.numero then return r.reglages or nil end
	local d = donnees[joueur]
	if not d or not chargeOk[joueur] then return nil end
	-- (un match rejoint tard n'entre pas dans d.parties, mais sa première caisse dit qu'il en a fini un)
	local finis = math.max(math.floor(tonumber(d.parties) or 0), d.premiereCaisse == true and 1 or 0)
	local L = CONFIG.BOT_DEBUTANT
	local n = finis + 1
	if L[n] and (tonumber(d.kills) or 0) > L[n].KILLS_MAX then n += 1 end
	LOBBY.DB.matchs[joueur] = { numero = manche.numero, reglages = L[n] or false }
	return L[n]
end
-- chance qu'une balle de bot touche ce joueur (malus = ses mouvements, malusCibleMobile)
function LOBBY.DB.chance(cible, dist, malus)
	local D = cible.debutant
	local sv = scores[cible.cle]
	local doux = math.max(D.MINI, D.APRES_MORT ^ (sv and sv.morts or 0))
	local montee = math.clamp((os.clock() - cible.finCalme) / D.MONTEE, 0, 1)
	return D.TOUCHE * math.clamp(1.25 - dist / CONFIG.BOT.PORTEE, 0.2, 1) * doux * montee * malus
end
-- quand un bot pourra-t-il tirer sur lui ? (calme de l'apparition, puis une balle à la fois)
function LOBBY.DB.tirPossible(cible)
	return math.max(cible.finCalme, (cible.dernierTirBot or 0) + cible.debutant.ENTRE_TIRS)
end
-- où part une balle RATÉE : à sa gauche ou à sa droite, au-delà de ses bras ; pas dans un baril (l'explosion le tuerait)
function LOBBY.DB.aCote(origine, point)
	local E = CONFIG.BOT_DEBUTANT.ECART
	local d = point - origine
	local cote = Vector3.new(-d.Z, 0, d.X)
	cote = cote.Magnitude > 0.01 and cote.Unit or Vector3.xAxis
	cote *= (math.random() < 0.5 and -1 or 1) * (E[1] + math.random() * (E[2] - E[1]))
	for _, decalage in ipairs({ cote, -cote }) do
		local p = point + decalage + Vector3.new(0, math.random() * 1.2, 0)
		local res = workspace:Raycast(origine, (p - origine).Unit * CONFIG.SHERIFF.PORTEE, paramsCarte)
		if not (res and res.Instance:GetAttribute("BarilExplosif")) then return p end
	end
	return point + Vector3.new(0, E[2] + 2, 0) -- un baril de chaque côté : par-dessus sa tête
end

local function enleverProtection(fiche)
	fiche.protegeJusqua = 0
	local ff = fiche.modele:FindFirstChild("ArenaProtection")
	if ff then ff:Destroy() end
	for _, d in ipairs(fiche.modele:GetDescendants()) do
		if d.Name == "ArenaBouclier" and d:IsA("LayerCollector") then d:Destroy() end
	end
end

-- PROTECTION D'APPARITION : pas de bulle, l'icône de BOUCLIER (cartoon) AU-DESSUS DE L'AVATAR (au-dessus de la barre
-- de vie), avec le contour bleu du client. Historique 2026-12-05 : au-dessus de la tête -> sur le torse -> collée sur
-- le torse -> le user la veut finalement de nouveau AU-DESSUS de l'avatar.
local function iconeBouclier(fiche, modele, permanent)
	local tete = modele:FindFirstChild("Head")
	if not tete then return end
	local bb = nouveau("BillboardGui", {
		-- 1,3 stud + 18 px : grand de près, et jamais minuscule de loin. Pas AlwaysOnTop : invisible à travers les murs.
		Name = "ArenaBouclier", Size = UDim2.new(1.3, 18, 1.3, 18), StudsOffsetWorldSpace = Vector3.new(0, 4, 0),
		AlwaysOnTop = false, MaxDistance = 250, LightInfluence = 0, ResetOnSpawn = false,
	}, tete)
	if fiche.joueur then bb.PlayerToHideFrom = fiche.joueur end
	nouveau("ImageLabel", {
		Name = "Icone", Size = UDim2.fromScale(1, 1), BackgroundTransparency = 1,
		Image = CONFIG.IMAGE_BOUCLIER, ScaleType = Enum.ScaleType.Fit,
	}, bb)
	if not permanent then Debris:AddItem(bb, fiche.protection or CONFIG.PROTECTION) end
end

-- BARRE DE VIE au-dessus de la tête (cachée pour soi-même) : PARALLÉLOGRAMME à contour noir, vie rouge sang
-- (demande du user 2026-12-05). Roblox n'a pas de forme penchée : un grand rectangle TOURNÉ, coupé en haut et en
-- bas par une bande (ClipsDescendants), donne un parallélogramme. Cotes en studs : même forme à toutes les distances.
local VIE = {
	BB = Vector2.new(4.65, 1.32), -- taille du BillboardGui (studs)
	MIN_PX = 70,                 -- + 70 px de large en plus : de loin la barre ne devient jamais minuscule
	L = 3.95, H = 0.52,           -- barre, contour compris (2026-12-05 : agrandie 2 fois, puis « rapetisser un peu » avec un contour plus épais)
	BORD = 0.12,                  -- épaisseur du contour noir (épaissi le 2026-12-05, demande du user)
	PENTE = math.rad(24),         -- inclinaison des bouts
	-- fond (vie perdue) gris un peu clair et transparent : le contour noir se voit tout autour
	ROUGE = Color3.fromRGB(185, 10, 22), TRAINEE = Color3.fromRGB(255, 150, 150), FOND = Color3.fromRGB(72, 72, 78), FOND_TRANSP = 0.3,
	TETE = Color3.fromRGB(255, 210, 90), -- traînée sur une tête au Sheriff : le jaune de l'ancienne barre
}
-- rectangle tourné dont les bords penchés coupent le MILIEU de la bande en x0 et x1 (studs depuis la gauche)
local function propsParallelo(x0, x1)
	return {
		Position = UDim2.fromScale((x0 + x1) / 2 / VIE.L, 0.5),
		Size = UDim2.fromScale(math.max(0, x1 - x0) * math.cos(VIE.PENTE) / VIE.L, 12),
	}
end
local function barreVie(fiche)
	local tete = fiche.modele:FindFirstChild("Head")
	local hum = fiche.humanoid
	if not tete or not hum then return end
	hum.DisplayDistanceType = Enum.HumanoidDisplayDistanceType.None
	hum.HealthDisplayType = Enum.HumanoidHealthDisplayType.AlwaysOff
	local bb = nouveau("BillboardGui", {
		Name = "ArenaVie", Size = UDim2.new(VIE.BB.X, VIE.MIN_PX, VIE.BB.Y, VIE.MIN_PX * VIE.BB.Y / VIE.BB.X),
		StudsOffsetWorldSpace = Vector3.new(0, 2.6, 0),
		AlwaysOnTop = false, MaxDistance = 300, LightInfluence = 0, ResetOnSpawn = false,
	}, tete)
	if fiche.joueur then bb.PlayerToHideFrom = fiche.joueur end
	local nomLbl = nouveau("TextLabel", {
		BackgroundTransparency = 1, Size = UDim2.fromScale(1, 0.52), Text = fiche.nom, Font = Enum.Font.GothamBlack,
		TextScaled = true, TextColor3 = Color3.new(1, 1, 1), TextStrokeTransparency = 1,
	}, bb)
	nouveau("UIStroke", {
		Color = Color3.new(0, 0, 0), Thickness = 2, LineJoinMode = Enum.LineJoinMode.Round,
	}, nomLbl)
	local barre = nouveau("Frame", {
		AnchorPoint = Vector2.new(0.5, 0), Position = UDim2.fromScale(0.5, 0.6),
		Size = UDim2.fromScale(VIE.L / VIE.BB.X, VIE.H / VIE.BB.Y), BackgroundTransparency = 1,
	}, bb)
	local c0 = VIE.H / 2 * math.tan(VIE.PENTE) -- les bouts penchés coupent le milieu de la barre à c0 des bords
	local function morceau(bande, couleur, transp, x0, x1)
		local f = nouveau("Frame", {
			AnchorPoint = Vector2.new(0.5, 0.5), Rotation = math.deg(VIE.PENTE), BackgroundColor3 = couleur,
			BackgroundTransparency = transp, BorderSizePixel = 0,
		}, bande)
		for k, v in pairs(propsParallelo(x0, x1)) do f[k] = v end
		return f
	end
	-- contour noir : bande de toute la hauteur
	local bandeContour = nouveau("Frame", { Size = UDim2.fromScale(1, 1), BackgroundTransparency = 1, ClipsDescendants = true }, barre)
	morceau(bandeContour, Color3.new(0, 0, 0), 0, c0, VIE.L - c0)
	-- intérieur : bande moins haute (le contour dépasse de BORD en haut et en bas), bouts rentrés de BORD
	local bandeIn = nouveau("Frame", {
		Position = UDim2.fromScale(0, VIE.BORD / VIE.H), Size = UDim2.fromScale(1, 1 - 2 * VIE.BORD / VIE.H),
		BackgroundTransparency = 1, ClipsDescendants = true,
	}, barre)
	local cos = math.cos(VIE.PENTE)
	local x0, x1 = c0 + VIE.BORD / cos, VIE.L - c0 - VIE.BORD / cos
	morceau(bandeIn, VIE.FOND, VIE.FOND_TRANSP, x0, x1)
	-- vie et traînée : le parallélogramme ENTIER, montré à travers un masque droit (non tourné) qui part de la
	-- gauche : à mi-vie la barre est COUPÉE DROIT (demande du user 2026-12-05), les bouts restent penchés.
	-- Le masque va du coin le plus à gauche de l'intérieur (en bas) au plus à droite (en haut) : pleine vie = rien
	-- de coupé, 50 PV = pile au milieu.
	local cIn = (VIE.H - 2 * VIE.BORD) / 2 * math.tan(VIE.PENTE)
	local gauche, droite = x0 - cIn, x1 + cIn
	local base = propsParallelo(x0, x1)
	local function remplissage(couleur)
		local masque = nouveau("Frame", { Size = UDim2.fromScale(1, 1), BackgroundTransparency = 1, ClipsDescendants = true }, bandeIn)
		local f = morceau(masque, couleur, 0, x0, x1)
		local function regler(p) -- p = part de vie montrée (0 à 1)
			local w = (gauche + (droite - gauche) * math.clamp(p, 0, 1)) / VIE.L
			masque.Visible = p > 0.001
			if not masque.Visible then return end
			masque.Size = UDim2.fromScale(w, 1)
			-- le masque rétrécit : on recale le parallélogramme pour qu'il reste au même endroit
			f.Position = UDim2.fromScale(base.Position.X.Scale / w, 0.5)
			f.Size = UDim2.fromScale(base.Size.X.Scale / w, base.Size.Y.Scale)
		end
		return regler, f
	end
	local reglerTrainee, trainee = remplissage(VIE.TRAINEE) -- traînée claire quand on prend des dégâts
	local reglerPlein = remplissage(VIE.ROUGE)
	reglerTrainee(1)
	reglerPlein(1)
	local pTrainee, anim = 1, 0
	hum.HealthChanged:Connect(function(pv)
		local p = math.clamp(pv / math.max(1, hum.MaxHealth), 0, 1)
		reglerPlein(p)
		-- tête au Sheriff : la traînée est JAUNE (la couleur de l'ancienne barre), sinon rose clair
		local a = fiche.derniereAttaque
		local tete = a and a.tete and a.arme == "Sheriff" and os.clock() - a.t < 0.3
		trainee.BackgroundColor3 = tete and VIE.TETE or VIE.TRAINEE
		-- la traînée rejoint la vie après 0,25 s, en 0,45 s (ralentit à la fin)
		anim += 1
		local id = anim
		task.spawn(function()
			task.wait(0.25)
			local depart, t0 = pTrainee, os.clock()
			while id == anim and bb.Parent do
				local k = math.min(1, (os.clock() - t0) / 0.45)
				pTrainee = depart + (p - depart) * (1 - (1 - k) ^ 2)
				reglerTrainee(pTrainee)
				if k >= 1 then break end
				RunService.Heartbeat:Wait()
			end
		end)
	end)
end

-- FLUIDITÉ (2026-12-06) : les persos (joueurs, bots, mannequins) ne se BLOQUENT plus entre eux, ils se traversent.
-- Se cogner à un perso venu du réseau (affiché avec un peu de retard) donnait des à-coups : on était poussé, on
-- butait sur un bot qui n'était plus vraiment là. Les murs, le sol, les jump pads et les tirs ne changent pas
-- (les persos touchent toujours le groupe « Default » : les raycasts les trouvent comme avant).
-- Remettre les collisions entre persos : COLLISION_ENTRE_PERSOS = true.
local COLLISION_ENTRE_PERSOS = false
local GROUPE_PERSOS = "ArenaPersos"
pcall(function()
	local PS = game:GetService("PhysicsService")
	PS:RegisterCollisionGroup(GROUPE_PERSOS)
	PS:CollisionGroupSetCollidable(GROUPE_PERSOS, GROUPE_PERSOS, COLLISION_ENTRE_PERSOS)
	PS:CollisionGroupSetCollidable("ArenaGrillage", GROUPE_PERSOS, true)
	PS:CollisionGroupSetCollidable("ArenaRayonTir", GROUPE_PERSOS, true)
end)
local function mettreGroupePerso(modele)
	local function regler(d)
		if not d:IsA("BasePart") then return end
		if d.CollisionGroup == "Default" then d.CollisionGroup = GROUPE_PERSOS end
		-- Zéro obstacle parasite : les armes équipées (Tool) et accessoires décoratifs ne bloquent jamais une balle
		if d:FindFirstAncestorOfClass("Tool") or d:FindFirstAncestorOfClass("Accessory") then
			d.CanQuery = false
			d.CanTouch = false
		end
	end
	for _, d in ipairs(modele:GetDescendants()) do regler(d) end
	modele.DescendantAdded:Connect(regler)
end

local function enregistrer(modele, infos)
	pcall(mettreGroupePerso, modele)
	local hum = modele:FindFirstChildOfClass("Humanoid")
	local fiche = {
		modele = modele, humanoid = hum, joueur = infos.joueur, bot = infos.bot,
		nom = infos.nom, cle = infos.cle, serie = 0, protegeJusqua = os.clock() + (infos.protection or CONFIG.PROTECTION),
		protection = infos.protection, -- (2026-12-23) entrée dans le match : un peu plus long (l'écran s'ouvre après l'arrivée)
	}
	-- (2026-12-27) ses tout premiers matchs : bots plus doux avec lui (LOBBY.DB) ; debutant = sa ligne de réglages
	fiche.debutant = infos.joueur and LOBBY.DB.reglages(infos.joueur) or nil
	if fiche.debutant then fiche.finCalme = fiche.protegeJusqua + fiche.debutant.CALME end
	combattants[modele] = fiche
	etatArme[infos.cle] = { balles = CONFIG.SHERIFF.BALLES, dernierTir = 0, dernierCouteau = 0 }
	if infos.joueur then
		infos.joueur:SetAttribute("Balles", CONFIG.SHERIFF.BALLES)
		infos.joueur:SetAttribute("Recharge", false)
		infos.joueur:SetAttribute("Serie", 0)
	end
	if not scores[infos.cle] and not infos.mannequin then
		scores[infos.cle] = { nom = infos.nom, kills = 0, morts = 0, bot = infos.bot ~= nil, idBot = infos.bot, userId = infos.joueur and infos.joueur.UserId or nil, serie = LOBBY.SK.depart(infos.joueur) } -- (2026-12-22) serie : la série cumulée ; (LOBBY v5) idBot : avatar du bot pour le podium
		publierScores()
	end
	if infos.mannequin and infos.protege then
		-- mannequin admin INVULNÉRABLE (Maj+F3) : protégé pour toujours, pour voir le bouclier et le contour bleu
		fiche.mannequin = infos.mannequin
		fiche.protegeJusqua = math.huge
		nouveau("ForceField", { Name = "ArenaProtection", Visible = false }, modele)
		pcall(iconeBouclier, fiche, modele, true)
	elseif infos.mannequin then
		fiche.mannequin = infos.mannequin
		fiche.protegeJusqua = 0 -- un mannequin d'entraînement se touche tout de suite
	else
		local ff = nouveau("ForceField", { Name = "ArenaProtection", Visible = false }, modele) -- protégé, mais sans bulle
		Debris:AddItem(ff, fiche.protection or CONFIG.PROTECTION)
		pcall(iconeBouclier, fiche, modele)
	end
	hum.Died:Connect(function() surMort(fiche) end)
	barreVie(fiche)
	return fiche
end

local function infliger(attaquant, cible, degats, zone, arme, point)
	if not cible or cible.mort or attaquant == cible then return false end
	local hum = cible.humanoid
	if not hum or hum.Health <= 0 then return false end
	if os.clock() < (cible.protegeJusqua or 0) then return false end
	if cible.joueur and cible.joueur:GetAttribute("Invincible") then return false end -- mode admin
	if manche.verrou then return false end -- (2026-12-09) chrono fini : plus aucun dégât pendant le décompte des derniers kills
	cible.derniereAttaque = { par = attaquant, tete = zone == "tete", arme = arme, t = os.clock(), point = point }
	hum.Health = math.max(0, hum.Health - degats)
	local tue = hum.Health <= 0
	-- (2026-12-09) vrai si CE coup a tué : sinon la mort vient d'ailleurs (vide / hors map) et le fil des kills le dit
	cible.derniereAttaque.tue = tue
	if attaquant.joueur then
		local tete = cible.modele:FindFirstChild("Head")
		-- (2026-12-18, FIN DE PARTIE / kills) nouvelle valeur (6e reçue par le client) = le modèle touché : le tireur relie cette réponse au coup (et au
		-- kill) qu'il a déjà joués à son écran au moment du tir, pour ne pas les rejouer
		R.Touche:FireClient(attaquant.joueur, zone == "tete", tue, degats, point or (tete and tete.Position) or nil, arme, cible.modele)
	end
	if cible.joueur then
		local r = attaquant.modele:FindFirstChild("HumanoidRootPart")
		R.Degat:FireClient(cible.joueur, r and r.Position or nil, degats)
	end
	-- (2026-12-18, FIN DE PARTIE / kills) LA MORT TOUT DE SUITE : surMort (finisher, score, pièces, « Eliminated », fil
	-- des kills) attendait Humanoid.Died. Pour un JOUEUR touché, son Humanoid est piloté par SON client : Died n'arrive
	-- au serveur qu'après que ce client a reçu ses PV à 0 et renvoyé l'état « mort » (son aller-retour réseau en plus,
	-- davantage s'il rame) ; pour un bot, une étape plus tard. Ici, le coup qui tue lance surMort dans la même image que
	-- RE.Touche. Le Died qui suit ne fait plus rien (surMort : « if fiche.mort then return end ») ; la réapparition du
	-- joueur reste branchée sur son Died (inchangée). task.spawn : une erreur dans surMort ne casse pas ce coup.
	if tue then task.spawn(surMort, cible) end
	return true
end

-- HITBOX REMONTÉES DANS LE TEMPS (lag compensation, même principe que le module EnaltCast, licence MIT) :
-- le serveur garde 1 s d'historique des parties de chaque perso (30 photos par seconde). Quand un joueur tire,
-- il envoie l'heure de son tir ; le serveur replace les hitbox là où elles étaient SUR L'ÉCRAN DU TIREUR et
-- teste la balle contre ces boîtes. C'est un calcul géométrique (rayon contre boîte orientée) : aucune vraie
-- partie n'est déplacée. Résultat : si tu vises quelqu'un qui court, tu le touches même avec du ping.
local HISTO_DUREE, HISTO_PAS = 1, 1 / 30
local RAYON_BALLE = 0.45 -- balle « épaisse » (comme l'aide à la visée du client) si le rayon fin ne touche rien
local histo = {}         -- { t = heure serveur, poses = { [partie] = CFrame } }, de la plus ancienne à la plus récente
local histoProchain = 0

-- FLUIDITÉ (2026-12-06) : la liste est GARDÉE par perso et refaite seulement si une pièce est ajoutée ou enlevée
-- (avant : GetDescendants de chaque perso 30 fois par seconde = la plus grosse dépense du serveur, ~26 ms par seconde).
-- La liste rendue ne doit pas être modifiée par l'appelant.
local cacheHitbox = setmetatable({}, { __mode = "k" })
local function partiesHitbox(modele)
	local c = cacheHitbox[modele]
	if c then return c.liste end
	local liste = {}
	for _, p in ipairs(modele:GetDescendants()) do
		if p:IsA("BasePart") and p.Parent == modele then
			table.insert(liste, p)
		end
	end
	c = { liste = liste }
	local function invalider()
		if cacheHitbox[modele] ~= c then return end
		cacheHitbox[modele] = nil
		c.a:Disconnect()
		c.b:Disconnect()
	end
	c.a = modele.DescendantAdded:Connect(invalider)
	c.b = modele.DescendantRemoving:Connect(invalider)
	cacheHitbox[modele] = c
	return liste
end

RunService.Heartbeat:Connect(function()
	local now = workspace:GetServerTimeNow()
	if now < histoProchain then return end
	histoProchain += HISTO_PAS
	if histoProchain <= now then histoProchain = now + HISTO_PAS end
	local poses = {}
	for modele, f in pairs(combattants) do
		if not f.mort then
			for _, p in ipairs(partiesHitbox(modele)) do
				if p.CanQuery then poses[p] = p.CFrame end
			end
		end
	end
	table.insert(histo, { t = now, poses = poses })
	while #histo > 2 and histo[1].t < now - HISTO_DUREE do table.remove(histo, 1) end
end)

-- les 2 photos qui encadrent l'instant t (B = nil : entre la dernière photo et maintenant)
local function cadreTemps(t)
	local n = #histo
	if n == 0 then return nil, nil, 0 end
	local dernier = histo[n]
	if t >= dernier.t then
		local span = workspace:GetServerTimeNow() - dernier.t
		return dernier, nil, span > 1e-6 and math.clamp((t - dernier.t) / span, 0, 1) or 1
	end
	if t <= histo[1].t then return histo[1], histo[1], 0 end
	local lo, hi = 1, n
	while hi - lo > 1 do
		local m = (lo + hi) // 2
		if histo[m].t <= t then lo = m else hi = m end
	end
	local A, B = histo[lo], histo[hi]
	return A, B, (t - A.t) / math.max(B.t - A.t, 1e-6)
end

-- rayon contre boîte orientée : distance d'entrée le long de dir (vecteur unitaire), ou nil
local function rayonBoite(origine, dir, distMax, cf, taille)
	local o = cf:PointToObjectSpace(origine)
	local d = cf:VectorToObjectSpace(dir)
	local h = taille * 0.5
	local tMin, tMax = 0, distMax
	for _, axe in ipairs({ "X", "Y", "Z" }) do
		local oa, da, ha = o[axe], d[axe], h[axe]
		if math.abs(da) < 1e-6 then
			if oa < -ha or oa > ha then return nil end
		else
			local t1, t2 = (-ha - oa) / da, (ha - oa) / da
			if t1 > t2 then t1, t2 = t2, t1 end
			tMin, tMax = math.max(tMin, t1), math.min(tMax, t2)
			if tMin > tMax then return nil end
		end
	end
	return tMin
end

-- où était cette partie à l'instant t (historique), ou maintenant si on ne l'a pas en mémoire
local function poseA(p, t)
	local A, B, alpha = cadreTemps(t)
	local a = A and A.poses[p]
	if not a then return p.CFrame end
	local b = (B == nil) and p.CFrame or B.poses[p] or a
	return a:Lerp(b, alpha)
end

-- VÉRIFICATION D'UN TIR DE JOUEUR (hitbox compétitive : c'est le CLIENT qui décide du touché, au pixel, sans retard).
-- Le serveur vérifie que c'est POSSIBLE : ligne de tir à moins de VERIF_MARGE studs de la partie dans l'historique,
-- aucun mur plein entre les deux (tolère la pose de glissade PosesPersos et les mouvements rapides double-satchel).
local VERIF_MARGE = 3.2
-- instants testés autour de « base » : TOUS les 1/60 s de -0,55 à +0,35 s
local VERIF_ECARTS = {}
for i = -33, 21 do table.insert(VERIF_ECARTS, i / 60) end
-- les mêmes, du plus probable (base) au moins probable : verifierTir s'arrête à la 1re pose qui passe tout
local VERIF_ORDRE = table.clone(VERIF_ECARTS)
table.sort(VERIF_ORDRE, function(a, b) return math.abs(a) < math.abs(b) end)
-- TIRS AU BORD (2026-12-19, demande du user : « rends le serveur plus souple pour les tirs au bord »). Avant, la VRAIE
-- pièce n'était « visible » que par UN point (le plus proche de la ligne de tir, à la profondeur du centre), alors que
-- le client accepte aussi le point d'entrée. Un tir au bord d'un perso collé à un angle de mur, compté par l'écran,
-- était refusé ici (touché sans dégâts ; kill fantôme du clip du 19/12 sur SANDBAR). Maintenant :
--  * on essaie plusieurs points de la pièce le long de la ligne de tir (entrée dans la vraie pièce, puis de l'entrée
--    dans la boîte gonflée jusqu'au centre) : il suffit qu'UN soit visible ;
--  * un mur à moins de VISU_TOLERANCE stud devant le point ne le cache pas (pose du serveur un peu différente de
--    celle de l'écran contre un coin, bras qui rentre un peu dans une boîte de collision).
-- Un perso entièrement derrière un mur reste protégé : aucun point de sa pièce n'est visible, et les murs les plus
-- fins des maps (parois de 0,5 stud) dépassent la tolérance.
local VISU_TOLERANCE = 0.25
local function pointVu(origine, q)
	local v = q - origine
	local L = v.Magnitude
	if L < 0.05 then return true end
	local r = workspace:Raycast(origine, v, paramsCarte)
	if r == nil or r.Distance >= L - VISU_TOLERANCE then return true end
	return false, r.Instance
end
-- la vraie pièce (cf, taille) est-elle visible depuis l'œil, en un point proche de la ligne de tir ?
-- dGonfle = distance d'entrée de la ligne dans la boîte gonflée (ou nil). Renvoie true, ou false + ce qui la cache.
local function pieceVisible(origine, dir, cf, taille, dGonfle)
	local h = taille * 0.5
	local proj = math.max(0, (cf.Position - origine):Dot(dir))
	local dists = { proj }
	local dReel = rayonBoite(origine, dir, CONFIG.SHERIFF.PORTEE, cf, taille)
	if dReel then table.insert(dists, dReel) end
	if dGonfle and dGonfle < proj then
		for k = 0, 3 do table.insert(dists, dGonfle + (proj - dGonfle) * k / 4) end
	end
	local cache
	for _, dist in ipairs(dists) do
		local p = cf:PointToObjectSpace(origine + dir * dist)
		local ok, par = pointVu(origine, cf * Vector3.new(math.clamp(p.X, -h.X, h.X), math.clamp(p.Y, -h.Y, h.Y), math.clamp(p.Z, -h.Z, h.Z)))
		if ok then return true end
		cache = cache or par
	end
	return false, cache
end
-- 2e CHANCE : le client envoie aussi OÙ il voyait la partie touchée. On accepte si :
--  1. le tir part près de la tête du tireur (marge 24 studs pour couvrir slide-jump / double-satchel + ping),
--  2. la ligne de tir passe sur cette position,
--  3. cette position est à moins de VERIF_VUE studs d'un endroit où la partie était dans la dernière seconde,
--  4. aucun mur plein entre les deux.
local VERIF_VUE = 12
local function verifierParVue(fiche, origine, dir, partie, posVue)
	if typeof(posVue) ~= "Vector3" or posVue ~= posVue then return nil, "pas de position vue" end
	local teteTireur = fiche.modele:FindFirstChild("Head")
	if teteTireur and (teteTireur.Position - origine).Magnitude > 24 then return nil, "départ du tir loin de la tête du tireur" end
	local v = posVue - origine
	local d = v:Dot(dir)
	if d <= 0 or d > CONFIG.SHERIFF.PORTEE then return nil, "position vue derrière le tireur" end
	if (v - dir * d).Magnitude > VERIF_MARGE + partie.Size.Magnitude / 2 then return nil, "ligne de tir loin de la position vue" end
	local ecart = (partie.Position - posVue).Magnitude
	for _, h in ipairs(histo) do
		local cf = h.poses[partie]
		if cf then ecart = math.min(ecart, (cf.Position - posVue).Magnitude) end
	end
	if ecart > VERIF_VUE then return nil, string.format("position vue à %.1f studs du serveur", ecart) end
	local mur = d > 2 and workspace:Raycast(origine, dir * math.max(0.2, d - 1.5), paramsCarte)
	if mur then return nil, "mur : " .. mur.Instance:GetFullName() end
	-- MURS (2026-12-09) : la VRAIE pièce, là où le client la voyait, doit être visible depuis l'œil du tireur
	-- (points de la pièce proches de la ligne de tir, pieceVisible) : un perso collé derrière un mur est protégé.
	local cfVue = partie.CFrame.Rotation + posVue
	local dGonfle = rayonBoite(origine, dir, CONFIG.SHERIFF.PORTEE, cfVue, partie.Size + Vector3.one * (VERIF_MARGE * 2))
	local vu, cache = pieceVisible(origine, dir, cfVue, partie.Size, dGonfle)
	if not vu then
		return nil, "cible derrière un mur : " .. (cache and cache:GetFullName() or "?")
	end
	return d, ecart
end
local function verifierTir(fiche, origine, dir, partie, zone, base, posVue)
	if typeof(partie) ~= "Instance" or not partie:IsA("BasePart") or not partie:IsDescendantOf(workspace) then return nil end
	local cible = trouverFiche(partie)
	if not cible or cible == fiche or cible.mort then return nil end
	local tete = cible.modele:FindFirstChild("Head")
	if zone == "tete" then
		if not tete then return nil end
	else
		zone = zoneTouchee(partie)
		if zone == "tete" then zone = "corps" end
	end
	local test = (zone == "tete") and tete or partie
	local maintenant = workspace:GetServerTimeNow()
	local gonfle = test.Size + Vector3.one * (VERIF_MARGE * 2)
	local ecartMin, cacheePar, raisonEnfoncee, raisonMur
	-- MURS (2026-12-09) : une pièce qui RENTRE dans un mur (bras R15 qui dépasse d'une paroi de container de 0,5 stud)
	-- ne compte pas si le CŒUR du perso (bassin, tête, 2 côtés du torse) est entièrement caché derrière la carte pour
	-- le tireur. Le client rend ces pièces invisibles et ne les vise pas : même règle des deux côtés.
	local function enfonceeCachee(cfPiece, taillePiece, decalage, t)
		local op = OverlapParams.new()
		op.FilterType = Enum.RaycastFilterType.Include
		op.FilterDescendantsInstances = { dossierCartes }
		op.CollisionGroup = "ArenaRayonTir"
		if #workspace:GetPartBoundsInBox(cfPiece, taillePiece, op) == 0 then return false end
		local m = cible.modele
		local points = {}
		for _, nom in ipairs({ "HumanoidRootPart", "Head" }) do
			local p = m:FindFirstChild(nom)
			if p then table.insert(points, (t and poseA(p, t) or p.CFrame).Position + decalage) end
		end
		local up = m:FindFirstChild("UpperTorso")
		if up then
			local cfu = (t and poseA(up, t) or up.CFrame) + decalage
			table.insert(points, (cfu * CFrame.new(0.8, 0, 0)).Position)
			table.insert(points, (cfu * CFrame.new(-0.8, 0, 0)).Position)
		end
		for _, pt in ipairs(points) do
			if pointVu(origine, pt) then return false end -- un point du cœur est visible
		end
		return #points > 0
	end
	-- 1er mur sur la ligne de tir (une seule fois pour toutes les poses testées)
	local murLigne = workspace:Raycast(origine, dir * CONFIG.SHERIFF.PORTEE, paramsCarte)
	local distMurLigne = murLigne and murLigne.Distance or math.huge
	-- TIRS AU BORD (2026-12-19) : chaque pose de l'historique est testée en entier (boîte gonflée touchée, pas de mur sur
	-- la ligne, vraie pièce visible, pas enfoncée dans un mur) ; la 1re qui passe tout valide le tir. Avant, seule la pose
	-- la plus proche passait les 2 derniers tests : un refus là ne laissait pas sa chance aux autres poses.
	for _, e in ipairs(VERIF_ORDRE) do
		local t = math.clamp(base + e, maintenant - HISTO_DUREE, maintenant)
		local cf = poseA(test, t)
		local d = rayonBoite(origine, dir, CONFIG.SHERIFF.PORTEE, cf, gonfle)
		-- pour le diagnostic : à combien de studs la ligne de tir passe du centre de la partie
		local v = cf.Position - origine
		local proj = math.max(0, v:Dot(dir))
		local ecart = (v - dir * proj).Magnitude
		if not ecartMin or ecart < ecartMin then ecartMin = ecart end
		if d then
			-- mur plein entre le tireur et la cible ? (légère marge 0,8 stud avant la boîte pour les cibles collées contre un mur)
			local distTestMur = math.max(0, d - 0.8)
			if distTestMur > 0.2 and distMurLigne < distTestMur then
				raisonMur = raisonMur or ("mur : " .. murLigne.Instance:GetFullName())
			else
				-- MURS (2026-12-09) : la boîte gonflée (marge de lag) ne suffit pas. La VRAIE pièce, à cet instant, doit être
				-- visible depuis l'œil du tireur, près de la ligne de tir (pieceVisible). Avant, le test de mur s'arrêtait
				-- ~4 studs avant la cible : un perso collé derrière un mur fin était tué à travers.
				local vu, cache = pieceVisible(origine, dir, cf, test.Size, d)
				if not vu then
					cacheePar = cacheePar or (cache and cache:GetFullName() or "?")
				elseif enfonceeCachee(cf, test.Size, Vector3.zero, t) then
					raisonEnfoncee = raisonEnfoncee or ("pièce enfoncée dans un mur, perso caché derrière (" .. test.Name .. ")")
				else
					return cible, zone, origine + dir * (d + VERIF_MARGE * 0.5)
				end
			end
		end
	end
	local raison = (cacheePar and ("cible derrière un mur : " .. cacheePar)) or raisonEnfoncee or raisonMur
		or string.format("ligne de tir à %.1f studs de la %s (marge %.1f)", ecartMin or -1, zone, VERIF_MARGE)
	local d, info = verifierParVue(fiche, origine, dir, test, posVue)
	if not d then return nil, raison .. " ; 2e chance refusée : " .. tostring(info) end
	if enfonceeCachee(test.CFrame.Rotation + posVue, test.Size, posVue - test.Position, nil) then
		return nil, raison .. " ; 2e chance refusée : pièce enfoncée dans un mur, perso caché derrière"
	end
	print(string.format("[Tir] %s ; accepté grâce à la position vue (à %.1f studs du serveur)", raison, info))
	return cible, zone, origine + dir * d
end

-- où la balle entre dans ce perso à l'instant t : (partie, distance) ou nil. Rayon fin d'abord, balle épaisse sinon.
local function toucheModele(modele, origine, dir, distMax, t)
	local A, B, alpha = cadreTemps(t)
	local parties = partiesHitbox(modele)
	for _, rayon in ipairs({ 0, RAYON_BALLE }) do
		local gonfle = Vector3.one * (rayon * 2)
		local meilleur, meilleurD = nil, distMax
		for _, p in ipairs(parties) do
			local cf
			if not A then
				cf = p.CFrame
			else
				local a = A.poses[p]
				if a then
					local b = (B == nil) and p.CFrame or B.poses[p] or a
					cf = a:Lerp(b, alpha)
				end
			end
			if cf then
				local d = rayonBoite(origine, dir, meilleurD, cf, p.Size + gonfle)
				-- MURS (2026-12-09) : la « balle épaisse » ne compte que si la VRAIE pièce est visible depuis le départ du
				-- trajet (sinon la marge de 0,45 dépassait d'un mur fin et touchait le perso collé derrière)
				if d and d < meilleurD and rayon > 0 then
					local hh = p.Size * 0.5
					local pp = cf:PointToObjectSpace(origine + dir * d)
					local q = cf * Vector3.new(math.clamp(pp.X, -hh.X, hh.X), math.clamp(pp.Y, -hh.Y, hh.Y), math.clamp(pp.Z, -hh.Z, hh.Z))
					local vq = q - origine
					local cache = vq.Magnitude > 0.05 and workspace:Raycast(origine, vq, paramsCarte)
					if cache and cache.Distance < vq.Magnitude - 0.05 then d = nil end
				end
				if d and d < meilleurD then meilleur, meilleurD = p, d end
			end
		end
		if meilleur then return meilleur, meilleurD end
	end
	return nil
end

-- BALLES PHYSIQUES (toutes les notions du module EnaltCast utiles à un revolver) : la balle VOYAGE.
--  * vitesse + légère gravité (la chute ne se voit que de loin), durée de vie limitée
--  * RICOCHET sur une surface dure touchée en rasant (petit angle), avec perte de vitesse (max 2)
--  * PÉNÉTRATION des pièces fines : coût = épaisseur × dureté du matériau ; la balle ressort plus lente.
--    Dureté : CONFIG.BALLE.DURETES (par matériau) ou attribut « Hardness » posé sur une pièce de la map.
--  * dégâts proportionnels à la vitesse gardée (une balle qui a ricoché ou traversé tape moins fort)
--  * hitbox remontées dans le temps (voir plus haut) à l'instant où la balle passe, pour les tirs des joueurs
--  * la balle traverse les persos (comme avant) et s'arrête sur la carte
--  * FRÔLEMENT : une balle qui passe tout près de la tête d'un joueur le prévient (secousse « fiou »)
--  * debug (admin F6) : chemin et impacts calculés par le serveur affichés chez l'admin (gros, transparents)
--  * ralenti des balles (admin F8) : attribut TempsBalles, ne ralentit que la balle visible (dégâts tout de suite)
-- Le client simule la même trajectoire pour l'affichage (mêmes réglages, envoyés dans l'attribut « Config »).
-- Pas repris d'EnaltCast : calcul en parallèle (Actors) et LOD d'affichage, utiles pour des milliers de balles.
local BAL = CONFIG.BALLE
local SURFACE = 0.01
local ECARTS_TEMPS = { 0, -0.05, 0.05, -0.1, 0.1, -0.15, 0.15 }
local paramsSortie = RaycastParams.new()
paramsSortie.FilterType = Enum.RaycastFilterType.Include

local function graviteBalle()
	return Vector3.new(0, -workspace.Gravity * BAL.GRAVITE, 0)
end

local function dureteDe(partie)
	local a = partie:GetAttribute("Hardness")
	if typeof(a) == "number" then return a end
	return BAL.DURETES[partie.Material.Name] or BAL.DURETES.Default
end

-- que fait la balle en touchant la carte : "ricochet" / "penetration" (+ nouvelle vitesse, position, puissance) ou "impact"
local function resoudre(res, vel, puissance)
	local partie = res.Instance
	local vitesse = vel.Magnitude
	local dir = vel / math.max(vitesse, 1e-6)
	local n = res.Normal
	local durete = (partie ~= workspace.Terrain and partie:IsA("BasePart")) and dureteDe(partie) or BAL.DURETES.Default
	local rasant = math.deg(math.asin(math.clamp(-dir:Dot(n), 0, 1)))
	if rasant <= BAL.RICOCHET_ANGLE and durete >= BAL.RICOCHET_DURETE then
		return "ricochet", (vel - 2 * vel:Dot(n) * n) * (1 - BAL.PERTE_RICOCHET), res.Position + n * SURFACE, puissance
	end
	if puissance > 0 and partie ~= workspace.Terrain and partie:IsA("BasePart") then
		-- sortie : rayon lancé en sens inverse depuis l'autre côté de la pièce
		local sonde = math.min(partie.Size.Magnitude, 64)
		paramsSortie.FilterDescendantsInstances = { partie }
		local s = workspace:Raycast(res.Position + dir * sonde, -dir * sonde, paramsSortie)
		if s then
			local cout = (s.Position - res.Position).Magnitude * durete
			if cout <= puissance then
				return "penetration", vel * math.sqrt((puissance - cout) / puissance), s.Position + dir * SURFACE, puissance - cout
			end
		end
	end
	return "impact"
end

local function debugActif()
	for _, pl in ipairs(Players:GetPlayers()) do
		if pl:GetAttribute("DebugBalles") then return true end
	end
	return false
end

-- instants où tester les persos : pour un joueur, ce qu'il voyait quand la balle passait là (± marge) ; bot : maintenant
local function tempsTest(b, maintenant)
	if not b.base then return { maintenant } end
	local liste = {}
	for _, e in ipairs(ECARTS_TEMPS) do
		table.insert(liste, math.clamp(b.base + b.age + e, maintenant - HISTO_DUREE, maintenant))
	end
	table.insert(liste, maintenant)
	return liste
end

-- tri rapide : ce perso est-il assez près de ce bout de trajet pour valoir le calcul détaillé ?
local function presDuTrajet(modele, pos, dir, long)
	local r = modele:FindFirstChild("HumanoidRootPart")
	if not r then return true end
	local le = math.clamp((r.Position - pos):Dot(dir), 0, long)
	return (r.Position - (pos + dir * le)).Magnitude < 16
end

-- BARILS EXPLOSIFS INTERACTIFS (Port Cargo) :
--  * Déclenchement double : tir (Sheriff) OU coup de couteau (Knife)
--  * Propulsion directionnelle ("Barrel-Jump") fluide pour le joueur déclencheur et les survivants proches
--  * Vraie zone de dégâts AoE sur les ennemis (zéro auto-one-shot pour le déclencheur)
--  * son + effets joués par chaque client au bon moment (ReplicatedStorage.ExplosionBaril), réaction en chaîne,
--    réapparition propre anti-piège après 10 s
-- (2026-12-11) le souffle d'un baril atteint-il cet autre baril ? Non s'il y a un mur, une maison, une caisse entre
-- les deux : un rayon au milieu des fûts et un au-dessus (un obstacle bas ne coupe pas tout) ; les autres barils ne
-- bloquent pas (ils sautent eux aussi). Même règle chez le tireur (ReplicatedStorage.ExplosionBaril).
local function souffleLibre(centre, autre)
	local cible = autre.PrimaryPart.Position + Vector3.new(0, 0.4, 0)
	for _, h in ipairs({ 0, 2.5 }) do
		local origine, b = centre + Vector3.new(0, h, 0), cible + Vector3.new(0, h, 0)
		for _ = 1, 6 do
			local d = b - origine
			if d.Magnitude < 0.1 then return true end
			local res = workspace:Raycast(origine, d, paramsCarte)
			if not res then return true end
			local m = res.Instance:FindFirstAncestorOfClass("Model")
			if not (res.Instance:GetAttribute("BarilExplosif") or (m and m:GetAttribute("BarilExplosif"))) then break end
			if m == autre then return true end
			origine = res.Position + d.Unit * 0.05
		end
	end
	return false
end

local function exploserBaril(part, attaquant, arme, posAttaquant)
	if not part or not part.Parent then return end
	local mdl = part:FindFirstAncestorOfClass("Model")
	if not mdl or not mdl:GetAttribute("BarilExplosif") or mdl:GetAttribute("Explose") then return end
	mdl:SetAttribute("Explose", true)
	local ref = mdl.PrimaryPart or part
	local centre = ref.Position + Vector3.new(0, 0.4, 0)
	local dossierParent = mdl.Parent

	-- Masquer immédiatement toutes les pièces du baril (et libérer les raycasts LOS)
	local pieces = {}
	for _, d in ipairs(mdl:GetDescendants()) do
		if d:IsA("BasePart") then
			table.insert(pieces, { p = d, col = d.CanCollide, q = d.CanQuery })
			d.Transparency = 1
			d.CanCollide = false
			d.CanQuery = false
		end
	end

	-- SON ET EFFETS (2026-12-09) : plus créés ici. Chaque client les joue lui-même à la réception de « ExplosionBaril »
	-- (ReplicatedStorage.ExplosionBaril : sons préchargés, effets locaux, dans la même image). Avant, ce son répliqué
	-- arrivait en retard (ping + téléchargement, pic du son à ~150 ms).
	R.Effet:FireAllClients("ExplosionBaril", mdl, centre)

	-- Dégâts AoE (ennemis uniquement : 0 auto-dégât pour que le barrel-jump reste fun et jamais punitif)
	-- + Propulsion directionnelle ("Barrel-Jump" & Double-Satchel façon Raze) fluide sur joueur déclencheur & survivants proches
	for m, c in pairs(combattants) do
		if not c.mort then
			local hrp = m:FindFirstChild("HumanoidRootPart")
			if hrp then
				local posCible = hrp.Position
				if c == attaquant and typeof(posAttaquant) == "Vector3" and (posAttaquant - centre).Magnitude < (posCible - centre).Magnitude then
					posCible = posAttaquant
				end
				local diff = posCible - centre
				local dist = diff.Magnitude
				local rayonMax = (c == attaquant) and 30 or 24
				if dist <= rayonMax and ligneLibre(centre + Vector3.new(0, 0.8, 0), posCible + Vector3.new(0, 0.6, 0)) then
					-- 1. Vraie zone de dégâts sur les ennemis (létale <= 14 studs, dégressive jusqu'à 24 studs)
					if c ~= attaquant and dist <= 24 then
						local dmg = (dist <= 14) and 100 or math.floor(100 * math.clamp(1 - (dist - 14) / 12, 0.18, 1))
						if dmg > 0 then
							-- (2026-12-09) la cause est le BARIL, quelle que soit l'arme qui l'a fait exploser (avant : un baril
							-- déclenché au couteau affichait un kill au couteau dans le fil des kills)
							infliger(attaquant or c, c, dmg, "corps", "Baril", centre)
						end
					end
					-- 2. Propulsion directionnelle "Barrel-Jump" si encore vivant dans le rayon de souffle (<= 30 pour le déclencheur en vol rapide, <= 22 pour les autres)
					local rayonProp = (c == attaquant) and 30 or 22
					if dist <= rayonProp and not c.mort and c.humanoid and c.humanoid.Health > 0 then
						local f = math.clamp(1 - math.max(0, dist - 14) / 16, 0.42, 1.0)
						if c.joueur then
							R.Effet:FireClient(c.joueur, "PropulsionBaril", nil, centre, f)
						else
							-- Bot (physique serveur) avec sécurité anti-mur
							local awayH = Vector3.new(diff.X, 0, diff.Z)
							local dirH = awayH.Magnitude > 0.5 and awayH.Unit or Vector3.new(0, 0, 1)
							local vy = 54 + 42 * f
							local vh = 26 + 38 * f
							local vH = dirH * vh
							local mur = workspace:Raycast(hrp.Position, dirH * 3.2, paramsCarte)
							if mur then
								local n = Vector3.new(mur.Normal.X, 0, mur.Normal.Z)
								if n.Magnitude > 0.3 then
									n = n.Unit
									local dedans = vH:Dot(n)
									if dedans < 0 then vH -= n * dedans end
								end
							end
							c.humanoid:ChangeState(Enum.HumanoidStateType.Freefall)
							hrp.AssemblyLinearVelocity = Vector3.new(vH.X, vy, vH.Z)
							if c.ia then c.ia.volFin = os.clock() + 0.85 end
						end
					end
				end
			end
		end
	end

	-- Réaction en chaîne sur les barils voisins (< 22 studs), seulement s'ils sont À DÉCOUVERT (2026-12-11, le user :
	-- « un baril de l'autre côté de la maison explose aussi, l'explosion ne doit pas traverser les structures »)
	if dossierParent then
		for _, autre in ipairs(dossierParent:GetChildren()) do
			if autre ~= mdl and autre:IsA("Model") and autre:GetAttribute("BarilExplosif") and not autre:GetAttribute("Explose") then
				local pAutre = autre.PrimaryPart
				if pAutre and (pAutre.Position - centre).Magnitude <= 22 and souffleLibre(centre, autre) then
					task.delay(BAL.BARIL_CHAINE or 0.16, function()
						exploserBaril(pAutre, attaquant, arme)
					end)
				end
			end
		end
	end

	-- Réapparition propre du baril après 10 s (avec garde anti-piège si un joueur est pile dessus)
	local function reapparaitreBaril()
		if not mdl.Parent then return end
		for m, c in pairs(combattants) do
			if not c.mort then
				local hrp = m:FindFirstChild("HumanoidRootPart")
				if hrp then
					local d = hrp.Position - ref.Position
					if Vector3.new(d.X, 0, d.Z).Magnitude < 3.4 and math.abs(d.Y) < 5.5 then
						task.delay(0.8, reapparaitreBaril)
						return
					end
				end
			end
		end
		for _, item in ipairs(pieces) do
			if item.p.Parent then
				item.p.CanCollide = item.col
				item.p.CanQuery = item.q
				item.p.Transparency = 0.85
				TweenService:Create(item.p, TweenInfo.new(0.22, Enum.EasingStyle.Back, Enum.EasingDirection.Out), {
					Transparency = 0,
				}):Play()
			end
		end
		local pop = Instance.new("Part")
		pop.Name = "BarilRespawnPop"
		pop.Anchored = true
		pop.Shape = Enum.PartType.Cylinder
		pop.Size = Vector3.new(0.16, 2.2, 2.2)
		pop.CFrame = CFrame.new(ref.Position - Vector3.new(0, 1.4, 0)) * CFrame.Angles(0, 0, math.pi / 2)
		pop.Color = Color3.fromRGB(255, 255, 255)
		pop.Material = Enum.Material.Neon
		pop.Transparency = 0.35
		pop.CanCollide = false
		pop.CanQuery = false
		pop.CanTouch = false
		pop.CastShadow = false
		pop.Parent = workspace
		TweenService:Create(pop, TweenInfo.new(0.28, Enum.EasingStyle.Quad, Enum.EasingDirection.Out), {
			Size = Vector3.new(0.08, 5.4, 5.4), Transparency = 1,
		}):Play()
		Debris:AddItem(pop, 0.35)
		mdl:SetAttribute("Explose", false)
	end
	task.delay(10, reapparaitreBaril)
end

local function etapeBalle(b, dt, maintenant)
	local g = graviteBalle()
	local reste = b.vel * dt + g * (0.5 * dt * dt)
	b.vel += g * dt
	local pos = b.pos
	local temps = tempsTest(b, maintenant)
	local totalPas, parcouruPas = reste.Magnitude, 0 -- pour situer un impact DANS ce pas (temps de vol exact)
	for _ = 1, 6 do -- un même pas peut contenir un ricochet ou une traversée
		local long = reste.Magnitude
		if long < 1e-4 then break end
		local dir = reste / long
		local mur = workspace:Raycast(pos, reste, paramsCarte)
		local distMur = mur and mur.Distance or long
		-- persos sur ce bout de trajet (hitbox remontées dans le temps)
		local touches = {}
		for modele, cible in pairs(combattants) do
			if cible ~= b.fiche and not cible.mort and not b.touches[modele] and presDuTrajet(modele, pos, dir, distMur) then
				for _, t in ipairs(temps) do
					local partie, d = toucheModele(modele, pos, dir, distMur, t)
					if partie then
						table.insert(touches, { cible = cible, partie = partie, d = d })
						break
					end
				end
			end
		end
		table.sort(touches, function(x, y) return x.d < y.d end)
		local facteur = math.min(b.vel.Magnitude / BAL.VITESSE, 1)
		for _, h in ipairs(touches) do
			b.touches[h.cible.modele] = true
			local zone = zoneTouchee(h.partie)
			local degats = degatsZone(zone)
			if facteur < 0.98 then degats = math.max(1, math.floor(degats * facteur + 0.5)) end
			local point = pos + dir * h.d
			-- COLLATÉRAL (tir de joueur) : la cible visée est déjà tuée ; ceux qui sont DERRIÈRE elle sur le trajet prennent la balle aussi
			local collat = b.collat and (b.dist + (pos - b.pos).Magnitude + h.d) >= b.collat.apres - 0.5
			-- MURS (2026-12-09) : une balle qui a TRAVERSÉ un mur ne blesse plus personne (même en collatéral) :
			-- un perso derrière un mur doit être totalement protégé
			if (not b.sansDegats or collat) and not b.traverse and infliger(b.fiche, h.cible, degats, zone, "Sheriff", point) then b.touche = true end
			if b.debug then table.insert(b.debug.impacts, { p = point, g = "perso" }) end
		end
		-- frôlement : la balle passe près de la tête d'un joueur qu'elle n'a pas touché
		for _, pl in ipairs(Players:GetPlayers()) do
			local perso = pl.Character
			local tete = perso and perso:FindFirstChild("Head")
			if tete and not b.frole[pl] and not b.touches[perso] then
				local le = math.clamp((tete.Position - pos):Dot(dir), 0, distMur)
				local proche = pos + dir * le
				if (tete.Position - proche).Magnitude <= BAL.FROLEMENT then
					b.frole[pl] = true
					R.Effet:FireClient(pl, "Frole", nil, proche)
				end
			end
		end
		if not mur then
			pos += reste
			break
		end
		if mur.Instance and mur.Instance:GetAttribute("BarilExplosif") then
			-- SYNCHRO (2026-12-09) : le trajet est calculé d'un coup à la réception du tir, mais le baril ne saute qu'à
			-- l'heure où la balle l'atteint vraiment (temps de vol) + BARIL_MECHE. Chez les autres joueurs, la balle
			-- visible part à la réception du « Tir » : elle touche le baril, « ting », puis l'annonce de l'explosion
			-- arrive pile MECHE après. Le tireur, lui, la prédit tout seul (ReplicatedStorage.ExplosionBaril).
			-- (avant : explosion immédiate, avant même que la balle visible arrive)
			local frac = math.clamp((parcouruPas + distMur) / math.max(totalPas, 1e-6), 0, 1)
			local vol = math.max(0, b.t - dt + frac * dt)
			task.delay(vol + (BAL.BARIL_MECHE or 0.07), exploserBaril, mur.Instance, b.fiche, "Sheriff")
			b.pos, b.fini = mur.Position, true
			return
		end
		local avant = b.vel.Magnitude
		local genre, nv, np, puissance = resoudre(mur, b.vel, b.puissance)
		if b.debug then
			table.insert(b.debug.chemin, mur.Position)
			table.insert(b.debug.impacts, { p = mur.Position, g = (genre == "ricochet" and b.ricochets >= BAL.RICOCHETS_MAX) and "impact" or genre })
		end
		if genre == "ricochet" and b.ricochets < BAL.RICOCHETS_MAX then
			b.ricochets += 1
		elseif genre ~= "penetration" then
			b.pos, b.fini = mur.Position, true
			return
		end
		if genre == "penetration" then b.traverse = true end
		b.vel, b.puissance = nv, puissance
		reste = nv.Unit * math.max(long - distMur, 0) * (nv.Magnitude / math.max(avant, 1e-6))
		pos = np
		parcouruPas += distMur
	end
	b.dist += (pos - b.pos).Magnitude
	b.pos = pos
	if b.debug then table.insert(b.debug.chemin, pos) end
	if b.t >= BAL.DUREE or b.dist >= CONFIG.SHERIFF.PORTEE then b.fini = true end
end

local function finirBalle(b)
	if not b.debug then return end
	for _, pl in ipairs(Players:GetPlayers()) do
		if pl:GetAttribute("DebugBalles") then R.Effet:FireClient(pl, "DebugBalle", nil, b.debug.chemin, b.debug.impacts) end
	end
end

-- base = heure (serveur) de ce que voyait le tireur au moment du tir (nil pour un bot).
-- Le trajet ENTIER est calculé tout de suite (pas de 1/60 s, mêmes ricochets / traversées / gravité que la balle
-- visible) : les dégâts et le kill tombent dès que le serveur reçoit le tir, quelle que soit la distance.
-- Avant, le serveur attendait que la balle arrive : plus la cible était loin, plus le kill s'affichait tard.
-- Les hitbox restent replacées à l'instant où la balle passe (base + temps de vol).
-- sansDegats = true pour les tirs des joueurs : leurs dégâts viennent de verifierTir, la balle ne sert plus qu'à
-- l'affichage chez les autres, au debug et au frôlement.
-- collat = { cible = fiche déjà tuée par ce tir, apres = sa distance } : la balle tue aussi ceux qui sont derrière
local function lancerBalle(fiche, origine, direction, base, sansDegats, collat)
	local b = {
		fiche = fiche, pos = origine, vel = direction.Unit * BAL.VITESSE, base = base, t = 0, age = 0, dist = 0, sansDegats = sansDegats,
		ricochets = 0, puissance = BAL.PENETRATION, touches = {}, frole = {}, collat = collat,
		debug = debugActif() and { chemin = { origine }, impacts = {} } or nil,
	}
	if collat then b.touches[collat.cible.modele] = true end -- la cible visée a déjà pris ses dégâts
	-- balle de BOT : s'arrête au premier mur (pas de traversée, pas de ricochet qui contourne une structure)
	if not fiche.joueur then b.puissance, b.ricochets = 0, BAL.RICOCHETS_MAX end
	if fiche.joueur then b.frole[fiche.joueur] = true end
	R.Effet:FireAllClients("Tir", fiche.modele, origine, direction.Unit) -- chaque client affiche la même balle
	local maintenant = workspace:GetServerTimeNow()
	local pas = 1 / 60
	for _ = 1, math.ceil(BAL.DUREE / pas) + 1 do
		if b.fini then break end
		b.t += pas
		b.age += pas
		etapeBalle(b, pas, maintenant)
	end
	finirBalle(b)
end

lancerRecharge = function(fiche)
	local e = etatArme[fiche.cle]
	if not e or e.rechargeFin or e.balles >= CONFIG.SHERIFF.BALLES then return end
	-- RECHARGE ANNULÉE SI ON CHANGE D'ARME (demande du user 2026-12-06) : les balles ne reviennent qu'à la FIN de la
	-- recharge, revolver EN MAIN. Ranger le revolver pendant la recharge l'annule (avant : sortir le couteau puis
	-- revenir rendait quand même toutes les balles). Il faut aussi tenir le revolver pour lancer une recharge.
	local outil = fiche.modele and fiche.modele:FindFirstChild("Sheriff")
	if not (outil and outil:IsA("Tool")) then return end
	local id = {}
	e.rechargeId = id
	e.rechargeFin = os.clock() + CONFIG.SHERIFF.RECHARGE
	if fiche.joueur then fiche.joueur:SetAttribute("Recharge", true) end
	R.Effet:FireAllClients("Recharge", fiche.modele)
	local cx
	cx = outil.AncestryChanged:Connect(function()
		if outil.Parent == fiche.modele then return end
		cx:Disconnect()
		if e.rechargeId ~= id then return end
		e.rechargeId = nil
		e.rechargeFin = nil -- annulée : les balles restent comme avant
		if fiche.joueur then fiche.joueur:SetAttribute("Recharge", false) end
	end)
	task.delay(CONFIG.SHERIFF.RECHARGE, function()
		cx:Disconnect()
		if etatArme[fiche.cle] ~= e or e.rechargeId ~= id then return end
		e.rechargeId = nil
		e.rechargeFin = nil
		e.balles = CONFIG.SHERIFF.BALLES
		if fiche.joueur then
			fiche.joueur:SetAttribute("Balles", e.balles)
			fiche.joueur:SetAttribute("Recharge", false)
		end
	end)
end

-- Ligne de vue couteau multi-hauteurs stricte : bloque même les parois fines de containers (marge 0,35 stud),
-- mais ne rate jamais à cause d'une marche, d'une palette ou d'un perso en glissade basse.
local function ligneLibreCouteau(a, b)
	for _, off in ipairs({ Vector3.new(0, 1.6, 0), Vector3.new(0, 0.5, 0) }) do
		local pA, pB = a + off, b + off
		local d = pB - pA
		if d.Magnitude < 0.4 then return true end
		local res = workspace:Raycast(pA, d, paramsCarte)
		if res == nil or (res.Position - pA).Magnitude >= d.Magnitude - 0.35 then
			return true
		end
	end
	return false
end

-- COUTEAU (refait le 2026-12-09 soir, voir CONFIG.COUTEAU) : UNE seule zone de frappe, mesurée de l'ŒIL de
-- l'attaquant jusqu'au point le plus proche de chaque pièce du corps visé :
--   * bande balayée par la lame : la pièce passe à moins de RAYON studs du regard, à moins de PORTEE studs de l'œil ;
--   * corps collé : à moins de PRES studs de l'œil, dans un cône de ±ANGLE_PRES° autour du regard ;
--   * jamais dans le dos, jamais à travers un mur.
-- Les joueurs : leur client décide pendant que la lame traverse l'écran (R.CouteauTouche) avec des rayons qui
-- passent par la LAME (2026-12-10) ; il envoie le rayon qui a touché comme « regard » et le serveur vérifie la pièce
-- dans la bande de RAYON studs autour de ce rayon (le rayon du client fait LAME studs : marge réseau incluse).
-- Les bots : le serveur décide au moment du coup, avec la bande autour de leur regard.
local ZONE_COUTEAU = {}
-- (2026-12-23) UN BOT RESTE TOUJOURS CALCULÉ PAR LE SERVEUR. EquipTool EFFACE SetNetworkOwner(nil) (vérifié) : le serveur
-- confiait alors ses bots à l'ordinateur du joueur le plus proche -> tous figés ~0,4 s quand un joueur arrivait, puis
-- dépendants de sa connexion (et un tricheur pouvait les déplacer). À appeler APRÈS chaque changement d'arme d'un bot.
function ZONE_COUTEAU.auServeur(modele)
	local hrp = modele and modele:FindFirstChild("HumanoidRootPart")
	if hrp then pcall(function() hrp:SetNetworkOwner(nil) end) end
end
do
	-- point de la boîte (cf, demi-tailles) le plus proche du segment [a, b], et point du segment le plus proche de lui
	-- (projections alternées entre deux formes convexes : 6 passes suffisent à quelques centièmes de stud)
	function ZONE_COUTEAU.proche(a, b, cf, demi)
		local ab = b - a
		local L2 = ab:Dot(ab)
		local function surSegment(p)
			local u = L2 > 1e-9 and math.clamp((p - a):Dot(ab) / L2, 0, 1) or 0
			return a + ab * u
		end
		local s = surSegment(cf.Position)
		local q = s
		for _ = 1, 6 do
			local o = cf:PointToObjectSpace(s)
			q = cf * Vector3.new(math.clamp(o.X, -demi.X, demi.X), math.clamp(o.Y, -demi.Y, demi.Y), math.clamp(o.Z, -demi.Z, demi.Z))
			s = surSegment(q)
		end
		return q, s
	end
	-- la pièce (cf, taille) est-elle dans la zone de frappe ? renvoie (true, score, point) ; score bas = meilleur
	-- z = la zone (CONFIG.COUTEAU pour les bots, CONFIG.COUTEAU.JOUEUR pour vérifier un joueur)
	function ZONE_COUTEAU.tester(oeil, look, cf, taille, marge, z)
		local C = z or CONFIG.COUTEAU
		marge = marge or 0
		local portee = C.PORTEE + marge
		local q, s = ZONE_COUTEAU.proche(oeil, oeil + look * portee, cf, taille * 0.5)
		local v = q - oeil
		local dist = v.Magnitude
		-- (+0,01 : un corps à cheval sur le bout de la zone donne dist = portee à l'arrondi près ; le client, avec la même
		-- formule, l'acceptait et le serveur le refusait)
		if dist > portee + 0.01 then return false end
		local lateral = (q - s).Magnitude
		local avant = v:Dot(look)
		if avant < -0.3 then return false end -- dans le dos
		local dansBande = lateral <= (C.VISEE or C.RAYON) + marge
		local colle = dist <= C.PRES + marge and (dist < 0.05 or math.deg(math.acos(math.clamp(avant / dist, -1, 1))) <= C.ANGLE_PRES)
		if not (dansBande or colle) then return false end
		return true, dist + lateral * 2, q
	end
	-- rien de la carte entre l'œil et le point visé (on tolère 0,35 stud : point posé sur la surface d'un perso
	-- collé contre un mur)
	function ZONE_COUTEAU.libre(oeil, point)
		local d = point - oeil
		if d.Magnitude < 0.4 then return true end
		local res = workspace:Raycast(oeil, d, paramsCarte)
		return res == nil or res.Distance >= d.Magnitude - 0.35
	end
end

-- COUTEAU SUR LES BARILS (barrel-jump / double-satchel) : réglages d'avant, inchangés (BARIL_PORTEE 13,5,
-- BARIL_HAUTEUR 16, BARIL_LARGEUR 2,8) ; décidé au CLIC par le serveur, pour garder le timing du saut.
local function couteauBarils(fiche, look, originesBaril, posAtt)
	local C = CONFIG.COUTEAU
	if not (manche.carte and manche.carte.dossier) then return false end
	local lookPlat = Vector3.new(look.X, 0, look.Z)
	lookPlat = lookPlat.Magnitude > 0.01 and lookPlat.Unit or Vector3.new(0, 0, -1)
	local meilleurBaril, mbDist = nil, math.huge
	for _, ch in ipairs(manche.carte.dossier:GetChildren()) do
		if ch:IsA("Model") and ch:GetAttribute("BarilExplosif") and not ch:GetAttribute("Explose") and ch.PrimaryPart then
			local posB = ch.PrimaryPart.Position
			local vis = posB + Vector3.new(0, 0.8, 0)
			for _, orig in ipairs(originesBaril) do
				local d = posB - orig
				local plat = Vector3.new(d.X, 0, d.Z)
				local mag = plat.Magnitude
				local proj = d:Dot(look)
				local distLat = (d - look * math.max(0, proj)).Magnitude
				-- Barils : devant soi dans le champ de vision, ou juste sous ses pieds en saut/vol (barrel-jump / double-satchel)
				local dotPlatB = (mag > 0.05) and plat.Unit:Dot(lookPlat) or 1
				local dot3DB = (d.Magnitude > 0.1) and d.Unit:Dot(look) or 1
				local devantB = (proj > 0 and (dot3DB >= 0.35 or dotPlatB >= 0.45 or (proj <= C.BARIL_PORTEE and distLat <= C.BARIL_LARGEUR and dotPlatB >= 0.35)))
					or (mag <= 4.8 and (look.Y < -0.2 or dotPlatB >= 0.25))
				if mag <= C.BARIL_PORTEE and mag < mbDist and math.abs(d.Y) <= C.BARIL_HAUTEUR and devantB then
					local dep = orig + Vector3.new(0, 1.1, 0)
					local res = workspace:Raycast(dep, vis - dep, paramsCarte)
					if res == nil or res.Instance:IsDescendantOf(ch) then
						meilleurBaril, mbDist = ch, mag
					end
				end
			end
		end
	end
	if meilleurBaril then
		exploserBaril(meilleurBaril.PrimaryPart, fiche, "Knife", posAtt)
		return true
	end
	return false
end

-- COUP DE COUTEAU (au clic). Joueur : barils seulement (le touché d'un adversaire arrive ensuite par
-- R.CouteauTouche, décidé par son client). Bot : le serveur cherche aussi la cible dans la zone de frappe.
local function coupCouteau(fiche, direction, base, posClient)
	local hrp = fiche.modele:FindFirstChild("HumanoidRootPart")
	if not hrp then return end
	local C = CONFIG.COUTEAU
	local look = (typeof(direction) == "Vector3" and direction.Magnitude > 0.1) and direction.Unit or hrp.CFrame.LookVector

	-- position de l'attaquant : celle de son écran si elle est crédible (<= 28 studs du serveur, sans mur entre les
	-- deux : slide-jump / double-satchel avec du ping), sinon celle du serveur
	local posAtt = hrp.Position
	local originesBaril = { hrp.Position }
	if typeof(posClient) == "Vector3" and posClient == posClient then
		local ecart = (posClient - hrp.Position).Magnitude
		if ecart > 0.25 and ecart <= 28 and ligneLibreCouteau(hrp.Position, posClient) then
			posAtt = posClient
			table.insert(originesBaril, 1, posClient)
		end
	end

	local touche = false
	if not fiche.joueur then
		-- BOT : même zone que les joueurs, depuis sa tête, cibles à leur position actuelle
		local tete = fiche.modele:FindFirstChild("Head")
		local oeil = (tete and tete.Position) or (hrp.Position + Vector3.new(0, 1.5, 0))
		local meilleur, meilleurScore, meilleurPoint = nil, math.huge, nil
		for m, c in pairs(combattants) do
			if c ~= fiche and not c.mort then
				for _, p in ipairs(partiesHitbox(m)) do
					if p.Name ~= "HumanoidRootPart" and p.Transparency < 1 then
						local ok, score, q = ZONE_COUTEAU.tester(oeil, look, p.CFrame, p.Size)
						if ok and score < meilleurScore and ZONE_COUTEAU.libre(oeil, q) then
							meilleur, meilleurScore, meilleurPoint = c, score, q
						end
					end
				end
			end
		end
		if meilleur then touche = infliger(fiche, meilleur, C.DEGATS, "corps", "Knife", meilleurPoint) end
	end

	if couteauBarils(fiche, look, originesBaril, posAtt) then touche = true end
	R.Effet:FireAllClients("Couteau", fiche.modele, touche)
end

R.Tir.OnServerEvent:Connect(function(joueur, origine, direction, partie, zone, heureTir, posVue)
	-- (2026-12-19, KILL FANTÔME) le client joue le kill AU COUP quand il le croit sûr (prédiction, 2026-12-18) : un tir
	-- qui visait quelqu'un mais que le serveur refuse, ou qui ne fait rien, lui est dit TOUT DE SUITE (RE.Touche avec
	-- 0 dégât, le modèle visé et l'heure du tir) pour qu'il défasse ce kill (son, ligne « Eliminated », série) au lieu
	-- d'attendre ~1 s. Rien n'est envoyé pour un tir qui ne visait personne. Ne change rien aux dégâts.
	local function refus()
		if typeof(partie) ~= "Instance" then return end
		local m = partie:FindFirstAncestorOfClass("Model")
		if m and m ~= joueur.Character then
			R.Touche:FireClient(joueur, false, false, 0, nil, "Sheriff", m, (typeof(heureTir) == "number" and heureTir == heureTir) and heureTir or nil)
		end
	end
	if manche.etat ~= "Match" then refus() return end
	if typeof(origine) ~= "Vector3" or typeof(direction) ~= "Vector3" or direction.Magnitude < 0.5 then return end
	direction = direction.Unit
	local perso = joueur.Character
	local fiche = perso and combattants[perso]
	if not fiche or fiche.mort or not perso:FindFirstChild("Sheriff") then refus() return end
	local tete = perso:FindFirstChild("Head")
	-- Tolérance 24 studs (avant 10) : évite les tirs jetés silencieusement pendant un slide-jump / double-satchel avec du ping
	if not tete or (tete.Position - origine).Magnitude > 24 then refus() return end
	LOBBY.ST.tir(joueur)
	local e = etatArme[fiche.cle]
	local now = os.clock()
	if not e or e.rechargeFin or e.balles <= 0 then refus() return end
	-- cadence : avec le ping, deux tirs envoyés à 0,42 s d'écart peuvent ARRIVER collés. On ne compare donc pas
	-- au tir précédent (ça jetait des tirs valides : on voyait la balle toucher mais sans dégâts) ; on suit le
	-- rythme moyen : un tir peut arriver jusqu'à 0,25 s en avance, mais tirer plus vite en continu est refusé.
	local cad = CONFIG.SHERIFF.CADENCE
	if now < (e.tirAutorise or 0) - cad * 0.6 then refus() return end
	e.tirAutorise = math.max(now, e.tirAutorise or 0) + cad
	e.dernierTir = now
	e.balles -= 1
	joueur:SetAttribute("Balles", e.balles)
	enleverProtection(fiche)

	-- c'est le CLIENT qui a décidé ce qui est touché (partie + zone) ; le serveur vérifie que c'est possible
	-- (verifierTir) avec les hitbox replacées là où le tireur les voyait (« ping + ~0,1 s » de retard).
	local maintenant = workspace:GetServerTimeNow()
	local heure = (typeof(heureTir) == "number" and heureTir == heureTir) and math.clamp(heureTir, maintenant - 1, maintenant) or maintenant
	local base = heure - joueur:GetNetworkPing() - 0.08
	local collat
	if partie ~= nil then
		local cible, z, point = verifierTir(fiche, origine, direction, partie, zone, base, posVue)
		if cible then
			if not infliger(fiche, cible, degatsZone(z), z, "Sheriff", point) then refus() end
			-- COLLATÉRAL (demande du user 2026-12-06) : si ce tir TUE la cible, la balle continue et tue aussi ceux qui sont
			-- alignés derrière elle (3 joueurs alignés = 3 kills avec une balle). Calculé par la balle du serveur (mêmes
			-- murs traversés / ricochets que la balle visible, hitbox remontées dans le temps).
			if cible.mort or (cible.humanoid and cible.humanoid.Health <= 0) then
				collat = { cible = cible, apres = (point - origine).Magnitude }
			end
		else
			-- z = la raison (pour comprendre un refus dans la Sortie)
			warn("[Tir] refusé pour", joueur.Name, "->", z or "cible invalide", string.format("(ping %d ms)", math.floor(joueur:GetNetworkPing() * 1000)))
			refus()
		end
	end
	lancerBalle(fiche, origine, direction, base, true, collat)
	if e.balles <= 0 then lancerRecharge(fiche) end
end)

R.Recharger.OnServerEvent:Connect(function(joueur)
	local perso = joueur.Character
	local fiche = perso and combattants[perso]
	if fiche and not fiche.mort and manche.etat == "Match" then lancerRecharge(fiche) end
end)

R.Couteau.OnServerEvent:Connect(function(joueur, direction, heureCoup, posClient)
	if manche.etat ~= "Match" then return end
	local perso = joueur.Character
	local fiche = perso and combattants[perso]
	if not fiche or fiche.mort or not perso:FindFirstChild("Knife") then return end
	local e = etatArme[fiche.cle]
	local now = os.clock()
	if not e or now - e.dernierCouteau < CONFIG.COUTEAU.CADENCE * 0.78 then return end
	e.dernierCouteau = now
	-- le touché d'un adversaire peut arriver (R.CouteauTouche) pendant ce coup ; look = regard au clic (VERIF_ANGLE)
	e.coupCouteau = { t = now, touche = false, look = (typeof(direction) == "Vector3" and direction.Magnitude > 0.1) and direction.Unit or nil }
	enleverProtection(fiche)
	-- heure du coup sur l'écran du joueur (même principe que les tirs) pour remonter les hitbox dans le temps
	local maintenant = workspace:GetServerTimeNow()
	local heure = (typeof(heureCoup) == "number" and heureCoup == heureCoup) and math.clamp(heureCoup, maintenant - 1, maintenant) or maintenant
	coupCouteau(fiche, direction, heure - joueur:GetNetworkPing() - 0.08, posClient)
end)

-- TOUCHÉ AU COUTEAU décidé par le client (2026-12-09 soir) : sa lame a traversé un adversaire pendant la FENETRE du
-- coup, contre la silhouette qu'il voyait. Le serveur vérifie : un coup vient d'être donné et n'a encore touché
-- personne, l'œil envoyé est crédible, la cible était bien là (historique, VERIF_VUE), elle est dans la zone de
-- frappe (petite marge réseau) et rien de la carte n'est entre les deux.
R.CouteauTouche.OnServerEvent:Connect(function(joueur, partie, posVue, oeil, look, heureTouche)
	-- (2026-12-19, KILL FANTÔME) même règle que les tirs (R.Tir) : un coup refusé ou sans effet est dit tout de suite au
	-- client (RE.Touche avec 0 dégât), qui a peut-être déjà joué ce kill à son écran (S.toucheCouteauLocale). Le contrôle
	-- ci-dessous est celui d'avant, rangé dans une fonction : « return » sans valeur = refusé.
	local accepte = (function()
	if manche.etat ~= "Match" then return end
	if typeof(partie) ~= "Instance" or not partie:IsA("BasePart") or typeof(posVue) ~= "Vector3" or posVue ~= posVue
		or typeof(oeil) ~= "Vector3" or oeil ~= oeil or typeof(look) ~= "Vector3" or look.Magnitude < 0.5 then return end
	look = look.Unit
	local perso = joueur.Character
	local fiche = perso and combattants[perso]
	-- (2026-12-10) le couteau peut déjà être rangé dans le sac : on tape puis on reprend vite le gun, le coup compte
	local sac = joueur:FindFirstChildOfClass("Backpack")
	if not fiche or fiche.mort or not (perso:FindFirstChild("Knife") or (sac and sac:FindFirstChild("Knife"))) then return end
	local C = CONFIG.COUTEAU
	local e = etatArme[fiche.cle]
	local coup = e and e.coupCouteau
	local finFenetres = C.JOUEUR.DUREE
	for _, f in ipairs(C.FENETRES) do finFenetres = math.max(finFenetres, f[2]) end
	if not coup or coup.touche or os.clock() - coup.t > finFenetres + 0.6 then return end
	local cible = trouverFiche(partie)
	if not cible or cible == fiche or cible.mort then return end
	-- le rayon qui a touché passe par la lame : jamais loin du regard qu'on avait au clic (+ ce qu'on a tourné depuis)
	if coup.look and math.deg(math.acos(math.clamp(look:Dot(coup.look), -1, 1))) > C.VERIF_ANGLE then
		warn("[Couteau] refusé pour", joueur.Name, "-> rayon trop loin du regard du clic")
		return
	end
	-- l'œil : près de la tête serveur (24 studs comme les tirs : slide-jump / double-satchel avec du ping), sans mur
	local tete = perso:FindFirstChild("Head")
	if not tete or (tete.Position - oeil).Magnitude > 24 or not ZONE_COUTEAU.libre(tete.Position, oeil) then
		warn("[Couteau] refusé pour", joueur.Name, "-> œil loin de la tête serveur")
		return
	end
	-- la cible était bien là où le joueur la voyait (historique autour de l'instant du touché)
	local maintenant = workspace:GetServerTimeNow()
	local heure = (typeof(heureTouche) == "number" and heureTouche == heureTouche) and math.clamp(heureTouche, maintenant - 1, maintenant) or maintenant
	local base = heure - joueur:GetNetworkPing() - 0.08
	local ecart = (partie.Position - posVue).Magnitude
	for _, d in ipairs(VERIF_ECARTS) do
		local t = math.clamp(base + d, maintenant - HISTO_DUREE, maintenant)
		ecart = math.min(ecart, (poseA(partie, t).Position - posVue).Magnitude)
	end
	if ecart > C.VERIF_VUE then
		warn(string.format("[Couteau] refusé pour %s -> cible vue à %.1f studs de sa position serveur", joueur.Name, ecart))
		return
	end
	-- dans la zone de frappe : la pièce là où il la voyait, grossie de 0,6 stud par côté (le client teste les
	-- enveloppes torse / bassin du Sheriff) + 0,6 stud de marge (arrondis réseau)
	local ok, _, q = ZONE_COUTEAU.tester(oeil, look, partie.CFrame.Rotation + posVue, partie.Size + Vector3.one * 1.2, 0.6, C.JOUEUR)
	if not ok then
		warn(string.format("[Couteau] refusé pour %s -> hors de la zone (%.1f studs de l'œil)", joueur.Name, (posVue - oeil).Magnitude))
		return
	end
	if not ZONE_COUTEAU.libre(oeil, q) then
		warn("[Couteau] refusé pour", joueur.Name, "-> mur entre les deux")
		return
	end
	coup.touche = true
	return infliger(fiche, cible, C.DEGATS, "corps", "Knife", q)
	end)()
	if not accepte and typeof(partie) == "Instance" then
		local m = partie:FindFirstAncestorOfClass("Model")
		if m and m ~= joueur.Character then
			R.Touche:FireClient(joueur, false, false, 0, nil, "Knife", m, (typeof(heureTouche) == "number" and heureTouche == heureTouche) and heureTouche or nil)
		end
	end
end)

local function recompenserKill(joueur, tete, serie, infos)
	local d = donnees[joueur]
	if not d then return 0 end
	-- (2026-12-11, mission LOBBY) en duel classé, les stats du mode normal (classements) ne bougent pas ; pièces et
	-- XP : LobbyCommun.ECO (plafonnés par partie, Economie.recompenseKill)
	if not LOBBY.CL.estServeurClasse then
		d.kills += 1
		if serie > d.meilleureSerie then d.meilleureSerie = serie end
	elseif type(d.classe) == "table" then
		-- stats du mode classé, à part
		d.classe.kills = (tonumber(d.classe.kills) or 0) + 1
		d.classe.serieMax = math.max(tonumber(d.classe.serieMax) or 0, serie)
	end
	return LOBBY.E.recompenseKill(joueur, tete, infos)
end

-- À LA MORT, L'ARME DISPARAÎT tout de suite (elle ne reste pas en l'air et ne tombe pas avec le corps)
local function figerArme(modele)
	local outil = modele and modele:FindFirstChildOfClass("Tool")
	if outil then outil:Destroy() end
end

local function ancienneArmeFigee(modele) -- (plus utilisé) ancienne version : copie ancrée en l'air puis fondu
	local DUREE_ARME_FIGEE = 3
	local outil = modele and modele:FindFirstChildOfClass("Tool")
	if not outil then return end
	outil.Archivable = true
	local ok, copieOutil = pcall(function() return outil:Clone() end)
	if not ok or not copieOutil then return end
	local copie = Instance.new("Model")
	copie.Name = "ArmeFigee"
	local parties = {}
	for _, d in ipairs(copieOutil:GetChildren()) do d.Parent = copie end
	copieOutil:Destroy()
	for _, d in ipairs(copie:GetDescendants()) do
		if d:IsA("LuaSourceContainer") or d:IsA("Sound") then
			d:Destroy()
		elseif d:IsA("BasePart") then
			d.Anchored = true
			d.CanCollide, d.CanQuery, d.CanTouch = false, false, false
			table.insert(parties, { p = d, t = d.Transparency })
		end
	end
	copie.Parent = workspace
	outil:Destroy()
	task.delay(DUREE_ARME_FIGEE, function()
		for i = 1, 10 do
			for _, x in ipairs(parties) do
				if x.p.Parent then x.p.Transparency = x.t + (1 - x.t) * i / 10 end
			end
			task.wait(0.04)
		end
		copie:Destroy()
	end)
end

-- FINISHER DU SKIN (demande du user 2026-12-06) : quand un JOUEUR tue au Sheriff avec une arme qui a un finisher
-- (Gaia = l'arme a des ailes « Wing_Left »), le corps est FIGÉ (toutes ses pièces ancrées : tout le monde voit la
-- même pose, rien ne tombe) et chaque client dessine l'effet (LocalScript Finishers). Les kills des bots : rien.
-- groupe « fantôme » : ne touche rien. Le Humanoid du corps remet CanCollide sur la tête et le torse chez les clients,
-- mais il ne touche pas au groupe de collision : on traverse vraiment le corps pendant l'animation.
local PhysicsService = game:GetService("PhysicsService")
local GROUPE_FANTOME = "ArenaFantome"
pcall(function()
	PhysicsService:RegisterCollisionGroup(GROUPE_FANTOME)
	for _, g in ipairs(PhysicsService:GetRegisteredCollisionGroups()) do
		PhysicsService:CollisionGroupSetCollidable(GROUPE_FANTOME, g.name, false)
	end
end)

-- (2026-12-10) groupe « ragdoll » : la COPIE du corps que le finisher « Ragdoll » fait tomber chez chaque client
-- (ReplicatedStorage.FinisherRagdoll) touche le décor, mais ni les persos, ni les rayons des tirs, ni lui-même.
pcall(function()
	PhysicsService:RegisterCollisionGroup("ArenaRagdoll")
	for _, g in ipairs({ "ArenaRagdoll", "ArenaPersos", "ArenaRayonTir", GROUPE_FANTOME }) do
		PhysicsService:CollisionGroupSetCollidable("ArenaRagdoll", g, false)
	end
	PhysicsService:CollisionGroupSetCollidable("ArenaRagdoll", "Default", true)
	PhysicsService:CollisionGroupSetCollidable("ArenaRagdoll", "ArenaGrillage", true)
end)

-- 2026-12-09 (demande du user : « un finisher à CHAQUE élimination, court, style RGX, qui ne bloque jamais ») : tout
-- kill d'un JOUEUR (Sheriff OU couteau) a son finisher, selon le skin de son Sheriff : Gaia (ailes « Wing_Left ») =
-- floraison de cristal (inchangée), sinon « RGX » = désintégration numérique à la couleur du skin (~0,85 s).
-- (2026-12-09 : aussi les kills au BARIL ; jamais si le corps est tombé hors de la map)
local function lancerFinisher(fiche)
	local att = fiche.derniereAttaque
	local tueur = att and att.par
	if not tueur or tueur == fiche or not att.tue or os.clock() - att.t > 1 then return end
	if att.arme ~= "Sheriff" and att.arme ~= "Knife" and att.arme ~= "Baril" then return end
	local nom, couleur
	if not tueur.joueur then
		-- (2026-12-10 soir, demande du user) un BOT qui tue (au Sheriff, au couteau ou au baril) : toujours le ragdoll
		-- des skins de base ; un vrai joueur garde le finisher de son arme (ci-dessous)
		nom = "Ragdoll"
	elseif att.arme == "Knife" then
		-- (2026-12-09) COUTEAU : son propre finisher, le même pour TOUS les couteaux (ragdoll figé puis coupe
		-- horizontale : ReplicatedStorage.FinisherCouteau), quel que soit le skin du Sheriff
		nom = "Couteau"
		-- (2026-12-11, le user) SAUF le couteau du bundle Hollyquill, et lui seul : sa « coupe givrée », la même coupe
		-- habillée comme le finisher de son Sheriff (FinisherHollyquill.demarrerCouteau)
		local sac = tueur.joueur:FindFirstChildOfClass("Backpack")
		local couteau = (tueur.modele and tueur.modele:FindFirstChild("Knife")) or (sac and sac:FindFirstChild("Knife"))
		-- (2026-12-31) et les couteaux à eux (SWITCHBACK...), « Couteau<Profil> » : la règle est dans ReplicatedStorage.Couteaux
		-- (« @<couleur> » : le finisher aux teintes de sa couleur, CouleursSkins.decoupe)
		if couteau then nom = LOBBY.Couteaux.nomFinisher(couteau) end
	else
		local outil = tueur.modele and tueur.modele:FindFirstChild("Sheriff")
		if not outil then
			local sac = tueur.joueur:FindFirstChildOfClass("Backpack")
			outil = sac and sac:FindFirstChild("Sheriff")
		end
		if not outil then return end
		-- (2026-12-10) d'abord le finisher écrit dans la fiche du skin (attribut « Finisher » de l'outil, ex. « Ragdoll »
		-- pour les skins simples) ; sinon l'ancienne détection par les pièces du modèle :
		-- (Water Gun = l'arme a un réservoir « Reservoir_Verre_G » : finisher « Eau », bulle d'eau qui éclate)
		nom = outil:GetAttribute("Finisher")
		if type(nom) ~= "string" or nom == "" then
			nom = outil:FindFirstChild("Wing_Left", true) and "Gaia" or (outil:FindFirstChild("Reservoir_Verre_G", true) and "Eau") or "RGX"
		end
		couleur = outil:GetAttribute("AccentRGX")
	end
	local modele = fiche.modele
	if not (modele and modele.Parent) then return end
	for _, d in ipairs(modele:GetDescendants()) do
		-- figé ET fantôme : le corps ne bloque plus personne (ni les balles) pendant l'animation, purement visuelle
		if d:IsA("BasePart") then
			d.Anchored = true
			d.CanCollide = false
			d.CanQuery = false
			d.CanTouch = false
			d.CollisionGroup = GROUPE_FANTOME
		end
	end
	local hrpT = tueur.modele and tueur.modele:FindFirstChild("HumanoidRootPart")
	-- (8e valeur : la série de kills du tueur, CE kill compris -> finisher spécial du Water Gun à partir de 5)
	-- (9e valeur, 2026-12-10 : l'arme du coup, "Sheriff" / "Knife" / "Baril" : le ragdoll pousse depuis le baril)
	R.Finisher:FireAllClients(nom, modele, att.point, hrpT and hrpT.Position or nil, att.tete == true,
		typeof(couleur) == "Color3" and couleur or nil, tueur.joueur, (tueur.serie or 0) + 1, att.arme)
	return nom
end

surMort = function(fiche)
	if fiche.mort then return end
	fiche.mort = true
	combattants[fiche.modele] = nil
	pcall(figerArme, fiche.modele)
	local finisherOk, finisher = pcall(lancerFinisher, fiche)
	if fiche.mannequin then
		-- MANNEQUIN (mode admin) : pas de score ni de kill feed, il réapparaît à la même place 2 s après
		local cf = fiche.mannequin
		task.delay(2, function()
			if fiche.modele then fiche.modele:Destroy() end
			if manche.etat == "Match" and not fiche.retire then creerMannequin(cf) end
		end)
		return
	end
	local enCours = manche.etat == "Match"
	local numero = manche.numero
	local sv = scores[fiche.cle]
	if sv and enCours then sv.morts += 1 end
	if sv then sv.serie = 0 end -- mort : sa série de kills s'arrête
	if fiche.joueur and donnees[fiche.joueur] then
		donnees[fiche.joueur].morts += 1
		if enCours then LOBBY.SK.perdre(fiche.joueur) end -- (2026-12-22) la série cumulée s'arrête (elle peut se restaurer)
	end
	if fiche.joueur then LOBBY.ST.mort(fiche.joueur, fiche.derniereAttaque) end

	local att = fiche.derniereAttaque
	local tueur = att and att.par
	if tueur == fiche or (att and os.clock() - att.t > 10) then tueur = nil end
	-- (2026-12-09) la VRAIE cause affichée : l'arme du coup qui a tué ("Sheriff", "Knife", "Baril") ; si la mort vient
	-- d'ailleurs juste après un coup (tombé dans le vide, sorti de la map), le kill reste au dernier attaquant, cause "Vide"
	local cause = att and (att.tue and att.arme or "Vide") or nil
	-- (2026-12-09) kill au couteau AVEC son finisher (coupe horizontale) : « KnifeFinisher » (icône du couteau + trait
	-- de coupe) ; sans finisher (le tueur est un bot...) : « Knife », l'élimination classique au couteau
	-- (2026-12-24 : aussi « CouteauHollyquill@<couleur> »)
	if cause == "Knife" and finisherOk and type(finisher) == "string" and finisher:sub(1, 7) == "Couteau" then cause = "KnifeFinisher" end
	local serieVue = 0
	if tueur and enCours then
		local sk = scores[tueur.cle]
		if sk then
			sk.kills += 1
			sk.tKill = os.clock() -- égalité à la fin : devant, celui qui a atteint ce score le premier
		end
		tueur.serie = (tueur.serie or 0) + 1
		-- (2026-12-22) série MONTRÉE : la cumulée de partie en partie pour un joueur, celle de la vie pour un bot
		serieVue = tueur.joueur and LOBBY.SK.kill(tueur.joueur, tueur.serie) or tueur.serie
		if sk then
			sk.serie = serieVue
			sk.meilleure = math.max(sk.meilleure or 0, serieVue) -- (2026-12-18) meilleure série du match (cinématique de fin)
		end
		if tueur.joueur then
			tueur.joueur:SetAttribute("Serie", tueur.serie)
			LOBBY.ST.kill(tueur.joueur)
			local dt = donnees[tueur.joueur]
			if dt then
				-- KILLS À VIE de l'arme (2026-12-09) : chaque kill AU SHERIFF compte pour la famille de son skin (l'écran du
				-- RGX l'affiche) ; sauvegardé, jamais remis à 0 (ni à la mort, ni en fin de partie)
				if cause == "Sheriff" then
					local sh = tueur.modele and tueur.modele:FindFirstChild("Sheriff")
					if not sh then
						local sac = tueur.joueur:FindFirstChildOfClass("Backpack")
						sh = sac and sac:FindFirstChild("Sheriff")
					end
					local fam = familleSkin((sh and sh:GetAttribute("Skin")) or dt.skin)
					dt.killsArmes[fam] = (dt.killsArmes[fam] or 0) + 1
					tueur.joueur:SetAttribute("KillsArmes", HttpService:JSONEncode(dt.killsArmes))
				end
				sauvegarderAsync(tueur.joueur)
			end
			-- (2026-12-23) infos des quêtes : l'arme du coup, en glissade ou non, kills sans mourir (tueur.serie, pas la cumulée)
			local gain = recompenserKill(tueur.joueur, att.tete, serieVue, { couteau = att.arme == "Knife",
				glisse = tueur.modele ~= nil and tueur.modele:GetAttribute("Glisse") == true, serie = tueur.serie })
			local ls = tueur.joueur:FindFirstChild("leaderstats")
			local kv = ls and ls:FindFirstChild("Kills")
			if kv and sk then kv.Value = sk.kills end
			-- 6e valeur = position du corps de la victime : les pièces gagnées en jaillissent (côté client)
			local hrpV = fiche.modele and fiche.modele:FindFirstChild("HumanoidRootPart")
			R.Kill:FireClient(tueur.joueur, fiche.nom, att.tete, gain, tueur.serie, hrpV and hrpV.Position or nil, serieVue)
		end
		if not tueur.mort and tueur.humanoid and tueur.humanoid.Health > 0 then
			tueur.humanoid.Health = math.min(tueur.humanoid.MaxHealth, tueur.humanoid.Health + CONFIG.SOIN_KILL)
		end
		local s = tueur.serie
		-- (2026-12-07 / 12-08, le user : plus de message de série en haut, ni de « X ENDED Y'S STREAK »)
	end
	if enCours then
		-- 5e valeur = série du tueur (flamme « xN » à côté de son nom dans le fil des kills)
		R.KillFeed:FireAllClients(tueur and tueur.nom or nil, fiche.nom, cause, (tueur and att.tete) or false, serieVue)
		-- (2026-12-11) CHAT DES BOTS : prévient ServerScriptService.ChatBots de ce kill (les bots y réagissent parfois)
		local evtChat = ServerStorage:FindFirstChild("ArenaEvenements")
		if evtChat then
			evtChat:Fire("Kill", {
				tueur = tueur and tueur.nom or nil, tueurBot = tueur ~= nil and tueur.bot ~= nil,
				victime = fiche.nom, victimeBot = fiche.bot ~= nil, cause = cause, tete = (tueur and att.tete) or false,
				serie = tueur and tueur.serie or 0, finisher = finisherOk and finisher or nil,
			})
		end
	end
	if fiche.joueur then
		local hrpT = tueur and tueur.modele:FindFirstChild("HumanoidRootPart")
		R.Mort:FireClient(fiche.joueur, tueur and tueur.nom or nil, CONFIG.REAPPARITION, hrpT and hrpT.Position or nil,
			tueur and tueur.humanoid and math.ceil(tueur.humanoid.Health) or nil, tueur and tueur.modele or nil)
	end
	publierScores()
	if enCours and tueur then
		local sk = scores[tueur.cle]
		if sk and CONFIG.KILLS_VICTOIRE > 0 and sk.kills >= CONFIG.KILLS_VICTOIRE then task.defer(finirMatch) end
	end
	if fiche.bot then
		task.delay(CONFIG.REAPPARITION_BOT, function()
			if fiche.modele then fiche.modele:Destroy() end
			if manche.etat == "Match" and manche.numero == numero and not fiche.bot.retire then apparaitreBot(fiche.bot) end
		end)
	end
end

-- dernier moment où chaque joueur a touché une touche (détection AFK, voir R.Actif)
local dernierActif = {}
-- spawns pris il y a moins de 3 s : deux persos qui réapparaissent en même temps ne prennent pas le même
local spawnsRecents = {}

-- 2026-12-07 (le user : « je ne veux pas spawn au même endroit qu'un bot ou qu'un joueur ») : on prend le spawn le
-- plus loin de TOUS les persos (joueurs et bots, vivants ou au sol) et des spawns qui viennent d'être pris ;
-- au hasard entre les 2 meilleurs seulement s'ils sont vraiment libres (> CONFIG.SPAWN_LIBRE)
local function choisirSpawn()
	local carte = manche.carte
	if not carte then return CFrame.new(CONFIG.PARC + Vector3.new(0, 4, 0)) end
	local now = os.clock()
	local occupes = {}
	for m in pairs(combattants) do
		local r = m:FindFirstChild("HumanoidRootPart")
		if r then table.insert(occupes, r.Position) end
	end
	for _, j in ipairs(Players:GetPlayers()) do
		local r = j.Character and j.Character:FindFirstChild("HumanoidRootPart")
		if r and j:GetAttribute("EnArene") then table.insert(occupes, r.Position) end
	end
	for i = #spawnsRecents, 1, -1 do
		if now - spawnsRecents[i].t < 3 then table.insert(occupes, spawnsRecents[i].pos) else table.remove(spawnsRecents, i) end
	end
	local candidats = {}
	for _, pos in ipairs(carte.spawns) do
		local mini = math.huge
		for _, o in ipairs(occupes) do mini = math.min(mini, (o - pos).Magnitude) end
		table.insert(candidats, { pos = pos, d = mini })
	end
	table.sort(candidats, function(a, b) return a.d > b.d end)
	local libres = 0
	for _, k in ipairs(candidats) do if k.d >= CONFIG.SPAWN_LIBRE then libres += 1 end end
	local c = candidats[math.random(1, math.clamp(libres, 1, 2))]
	table.insert(spawnsRecents, { pos = c.pos, t = now })
	local centre = Vector3.new(carte.origine.X, c.pos.Y, carte.origine.Z)
	if (centre - c.pos).Magnitude < 1 then return CFrame.new(c.pos) end
	return CFrame.lookAt(c.pos, centre)
end

---------------------------------------------------------------------------
-- APPARITION DES JOUEURS (menu ou match)
---------------------------------------------------------------------------
local function donnerArmes(joueur, perso)
	local d = donnees[joueur]
	local id = d and d.skin or CONFIG.SKIN_DEPART
	local sac = joueur:FindFirstChildOfClass("Backpack")
	if not sac then return end
	sac:ClearAllChildren()
	for _, o in ipairs(perso:GetChildren()) do
		if o:IsA("Tool") then o:Destroy() end
	end
	local arme = cloneArme("Sheriff", id)
	-- (2026-12-11, mission LOBBY) le couteau se choisit à part dans l'INVENTORY (Classic, couteaux assortis, couteaux seuls)
	local idCouteau = LOBBY.E.couteauModele(joueur, d)
	-- (2026-12-23) couleur d'un bundle (Hollyquill) : son couteau, s'il est équipé aussi, prend la même couleur
	if LOBBY.Couleurs.est(id) and LOBBY.Couleurs.base(id) == idCouteau then idCouteau = id end
	local cou = cloneArme("Knife", idCouteau)
	LOBBY.E.decorerArmes(joueur, d, arme, cou)
	arme.Parent = sac
	cou.Parent = sac
	local hum = perso:FindFirstChildOfClass("Humanoid")
	if hum then hum:EquipTool(arme) end
end

local function faireApparaitre(joueur)
	if not joueur.Parent then return end
	local enArene = manche.etat == "Match" and manche.carte ~= nil and joueur:GetAttribute("Pret") == true
	-- (2026-12-13, LOBBY v5, bug du réticule) ENTRÉE depuis le lobby : « EntreeArene » dit au client que le perso du match
	-- n'existe pas encore (chargement de la zone + LoadCharacter : jusqu'à quelques secondes en ligne). Le client ne prend
	-- la vue FPS, le HUD et le réticule qu'une fois le NOUVEAU perso placé (avant : il les prenait sur l'ancien perso du
	-- lobby, encore lancé dans la chambre du portail par la glissade). Pas pour une réapparition dans le match (mort).
	local entree = enArene and joueur:GetAttribute("EnArene") ~= true
	-- (2026-12-23) à chaque apparition : une attente de chargement plus ancienne du même joueur est abandonnée
	local passage = LOBBY.EM.actif and LOBBY.EM.nouveau(joueur, entree and manche.carte or nil) or nil
	joueur:SetAttribute("EntreeArene", entree or nil)
	joueur:SetAttribute("EnArene", enArene)
	if enArene then dernierActif[joueur] = os.clock() end
	-- (2026-12-23, demande du user) la map et les bots chargent chez lui AVANT qu'il soit placé (il attend au lobby, derrière
	-- l'écran d'entrée). Le match a pu finir, ou lui repartir au lobby, pendant ce temps : on refait alors le bon choix.
	if entree and passage then
		if not LOBBY.EM.attendre(joueur, passage) then return end
		if manche.etat ~= "Match" or manche.carte == nil or joueur:GetAttribute("Pret") ~= true then return faireApparaitre(joueur) end
		dernierActif[joueur] = os.clock()
	end
	-- (2026-12-11, mission LOBBY) hors match : dans le LOBBY où l'on marche (LobbyMonde) s'il est installé
	local cfLobby = (not enArene) and LOBBY.M.apparition() or nil
	local cf = enArene and choisirSpawn() or cfLobby or CFrame.new(CONFIG.PARC + Vector3.new(math.random(-30, 30), 4, math.random(-30, 30)))
	if workspace.StreamingEnabled then
		pcall(function() joueur:RequestStreamAroundAsync(cf.Position, 5) end)
	end
	joueur:LoadCharacter()
	local perso = joueur.Character
	local hrp = perso and perso:WaitForChild("HumanoidRootPart", 5)
	if not hrp then
		if joueur.Parent then joueur:SetAttribute("EntreeArene", nil) end
		return
	end
	perso:PivotTo(cf)
	if enArene then
		enregistrer(perso, { joueur = joueur, nom = joueur.DisplayName, cle = "J" .. joueur.UserId,
			protection = passage and entree and CONFIG.PROTECTION + LOBBY.EM.REGLAGES.PROTECTION_PLUS or nil })
		donnerArmes(joueur, perso)
		joueur:SetAttribute("EntreeArene", nil) -- (v5) le perso du match est placé et armé : le client prend la main
		if passage then LOBBY.EM.place(joueur, passage) end
		LOBBY.E.entreeArene(joueur) -- (2026-12-11) sa présence dans le match compte (récompenses de fin)
	elseif not cfLobby then
		hrp.Anchored = true
	end
	LOBBY.ST.apparu(joueur, enArene, entree)
end

---------------------------------------------------------------------------
-- BOTS
---------------------------------------------------------------------------
-- (plus d'anim « assis » pour la glissade : la pose de glissade est dessinée par chaque client, voir PosesPersos)
-- coupe = le coup d'outil R15 de Roblox (« toolslash » de l'Animate par défaut) : le bot qui frappe au couteau
local ANIMS_BOT = { idle = "rbxassetid://507766666", course = "rbxassetid://507767714", arme = "rbxassetid://507768375", coupe = "rbxassetid://522635514" }

-- BOTS « COMME DE VRAIS JOUEURS » :
--  * skin de DÉBUT de Roblox (cheveux bacon, coupes et vêtements de départ), tous de la même taille ;
--    glissades et sauts comme un joueur (voir glisserBot)
--  * pseudo généré au hasard dans le style des pseudos Roblox ordinaires (prénom + chiffres, deux mots collés,
--    « itz », un « _ »…), jamais deux fois le même dans une partie, jamais le nom d'un joueur présent
--  * plus de « [BOT] » au-dessus de la tête ni de « (bot) » dans les scores
local PRENOMS = {
	"maya", "leo", "ava", "noah", "zoe", "liam", "ella", "lucas", "mia", "owen", "lily", "aiden", "chloe", "ryan",
	"nora", "caleb", "ruby", "jaden", "isla", "mason", "sofia", "dylan", "hazel", "kai", "aria", "eli", "finn",
	"ivy", "theo", "max", "sam", "alex", "jordan", "tyler", "emma", "jake", "ben", "kayla", "nico", "adam",
	"sara", "milo", "jade", "evan", "lena", "oscar", "nina", "hugo", "rosa", "felix", "tess", "marco", "lola",
}
local MOTS = {
	"mochi", "boba", "kiwi", "mango", "pixel", "cloud", "frost", "sunny", "maple", "olive", "waffle", "noodle",
	"pebble", "toast", "cookie", "peach", "honey", "comet", "orbit", "lemon", "berry", "cocoa", "ziggy", "bubble",
	"velvet", "cosmo", "jelly", "panda", "otter", "koala", "bean", "sprout", "cactus", "marble", "coral", "misty",
	"breeze", "nugget", "dino", "rocket", "biscuit", "muffin", "pickle", "taco", "sushi", "latte", "mint", "plum",
	"cherry", "melon", "lychee", "tofu", "sky", "moon", "star", "river", "willow", "ember", "frog", "duck", "bunny",
}
local function majuscule(m) return string.upper(string.sub(m, 1, 1)) .. string.sub(m, 2) end
local function chiffres(nmin, nmax)
	local s = ""
	for _ = 1, math.random(nmin, nmax) do s ..= tostring(math.random(0, 9)) end
	return s
end
local function au(t) return t[math.random(1, #t)] end
local MODELES_PSEUDO = {
	function() return au(PRENOMS) .. chiffres(2, 4) end,                          -- maya2093
	function() return majuscule(au(PRENOMS)) .. chiffres(1, 3) end,               -- Leo07
	function() return majuscule(au(MOTS)) .. majuscule(au(MOTS)) end,             -- MochiCloud
	function() return au(MOTS) .. au(MOTS) .. chiffres(0, 2) end,                 -- kiwiboba4
	function() return au(PRENOMS) .. "_" .. au(MOTS) end,                         -- leo_pebble
	function() return au(MOTS) .. "_" .. chiffres(2, 3) end,                      -- frost_772
	function() return "itz" .. majuscule(au(PRENOMS)) .. chiffres(0, 2) end,      -- itzAva12
	function() return "x" .. majuscule(au(PRENOMS)) .. "x" .. chiffres(0, 2) end, -- xNorax
	function() return majuscule(au(PRENOMS)) .. majuscule(au(MOTS)) end,          -- MiloMango
	function() return au(MOTS) .. au(PRENOMS) .. chiffres(2, 2) end,              -- honeyeli09
	function()                                                                    -- Mxrcus, jadennn
		local p = au(PRENOMS)
		if math.random() < 0.5 then
			local i = string.find(p, "[aeiou]", 2)
			if i then p = string.sub(p, 1, i - 1) .. "x" .. string.sub(p, i + 1) end
			return majuscule(p)
		end
		return p .. string.rep(string.sub(p, -1), math.random(2, 3))
	end,
}
local function genererPseudo(pris)
	for _ = 1, 50 do
		local n = au(MODELES_PSEUDO)()
		if #n >= 3 and #n <= 20 and not pris[string.lower(n)] then return n end
	end
	return au(PRENOMS) .. chiffres(4, 4)
end

-- LOOKS DES BOTS : les skins de DÉBUT de Roblox (cheveux bacon, chignon, coupes de base, vêtements de départ),
-- corps de base en blocs et TOUS À LA MÊME TAILLE (échelles par défaut, pas de morphologie de compte).
local CHEVEUX_DEPART = {
	63690008,   -- cheveux de pote (« bacon hair »)
	63690008,   -- (deux fois : c'est le plus connu)
	62724852,   -- chignon châtain
	451220849,  -- chignon lavande
	376548738,  -- coupe de charme brune
	451221329,  -- cheveux bleu pur
	376526888,  -- cheveux blonds lissés
	376524487,  -- cheveux blonds en épi
	62234425,   -- cheveux bruns
}
local TENUES_DEPART = { -- { haut, bas } : vêtements de départ ; { 0, 0 } = sans vêtements (couleurs « noob »)
	{ 144076358, 144076760 }, -- t-shirt rayé + veste en jean / jean vert foncé
	{ 382538059, 382537569 }, -- maillot vert / jean noir
	{ 398633584, 398635338 }, -- veste en jean à capuche / pantalon de skateur
	{ 398635081, 382537569 }, -- chemise écossaise bleue / jean noir
	{ 0, 0 },
}

-- pris = pseudos déjà utilisés (en minuscules) ; avatarsPris = avatars déjà donnés à un bot de cette partie
local function creerIdentiteBot(i, pris, avatarsPris)
	local peaux = { Color3.fromRGB(234, 184, 146), Color3.fromRGB(204, 142, 105), Color3.fromRGB(160, 105, 70), Color3.fromRGB(110, 70, 45) }
	local hauts = { Color3.fromRGB(40, 44, 52), Color3.fromRGB(70, 80, 60), Color3.fromRGB(120, 40, 40), Color3.fromRGB(40, 70, 120), Color3.fromRGB(200, 200, 205) }
	-- (2026-12-10 soir, demande du user) skin du bot : tiré au sort à CHAQUE partie (« roulette ») parmi les skins de
	-- BASE (profil « Basique », jamais un camo) ; avant : le skin de départ pour tous les bots
	local basiques = {}
	for _, s in ipairs(SKINS) do
		-- (2026-12-13, LOBBY v5) ni une couleur de skin (une future couleur d'un skin de base garderait son profil « Basique »)
		if s.profil == "Basique" and not s.camo and not LOBBY.C.estCouleur(s.id) then table.insert(basiques, s.id) end
	end
	return {
		cle = "B" .. i,
		nom = genererPseudo(pris),
		cheveux = CHEVEUX_DEPART[math.random(1, #CHEVEUX_DEPART)],
		tenue = TENUES_DEPART[math.random(1, #TENUES_DEPART)],
		peau = peaux[math.random(1, #peaux)],
		haut = hauts[math.random(1, #hauts)],
		bas = Color3.fromRGB(math.random(30, 70), math.random(30, 60), math.random(30, 60)),
		skin = #basiques > 0 and basiques[math.random(1, #basiques)] or CONFIG.SKIN_DEPART,
	}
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

apparaitreBot = function(id)
	-- FLUIDITÉ (2026-12-06) : l'avatar n'est construit qu'à la PREMIÈRE apparition de ce bot ; ensuite on COPIE ce modèle.
	-- Construire un avatar (CreateHumanoidModelFromDescription) bloquait le serveur ~15 ms d'un coup à chaque
	-- réapparition : tous les persos sautaient un peu chez tout le monde.
	local modele
	if id.modeleBase then
		modele = id.modeleBase:Clone()
	else
		-- skin de départ : corps de base, échelles par défaut (tous la même taille), cheveux + tenue de départ
		local desc = Instance.new("HumanoidDescription")
		desc.HeightScale, desc.WidthScale, desc.DepthScale, desc.HeadScale = 1, 1, 1, 1
		desc.BodyTypeScale, desc.ProportionScale = 0, 0
		desc.HairAccessory = tostring(id.cheveux or 63690008)
		local tenue = id.tenue or TENUES_DEPART[1]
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
		local ok, m = pcall(function() return Players:CreateHumanoidModelFromDescription(desc, Enum.HumanoidRigType.R15) end)
		if not ok or not m then
			warn("[SIX SHOTS] Bot impossible à créer : " .. tostring(m))
			return
		end
		local animate = m:FindFirstChild("Animate")
		if animate then animate:Destroy() end
		id.modeleBase = m:Clone() -- modèle neuf gardé hors du jeu pour les réapparitions de ce bot
		modele = m
	end
	if manche.etat ~= "Match" or id.retire then modele:Destroy() return end -- (retire : il a laissé sa place à un joueur)
	modele.Name = id.nom
	local hum = modele:FindFirstChildOfClass("Humanoid")
	local hrp = modele:FindFirstChild("HumanoidRootPart")
	hum.DisplayName = id.nom
	hum.MaxHealth = CONFIG.PV
	hum.Health = CONFIG.PV
	hum.WalkSpeed = CONFIG.BOT.VITESSE
	local animate = modele:FindFirstChild("Animate")
	if animate then animate:Destroy() end
	modele:PivotTo(choisirSpawn())
	-- (2026-12-19) le bot arrive d'un bloc chez les joueurs (pas de pièces qui arrivent une à une : il semblait figé)
	pcall(function() modele.ModelStreamingMode = Enum.ModelStreamingMode.Atomic end)
	modele.Parent = dossierBots
	hum:EquipTool(cloneArme("Sheriff", id.skin))
	ZONE_COUTEAU.auServeur(modele) -- (après l'arme : EquipTool efface ce réglage)

	-- le corps est tourné par cet AlignOrientation, vers un angle LISSÉ à chaque image (piloterBot)
	local att = nouveau("Attachment", { Name = "ArenaVisee" }, hrp)
	local ao = nouveau("AlignOrientation", {
		Mode = Enum.OrientationAlignmentMode.OneAttachment, Attachment0 = att,
		MaxTorque = math.huge, Responsiveness = 60, Enabled = false,
	}, hrp)
	hum.AutoRotate = false

	local fiche = enregistrer(modele, { bot = id, nom = id.nom, cle = id.cle })
	fiche.ia = { prochainChoix = 0, prochainTir = os.clock() + 1, prochainPas = 0, prochainCouteau = 0, finDestination = 0, bloque = 0, errance = 0, ao = ao,
		cote = math.random() < 0.5 and 1 or -1, finStrafe = 0, intention = Vector3.zero, dirLisse = Vector3.zero }
	local animator = hum:FindFirstChildOfClass("Animator") or nouveau("Animator", {}, hum)
	fiche.anims = {
		idle = chargerAnim(animator, ANIMS_BOT.idle, Enum.AnimationPriority.Idle),
		course = chargerAnim(animator, ANIMS_BOT.course, Enum.AnimationPriority.Movement),
		arme = chargerAnim(animator, ANIMS_BOT.arme, Enum.AnimationPriority.Action),
		coupe = chargerAnim(animator, ANIMS_BOT.coupe, Enum.AnimationPriority.Action2),
	}
	if fiche.anims.idle then fiche.anims.idle:Play() end
	if fiche.anims.arme then fiche.anims.arme:Play() end
end

-- MANNEQUINS D'ENTRAÎNEMENT (mode admin, F3) : persos immobiles qui encaissent les tirs et les coups de couteau
-- comme un vrai joueur (mêmes hitbox, mêmes dégâts, barre de vie), sans compter dans les scores ; les bots les ignorent.
local mannequins = {}
local nbMannequins = 0
creerMannequin = function(sol, protege)
	local desc = Instance.new("HumanoidDescription")
	local peau = Color3.fromRGB(205, 205, 210)
	desc.HeadColor, desc.LeftArmColor, desc.RightArmColor = peau, peau, peau
	desc.TorsoColor = Color3.fromRGB(215, 70, 60)
	desc.LeftLegColor, desc.RightLegColor = Color3.fromRGB(60, 60, 70), Color3.fromRGB(60, 60, 70)
	local ok, modele = pcall(function() return Players:CreateHumanoidModelFromDescription(desc, Enum.HumanoidRigType.R15) end)
	if not ok or not modele then return end
	nbMannequins += 1
	modele.Name = "Dummy"
	modele:SetAttribute("Mannequin", true)
	local hum = modele:FindFirstChildOfClass("Humanoid")
	local hrp = modele:FindFirstChild("HumanoidRootPart")
	hum.DisplayName = protege and "SHIELDED DUMMY" or "DUMMY"
	hum.MaxHealth = CONFIG.PV
	hum.Health = CONFIG.PV
	hum.WalkSpeed = 0
	hum.JumpPower = 0
	local animate = modele:FindFirstChild("Animate")
	if animate then animate:Destroy() end
	modele:PivotTo(sol + Vector3.new(0, hum.HipHeight + hrp.Size.Y / 2, 0))
	hrp.Anchored = true
	modele.Parent = dossierBots
	local fiche = enregistrer(modele, { mannequin = sol, protege = protege, nom = protege and "Shielded Dummy" or "Dummy", cle = "mannequin" .. nbMannequins })
	table.insert(mannequins, fiche)
end

-- (2026-12-12, LOBBY v4) MANNEQUIN DE LA VITRINE D'ARMES du lobby (ClientLobby/Vitrine.lua) : un R15 aux couleurs des
-- mannequins d'entraînement, rangé dans ReplicatedStorage.MannequinVitrine ; chaque client le COPIE (copie locale)
-- pour y jouer les finishers de démonstration. Construit une fois, au démarrage, sans rien bloquer.
task.spawn(function()
	if ReplicatedStorage:FindFirstChild("MannequinVitrine") then return end
	local desc = Instance.new("HumanoidDescription")
	local peau = Color3.fromRGB(205, 205, 210)
	desc.HeadColor, desc.LeftArmColor, desc.RightArmColor = peau, peau, peau
	desc.TorsoColor = Color3.fromRGB(215, 70, 60)
	desc.LeftLegColor, desc.RightLegColor = Color3.fromRGB(60, 60, 70), Color3.fromRGB(60, 60, 70)
	local ok, m = pcall(function() return Players:CreateHumanoidModelFromDescription(desc, Enum.HumanoidRigType.R15) end)
	if not ok or not m then
		warn("[SIX SHOTS] Mannequin de la vitrine impossible à créer : " .. tostring(m))
		return
	end
	local animate = m:FindFirstChild("Animate")
	if animate then animate:Destroy() end
	for _, d in ipairs(m:GetDescendants()) do
		if d:IsA("BasePart") then d.Anchored = true end
	end
	m.Name = "MannequinVitrine"
	m.Parent = ReplicatedStorage
end)

R.AdminTest.OnServerEvent:Connect(function(joueur, action, regard)
	-- (2026-12-11) MODE TESTEUR : le choix de la map est ouvert à tous (le reste reste admin)
	if not estAdmin(joueur) and not (CONFIG.MODE_TESTEUR and action == "choisirCarte") then return end
	if action == "pause" then
		ReplicatedStorage:SetAttribute("BotsEnPause", not ReplicatedStorage:GetAttribute("BotsEnPause"))
	elseif action == "debug" then
		joueur:SetAttribute("DebugBalles", not joueur:GetAttribute("DebugBalles"))
	elseif action == "ralenti" then
		ReplicatedStorage:SetAttribute("TempsBalles", (ReplicatedStorage:GetAttribute("TempsBalles") or 1) < 1 and 1 or 0.1)
	elseif action == "choisirCarte" and type(regard) == "string" and CARTE_PAR_ID[regard] then
		-- (2026-12-10) sélection admin : pendant le vote, cette map est jouée tout de suite (la boucle du vote la lit)
		if manche.etat == "Vote" and not CARTE_PAR_ID[regard].indisponible then
			manche.choixAdmin = CARTE_PAR_ID[regard]
		end
	elseif action == "lumiereCarte" and type(regard) == "string" and CARTE_PAR_ID[regard] then
		-- (2026-12-10) admin : poser la lumière d'une map (photos des aperçus du vote, même rendu qu'en match)
		appliquerLumiere(CARTE_PAR_ID[regard].lumiere)
	elseif action == "retirer" then
		for _, f in ipairs(mannequins) do
			f.retire = true
			combattants[f.modele] = nil
			if f.modele then f.modele:Destroy() end
		end
		mannequins = {}
	elseif (action == "mannequin" or action == "mannequinProtege") and manche.etat == "Match" and typeof(regard) == "Vector3" and regard.Magnitude > 0.5 then
		local perso = joueur.Character
		local tete = perso and perso:FindFirstChild("Head")
		if not tete then return end
		local dir = regard.Unit
		-- là où on vise (au plus 80 studs), un peu en retrait d'un mur, puis posé au sol
		local res = workspace:Raycast(tete.Position, dir * 80, paramsCarte)
		local pos = res and (res.Position - dir * 1.5) or (tete.Position + dir * 25)
		local sol = workspace:Raycast(pos + Vector3.new(0, 3, 0), Vector3.new(0, -80, 0), paramsCarte)
		local p = sol and sol.Position or pos
		local face = Vector3.new(tete.Position.X, p.Y, tete.Position.Z)
		creerMannequin((face - p).Magnitude > 0.1 and CFrame.lookAt(p, face) or CFrame.new(p), action == "mannequinProtege")
	end
end)

local function voit(fiche, cible)
	local t1 = fiche.modele:FindFirstChild("Head")
	local t2 = cible.modele:FindFirstChild("Head")
	if not t1 or not t2 then return false end
	return ligneLibre(t1.Position, t2.Position)
end

local function chercherCible(fiche, hrp)
	local meilleur, score = nil, math.huge
	for m, c in pairs(combattants) do
		if c ~= fiche and not c.mort and not c.mannequin then
			local r = m:FindFirstChild("HumanoidRootPart")
			if r then
				local d = (r.Position - hrp.Position).Magnitude
				if d <= CONFIG.BOT.VUE then
					local s = d
					if not voit(fiche, c) then s += 120 end
					if s < score then meilleur, score = c, s end
				end
			end
		end
	end
	return meilleur
end

-- CIBLE QUI BOUGE VITE = PLUS DURE À TOUCHER POUR UN BOT (demande du user 2026-12-06 : « quand je saute sur un
-- bumper, je slide... le bot galère plus à me tuer »). Renvoie un multiplicateur de précision (1 = normal) :
--  * vitesse au-dessus de la marche (21) : glissade (~44 au départ), slide-jump, vol de jump pad -> jusqu'à x0,35
--  * en l'air (saut, bumper, chute) : x0,6
--  * en glissade : x0,7 en plus
-- Tout se cumule : en plein vol de bumper ou en slide-jump, le bot ne touche presque plus.
local BOT_CIBLE_MOBILE = { VITESSE_NORMALE = 23, VITESSE_MAX = 45, MIN_VITESSE = 0.35, EN_L_AIR = 0.6, GLISSE = 0.7 }
local function malusCibleMobile(cible)
	local hrp = cible.modele and cible.modele:FindFirstChild("HumanoidRootPart")
	if not hrp then return 1 end
	local M = BOT_CIBLE_MOBILE
	local v = hrp.AssemblyLinearVelocity
	local vit = Vector3.new(v.X, 0, v.Z).Magnitude
	local k = (vit - M.VITESSE_NORMALE) / (M.VITESSE_MAX - M.VITESSE_NORMALE)
	local malus = 1 - (1 - M.MIN_VITESSE) * math.clamp(k, 0, 1)
	local hum = cible.humanoid
	if hum and hum.FloorMaterial == Enum.Material.Air and math.abs(v.Y) > 4 then malus *= M.EN_L_AIR end
	if cible.modele:GetAttribute("Glisse") then malus *= M.GLISSE end
	return malus
end

local function tirBot(fiche, cible, dist)
	local e = etatArme[fiche.cle]
	if not e or e.rechargeFin then return end
	if e.balles <= 0 then lancerRecharge(fiche) return end
	local tete = fiche.modele:FindFirstChild("Head")
	local malus = malusCibleMobile(cible)
	local visee = (not cible.debutant and math.random() < CONFIG.BOT.TETE * malus and cible.modele:FindFirstChild("Head"))
		or cible.modele:FindFirstChild("UpperTorso") or cible.modele:FindFirstChild("HumanoidRootPart")
	if not tete or not visee then return end
	-- 2026-12-07 (le user : « les bots ne doivent pas me tuer à travers les structures ») : il faut une ligne LIBRE
	-- entre SA tête et le point visé, et la balle part de sa tête (avant : 1,5 stud devant -> de l'autre côté du mur
	-- quand le bot y était collé). Ses balles ne traversent pas et ne ricochent pas (voir lancerBalle).
	if not ligneLibre(tete.Position, visee.Position) then return end
	local origine = tete.Position
	-- la précision tombe avec la distance : presque nulle au bout de sa portée (CONFIG.BOT.PORTEE)
	local chance = math.clamp(CONFIG.BOT.PRECISION * (1.25 - dist / CONFIG.BOT.PORTEE), 0.03, 0.7) * malus
	if cible.debutant then chance = LOBBY.DB.chance(cible, dist, malus) end -- (2026-12-27) un de ses tout premiers matchs
	local point = visee.Position
	if math.random() > chance then
		if cible.debutant then
			point = LOBBY.DB.aCote(origine, point)
		else
			local ecart = Vector3.new(math.random() - 0.5, math.random() - 0.5, math.random() - 0.5)
			if ecart.Magnitude < 0.01 then ecart = Vector3.new(1, 0, 0) end
			point += ecart.Unit * (2.5 + math.random() * 3)
		end
	end
	e.balles -= 1
	e.dernierTir = os.clock()
	if cible.debutant then cible.dernierTirBot = os.clock() end
	enleverProtection(fiche)
	lancerBalle(fiche, origine, point - origine, nil)
	if e.balles <= 0 then lancerRecharge(fiche) end
end

local function destinationAuHasard(etat, now)
	local carte = manche.carte
	if not carte then return end
	etat.destination = carte.spawns[math.random(1, #carte.spawns)]
	etat.finDestination = now + 10
end

-- DÉPLACEMENT DES BOTS (refait le 2026-12-06, demande du user : « plus prévisibles et moins saccadés ») :
--  * l'IA (toutes les 0,15 s) choisit seulement une INTENTION : la direction où il veut aller, et où il regarde ;
--  * le déplacement est piloté à CHAQUE IMAGE (piloterBot) : la direction suit l'intention avec une accélération
--    limitée (de gauche à droite, il freine puis repart en ~0,3 s, comme un joueur ; avant : demi-tour instantané
--    à pleine vitesse) et le corps tourne à vitesse limitée vers la cible (avant : il pivotait d'un coup) ;
--  * en combat, il se décale en RYTHME régulier (gauche ~1 s, droite ~1 s...) qu'on peut lire et anticiper ;
--    une glissade part toujours dans le sens où il court déjà (plus de glissade à contresens).
-- ACCEL = suivi de la direction (par seconde) ; TOURNE = rotation max du corps (radians/s) ;
-- LISSAGE_TOURNE = douceur de la rotation ; STRAFE = durée d'un décalage d'un côté (min, max, secondes)
local BOT_MVT = { ACCEL = 7, TOURNE = 9, LISSAGE_TOURNE = 12, STRAFE = { 0.85, 1.25 } }

-- GLISSADE DES BOTS (comme le joueur) : départ rapide qui ralentit, perso plus bas ; parfois un slide-jump.
-- La POSE de glissade et ses effets (poussière, étincelles, traînée, son) sont dessinés par CHAQUE client
-- (script PosesPersos) : le serveur met juste l'attribut « Glisse » sur le perso -> fluide chez tout le monde.
-- MONTEE = la vitesse monte en douceur jusqu'à DEPART sur ces secondes (plus de bond d'une image à l'autre)
-- BAISSE = 1.3 comme le joueur (pose de glissade assise près du sol)
local BOT_GLISSE = { DEPART = 44, FIN = 21, DUREE = 0.85, BAISSE = 1.3, MONTEE = 0.1 }
local function finirGlisseBot(fiche)
	local g = fiche.ia and fiche.ia.glisse
	if not g then return end
	fiche.ia.glisse = nil
	if fiche.humanoid then fiche.humanoid.HipHeight = g.hip end
	if fiche.modele then fiche.modele:SetAttribute("Glisse", nil) end
end
local function glisserBot(fiche, hrp, dir)
	local etat, hum = fiche.ia, fiche.humanoid
	if etat.glisse or hum.FloorMaterial == Enum.Material.Air then return end
	local v = hrp.AssemblyLinearVelocity
	etat.glisse = { debut = os.clock(), dir = dir, hip = hum.HipHeight, saut = math.random() < 0.3,
		v0 = Vector3.new(v.X, 0, v.Z).Magnitude }
	fiche.modele:SetAttribute("Glisse", true)
end

-- angle (lacet) qui fait regarder dans la direction v : CFrame.Angles(0, angleVers(v), 0).LookVector = v
local function angleVers(v) return math.atan2(-v.X, -v.Z) end

-- PILOTAGE À CHAQUE IMAGE (Heartbeat) : vitesse, direction lissée, rotation lissée, glissade
local function piloterBot(f, dt)
	local etat, hum = f.ia, f.humanoid
	local hrp = f.modele and f.modele:FindFirstChild("HumanoidRootPart")
	if not hrp or not hum then return end
	if f.mort or hum.Health <= 0 or manche.etat ~= "Match" then
		finirGlisseBot(f)
		return
	end
	if ReplicatedStorage:GetAttribute("BotsEnPause") then -- mode admin : les bots restent plantés là
		finirGlisseBot(f)
		etat.dirLisse = Vector3.zero
		hum:Move(Vector3.zero)
		if etat.ao then etat.ao.Enabled = false end
		return
	end
	local now = os.clock()

	-- 1) direction et vitesse voulues (glissade en cours, sinon l'intention choisie par l'IA)
	local g = etat.glisse
	local voulu, vitesse = etat.intention or Vector3.zero, CONFIG.BOT.VITESSE
	if g then
		local t = now - g.debut
		local p = t / BOT_GLISSE.DUREE
		if p >= 1 then
			finirGlisseBot(f)
			g = nil
		else
			-- vitesse : monte en douceur jusqu'à DEPART (MONTEE), puis redescend vers FIN, doucement à la fin
			local v = BOT_GLISSE.DEPART - (BOT_GLISSE.DEPART - BOT_GLISSE.FIN) * (1 - (1 - p) ^ 2)
			if t < BOT_GLISSE.MONTEE then
				local u = t / BOT_GLISSE.MONTEE
				v = g.v0 + (v - g.v0) * (u * u * (3 - 2 * u))
			end
			voulu, vitesse = g.dir, v
			-- il se baisse en douceur au début et se relève en douceur à la fin
			if not (g.saut == false and g.sauteA) then
				local baisse = BOT_GLISSE.BAISSE * math.clamp((1 - p) / 0.18, 0, 1)
				local cible = g.hip - baisse
				local h = hum.HipHeight + (cible - hum.HipHeight) * (1 - math.exp(-dt * 20))
				if math.abs(h - hum.HipHeight) > 0.003 then hum.HipHeight = h end
			end
			if g.saut and p > 0.4 then -- slide-jump : il saute en gardant sa vitesse
				g.saut = false
				g.sauteA = now
				hum.HipHeight = g.hip
				hum.Jump = true
				f.modele:SetAttribute("Glisse", nil) -- la pose de glissade se coupe au saut (comme le joueur)
				g.debut = now - BOT_GLISSE.DUREE * 0.55 -- finit la glissade en l'air, un peu plus court
			end
		end
	end

	-- 2) direction LISSÉE : accélération limitée (pendant une glissade : droit devant, elle part déjà dans ce sens)
	local d = etat.dirLisse or Vector3.zero
	if g then
		d = voulu
	else
		d += (voulu - d) * (1 - math.exp(-dt * BOT_MVT.ACCEL))
	end
	etat.dirLisse = d
	local mag = d.Magnitude
	local vitFinale = vitesse
	if now < (etat.volFin or 0) then
		-- vol de jump pad : le Humanoid vise la même vitesse que le vol (sinon il le freine)
		local v = hrp.AssemblyLinearVelocity
		local plat = Vector3.new(v.X, 0, v.Z)
		if plat.Magnitude > 1 then
			hum:Move(plat.Unit)
			vitFinale = plat.Magnitude
		end
	elseif mag > 0.04 then
		hum:Move(d / mag) -- (Move ne tient pas compte de la longueur : la vitesse passe par WalkSpeed)
		vitFinale = vitesse * math.min(1, mag)
	else
		hum:Move(Vector3.zero)
	end
	if math.abs(hum.WalkSpeed - vitFinale) > 0.15 then hum.WalkSpeed = vitFinale end

	-- 3) glissade demandée par l'IA : elle part quand il court déjà dans la bonne direction
	if etat.glisseVoulue and not g then
		if now > etat.glisseVoulue then
			etat.glisseVoulue = nil -- trop tard (bloqué, en l'air...) : on oublie
		elseif mag > 0.8 and voulu.Magnitude > 0.5 and d:Dot(voulu.Unit) > 0.92 * mag and hum.FloorMaterial ~= Enum.Material.Air then
			etat.glisseVoulue = nil
			glisserBot(f, hrp, d.Unit)
		end
	end

	-- 4) ROTATION lissée : vers la cible en combat, sinon vers là où il court
	local versCible
	if etat.enCombat and etat.cible and etat.cible.modele then
		local thrp = etat.cible.modele:FindFirstChild("HumanoidRootPart")
		if thrp then
			local plat = Vector3.new(thrp.Position.X - hrp.Position.X, 0, thrp.Position.Z - hrp.Position.Z)
			if plat.Magnitude > 0.5 then versCible = plat end
		end
	end
	if not versCible and mag > 0.25 then versCible = d end
	if not etat.yaw then
		local lv = hrp.CFrame.LookVector
		etat.yaw = math.atan2(-lv.X, -lv.Z)
	end
	if versCible then
		local ecart = (angleVers(versCible) - etat.yaw + math.pi) % (2 * math.pi) - math.pi
		local pas = ecart * (1 - math.exp(-dt * BOT_MVT.LISSAGE_TOURNE))
		etat.yaw += math.clamp(pas, -BOT_MVT.TOURNE * dt, BOT_MVT.TOURNE * dt)
	end
	-- (l'angle n'est renvoyé que s'il a bougé : moins de données réseau)
	if not etat.yawEnvoye or math.abs(etat.yaw - etat.yawEnvoye) > 0.008 then
		etat.yawEnvoye = etat.yaw
		etat.ao.CFrame = CFrame.Angles(0, etat.yaw, 0)
	end
	if not etat.ao.Enabled then etat.ao.Enabled = true end
	if hum.AutoRotate then hum.AutoRotate = false end
end

-- un mur juste devant dans cette direction ? (pour changer de côté au lieu de courir dans le mur)
local function murDevant(hrp, dir)
	if dir.Magnitude < 0.1 then return false end
	return workspace:Raycast(hrp.Position, dir.Unit * 3.5, paramsCarte) ~= nil
end

-- COUTEAU DES BOTS (2026-12-10 nuit, demande du user) : au corps à corps, de temps en temps le bot SORT son couteau
-- (le vrai, en main, visible de tous), fonce sur sa cible et frappe ; il le range au bout de quelques secondes ou si
-- la cible s'éloigne, et reprend son revolver. (Rangés dans ZONE_COUTEAU : le script est près de la limite des
-- variables locales.) Avant : il frappait au couteau SANS le sortir, revolver en main, à moins de 6 studs.
function ZONE_COUTEAU.sortirBot(fiche, now)
	local etat, hum, m = fiche.ia, fiche.humanoid, fiche.modele
	local B = CONFIG.COUTEAU.BOT
	local sh = m and m:FindFirstChild("Sheriff")
	if not (sh and hum) then return end
	etat.couteau = etat.couteau or cloneArme("Knife", (fiche.bot and fiche.bot.skin) or CONFIG.SKIN_DEPART)
	if not etat.couteau then return end
	etat.sheriff = sh
	sh.Parent = nil -- (une recharge en cours est annulée, comme pour un joueur qui change d'arme)
	hum:EquipTool(etat.couteau)
	ZONE_COUTEAU.auServeur(m)
	etat.couteauSorti = true
	etat.couteauPret = now + B.DELAI
	etat.couteauFin = now + B.DUREE[1] + math.random() * (B.DUREE[2] - B.DUREE[1])
	if fiche.anims and fiche.anims.arme and not fiche.anims.arme.IsPlaying then fiche.anims.arme:Play() end
end
function ZONE_COUTEAU.rangerBot(fiche, now)
	local etat, hum = fiche.ia, fiche.humanoid
	etat.couteauSorti = false
	etat.prochainChoixCouteau = now + CONFIG.COUTEAU.BOT.REESSAI
	if etat.couteau then etat.couteau.Parent = nil end
	if etat.sheriff and hum then hum:EquipTool(etat.sheriff) end
	ZONE_COUTEAU.auServeur(fiche.modele)
	etat.prochainTir = math.max(etat.prochainTir, now + 0.4) -- le temps de reprendre le revolver
	if fiche.anims and fiche.anims.arme and not fiche.anims.arme.IsPlaying then fiche.anims.arme:Play() end
end

local function ia(fiche)
	local m = fiche.modele
	local hum = fiche.humanoid
	local hrp = m:FindFirstChild("HumanoidRootPart")
	if fiche.mort or not hrp or hum.Health <= 0 or manche.etat ~= "Match" then return end
	if ReplicatedStorage:GetAttribute("BotsEnPause") then return end -- (piloterBot les garde immobiles)
	local now = os.clock()
	local etat = fiche.ia
	if now >= etat.prochainChoix then
		etat.cible = chercherCible(fiche, hrp)
		etat.prochainChoix = now + 0.7
	end
	local cible = etat.cible
	if cible and (cible.mort or not cible.modele.Parent) then
		cible = nil
		etat.cible = nil
	end
	local thrp = cible and cible.modele:FindFirstChild("HumanoidRootPart")
	local visible = thrp ~= nil and voit(fiche, cible)
	-- temps de réaction : quand une cible apparaît, le bot ne tire pas tout de suite
	if visible and etat.cibleVue ~= cible then
		etat.prochainTir = math.max(etat.prochainTir, now + (cible.debutant or CONFIG.BOT).REACTION + math.random() * 0.35)
	end
	etat.cibleVue = visible and cible or nil
	local glisse = etat.glisse ~= nil
	-- s'il perd la cible de vue une fraction de seconde, il garde son comportement de combat
	if visible then etat.combatJusqua = now + 0.7 end
	local enCombat = thrp ~= nil and now < (etat.combatJusqua or 0)
	etat.enCombat = enCombat

	if enCombat then
		local versCible = thrp.Position - hrp.Position
		local dist = versCible.Magnitude
		local plat = Vector3.new(versCible.X, 0, versCible.Z)
		local devant = plat.Magnitude > 0.1 and plat.Unit or hrp.CFrame.LookVector
		local cote = Vector3.new(-devant.Z, 0, devant.X) -- perpendiculaire à la cible (stable, pas le corps du bot)
		-- COUTEAU (2026-12-10 nuit) : de près, de temps en temps il le SORT, fonce et frappe ; plus jamais de coup
		-- revolver en main (avant : coup invisible à moins de 6 studs toutes les 1,2 s)
		local BC = CONFIG.COUTEAU.BOT
		local sansCouteau = cible.debutant ~= nil and not cible.debutant.COUTEAU -- (2026-12-27) jamais de couteau contre un débutant
		if etat.couteauSorti then
			if not visible or dist > BC.RANGER or now >= etat.couteauFin or sansCouteau then
				ZONE_COUTEAU.rangerBot(fiche, now)
			elseif dist <= BC.FRAPPE and now >= etat.prochainCouteau and now >= etat.couteauPret then
				etat.prochainCouteau = now + BC.CADENCE * (0.9 + math.random() * 0.3)
				if fiche.anims and fiche.anims.coupe then fiche.anims.coupe:Play(0.05) end
				coupCouteau(fiche, versCible.Unit)
			end
		elseif visible and dist <= BC.SORTIR and not glisse and not sansCouteau and now >= (etat.prochainChoixCouteau or 0) then
			etat.prochainChoixCouteau = now + BC.REESSAI
			if math.random() < BC.CHANCE then ZONE_COUTEAU.sortirBot(fiche, now) end
		end
		-- RYTHME de décalage : gauche, droite, gauche... chaque côté ~1 s ; un mur de ce côté -> il repart de l'autre
		local intention = cote * etat.cote
		if not glisse and (now >= etat.finStrafe or (now > (etat.changeA or 0) + 0.4 and murDevant(hrp, intention))) then
			etat.changeA = now
			etat.cote = -etat.cote
			etat.finStrafe = now + BOT_MVT.STRAFE[1] + math.random() * (BOT_MVT.STRAFE[2] - BOT_MVT.STRAFE[1])
			local r = math.random()
			if r < 0.22 then
				etat.glisseVoulue = now + 0.7 -- glissade sur le côté, comme un joueur (part quand il a pris son élan)
			elseif r < 0.3 then
				etat.sautA = now + 0.2 -- petit saut en se décalant (de temps en temps seulement)
			end
		end
		-- avance s'il est loin, recule s'il est trop près
		local avance = 0
		if dist > 60 then avance = 0.8 elseif dist > 35 then avance = 0.3 elseif dist < 12 then avance = -0.45 end
		if etat.couteauSorti then avance = dist > 3 and 1 or 0 end -- couteau en main : il fonce sur sa cible
		local i = cote * etat.cote * (etat.couteauSorti and 0.45 or 1) + devant * avance
		etat.intention = i.Magnitude > 1 and i.Unit or i
		-- trop loin : il ne tire pas (il avance vers toi, voir « avance » au-dessus)
		if visible and not etat.couteauSorti and dist <= CONFIG.BOT.PORTEE and now >= etat.prochainTir then
			local attente = cible.debutant and LOBBY.DB.tirPossible(cible) or 0
			if now < attente then
				etat.prochainTir = attente + math.random() * 0.8 -- (2026-12-27) pas encore, ou un autre bot vient de lui tirer dessus
			else
				etat.prochainTir = now + CONFIG.BOT.CADENCE * (0.8 + math.random() * 0.5)
				tirBot(fiche, cible, dist)
			end
		end
	else
		local but
		if thrp and now >= etat.errance then
			but = thrp.Position
		else
			if not etat.destination or now >= etat.finDestination or (hrp.Position - etat.destination).Magnitude < 6 then
				destinationAuHasard(etat, now)
			end
			but = etat.destination
		end
		if but then
			local vers = Vector3.new(but.X - hrp.Position.X, 0, but.Z - hrp.Position.Z)
			etat.intention = vers.Magnitude > 1 and vers.Unit or Vector3.zero
			if now >= etat.prochainPas and not glisse then
				local v = hrp.AssemblyLinearVelocity
				-- en courant vers un endroit loin : parfois une glissade vers l'avant (et parfois un slide-jump)
				if vers.Magnitude > 30 and Vector3.new(v.X, 0, v.Z).Magnitude > 12 and math.random() < 0.12 then
					etat.glisseVoulue = now + 0.5
				end
				etat.prochainPas = now + 0.5
			end
		else
			etat.intention = Vector3.zero
		end
	end
	if etat.sautA and now >= etat.sautA then
		etat.sautA = nil
		if not glisse then hum.Jump = true end
	end

	local p = hrp.Position
	if etat.dernierePos and (p - etat.dernierePos).Magnitude < 0.25 and hum.MoveDirection.Magnitude > 0.1 then
		hum.Jump = true
		etat.bloque += 0.15
		if enCombat then etat.finStrafe = 0 end -- bloqué en combat : il repart de l'autre côté
		if etat.bloque > 1.2 then
			etat.bloque = 0
			etat.errance = now + 3
			destinationAuHasard(etat, now)
		end
	else
		etat.bloque = 0
	end
	etat.dernierePos = p

	local an = fiche.anims
	if an and an.course and an.idle then
		local v = hrp.AssemblyLinearVelocity
		local vh = Vector3.new(v.X, 0, v.Z).Magnitude
		-- pas d'anim de course pendant une glissade (les jambes ne courent pas en glissant) ; seuils différents pour
		-- démarrer et s'arrêter (pas de clignotement course / repos quand il change de côté)
		local bouge = not etat.glisse and vh > (an.course.IsPlaying and 1 or 3)
		if bouge and not an.course.IsPlaying then
			an.course:Play(0.2)
			an.idle:Stop(0.2)
		elseif not bouge and an.course.IsPlaying then
			an.course:Stop(0.2)
			an.idle:Play(0.2)
		end
		-- les jambes vont à la vitesse du perso (sinon il « patine »)
		if an.course.IsPlaying then an.course:AdjustSpeed(math.clamp(vh / 16, 0.8, 1.4)) end
	end
end

-- VOL DE JUMP PAD (même calcul que dans ClientJeu) : parabole du point de départ jusqu'à la cible, qui monte
-- VOL_PAD.HAUT studs au-dessus du plus haut des deux ; l'avance à plat RALENTIT en arrivant (on se pose pile au
-- centre, sans glisser hors de la plateforme). Le perso est piloté à chaque image : peu importe d'où il arrive.
local VOL_PAD = { HAUT = 9, GRAVITE = 150, RAPPEL = 10 }
local function volPad(depart, cible)
	local g = VOL_PAD.GRAVITE
	local apex = math.max(depart.Y, cible.Y) + VOL_PAD.HAUT
	local montee = math.sqrt(2 * (apex - depart.Y) / g)
	local descente = math.sqrt(2 * (apex - cible.Y) / g)
	return { depart = depart, cible = cible, duree = montee + descente, vy = g * montee, debut = os.clock() }
end
-- position et vitesse voulues t secondes après le départ
local function posVol(v, t)
	local g = VOL_PAD.GRAVITE
	local u = math.clamp(t / v.duree, 0, 1)
	local plat = Vector3.new(v.cible.X - v.depart.X, 0, v.cible.Z - v.depart.Z)
	local y = v.depart.Y + v.vy * t - 0.5 * g * t * t
	local pos = Vector3.new(v.depart.X, y, v.depart.Z) + plat * math.sin(u * math.pi / 2)
	local vit = plat * (math.cos(u * math.pi / 2) * math.pi / 2 / v.duree) + Vector3.new(0, v.vy - g * t, 0)
	return pos, vit
end

-- JUMP PADS / TRAMPOLINES : retour sonore + impulsion visuelle pour joueurs & bots ; propulsion libre (Rebond) ou guidée (Cible)
local function brancherPad(pad)
	local recharge = {}
	local dernierSon = 0
	local idx = string.match(pad.Name, "Pad_(%d+)")
	local anneauCyan = idx and pad.Parent and pad.Parent:FindFirstChild("TrampolineCyan_" .. idx)
	local son = pad:FindFirstChild("SonRebond")
	pad.Touched:Connect(function(touche)
		local modele = touche:FindFirstAncestorOfClass("Model")
		local f = modele and combattants[modele]
		if not f or f.mort then return end
		if recharge[modele] and os.clock() < recharge[modele] then return end
		local now = os.clock()
		if now - dernierSon > 0.22 then
			dernierSon = now
			if son and son:IsA("Sound") then son:Play() end
			if anneauCyan and anneauCyan:IsA("BasePart") then
				anneauCyan.Size = Vector3.new(0.14, 14.4, 14.4)
				TweenService:Create(anneauCyan, TweenInfo.new(0.28, Enum.EasingStyle.Back, Enum.EasingDirection.Out), {
					Size = Vector3.new(0.14, 13.0, 13.0),
				}):Play()
			end
		end
		if not f.bot then
			recharge[modele] = now + 0.45
			return
		end
		local hrp = modele:FindFirstChild("HumanoidRootPart")
		if not hrp then return end
		local rebond = pad:GetAttribute("Rebond")
		if type(rebond) == "number" then
			recharge[modele] = now + 1.1
			finirGlisseBot(f)
			local v = hrp.AssemblyLinearVelocity
			local h = Vector3.new(v.X, 0, v.Z)
			local dir = h.Magnitude > 3 and h.Unit or Vector3.new(hrp.CFrame.LookVector.X, 0, hrp.CFrame.LookVector.Z)
			dir = dir.Magnitude > 0.1 and dir.Unit or Vector3.new(0, 0, -1)
			if f.ia then
				f.ia.volFin = now + 0.85
				f.ia.glisseVoulue = nil
			end
			f.humanoid:ChangeState(Enum.HumanoidStateType.Jumping)
			hrp.AssemblyLinearVelocity = dir * 36 + Vector3.new(0, rebond, 0)
			return
		end
		local cible = pad:GetAttribute("Cible")
		if typeof(cible) ~= "Vector3" then return end
		local vol = volPad(hrp.Position, cible)
		recharge[modele] = now + vol.duree + 0.5
		-- glissade en cours : finie (sinon elle rebaisse le perso / le fait sauter en plein vol)
		finirGlisseBot(f)
		if f.ia then
			f.ia.volFin = vol.debut + vol.duree -- piloterBot suit le vol au lieu de le freiner
			f.ia.glisseVoulue = nil
		end
		f.humanoid:ChangeState(Enum.HumanoidStateType.Jumping)
		task.spawn(function()
			while hrp.Parent and not f.mort do
				local t = os.clock() - vol.debut
				if t >= vol.duree then
					local v = hrp.AssemblyLinearVelocity
					hrp.AssemblyLinearVelocity = Vector3.new(0, math.min(v.Y, 0), 0)
					break
				end
				local pos, vit = posVol(vol, t)
				hrp.AssemblyLinearVelocity = vit + (pos - hrp.Position) * VOL_PAD.RAPPEL
				RunService.Heartbeat:Wait()
			end
		end)
	end)
end
for _, pad in ipairs(CollectionService:GetTagged("ArenaPad")) do brancherPad(pad) end
CollectionService:GetInstanceAddedSignal("ArenaPad"):Connect(brancherPad)

local accIa = 0
local dernierAvertPilote = 0
RunService.Heartbeat:Connect(function(dt)
	-- déplacement des bots à CHAQUE image (fluide) ; les décisions de l'IA, elles, toutes les 0,15 s
	for _, f in pairs(combattants) do
		if f.bot and f.ia then
			local ok, err = pcall(piloterBot, f, dt)
			if not ok and os.clock() > dernierAvertPilote + 2 then
				dernierAvertPilote = os.clock()
				warn("[SIX SHOTS] Pilotage bot : " .. tostring(err))
			end
		end
	end
	accIa += dt
	if accIa < 0.15 then return end
	accIa = 0
	for _, f in pairs(combattants) do
		if f.bot and f.ia then
			local ok, err = pcall(ia, f)
			if not ok then warn("[SIX SHOTS] IA : " .. tostring(err)) end
		end
	end
end)

---------------------------------------------------------------------------
-- DÉROULEMENT : ATTENTE → VOTE → MATCH → FIN → VOTE...
---------------------------------------------------------------------------
local votes = {}       -- [joueur] = 1 ou 2
local choixVote = {}   -- 2 maps

local function definirEtat(etat, duree)
	manche.etat = etat
	ReplicatedStorage:SetAttribute("Etat", etat)
	ReplicatedStorage:SetAttribute("Fin", duree and (workspace:GetServerTimeNow() + duree) or 0)
end

local function joueursPrets()
	local liste = {}
	for _, j in ipairs(Players:GetPlayers()) do
		if j:GetAttribute("Pret") then table.insert(liste, j) end
	end
	ReplicatedStorage:SetAttribute("NbPrets", #liste)
	return liste
end

local function publierVotes()
	local c = { 0, 0 }
	for j, v in pairs(votes) do
		if j.Parent and c[v] then c[v] += 1 end
	end
	-- (2026-12-19) + les votes des bots du lobby (partie automatique, PartieAuto)
	for _, v in pairs(manche.votesBots or {}) do
		if c[v] then c[v] += 1 end
	end
	ReplicatedStorage:SetAttribute("Votes", HttpService:JSONEncode(c))
	return c
end

R.Voter.OnServerEvent:Connect(function(joueur, i)
	if manche.etat ~= "Vote" or (i ~= 1 and i ~= 2) then return end
	votes[joueur] = i
	LOBBY.ST.veutJouer(joueur)
	publierVotes()
end)

-- après la mort (10 s de spectateur) : retour au LOBBY. Il faut rappuyer sur PLAY pour revenir dans le match.
local function retourLobby(joueur, perso)
	if not joueur.Parent or joueur.Character ~= perso then return end
	if perso and perso:GetAttribute("Reapparition") then return end
	if perso then perso:SetAttribute("Reapparition", true) end
	joueur:SetAttribute("Pret", false)
	joueursPrets()
	faireApparaitre(joueur) -- Pret = false -> réapparaît dans la zone d'attente, le menu s'affiche
end

-- Espace pendant l'écran de mort : on RÉAPPARAÎT dans le match (seulement si on est vraiment mort).
-- Les kills/morts du match restent gardés (scores par joueur), même après un passage au lobby.
-- GLISSADE D'UN JOUEUR : son client prévient quand il commence / arrête de glisser -> attribut « Glisse » sur son
-- perso, répliqué à tout le monde ; chaque client dessine alors la pose de glissade et ses effets (PosesPersos)
-- (2026-12-12, LOBBY v3) glissade du lobby : attribut « GlisseLobby » ("glisse" / "bonk" / nil) sur le perso, au lobby
-- seulement ; 12 messages par seconde au plus (« fini » passe toujours). Dans un do : pas de nouvelle locale du script.
do
	local compteGlisseLobby = {}
	R.GlisseLobby.OnServerEvent:Connect(function(joueur, valeur)
		local s = math.floor(os.clock())
		local c = compteGlisseLobby[joueur]
		if not c or c.s ~= s then
			c = { s = s, n = 0 }
			compteGlisseLobby[joueur] = c
		end
		c.n += 1
		if c.n > 12 and valeur ~= nil then return end
		local perso = joueur.Character
		if not perso then return end
		local hum = perso:FindFirstChildOfClass("Humanoid")
		local v = nil
		if (valeur == "glisse" or valeur == "bonk") and hum and hum.Health > 0 and not joueur:GetAttribute("EnArene") then
			v = valeur
		end
		if perso:GetAttribute("GlisseLobby") ~= v then perso:SetAttribute("GlisseLobby", v) end
	end)
	Players.PlayerRemoving:Connect(function(joueur) compteGlisseLobby[joueur] = nil end)
end
R.Glisse.OnServerEvent:Connect(function(joueur, glisse)
	local perso = joueur.Character
	if not perso then return end
	local hum = perso:FindFirstChildOfClass("Humanoid")
	local vrai = glisse == true and hum ~= nil and hum.Health > 0
	if (perso:GetAttribute("Glisse") == true) ~= vrai then perso:SetAttribute("Glisse", vrai or nil) end
end)

R.Reapparaitre.OnServerEvent:Connect(function(joueur)
	local perso = joueur.Character
	local hum = perso and perso:FindFirstChildOfClass("Humanoid")
	if manche.etat == "Fin" then return end -- (2026-12-18, FIN DE PARTIE) pendant la fin (cinématique), personne ne réapparaît
	if not joueur:GetAttribute("EnArene") or (hum and hum.Health > 0) then return end
	if perso and perso:GetAttribute("Reapparition") then return end
	if perso then perso:SetAttribute("Reapparition", true) end
	task.spawn(faireApparaitre, joueur) -- Pret reste vrai -> spawn dans l'arène (ou au lobby si le match est fini)
end)

-- AFK : le client envoie « Actif » quand on touche une touche, un bouton de souris, l'écran ou la manette.
-- 30 s sans rien en match (vivant ou en spectateur) = retour au lobby, comme le bouton LOBBY.
R.Actif.OnServerEvent:Connect(function(joueur)
	dernierActif[joueur] = os.clock()
end)
Players.PlayerRemoving:Connect(function(joueur) dernierActif[joueur] = nil end)
task.spawn(function()
	while true do
		task.wait(1)
		local now = os.clock()
		for _, j in ipairs(Players:GetPlayers()) do
			-- (2026-12-18, FIN DE PARTIE) seulement en match : pendant la fin (cinématique) personne n'est renvoyé au lobby
			if manche.etat == "Match" and j:GetAttribute("EnArene") and j:GetAttribute("Pret") and now - (dernierActif[j] or now) > CONFIG.AFK then
				dernierActif[j] = now
				j:SetAttribute("Pret", false)
				joueursPrets()
				task.spawn(faireApparaitre, j)
			end
		end
		-- Sécurité hors-limites / vide : élimine proprement tout combattant sorti de la map ou tombé dans le vide
		local carte = manche.etat == "Match" and manche.carte
		if carte then
			local O = carte.origine
			local lim = (carte.demi or 120) + 14
			for m, f in pairs(combattants) do
				if not f.mort and f.humanoid and f.humanoid.Health > 0 then
					local hrp = m:FindFirstChild("HumanoidRootPart")
					if hrp then
						local p = hrp.Position
						if p.Y < O.Y - 18 or math.abs(p.X - O.X) > lim or math.abs(p.Z - O.Z) > lim then
							f.humanoid.Health = 0
						end
					end
				end
			end
		end
	end
end)

R.Jouer.OnServerEvent:Connect(function(joueur, pret)
	pret = pret == true
	if pret then LOBBY.ST.veutJouer(joueur) end
	-- (2026-12-18, FIN DE PARTIE) partie automatique : au lobby PLAY = « PLAY NOW » (prêt à partir) ; pendant la fin, ni
	-- entrée ni retour au lobby (cinématique) ; en match : comme avant (JOIN MATCH, bouton LOBBY)
	if LOBBY.PA.surJouer and LOBBY.PA.surJouer(joueur, pret) then return end
	if joueur:GetAttribute("Pret") == pret then
		-- (2026-12-12, LOBBY v3) déjà inscrit mais encore au lobby pendant un match (ex. inscrit pendant l'écran de
		-- fin) : PLAY ou le portail le font entrer tout de suite (avant : rien ne se passait, il devait annuler)
		if pret and manche.etat == "Match" and not joueur:GetAttribute("EnArene") and not combattants[joueur.Character] then
			task.spawn(faireApparaitre, joueur)
		end
		return
	end
	joueur:SetAttribute("Pret", pret)
	joueursPrets()
	if pret and manche.etat == "Match" then
		task.spawn(faireApparaitre, joueur)
	elseif not pret and joueur:GetAttribute("EnArene") then
		task.spawn(faireApparaitre, joueur)
	end
end)

local function demarrerMatch(carte)
	-- (2026-12-12, LOBBY v3) BUG « les bots ne bougent plus quand je lance une game » : la pause admin des bots (F5,
	-- qui est aussi la touche Play de Studio) restait active, sans qu'on le voie, pour TOUS les matchs suivants du
	-- serveur. Elle ne vaut plus que pour le match en cours : chaque nouveau match repart avec des bots qui bougent.
	ReplicatedStorage:SetAttribute("BotsEnPause", nil)
	LOBBY.E.debutMatch() -- (2026-12-11, mission LOBBY) compteurs de récompenses du match
	LOBBY.CL.debutMatch()
	manche.numero += 1
	manche.carte = carte
	manche.verrou = nil
	scores = {}
	ReplicatedStorage:SetAttribute("Carte", carte.nom)
	ReplicatedStorage:SetAttribute("CarteId", carte.id) -- (2026-12-23) son dossier dans ArenaCartes (écran de chargement)
	appliquerLumiere(carte.lumiere)
	for _, j in ipairs(Players:GetPlayers()) do
		local ls = j:FindFirstChild("leaderstats")
		local kv = ls and ls:FindFirstChild("Kills")
		if kv then kv.Value = 0 end
	end
	definirEtat("Match", CONFIG.DUREE_MATCH > 0 and CONFIG.DUREE_MATCH or nil) -- Fin = 0 : pas de chrono
	publierScores()
	local prets = joueursPrets()
	for _, j in ipairs(prets) do task.spawn(faireApparaitre, j) end
	-- (2026-12-24, demande du user) 8 au plus sur le serveur, bots compris : TOUS les joueurs présents comptent, même ceux qui
	-- restent au lobby (avant : 8 bots en match + 1 joueur au lobby). PartieAuto ajuste ensuite pendant le match.
	local nbBots = (LOBBY.PA.nbBots and LOBBY.PA.nbBots()) or math.max(0, CONFIG.REMPLIR_AVEC_BOTS - #Players:GetPlayers())
	local pris, avatarsPris = {}, {}
	for _, j in ipairs(Players:GetPlayers()) do
		pris[string.lower(j.Name)] = true
		pris[string.lower(j.DisplayName)] = true
	end
	for i = 1, nbBots do
		-- (2026-12-18, FIN DE PARTIE) partie automatique : les MÊMES bots que ceux qui se promenaient au lobby
		local okId, id = false, nil
		if LOBBY.PA.identiteBot then okId, id = pcall(LOBBY.PA.identiteBot, i, pris, avatarsPris) end
		if not okId or type(id) ~= "table" then id = creerIdentiteBot(i, pris, avatarsPris) end
		pris[string.lower(id.nom)] = true
		task.spawn(apparaitreBot, id)
	end
end

finirMatch = function()
	if manche.etat ~= "Match" then return end
	definirEtat("Fin", CONFIG.DUREE_FIN)
	for m, f in pairs(combattants) do
		f.protegeJusqua = math.huge
		for _, o in ipairs(m:GetChildren()) do
			if o:IsA("Tool") then o:Destroy() end
		end
		if f.joueur then
			local sac = f.joueur:FindFirstChildOfClass("Backpack")
			if sac then sac:ClearAllChildren() end
		end
		if f.humanoid then f.humanoid.WalkSpeed = 0 end
	end
	local liste = {}
	for cle, s in pairs(scores) do
		table.insert(liste, { cle = cle, nom = s.nom, kills = s.kills, morts = s.morts, bot = s.bot, userId = s.userId, t = s.tKill or 0 })
	end
	-- (2026-12-09) le plus de kills gagne ; égalité = moins de morts ; encore égal = le 1er à avoir atteint ce score
	table.sort(liste, function(a, b)
		if a.kills ~= b.kills then return a.kills > b.kills end
		if a.morts ~= b.morts then return a.morts < b.morts end
		return a.t < b.t
	end)
	-- (2026-12-13, LOBBY v5, agent PODIUM) le podium du lobby montre les 3 meilleurs de ce match (avatars construits à part)
	-- (2026-12-18, FIN DE PARTIE) classement gardé pour la cinématique de fin (PartieAuto.finDeMatch) ; le podium du lobby ne
	-- montre plus que les VRAIS joueurs (les bots se promènent au lobby : on ne verrait pas deux fois le même)
	manche.classement = liste
	if LOBBY.P.finMatch then task.spawn(LOBBY.P.finMatch, (LOBBY.PA.sansBots and LOBBY.PA.sansBots(liste)) or liste, scores, manche.carte and manche.carte.nom or "") end
	local departage -- comment une égalité en tête a été tranchée (affiché sur l'écran de fin)
	if liste[1] and liste[2] and liste[1].kills > 0 and liste[1].kills == liste[2].kills then
		departage = (liste[1].morts ~= liste[2].morts) and "morts" or "premier"
	end
	local gagnant = liste[1]
	if gagnant and gagnant.kills == 0 then gagnant = nil end
	local top = {}
	for i = 1, math.min(5, #liste) do
		top[i] = { n = liste[i].nom, k = liste[i].kills, m = liste[i].morts, u = liste[i].userId }
	end
	-- (2026-12-11, mission LOBBY) duel classé : RP des deux joueurs (Classe.finDuel) ; égalité = match nul
	local duelClasse = LOBBY.CL.estServeurClasse
	if duelClasse then LOBBY.CL.finDuel(liste) end
	for _, j in ipairs(Players:GetPlayers()) do
		local cle = "J" .. j.UserId
		local rang
		for i, e in ipairs(liste) do
			if e.cle == cle then rang = i end
		end
		local pieces, xp, raison, multVip = 0, 0, nil, nil
		local d = donnees[j]
		if rang then
			local estGagnant = gagnant ~= nil and gagnant.cle == cle
			-- (2026-12-11, mission LOBBY) récompenses : LobbyCommun.ECO (présence >= 90 s, place, bonus du jour)
			pieces, xp, raison, multVip = LOBBY.E.finMatch(j, rang, duelClasse, estGagnant)
			LOBBY.ST.finMatch(j, rang, liste[rang].kills)
			if d and not duelClasse then
				if estGagnant then
					d.victoires += 1
					d.suiteVictoires += 1
					if d.suiteVictoires > d.meilleureSuite then d.meilleureSuite = d.suiteVictoires end
				else
					d.suiteVictoires = 0
				end
			end
		end
		R.Fin:FireClient(j, {
			gagnant = gagnant and gagnant.nom or nil, killsGagnant = gagnant and gagnant.kills or 0,
			top = top, rang = rang, pieces = pieces, xp = xp, duree = CONFIG.DUREE_FIN,
			niv = d and d.niveau or 1, xpActuel = d and d.xp or 0, xpMax = d and xpMax(d.niveau) or 150,
			suite = d and d.suiteVictoires or 0, carte = manche.carte and manche.carte.nom or "",
			departage = gagnant and departage or nil,
			bonusJour = raison == "bonus" or nil, classe = duelClasse or nil,
			vipXp = multVip, -- (2026-12-23) VIP de la saison : XP x2, ou x3 pendant le bonus du jour (nil = pas VIP)
		})
	end
end

local function retourMenu()
	for _, m in ipairs(dossierBots:GetChildren()) do m:Destroy() end
	combattants = {}
	etatArme = {}
	manche.carte = nil
	ReplicatedStorage:SetAttribute("Carte", "")
	definirEtat("Attente")
	for _, j in ipairs(Players:GetPlayers()) do
		if j:GetAttribute("EnArene") then task.spawn(faireApparaitre, j) end
	end
end

local function minimumPrets()
	return CONFIG.REMPLIR_AVEC_BOTS > 0 and 1 or CONFIG.JOUEURS_MIN
end

task.spawn(function()
	while true do
		-- (2026-12-18, FIN DE PARTIE) PARTIE AUTOMATIQUE (module PartieAuto) : plus de bouton PLAY à attendre, il suffit d'un
		-- joueur vraiment chargé (Player.Presence) ; serveur classé ou module absent : comme avant
		local auto = LOBBY.PA.actif ~= nil and LOBBY.PA.actif() == true
		-- attente : il faut des joueurs qui ont cliqué sur JOUER
		while not auto and #joueursPrets() < minimumPrets() do
			if manche.etat ~= "Attente" then definirEtat("Attente") end
			task.wait(0.5)
			auto = LOBBY.PA.actif ~= nil and LOBBY.PA.actif() == true
		end
		if auto then
			local okA, errA = pcall(LOBBY.PA.attendreJoueurs)
			if not okA then warn("[SIX SHOTS] PartieAuto.attendreJoueurs : " .. tostring(errA)) task.wait(1) end
		end
		-- vote entre 2 maps au hasard
		local dispo = {}
		for _, c in ipairs(CARTES) do
			if not c.indisponible then table.insert(dispo, c) end
		end
		local test = CONFIG.CARTE_TEST and CARTE_PAR_ID[CONFIG.CARTE_TEST]
		if test and test.indisponible then test = nil end
		local premiere = test or dispo[math.random(1, #dispo)]
		local autres = {}
		for _, c in ipairs(dispo) do
			if c ~= premiere then table.insert(autres, c) end
		end
		choixVote = { premiere, autres[math.random(1, math.max(1, #autres))] or premiere }
		votes = {}
		manche.votesBots = {} -- (2026-12-19) votes des bots du lobby
		manche.choixAdmin = nil
		-- (2026-12-12, LOBBY v3) panneau admin : map choisie d'avance, ou START NOW pendant l'attente (pas de vote)
		if manche.prochaineCarte and not manche.prochaineCarte.indisponible then
			manche.choixAdmin = manche.prochaineCarte
		elseif manche.sansVote then
			manche.choixAdmin = choixVote[1]
		end
		manche.prochaineCarte, manche.sansVote = nil, nil
		ReplicatedStorage:SetAttribute("VoteChoix", HttpService:JSONEncode({
			-- (2026-12-10) + image de la map (vue aérienne, champ « image » de CARTES) pour les cartes du vote
			{ id = choixVote[1].id, nom = choixVote[1].nom, desc = choixVote[1].desc, couleur = choixVote[1].couleur, image = choixVote[1].image },
			{ id = choixVote[2].id, nom = choixVote[2].nom, desc = choixVote[2].desc, couleur = choixVote[2].couleur, image = choixVote[2].image },
		}))
		publierVotes()
		local assez = true
		if auto then
			-- (2026-12-18, FIN DE PARTIE) compte à rebours au lobby + vote, PLAY NOW, joueurs occupés ; rend la main au départ
			-- (ceux qui partent ont Pret = true) ou false s'il n'y a plus personne
			local okL, r = pcall(LOBBY.PA.phaseLobby)
			if not okL then warn("[SIX SHOTS] PartieAuto.phaseLobby : " .. tostring(r)) task.wait(1) end
			assez = okL and r == true
		else
			definirEtat("Vote", CONFIG.DUREE_VOTE)
			local fin = os.clock() + CONFIG.DUREE_VOTE
			while os.clock() < fin do
				task.wait(0.25)
				if #joueursPrets() < minimumPrets() then assez = false break end
				if manche.choixAdmin then break end -- (2026-12-10) un admin a choisi la map : on y va tout de suite
			end
		end
		if assez then
			local c = publierVotes()
			local gagnante = (c[1] > c[2] and 1) or (c[2] > c[1] and 2) or math.random(1, 2)
			local choixAdmin = manche.choixAdmin
			manche.choixAdmin = nil
			demarrerMatch(choixAdmin or choixVote[gagnante])
			-- (2026-12-09) fin = l'heure « Fin » publiée au lancement (la même que le chrono de tous les clients)
			local finServeur = ReplicatedStorage:GetAttribute("Fin") or 0
			if CONFIG.DUREE_MATCH <= 0 or finServeur <= 0 then finServeur = math.huge end -- sans chrono : jusqu'au 1er à KILLS_VICTOIRE
			while workspace:GetServerTimeNow() < finServeur and manche.etat == "Match" do
				task.wait(0.1)
				-- le match CONTINUE même si tout le monde est au menu (les bots jouent) ; il s'arrête seulement si le serveur est vide
				if #Players:GetPlayers() == 0 then break end
			end
			if manche.etat == "Match" then
				-- chrono fini : plus aucun dégât (verrou), puis on laisse passer les morts DÉJÀ en cours (l'événement Died
				-- arrive juste après le coup) : un kill fait pile à la dernière seconde compte, rien après
				manche.verrou = true
				task.wait(0.15)
				finirMatch()
			end
			manche.verrou = nil
			-- (2026-12-18, FIN DE PARTIE) cinématique de fin (ServerScriptService.CinematiqueFinServeur) AVANT le retour au lobby :
			-- les persos restent en place jusqu'à sa fin ; sans elle (ou sans PartieAuto) : l'écran de fin de DUREE_FIN s, comme avant
			local okF = LOBBY.PA.finDeMatch ~= nil and pcall(LOBBY.PA.finDeMatch, manche)
			if not okF then task.wait(CONFIG.DUREE_FIN) end
			retourMenu()
			if LOBBY.PA.retourLobby then pcall(LOBBY.PA.retourLobby) end -- (2026-12-18) plus personne d'inscrit, les bots reviennent
			LOBBY.CL.apresFin() -- (2026-12-11, mission LOBBY) duel classé fini : retour au jeu normal
		end
	end
end)

---------------------------------------------------------------------------
-- JOUEURS
---------------------------------------------------------------------------
local function surJoueur(joueur)
	-- (2026-12-24) serveur plein : il part vers un autre serveur, rien n'est chargé pour lui ici
	if LOBBY.PA.accueillir and LOBBY.PA.accueillir(joueur) then return end
	joueur.DevEnableMouseLock = false
	local ls = nouveau("Folder", { Name = "leaderstats" }, joueur)
	nouveau("IntValue", { Name = "Kills", Value = 0 }, ls)
	nouveau("IntValue", { Name = "Level", Value = 1 }, ls)
	cacheNoms[joueur.UserId] = joueur.DisplayName
	joueur:SetAttribute("Pret", false)
	donnees[joueur] = charger(joueur)
	joueur:SetAttribute("ReglagesSauves", donnees[joueur].reglages)
	publier(joueur)
	-- (2026-12-11, mission LOBBY) récompense du jour, pays (objets aléatoires payants), 2X COINS ; duel classé
	LOBBY.E.surArrivee(joueur)
	LOBBY.CL.surArrivee(joueur)
	task.spawn(LOBBY.A.joueurCharge, joueur) -- (2026-12-12, LOBBY v3) cadeaux admin reçus hors ligne

	joueur.CharacterAdded:Connect(function(perso)
		local hum = perso:WaitForChild("Humanoid", 10)
		if not hum then return end
		hum.MaxHealth = CONFIG.PV
		hum.Health = CONFIG.PV
		hum.WalkSpeed = CONFIG.VITESSE
		-- PAS de régénération : la vie ne remonte QUE par le vol de vie (+20 PV par kill)
		task.spawn(function()
			local regen = perso:WaitForChild("Health", 3)
			if regen and regen:IsA("Script") then regen:Destroy() end
		end)
		hum.Died:Connect(function()
			-- Sécurité : la série s'arrête à toute mort EN MATCH. (2026-12-22) plus au lobby : elle se cumule de partie en partie
			if manche.etat == "Match" and joueur:GetAttribute("EnArene") == true then LOBBY.SK.perdre(joueur) end
			task.delay(CONFIG.REAPPARITION, function()
				if not joueur.Parent or joueur.Character ~= perso then return end
				-- (2026-12-18, FIN DE PARTIE) mort juste avant la fin : il reste là pendant la cinématique ; retourMenu le ramène au lobby
				if manche.etat == "Fin" and joueur:GetAttribute("EnArene") then return end
				if joueur:GetAttribute("EnArene") then
					-- 2026-12-07 : on RÉAPPARAÎT dans le match (le retour au lobby = seulement si AFK, ou bouton LOBBY)
					if perso:GetAttribute("Reapparition") then return end
					perso:SetAttribute("Reapparition", true)
					faireApparaitre(joueur)
				else
					faireApparaitre(joueur)
				end
			end)
		end)
	end)
	joueur.CharacterRemoving:Connect(function(perso)
		local f = combattants[perso]
		if f then
			f.mort = true
			combattants[perso] = nil
		end
	end)
	faireApparaitre(joueur)
end

-- (2026-12-11, mission LOBBY) branchement des modules du lobby (avant l'arrivée des joueurs)
do
	local ctxLobby = {
		CONFIG = CONFIG, SKINS = SKINS, SKIN_PAR_ID = SKIN_PAR_ID, donnees = donnees, chargeOk = chargeOk,
		publier = publier, sauvegarderAsync = sauvegarderAsync, sauvegarder = sauvegarder, estAdmin = estAdmin, R = R,
		dossierRemotes = dossierRemotes, dossierModeles = dossierModeles, classe = LOBBY.CL,
		serie = LOBBY.SK, -- (2026-12-22) série de kills cumulée (Economie : achat RESTORE_STREAK)
		stats = LOBBY.ST, -- (2026-12-24) statistiques (Economie : Sheriff de départ choisi, achats)
		finirMatch = function() finirMatch() end,
	}
	do -- (2026-12-24) statistiques (funnels) ; en erreur : rien n'est compté, le jeu continue
		local ok, err = pcall(LOBBY.ST.init, { donnees = donnees, manche = manche, estAdmin = estAdmin, dossierRemotes = dossierRemotes, classe = LOBBY.CL })
		if not ok then warn("[SIX SHOTS] Statistiques.init : " .. tostring(err)) end
	end
	LOBBY.E.init(ctxLobby)
	ctxLobby.publierGlobal = LOBBY.E.publierGlobal
	LOBBY.CL.init(ctxLobby)
	LOBBY.M.init(ctxLobby)
	-- (2026-12-12, LOBBY v3) panneau admin (docs/lobby_v3/admin) ; chaque action est revérifiée côté serveur (estAdmin)
	LOBBY.A.init({
		E = LOBBY.E, C = LOBBY.C, CONFIG = CONFIG, estAdmin = estAdmin, donnees = donnees, chargeOk = chargeOk,
		publier = publier, sauvegarderAsync = sauvegarderAsync, dossierRemotes = dossierRemotes,
		-- (2026-12-13, LOBBY v5) remise à zéro de la progression : ses lignes des top 100 sont retirées, la mémoire
		-- « déjà écrit » oubliée ; refusée s'il est dans la file du classé
		ordonnes = ordonnes, classementsEcrits = classementsEcrits, classe = LOBBY.CL,
		serveur = {
			etat = function()
				return { prochaine = manche.prochaineCarte and manche.prochaineCarte.id or nil,
					choix = manche.choixAdmin and manche.choixAdmin.id or nil }
			end,
			lancerMaintenant = function(joueur)
				if manche.etat == "Vote" then
					if not manche.choixAdmin then
						local c = publierVotes()
						manche.choixAdmin = choixVote[(c[1] > c[2] and 1) or (c[2] > c[1] and 2) or math.random(1, 2)]
					end
					return true, "Match starts now"
				elseif manche.etat == "Attente" and LOBBY.PA.actif and LOBBY.PA.actif() then
					-- (2026-12-18, FIN DE PARTIE) partie automatique : personne à inscrire, le prochain départ se fait tout de suite
					manche.sansVote = true
					return true, "Match starts now (no vote)"
				elseif manche.etat == "Attente" then
					if #joueursPrets() < minimumPrets() and joueur.Parent and not joueur:GetAttribute("Pret") then
						joueur:SetAttribute("Pret", true) -- comme le bouton PLAY
					end
					local n, mini = #joueursPrets(), minimumPrets()
					if n < mini then return false, "Not enough players ready (" .. n .. " / " .. mini .. ")" end
					manche.sansVote = true
					return true, "Match starts now (no vote)"
				end
				return false, "A match is already running"
			end,
			finirMatch = function()
				if manche.etat ~= "Match" then return false, "No match running" end
				finirMatch()
				return true, "Match ended"
			end,
			choisirCarte = function(id)
				if id == nil then manche.prochaineCarte = nil return true, "Next map: vote" end
				local c = CARTE_PAR_ID[id]
				if not c or c.indisponible then return false, "Unknown map" end
				if manche.etat == "Vote" then manche.choixAdmin = c return true, c.nom .. " starts now" end
				manche.prochaineCarte = c
				return true, "Next match: " .. c.nom
			end,
			pauseBots = function(oui) ReplicatedStorage:SetAttribute("BotsEnPause", oui == true or nil) end,
		},
	})
	-- (2026-12-18, FIN DE PARTIE) partie automatique + bots au lobby (après LobbyMonde.init : le lobby est dans le monde).
	-- PartieAuto.init attrape ses propres erreurs (en erreur : l'ancien déroulé PLAY + vote). Pas de nouvelle locale.
	if LOBBY.PA.init then
		LOBBY.PA.init({
			CONFIG = CONFIG, R = R, dossierRemotes = dossierRemotes, manche = manche, dossierBots = dossierBots,
			classe = LOBBY.CL, monde = LOBBY.M,
			scores = function() return scores end, combattants = function() return combattants end,
			creerIdentiteBot = creerIdentiteBot, faireApparaitre = faireApparaitre, joueursPrets = joueursPrets,
			definirEtat = definirEtat, minimumPrets = minimumPrets,
			-- (2026-12-24) 8 places, bots compris : un bot arrive ou s'en va en plein match
			apparaitreBot = apparaitreBot, ligneLibre = ligneLibre,
			retirerBotMatch = function(id)
				id.retire = true -- mort en ce moment, ou en construction : il ne réapparaît pas
				for m, f in pairs(combattants) do
					if f.bot == id then
						f.mort = true
						combattants[m] = nil
						m:Destroy()
					end
				end
				scores[id.cle] = nil
				publierScores()
			end,
			-- (2026-12-19) seuls ceux qui ont voté partent ; les bots du lobby votent aussi
			aVote = function(j) return votes[j] ~= nil end,
			voterBot = function(cle, i)
				if manche.etat ~= "Vote" or (i ~= 1 and i ~= 2) then return end
				manche.votesBots = manche.votesBots or {}
				manche.votesBots[cle] = i
				publierVotes()
			end,
			comptesVotes = publierVotes,
		})
	end
	-- (2026-12-23) entrée dans un match : map et bots chargés avant (module EntreeMatch ; en erreur : comme avant)
	if LOBBY.EM.init then
		local ok, err = pcall(LOBBY.EM.init, {
			cartes = CARTES, parId = CARTE_PAR_ID, manche = manche, dossierRemotes = dossierRemotes,
			-- partira-t-il au prochain départ ? (il a voté, appuyé sur PLAY NOW, ou il est déjà inscrit)
			partira = function(j) return votes[j] ~= nil or j:GetAttribute("PartirVite") == true or j:GetAttribute("Pret") == true end,
		})
		if not ok then warn("[SIX SHOTS] EntreeMatch.init : " .. tostring(err)) LOBBY.EM.actif = nil end
	end
	-- l'ancien sol de la zone d'attente (sous le menu) n'a plus lieu d'être si le lobby est là (le SpawnLocation reste)
	if LOBBY.M.installe and dossierParc:FindFirstChild("Sol") then dossierParc.Sol:Destroy() end
end

Players.PlayerAdded:Connect(surJoueur)
for _, j in ipairs(Players:GetPlayers()) do task.spawn(surJoueur, j) end

Players.PlayerRemoving:Connect(function(joueur)
	LOBBY.ST.depart(joueur) -- (2026-12-24) où il était en partant (en premier : ses données sont encore là)
	LOBBY.CL.surDepart(joueur) -- (2026-12-11, mission LOBBY) file classée / abandon d'un duel = défaite (avant la sauvegarde)
	votes[joueur] = nil
	dernierSave[joueur] = nil
	saveEnAttente[joueur] = nil
	sauvegarder(joueur, true)
	donnees[joueur] = nil
	chargeOk[joueur] = nil
	LOBBY.DB.matchs[joueur] = nil
	task.defer(joueursPrets)
end)

game:BindToClose(function()
	for _, j in ipairs(Players:GetPlayers()) do sauvegarder(j, true) end
end)

task.spawn(function()
	while true do
		task.wait(120)
		for _, j in ipairs(Players:GetPlayers()) do sauvegarder(j) end
	end
end)

print("[SIX SHOTS] Serveur prêt (" .. #CARTES .. " maps).")
