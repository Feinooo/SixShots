--[[
	SIX SHOTS — LOBBY COMMUN (ModuleScript, ReplicatedStorage.LobbyCommun) — 2026-12-11, mission LOBBY
	LE catalogue partagé par le serveur (ServerScriptService.Economie / Classe) et les interfaces (ClientLobby) :
	raretés, objets (skins de Sheriff et de couteau), caisses + chances, passe de combat, récompenses de connexion,
	produits Robux, rangs du mode classé, chiffres de l'économie. Une seule source : changer un chiffre ici change le
	jeu ET ce qu'affichent les menus. Détails et calculs : docs/lobby/ECONOMIE.md.
	Rien de secret ici (le dépôt est public) : les ID de produits Robux ne sont pas des secrets.
]]

local C = {}

---------------------------------------------------------------------------
-- CHIFFRES DE L'ÉCONOMIE (pièces et XP gagnés en jouant)
---------------------------------------------------------------------------
-- (2026-12-12, LOBBY v2) le user trouvait les pièces trop faciles : les kills rapportent moins ET les caisses du haut
-- coûtent plus cher (calcul : docs/lobby/ECONOMIE.md). Partie typique : 95 -> 54 pièces. L'XP ne change pas (sauf
-- au-delà de 20 kills : le plafond des kills payés passe de 25 à 20).
C.ECO = {
	-- mode normal (par kill : bot ou joueur ; mannequins d'admin exclus)
	PIECES_KILL = 5, PIECES_TETE = 2,       -- 5 corps / 7 tête, tout au long de la game (sans plafond)
	KILLS_PAYES_MAX = math.huge,            -- (2026-12-16) plus de plafond de kills : pièces et XP sur chaque kill (prix des caisses ajustés en conséquence)
	PIECES_FIN = 20,                        -- partie finie (présent au moins PRESENCE_MIN secondes dans le match)
	PIECES_PLACE = { 30, 20, 10 },          -- 1er, 2e, 3e
	XP_KILL = 10, XP_TETE = 5,              -- (2026-12-16, Saison 1 - 60 jours) 10/kill sans plafond : ~9h tryhard, ~22h moyen (~30j à 30-45 min/j)
	XP_FIN = 50,
	XP_PLACE = { 80, 40, 20 },
	PRESENCE_MIN = 90,                      -- secondes de présence dans le match pour les récompenses de fin
	-- bonus du jour : les BONUS_JOUR premières parties finies de la journée (UTC) donnent XP x2
	BONUS_JOUR = 3,
	-- mode classé
	PIECES_CLASSE_FIN = 20, PIECES_CLASSE_VICTOIRE = 35,
	XP_CLASSE_FIN = 60, XP_CLASSE_VICTOIRE = 80,
	-- après le palier 50 : toutes les XP_BONUS XP, BONUS_PIECES pièces
	XP_BONUS = 2250, BONUS_PIECES = 100,
	-- achats Robux en trop (rendus en pièces) : Premium déjà possédé, paliers au-delà de 50
	PIECES_PREMIUM_DOUBLE = 6000, PIECES_PALIER_EN_TROP = 500, -- (≈ la valeur des packs de pièces)
	-- game pass 2X COINS ou VIP de la saison (2026-12-23 ; pas d'empilement : les deux ensemble = x2) : multiplie les
	-- pièces gagnées EN JOUANT (pas celles du passe, des récompenses ou des doublons)
	MULT_X2 = 2,
	-- (2026-12-23) XP d'un match : x1 ; +1 avec le VIP (x2) ; +1 pendant les BONUS_JOUR premières parties du jour (x2 sans
	-- VIP, x3 avec). Jamais au-dessus de XP_MULT_MAX.
	XP_MULT_MAX = 3,
	-- (2026-12-13, LOBBY v5) un achat Robux qui ne peut pas être livré (luck dans un pays restreint, couleur déjà à lui,
	-- temps de luck au-delà de 30 jours) est rendu en pièces : PIECES_PAR_ROBUX pièces par Robux (les packs : 32
	-- à 45 ; (2026-12-22) avant 15 : jamais moins que le meilleur pack)
	PIECES_PAR_ROBUX = 45,
}

---------------------------------------------------------------------------
-- RARETÉS (de la plus commune à la plus rare). prixEq = l'ancien « prix » de la rareté (les vieux menus et la carte
-- d'arme du HUD colorent par prix) ; doublon = pièces rendues pour un objet déjà possédé.
---------------------------------------------------------------------------
C.RARETES = {
	-- (2026-12-12) doublons et skin shop recalés sur la nouvelle économie (pièces plus rares, caisses plus chères)
	-- (2026-12-15) ÉCHELLE À 6 NIVEAUX (demande du user) : COMMON, UNCOMMON, RARE, EPIC, LEGENDARY, MYTHIC (+ LIMITED
	-- et SEASON 1 à part). Mêmes rangs 1..8 qu'avant : les tables par rang (ouverture des caisses) et les chances des
	-- caisses ne bougent pas. Progression couleur nette : gris, vert, bleu, violet, or, rouge.
	-- (2026-12-19, DOUBLONS ET ÉCHANGES) vente = pièces pour VENDRE un doublon gardé (bouton SELL de l'inventaire) : ~1/5 du
	-- prix direct de la rareté, jamais plus que le lot de pièces de la même rareté dans les caisses (UNCOMMON 300, RARE
	-- 600-750, EPIC 1 000-2 000, LEGENDARY 2 500, MYTHIC 5 000) : ouvrir des caisses pour revendre ne rapporte pas plus
	-- que les pièces des caisses (~25-40 % de leur prix). nil = ne se vend pas. doublon = pièces rendues d'office pour un
	-- doublon d'un objet qui NE S'ÉCHANGE PAS (skins de départ, passe), comme avant.
	{ id = "COMMON",    nom = "COMMON",    couleur = Color3.fromRGB(160, 168, 182), prixEq = 0,     doublon = 20,   direct = 300 },
	{ id = "UNCOMMON",  nom = "UNCOMMON",  couleur = Color3.fromRGB(60, 205, 95),   prixEq = 300,   doublon = 50,   direct = 750,   vente = 150 },
	{ id = "RARE",      nom = "RARE",      couleur = Color3.fromRGB(50, 135, 255),  prixEq = 1000,  doublon = 120,  direct = 2000,  vente = 400 },
	{ id = "EPIC",      nom = "EPIC",      couleur = Color3.fromRGB(165, 85, 255),  prixEq = 3000,  doublon = 350,  direct = 5000,  vente = 1000 },
	-- (2026-12-12, LOBBY v4) doublon LEGENDARY 900 -> 2 500 et MYTHIC 2 000 -> 5 000 : un skin en double ne vaut jamais
	-- moins que le lot de pièces de la même rareté dans la même caisse (2,500 COINS / 5,000 COINS)
	{ id = "LEGENDARY", nom = "LEGENDARY", couleur = Color3.fromRGB(255, 170, 30),  prixEq = 8000,  doublon = 2500, direct = 12000, vente = 2500 },
	{ id = "MYTHIC",    nom = "MYTHIC",    couleur = Color3.fromRGB(255, 45, 70),   prixEq = 12000, doublon = 5000, direct = 25000, vente = 5000 },
	-- au-dessus de tout : HOLLYQUILL seul (100 exemplaires numérotés, « WINTER 2026 »). Dégradé rouge / or / vert sapin ;
	-- couleur seule (rayons, lumières) = nacre, pour ne jamais ressembler au rouge du MYTHIC.
	{ id = "LIMITED",   nom = "LIMITED",   couleur = Color3.fromRGB(255, 238, 205), prixEq = 20000, doublon = 0,    direct = nil,
		degrade = { Color3.fromRGB(255, 46, 86), Color3.fromRGB(255, 196, 70), Color3.fromRGB(46, 214, 120) } },
	-- (2026-12-12, LOBBY v3) rareté à part du WYRMFIRE : « SEASON 1 », la récompense finale du passe de combat de la
	-- saison 1 (palier 50 de la piste premium, nulle part ailleurs). Dégradé cyan / rose / or (« holographique »),
	-- différent du LIMITED (rouge / or / vert sapin). Ajoutée EN DERNIER pour garder les rangs 1..7 des autres (tables
	-- par rang de l'ouverture des caisses) ; elle ne sort d'aucune caisse et n'est pas au skin shop.
	{ id = "SEASON1",   nom = "SEASON 1",  couleur = Color3.fromRGB(255, 70, 200),  prixEq = 15000, doublon = 2000, direct = nil,
		degrade = { Color3.fromRGB(0, 214, 255), Color3.fromRGB(255, 70, 200), Color3.fromRGB(255, 214, 64) } },
}
C.RARETE = {}
for i, r in ipairs(C.RARETES) do
	r.rang = i
	C.RARETE[r.id] = r
end

---------------------------------------------------------------------------
-- OBJETS
-- type "sheriff" : un skin du Sheriff (id = id de la table SKINS du serveur). couteau = true : il vient avec SON
--                  couteau à lui (débloqué en même temps, choisissable à part dans l'inventaire).
-- type "couteau" : un skin de couteau seul (camo du couteau de base : couleurs et matières, mêmes animations, même
--                  portée, même touché). look = l'apparence (lue par le serveur pour fabriquer Knife_<id>).
-- source : d'où il vient (affiché dans l'inventaire) : "depart", "passe", "caisse", "noel", "offre", "couleur".
-- (2026-12-13, LOBBY v5) COULEUR d'un skin (« variante », ex. RGX Crimson, couleur du RGX Cyber) : source = "couleur",
--   base = id du skin de base, produit = clé de son produit Robux à 10 R$ (C.PRODUITS, type "couleur"), même rareté
--   que sa base, teinte = couleur de sa pastille. Ne s'obtient QUE par ce produit (ni caisse, ni passe, ni offre, ni
--   skin shop ; l'admin peut en donner) ; il faut la BASE pour l'acheter et pour l'équiper. Aides : C.estCouleur,
--   C.baseDe, C.couleursDe, C.gammeDe, C.peutAcheterCouleur. Ajouter une couleur : docs/lobby/ECONOMIE.md (v5).
--   teinte (sur une base qui a des couleurs aussi) = pastille ; compteur = clé de ses kills à vie (C.familleKills).
-- bundle = true : Sheriff + couteau à lui (Hollyquill).
-- (2027-01-01, mission BUNDLES) paire = "K_..." (sur un Sheriff) : l'id du couteau assorti. DEUX objets du même nom et de la même
--   rareté, qui sortent des caisses, s'échangent et se vendent chacun de leur côté ; les menus les relient (C.paireDe).
-- (2026-12-12, LOBBY v4) MÉNAGE (demande du user, « pour l'instant ») : restent les 10 revolvers et les 4 couleurs du
-- RGX, et 2 couteaux : le Classic (tout le monde) et celui du bundle HOLLYQUILL. Les camos, les couteaux seuls et les
-- couteaux assortis (Gaia, Water Gun, RGX : ils prennent le Classic) sont supprimés ; leurs sources Blender et leurs
-- docs restent dans le dépôt. D'autres skins viendront plus tard (les types « couteau » et couteau = true restent prêts).
---------------------------------------------------------------------------
local c3 = Color3.fromRGB
C.OBJETS = {
	-- SHERIFF : les 5 skins de base (COMMON gris ; le joueur en choisit 1 à son entrée, les 4 autres se gagnent dans les QUÊTES :
	-- ReplicatedStorage.QuetesCommun ; (2026-12-23, demande du user) avant : dans le passe)
	{ id = "Service",  type = "sheriff", nom = "Service",  rarete = "COMMON", source = "depart" },
	{ id = "Frontier", type = "sheriff", nom = "Frontier", rarete = "COMMON", source = "quete" },
	{ id = "Marshal",  type = "sheriff", nom = "Marshal",  rarete = "COMMON", source = "quete" },
	{ id = "Ironclad", type = "sheriff", nom = "Ironclad", rarete = "COMMON", source = "quete" },
	{ id = "Tactical", type = "sheriff", nom = "Tactical", rarete = "COMMON", source = "quete" },
	-- (2026-12-14 -> 2026-12-15) Lot de 10 Sheriffs PEU COMMUN sculptés (UNCOMMON vert)
	{ id = "Sovereign",   type = "sheriff", nom = "Sovereign",   rarete = "UNCOMMON", source = "passe" },
	{ id = "Glacier",     type = "sheriff", nom = "Glacier",     rarete = "UNCOMMON", source = "caisse" },
	{ id = "Venom",       type = "sheriff", nom = "Venom",       rarete = "UNCOMMON", source = "caisse" },
	{ id = "Solaris",     type = "sheriff", nom = "Solaris",     rarete = "UNCOMMON", source = "passe" },
	{ id = "Crimsonite",  type = "sheriff", nom = "Crimsonite",  rarete = "UNCOMMON", source = "passe" },
	{ id = "Sakura",      type = "sheriff", nom = "Sakura",      rarete = "UNCOMMON", source = "caisse" },
	{ id = "Cobalt",      type = "sheriff", nom = "Cobalt",      rarete = "UNCOMMON", source = "caisse" },
	{ id = "Viper",       type = "sheriff", nom = "Viper",       rarete = "UNCOMMON", source = "caisse" },
	{ id = "Nebula",      type = "sheriff", nom = "Nebula",      rarete = "UNCOMMON", source = "caisse" },
	{ id = "Aegis",       type = "sheriff", nom = "Aegis",       rarete = "UNCOMMON", source = "caisse" },
	-- (2026-12-15) Lot de 10 Sheriffs RARE cinétiques (RARE bleu — ailes/glissière animées, néons réactifs, finisher Rare)
	{ id = "Valkyrie",    type = "sheriff", nom = "Valkyrie",    rarete = "RARE", source = "caisse" },
	{ id = "Tempest",     type = "sheriff", nom = "Tempest",     rarete = "RARE", source = "caisse" },
	{ id = "Phantom",     type = "sheriff", nom = "Phantom",     rarete = "RARE", source = "caisse" },
	{ id = "Inferno",     type = "sheriff", nom = "Inferno",     rarete = "RARE", source = "caisse" },
	{ id = "Chronos",     type = "sheriff", nom = "Chronos",     rarete = "RARE", source = "passe" },
	{ id = "Ronin",       type = "sheriff", nom = "Ronin",       rarete = "RARE", source = "caisse" },
	{ id = "Pulse",       type = "sheriff", nom = "Pulse",       rarete = "RARE", source = "caisse" },
	{ id = "Eclipse",     type = "sheriff", nom = "Eclipse",     rarete = "RARE", source = "passe" },
	{ id = "Zenith",      type = "sheriff", nom = "Zenith",      rarete = "RARE", source = "caisse" },
	{ id = "Vortex",      type = "sheriff", nom = "Vortex",      rarete = "RARE", source = "caisse" },
	-- (2026-12-15) Lot de 10 Sheriffs ÉPIQUES (EPIC violet — double-cinétique + noyau gyroscopique rotatif + FinisherEpic)
	{ id = "Astral",      type = "sheriff", nom = "Astral",      rarete = "EPIC", source = "caisse" },
	{ id = "Obsidian",    type = "sheriff", nom = "Obsidian",    rarete = "EPIC", source = "caisse" },
	{ id = "Seraph",      type = "sheriff", nom = "Seraph",      rarete = "EPIC", source = "caisse" },
	{ id = "Specter",     type = "sheriff", nom = "Specter",     rarete = "EPIC", source = "caisse" },
	{ id = "Plasma",      type = "sheriff", nom = "Plasma",      rarete = "EPIC", source = "caisse" },
	{ id = "Kitsune",     type = "sheriff", nom = "Kitsune",     rarete = "EPIC", source = "caisse" },
	{ id = "Kraken",      type = "sheriff", nom = "Kraken",      rarete = "EPIC", source = "caisse" },
	{ id = "Titan",       type = "sheriff", nom = "Titan",       rarete = "EPIC", source = "caisse" },
	{ id = "Nova",        type = "sheriff", nom = "Nova",        rarete = "EPIC", source = "caisse" },
	{ id = "Frostwyrm",   type = "sheriff", nom = "Frostwyrm",   rarete = "EPIC", source = "passe" },
	-- skins des caisses : Gaia, le RGX (RGX Cyber), le Water Gun et CURSED TREASURE (LEGENDARY) ; Requiem et Mosquito (MYTHIC)
	{ id = "Gaia",        type = "sheriff", nom = "Gaia",        rarete = "LEGENDARY", source = "caisse" },
	-- compteur = "RGX" : clé historique de ses kills à vie (ses couleurs comptent avec lui ; C.familleKills)
	{ id = "RGX_Green",   type = "sheriff", nom = "RGX Cyber",   rarete = "LEGENDARY", source = "caisse", teinte = c3(43, 255, 110), compteur = "RGX" },
	-- (2026-12-22, demande du user) le RGX et ses couleurs passent de MYTHIC à LEGENDARY
	-- (2026-12-13, LOBBY v5) les 4 COULEURS du RGX Cyber : 10 Robux chacune, il faut le RGX Cyber (plus dans les caisses)
	{ id = "RGX_Crimson", type = "sheriff", nom = "RGX Crimson", rarete = "LEGENDARY", source = "couleur", base = "RGX_Green", produit = "COULEUR_RGX_Crimson", teinte = c3(255, 36, 66) },
	{ id = "RGX_Cobalt",  type = "sheriff", nom = "RGX Cobalt",  rarete = "LEGENDARY", source = "couleur", base = "RGX_Green", produit = "COULEUR_RGX_Cobalt",  teinte = c3(30, 144, 255) },
	{ id = "RGX_Gold",    type = "sheriff", nom = "RGX Gold",    rarete = "LEGENDARY", source = "couleur", base = "RGX_Green", produit = "COULEUR_RGX_Gold",    teinte = c3(255, 208, 38) },
	{ id = "RGX_Violet",  type = "sheriff", nom = "RGX Violet",  rarete = "LEGENDARY", source = "couleur", base = "RGX_Green", produit = "COULEUR_RGX_Violet",  teinte = c3(184, 51, 255) },
	-- (2026-12-23, demande du user) MOSQUITO : revolver laqué noir, ailes de verre, sérum grenat. BOUNTY, VAULT et Noël.
	-- (2026-12-23, demande du user) le Mosquito passe MYTHIC, le Water Gun LEGENDARY (il perd son finisher à 5 kills)
	{ id = "Mosquito",    type = "sheriff", nom = "Mosquito",    rarete = "MYTHIC", source = "caisse" },
	{ id = "WaterGun",    type = "sheriff", nom = "Water Gun",   rarete = "LEGENDARY", source = "caisse" },
	-- (2026-12-23, demande du user) CURSED TREASURE : le revolver du capitaine maudit. BOUNTY, VAULT et Noël.
	{ id = "Pirate",      type = "sheriff", nom = "Cursed Treasure", rarete = "LEGENDARY", source = "caisse" },
	{ id = "Requiem",     type = "sheriff", nom = "Requiem",     rarete = "MYTHIC", source = "caisse" },
	-- (2026-12-12) le WYRMFIRE ne s'obtient QUE au palier 50 de la piste PREMIUM du passe (ni caisse, ni skin shop,
	-- ni offre ; acheter des paliers en Robux pour y arriver reste permis). Ceux qui l'ont déjà le gardent.
	{ id = "Wyrmfire",    type = "sheriff", nom = "Wyrmfire",    rarete = "SEASON1", source = "passe" },
	-- (2026-12-22) DAWNLOTUS (lotus de laque, printemps) et RECKONING. (2026-12-23, demande du user) dans les caisses : BOUNTY,
	-- VAULT et Noël (avant : source = "bientot", « Coming soon » partout ; la source reste prête pour un prochain skin).
	{ id = "Dawnlotus",   type = "sheriff", nom = "Dawnlotus",   rarete = "MYTHIC", source = "caisse" }, -- (2026-12-22, demande du user) avant LEGENDARY
	{ id = "Reckoning",   type = "sheriff", nom = "Reckoning",   rarete = "MYTHIC", source = "caisse" },
	-- (2027-01-01, demande du user) LES SHERIFFS ASSORTIS AUX COUTEAUX : 3 bundles. Leur date : C.SORTIES
	-- (2027-01-02, demande du user) SWITCHBACK (couteau papillon en acier) et ANDROMEDA (karambit galaxie) remplacent WINGBEAT et BIG CATCH,
	-- jamais sortis
	{ id = "Switchback",  type = "sheriff", nom = "Switchback",  rarete = "LEGENDARY", source = "caisse", paire = "K_Switchback" },
	{ id = "Andromeda",   type = "sheriff", nom = "Andromeda",   rarete = "MYTHIC",    source = "caisse", paire = "K_Andromeda" },
	-- (2027-01-02, demande du user) BLACKTHORN (couteau Bowie et son Sheriff, EPIC) remplace LAST TRAIN, jamais sorti
	{ id = "Blackthorn",  type = "sheriff", nom = "Blackthorn",  rarete = "EPIC",      source = "caisse", paire = "K_Blackthorn" },
	-- NOËL 2026 (CHRISTMAS CRATE seulement, jusqu'à la fin de l'événement)
	{ id = "Hollyquill", type = "sheriff", nom = "Hollyquill", rarete = "LIMITED",   source = "noel", couteau = true, bundle = true, limite = "Hollyquill" },

	-- (2026-12-31, mission COUTEAUX) COUTEAUX SEULS : modele = son modèle dans ReplicatedStorage, profil = sa fiche du registre
	-- ReplicatedStorage.Couteaux (gestes, sons, finisher). Ils touchent tous EXACTEMENT comme le Classic. Leur date : C.SORTIES.
	-- Ajouter un couteau : docs/couteaux/AJOUTER_UN_COUTEAU.md
	{ id = "K_Quickdraw", type = "couteau", nom = "Quickdraw",  rarete = "RARE",      source = "caisse", modele = "KnifeMesh_Quickdraw", profil = "Quickdraw" },
	{ id = "K_Switchback", type = "couteau", nom = "Switchback", rarete = "LEGENDARY", source = "caisse", modele = "KnifeMesh_Switchback", profil = "Switchback" },
	{ id = "K_Andromeda", type = "couteau", nom = "Andromeda",  rarete = "MYTHIC",    source = "caisse", modele = "KnifeMesh_Andromeda", profil = "Andromeda" },
	{ id = "K_Blackthorn", type = "couteau", nom = "Blackthorn", rarete = "EPIC",     source = "caisse", modele = "KnifeMesh_Blackthorn", profil = "Blackthorn" },
	-- LES 4 CAMOUFLAGES DU CLASSIC : 10 Robux chacun, pour tout le monde (tout le monde a le Classic). textures = leur dossier
	-- SkinsSA, sortie = leur ligne de C.SORTIES. base = le Classic, qui porte le même id que le Sheriff Service : passer par
	-- C.possedeBase et C.couleursDe(base, "couteau"), jamais par possede(o.base).
	{ id = "K_OilSlick",   type = "couteau", nom = "Oil Slick",  rarete = "COMMON", source = "couleur", base = "Service", sortie = "CAMOS",
		produit = "COULEUR_K_OilSlick",   modele = "KnifeMesh_Camo", textures = "K_OilSlick",   teinte = c3(86, 74, 168) },
	{ id = "K_Dazzle",     type = "couteau", nom = "Dazzle",     rarete = "COMMON", source = "couleur", base = "Service", sortie = "CAMOS",
		produit = "COULEUR_K_Dazzle",     modele = "KnifeMesh_Camo", textures = "K_Dazzle",     teinte = c3(236, 236, 230) },
	{ id = "K_Doodle",     type = "couteau", nom = "Doodle",     rarete = "COMMON", source = "couleur", base = "Service", sortie = "CAMOS",
		produit = "COULEUR_K_Doodle",     modele = "KnifeMesh_Camo", textures = "K_Doodle",     teinte = c3(66, 96, 200) },
	{ id = "K_Wildflower", type = "couteau", nom = "Wildflower", rarete = "COMMON", source = "couleur", base = "Service", sortie = "CAMOS",
		produit = "COULEUR_K_Wildflower", modele = "KnifeMesh_Camo", textures = "K_Wildflower", teinte = c3(238, 120, 150) },
}

---------------------------------------------------------------------------
-- (2026-12-31, mission COUTEAUX) DATES DE SORTIE : RÉGLAGE FACILE, une ligne par arme (heure UNIVERSELLE, UTC : l'hiver, l'heure
-- de Paris moins 1). Avant sa date, une arme n'existe pour personne sauf le OWNER : ni menu, ni caisse, ni achat, ni échange.
-- À l'heure dite tout s'ouvre seul, même pour ceux qui jouent déjà (Economie.surveillerSorties). Une couleur suit son arme.
-- Garder une arme pour plus tard : changer sa ligne. Un couteau ou un Sheriff de bundle (paire) sans ligne ne sort jamais.
-- (2027-01-01, mission BUNDLES) TOUTE LA VAGUE DES COUTEAUX ET DES 3 BUNDLES SORT À LA MÊME HEURE : changer SORTIE_BUNDLES, et elle seule.
---------------------------------------------------------------------------
local SORTIE_BUNDLES = { annee = 2027, mois = 1, jour = 8, heure = 17 } -- vendredi 8 janvier 2027, 18 h à Paris
C.SORTIES = {
	K_Switchback = SORTIE_BUNDLES, Switchback = SORTIE_BUNDLES,
	K_Andromeda  = SORTIE_BUNDLES, Andromeda  = SORTIE_BUNDLES,
	K_Blackthorn = SORTIE_BUNDLES, Blackthorn = SORTIE_BUNDLES,
	K_Quickdraw  = SORTIE_BUNDLES,
	CAMOS       = SORTIE_BUNDLES, -- les 4 camouflages du Classic
}
C.NOUVEAU_JOURS = 14 -- l'étiquette NEW reste au plus 14 jours
-- (2026-12-23, demande du user) LES AUTRES COULEURS À 10 ROBUX : 4 par skin au-dessus de RARE. Leurs lignes (objet, produit) sont
-- écrites ici depuis PalettesCouleurs, avec la rareté de leur skin de base ; leur arme : CouleursSkins.
local PALETTES = require(script.Parent:WaitForChild("PalettesCouleurs"))
do
	local parId = {}
	for _, o in ipairs(C.OBJETS) do parId[o.id] = o end
	for base, teinte in pairs(PALETTES.BASES) do
		if parId[base] then parId[base].teinte = teinte end
	end
	for _, p in ipairs(PALETTES.LISTE) do
		local b = parId[p.base]
		if b then
			table.insert(C.OBJETS, { id = p.id, type = b.type, nom = p.nom, court = p.court, rarete = b.rarete, source = "couleur", base = p.base,
				produit = "COULEUR_" .. p.id, teinte = p.pastille })
		end
	end
end
C.OBJET = {}
for i, o in ipairs(C.OBJETS) do
	o.ordre = i
	C.OBJET[o.id] = o
end
-- heure unix de sortie d'un objet ; nil = pas de date (il est là) ; un couteau de caisse, un camouflage ou un Sheriff de bundle sans
-- date : jamais
do
	local dates = {}
	for _, o in ipairs(C.OBJETS) do
		local s = C.SORTIES[o.sortie or o.base or o.id]
		if s then
			dates[o.id] = DateTime.fromUniversalTime(s.annee, s.mois, s.jour, s.heure or 0, s.minute or 0, 0).UnixTimestamp
		elseif o.type == "couteau" or (C.OBJET[o.base or o.id] and C.OBJET[o.base or o.id].paire) then
			dates[o.id] = math.huge
		end
	end
	function C.dateSortie(id) return id ~= nil and dates[id] or nil end
end
-- (2026-12-13, LOBBY v5) COULEURS DE SKIN : [famille] = { ids de ses couleurs, dans l'ordre de C.OBJETS }. (2026-12-31) famille = l'id
-- du skin de base, sauf les camouflages du couteau Classic : « K:Service » (le Classic et le Sheriff Service ont le même id)
function C.cleFamille(genre, base)
	return (genre == "couteau" and base == "Service") and "K:Service" or base
end
C.COULEURS = {}
for _, o in ipairs(C.OBJETS) do
	if o.base then
		local cle = C.cleFamille(o.type, o.base)
		C.COULEURS[cle] = C.COULEURS[cle] or {}
		table.insert(C.COULEURS[cle], o.id)
	end
end
-- est-ce une couleur d'un skin ?
function C.estCouleur(id)
	local o = id ~= nil and C.OBJET[id] or nil
	return o ~= nil and o.base ~= nil
end
-- id du skin de base d'une couleur (nil si ce n'est pas une couleur)
function C.baseDe(id)
	local o = id ~= nil and C.OBJET[id] or nil
	return o and o.base or nil
end
-- couleurs d'un skin de base, dans l'ordre (sans la base ; {} s'il n'en a pas). Copie : on peut la modifier. genre = "couteau" pour
-- les camouflages du Classic (sans genre, « Service » = le Sheriff)
function C.couleursDe(baseId, genre)
	return table.clone(C.COULEURS[C.cleFamille(genre, baseId)] or {})
end
-- (2027-01-01, mission BUNDLES) L'AUTRE MOITIÉ D'UN BUNDLE EN DEUX OBJETS (champ paire) : l'id du couteau d'un Sheriff, ou du Sheriff
-- d'un couteau ; nil s'il n'en a pas. Une couleur donne la couleur du même nom de l'autre arme (Switchback Ivory <-> le couteau Ivory)
-- si ok(id) l'accepte, sinon son skin de base. Le HOLLYQUILL n'est pas concerné : UN objet, deux armes (bundle = true).
do
	local paires = {}
	for _, o in ipairs(C.OBJETS) do
		if o.paire and C.OBJET[o.paire] then paires[o.id], paires[o.paire] = o.paire, o.id end
	end
	function C.paireDe(id, ok)
		local o = id ~= nil and C.OBJET[id] or nil
		local autre = o and paires[o.base or o.id] or nil
		if autre and o.court then
			for _, x in ipairs(C.couleursDe(autre)) do
				if C.OBJET[x].court == o.court and (ok == nil or ok(x)) then return x end
			end
		end
		return autre
	end
	-- combien de moitiés de ce bundle a-t-il : 0, 1 ou 2 (nil : pas un bundle en deux objets). possede(id) -> bool
	function C.moitiesBundle(possede, id)
		local o = id ~= nil and C.OBJET[id] or nil
		local base = o and (o.base or o.id)
		if not base or not paires[base] then return nil end
		return (possede(base) and 1 or 0) + (possede(paires[base]) and 1 or 0)
	end
end
-- a-t-il le skin de BASE de cette couleur ? possede(id) -> bool. Le couteau Classic : tout le monde l'a.
function C.possedeBase(possede, o)
	if o.type == "couteau" and o.base == "Service" then return true end
	return possede(o.base) == true
end
-- la gamme d'un skin (pour ses pastilles) : { base, couleur 1, couleur 2... } depuis la base OU une de ses couleurs ;
-- { id } pour un skin sans couleur
function C.gammeDe(id, genre)
	local o = id ~= nil and C.OBJET[id] or nil
	local base = C.baseDe(id) or id
	local t = { base }
	for _, c in ipairs(C.COULEURS[C.cleFamille((o and o.base and o.type) or genre, base)] or {}) do table.insert(t, c) end
	return t
end
-- peut-il ACHETER cette couleur ? possede(id) -> bool (possession réelle, pas le mode testeur). Vrai seulement si
-- c'est une couleur avec un produit, qu'il a la base et pas déjà la couleur. 2e valeur si faux : "inconnu",
-- "possede" (déjà à lui) ou "base" (il lui manque le skin de base)
function C.peutAcheterCouleur(possede, id)
	local o = id ~= nil and C.OBJET[id] or nil
	if not o or not o.base or not o.produit or not C.PRODUIT[o.produit] then return false, "inconnu" end
	if possede(id) then return false, "possede" end
	if not C.possedeBase(possede, o) then return false, "base" end
	return true
end
-- clé du compteur de KILLS À VIE d'un skin (attribut KillsArmes) : une couleur compte avec son skin de base ; un skin
-- peut garder une clé historique (compteur, ex. "RGX" pour le RGX Cyber et ses couleurs). Avant : préfixe "RGX_" codé
-- en dur (ArenaServer.familleSkin, AnimsSkins.familleSkin) ; même résultat pour tous les skins d'aujourd'hui.
function C.familleKills(id)
	if id == nil then return nil end
	id = tostring(id)
	local base = C.baseDe(id) or id
	local o = C.OBJET[base]
	return (o and o.compteur) or base
end
-- (2026-12-16) LES 5 SHERIFFS DE DÉPART : le joueur en choisit 1 gratuitement à son entrée. (2026-12-23, demande du user) les 4
-- autres se débloquent dans les QUÊTES (QuetesCommun.ARMES) ; avant : piste gratuite du passe, paliers 3, 6, 10 et 15.
C.STARTERS = { "Service", "Frontier", "Marshal", "Ironclad", "Tactical" }
C.STARTER = { Service = true, Frontier = true, Marshal = true, Ironclad = true, Tactical = true }
function C.estStarter(id)
	return type(id) == "string" and C.STARTER[id] == true
end
-- le couteau de base (« Classic ») : tout le monde l'a ; c'est le couteau des skins de base (Knife_Service)
C.COUTEAU_CLASSIC = "Service"
C.NOM_COUTEAU_CLASSIC = "Classic"

---------------------------------------------------------------------------
-- (2026-12-12, LOBBY v4) LOTS : ce qui sort d'une caisse et n'est pas un skin (pièces, XP, une autre caisse).
-- Format STABLE : docs/lobby_v4/menage/FORMAT_LOTS.md. id « L_... » ; rarete = celle du lot ; r = une récompense au
-- format du passe ({ t = "pieces", n } / { t = "xp", n } / { t = "caisse", id, n } ; jamais objet ni lot). Jamais
-- sauvegardés chez le joueur (ils deviennent tout de suite des pièces, de l'XP ou une caisse) : renommables sans
-- migration. Rempli au chargement : type = "lot", ordre = 1000 + i (après les skins), nom (en bas du module).
-- RÈGLE DES RARETÉS (la même partout) : pièces < 200 COMMON, < 500 UNCOMMON, < 1 000 RARE, < 2 500 EPIC,
-- < 5 000 LEGENDARY, sinon MYTHIC ; XP 300 / 750 / 1 500 = COMMON / UNCOMMON / RARE ; caisses : OUTLAW EPIC,
-- BOUNTY LEGENDARY, LEGEND VAULT MYTHIC. Un lot ne donne jamais une caisse de Noël ni la STARTER (pas vendue).
-- (2027-01-02, demande du user) PLUS DE PIÈCES NI D'XP DANS LES CAISSES : leurs lots sont supprimés, il reste les caisses. Le serveur
-- le revérifie au démarrage (Economie).
---------------------------------------------------------------------------
local function lot(id, rarete, r) return { id = id, rarete = rarete, r = r } end
C.LOTS = {
	lot("L_CRATE_Vault",  "MYTHIC",    { t = "caisse", id = "Vault", n = 1 }),
	lot("L_CRATE_Bounty", "LEGENDARY", { t = "caisse", id = "Bounty", n = 1 }),
	lot("L_CRATE_Outlaw", "EPIC",      { t = "caisse", id = "Outlaw", n = 1 }),
}
C.LOT = {}
for i, l in ipairs(C.LOTS) do
	l.type, l.ordre = "lot", 1000 + i
	C.LOT[l.id] = l
end

---------------------------------------------------------------------------
-- CAISSES. chances = % par rareté ; chaque entrée d'une rareté (skin ou lot) a la même part. Un skin indisponible (pas
-- installé, épuisé, ou unique et déjà possédé) sort de la liste : sa part revient aux autres (C.chances). Toujours 100 %.
-- objets = ids de skins (C.OBJET) et de lots (C.LOT, « L_... »).
-- prix en pièces ; produit = clé du produit Robux (C.PRODUITS) qui ouvre la même caisse. SANS prix : jamais vendue (ni
-- pièces ni Robux) mais montrée dans le lobby et le menu des caisses (la STARTER : gagnée dans le passe et la connexion).
---------------------------------------------------------------------------
-- (2026-12-12, LOBBY v2) prix revus (Starter 250 -> 300, Outlaw 800 -> 1 500, Bounty 2 000 -> 4 000, Vault 5 000 ->
-- 10 000) ; le Wyrmfire sort des caisses (passe premium seulement) ; la CHRISTMAS CRATE devient très très rare.
-- (2026-12-16) prix divisés par 2 proportionnellement (Outlaw 2 500 -> 1 250, Bounty 6 500 -> 3 250, Vault 16 000 ->
-- 8 000, Christmas 25 000 -> 12 500) : ~3 h pour la Christmas Crate à 45 kills/partie sans 2X Coins (au lieu de ~6 h).
-- (2026-12-12, LOBBY v4) ménage des skins : Gaia, les RGX et le Water Gun gardent EXACTEMENT leurs chances d'avant
-- (Outlaw : Gaia 1 % ; Bounty : Gaia 4,5 %, chaque RGX / Water Gun 0,71 % ; Vault : Gaia 10 %, chaque RGX / Water Gun
-- 2,86 % ; Noël : HOLLYQUILL 0,2 %, X2 0,4 %) ; les trous sont remplis par des LOTS. Calculs : docs/lobby/ECONOMIE.md.
-- gagnable = true : jamais achetable (ni pièces ni Robux), seulement gagnée (cadeau du 10e jour) ; cachée sans en avoir.
-- base = id de la caisse dont elle prend le modèle 3D et l'image (avec un badge « X2 »).
-- (2026-12-23, demande du user « remplir les caisses ») les lots de pièces laissent la place à 28 skins : ouvrir une
-- caisse donne presque toujours un skin. Étude, contre-calcul et tableau avant / après : docs/economie_v6/.
-- fixe = { [id] = % } : chance écrite d'un skin, qui ne bouge pas quand on ajoute ou retire des skins de sa rareté (C.chances).
-- LE RGX : 4,5 % dans la BOUNTY et 10 % dans la VAULT, validé par le user. Le HOLLYQUILL : 0,2 % (0,4 % dans la X2).
-- Les 6 skins du passe (Crimsonite, Sovereign, Solaris, Chronos, Eclipse, Frostwyrm) et le Wyrmfire ne sont dans AUCUNE
-- caisse, ni maintenant ni plus tard. Le serveur revérifie tout ça au démarrage (Economie).
local PEU_COMMUNS = { "Glacier", "Venom", "Sakura", "Cobalt", "Viper", "Nebula", "Aegis" }
local RARES = { "Valkyrie", "Tempest", "Phantom", "Inferno", "Ronin", "Pulse", "Zenith", "Vortex" }
local EPIQUES = { "Astral", "Obsidian", "Seraph", "Specter", "Plasma", "Kitsune", "Kraken", "Titan", "Nova" }
local MYTHIQUES = { "Mosquito", "Requiem", "Dawnlotus", "Reckoning" }
-- (2026-12-23) les parts par rareté n'ont pas bougé : Mosquito, Water Gun et Pirate se rangent dans leur rareté, qui se partage
-- autrement. Le RGX est à part : sa chance est fixe. Calculs et contre-calcul : docs/economie_v7.
local LEGENDAIRES = { "Gaia", "WaterGun", "Pirate" }
-- (2026-12-31, mission COUTEAUX) les couteaux se rangent dans la part de LEUR rareté, qui ne bouge pas. Listes à part : EPIQUES sert
-- aussi à la FIRST SHOT CRATE ((2027-01-02, demande du user) avec les couteaux RARE et EPIC dès leur sortie). Avant leur date (C.SORTIES) ils sont « indisponibles » : les
-- chances sont exactement celles d'avant. Pas de SWITCHBACK dans l'OUTLAW (la place de Gaia). Calculs : docs/couteaux/ECONOMIE_COUTEAUX.md
-- (2027-01-01, mission BUNDLES) chaque bundle = deux entrées, son Sheriff et son couteau, dans les mêmes caisses : docs/bundles/ECONOMIE_BUNDLES.md
local COUTEAUX_RARES = { "K_Quickdraw" }
-- (2027-01-02, mission SKINS V3) BLACKTHORN, le bundle EPIC ; LAST TRAIN supprimé : docs/skins_v3/ECONOMIE_SKINS_V3.md
local BUNDLES_EPIQUES = { "Blackthorn", "K_Blackthorn" }
local BUNDLES_LEGENDAIRES = { "Switchback", "K_Switchback" }
local BUNDLES_MYTHIQUES = { "Andromeda", "K_Andromeda" }
-- entrees("Gaia", RARES, ...) : une seule liste d'ids
local function entrees(...)
	local l = {}
	for _, x in ipairs({ ... }) do
		if type(x) == "table" then table.move(x, 1, #x, #l + 1, l) else table.insert(l, x) end
	end
	return l
end
C.CAISSES = {
	-- (2026-12-12, LOBBY v4) STARTER : plus vendue (sans skin, l'acheter serait une loterie de pièces) ; un cadeau du
	-- passe gratuit (12 en tout) et de la connexion (jour 3) : un skin ou une vraie caisse.
	{ id = "Starter", nom = "STARTER CRATE", couleur = c3(80, 195, 110),
		-- (2026-12-23) 56 % de skins UNCOMMON ; (2027-01-02, demande du user) ni pièces ni XP : un skin à chaque fois (84 % UNCOMMON,
		-- 12 % RARE), ou une vraie caisse (4 %)
		accroche = "A skin every time, or a better crate", chances = { LEGENDARY = 0.5, EPIC = 3.5, RARE = 12, UNCOMMON = 84 },
		objets = entrees("L_CRATE_Bounty", "L_CRATE_Outlaw", RARES, PEU_COMMUNS) },
	{ id = "Outlaw", nom = "OUTLAW CRATE", prix = 1250, produit = "CAISSE_OUTLAW", couleur = c3(70, 140, 255),
		accroche = "Chance of GAIA", chances = { LEGENDARY = 2, EPIC = 10, RARE = 32, UNCOMMON = 56 },
		objets = entrees("Gaia", "L_CRATE_Bounty", EPIQUES, BUNDLES_EPIQUES, RARES, COUTEAUX_RARES, PEU_COMMUNS) },
	{ id = "Bounty", nom = "BOUNTY CRATE", prix = 3250, produit = "CAISSE_BOUNTY", couleur = c3(165, 90, 245),
		-- (2026-12-13, LOBBY v5) les 4 couleurs du RGX sortent des caisses (10 Robux chacune, il faut le RGX Cyber) : chaque
		-- entrée qui reste garde EXACTEMENT sa chance (RGX Cyber, Water Gun, LEGEND VAULT : 0,714 % chacun) ; la part
		-- libérée (4 x 0,714 = 2,857 %) va au lot le plus commun de la caisse (750 COINS : 50 % -> 52,857 %).
		-- (2026-12-22) le RGX devient LEGENDARY : il prend la chance d'un légendaire (4,5 %, comme GAIA), les autres
		-- entrées ne bougent pas (Water Gun et LEGEND VAULT 0,714 %, GAIA et 2,500 COINS 4,5 %) ; la part RARE paie.
		-- (2026-12-23) des skins à la place des pièces : RGX 4,5 % (fixe), les 3 autres LEGENDARY 3 % chacun, les 4 MYTHIC et la
		-- LEGEND VAULT 0,5 % chacun
		accroche = "Chance of a Mythic", chances = { MYTHIC = 2.5, LEGENDARY = 13.5, EPIC = 36, RARE = 48 }, fixe = { RGX_Green = 4.5 },
		objets = entrees(MYTHIQUES, BUNDLES_MYTHIQUES, "L_CRATE_Vault", "RGX_Green", LEGENDAIRES, BUNDLES_LEGENDAIRES, EPIQUES, BUNDLES_EPIQUES, RARES, COUTEAUX_RARES) },
	{ id = "Vault", nom = "LEGEND VAULT", prix = 8000, produit = "CAISSE_VAULT", couleur = c3(255, 165, 40),
		-- (2026-12-13, LOBBY v5) sans les 4 couleurs du RGX : RGX Cyber, Water Gun et 5,000 COINS gardent 2,857 % chacun ;
		-- la part libérée (11,43 %) va aux lots les plus communs (2,000 et 1,500 COINS : 25 % -> 30,71 % chacun).
		-- (2026-12-22) le RGX devient LEGENDARY : 10 % comme les autres légendaires de la VAULT (la part EPIC paie)
		-- (2026-12-23) plus une seule pièce : EPIC ou mieux à chaque fois ; RGX 10 % (fixe), les 4 MYTHIC 2 % chacun
		accroche = "Best Mythic odds", chances = { MYTHIC = 8, LEGENDARY = 30, EPIC = 62 }, fixe = { RGX_Green = 10 },
		objets = entrees(MYTHIQUES, BUNDLES_MYTHIQUES, "RGX_Green", LEGENDAIRES, BUNDLES_LEGENDAIRES, EPIQUES, BUNDLES_EPIQUES) },
	-- NOËL 2026 : seule source du bundle HOLLYQUILL (100 exemplaires dans tout le jeu). evenement = "noel".
	-- (2026-12-12) TRÈS TRÈS RARE (demande du user) : 15 000 pièces ou 799 R$, HOLLYQUILL 0,2 % (avant 1 500 / 119 R$ / 0,5 %).
	-- (2026-12-12, LOBBY v4) le HOLLYQUILL est le seul skin ; le reste : une vraie caisse 1 fois sur 4 (LEGEND VAULT 4 %,
	-- BOUNTY 12 %, OUTLAW 10 %) et des pièces. Quand les 100 sont partis, sa part revient aux autres (chances affichées).
	{ id = "Noel", nom = "CHRISTMAS CRATE", prix = 12500, produit = "CAISSE_NOEL", couleur = c3(255, 46, 86), evenement = "noel",
		-- (2026-12-23) HOLLYQUILL inchangé ; le reste devient EPIC ou mieux à chaque fois (une vraie caisse 1 fois sur 9)
		accroche = "Only 100 HOLLYQUILL in the whole game", chances = { LIMITED = 0.2, MYTHIC = 7, LEGENDARY = 30, EPIC = 62.8 },
		objets = entrees("Hollyquill", MYTHIQUES, BUNDLES_MYTHIQUES, "L_CRATE_Vault", LEGENDAIRES, BUNDLES_LEGENDAIRES, "L_CRATE_Bounty", EPIQUES, BUNDLES_EPIQUES) },
	-- CHRISTMAS CRATE X2 : le cadeau du 10e jour pendant Noël. Mêmes entrées, chances propres (affichées) : HOLLYQUILL
	-- x2 (0,4 %) et LEGEND VAULT x2 (8 %), le reste pareil, moins de 300 COINS. Jamais achetable.
	{ id = "NoelX2", nom = "CHRISTMAS CRATE X2", gagnable = true, x2 = true, base = "Noel", couleur = c3(255, 196, 70), evenement = "noel",
		-- (2026-12-23) gratuite et par 5 : HOLLYQUILL doublé, le reste plus modeste que dans la caisse payante
		accroche = "2X HOLLYQUILL CHANCE", chances = { LIMITED = 0.4, MYTHIC = 2.5, LEGENDARY = 12, EPIC = 36, RARE = 49.1 },
		objets = entrees("Hollyquill", MYTHIQUES, BUNDLES_MYTHIQUES, "L_CRATE_Vault", LEGENDAIRES, BUNDLES_LEGENDAIRES, "L_CRATE_Bounty", EPIQUES, BUNDLES_EPIQUES, RARES, COUTEAUX_RARES) },
	-- (2026-12-23, demande du user) LA PREMIÈRE CAISSE : donnée UNE fois par compte, à la fin de sa toute première partie
	-- (Economie, E.finMatch). Caisse à part : son nom et son look à elle. premiere = true : son écran s'ouvre tout seul au retour au
	-- lobby. sansDoublon = true : un skin qu'il n'a pas encore. lie = true : ce skin ne s'échange pas et ne se vend pas (d.lies).
	-- (2027-01-02, demande du user) EPIC 40 %, RARE 60 %, Sheriffs ET couteaux (avant : 100 % EPIC). sansPourcent = true (demande du
	-- user) : les écrans montrent ce qu'elle contient, sans aucun pourcentage. Permis par Roblox parce qu'elle est OFFERTE : jamais
	-- vendue, ni en pièces ni en Robux. Si elle est vendue un jour, retirer sansPourcent (règle des objets aléatoires payants).
	{ id = "Premiere", nom = "FIRST SHOT CRATE", gagnable = true, premiere = true, sansDoublon = true, lie = true, sansPourcent = true, couleur = c3(236, 222, 190),
		accroche = "Your very first crate", chances = { EPIC = 40, RARE = 60 }, objets = entrees(EPIQUES, BUNDLES_EPIQUES, RARES, COUTEAUX_RARES) },
}
C.CAISSE = {}
for i, c in ipairs(C.CAISSES) do
	c.ordre = i
	C.CAISSE[c.id] = c
end
-- refus d'une ouverture quand les chances affichées ne sont plus les bonnes (un couteau vient de sortir) : rien n'est pris
C.COTES_CHANGEES = "The odds just changed. Take a look and open again!"
-- (2026-12-31, mission COUTEAUX) ÉTIQUETTE NEW : date de la sortie la plus récente à un endroit ("COUTEAUX" = l'onglet KNIFE, ou l'id
-- d'une caisse), si elle a moins de C.NOUVEAU_JOURS jours ; nil sinon. sorti(id) -> bool, t = l'heure
function C.sortieRecente(lieu, sorti, t)
	local ids = C.CAISSE[lieu] and C.CAISSE[lieu].objets
	if not ids then
		if lieu ~= "COUTEAUX" then return nil end
		ids = {}
		for _, o in ipairs(C.OBJETS) do
			if o.type == "couteau" then table.insert(ids, o.id) end
		end
	end
	local recente = nil
	for _, id in ipairs(ids) do
		local q = C.dateSortie(id)
		if q and sorti(id) and t - q < C.NOUVEAU_JOURS * 86400 and (not recente or q > recente) then recente = q end
	end
	return recente
end

-- ÉVÉNEMENT DE NOËL 2026 : RÉGLAGE FACILE de la date de fin (heure UNIVERSELLE, UTC). Après cette date, la CHRISTMAS
-- CRATE n'est plus vendue ni donnée ; celles déjà gagnées (pas encore ouvertes) restent ouvrables. (2026-12-23, demande du user)
-- SAUF les 5 du passe PREMIUM : elles se réclament et s'ouvrent toute la saison, même après cette date.
C.NOEL = {
	FIN = { annee = 2027, mois = 1, jour = 6, heure = 0 }, -- = la nuit du 5 au 6 janvier 2027 (00:00 UTC)
	LIMITE = 100,                 -- exemplaires de HOLLYQUILL dans tout le jeu (tous serveurs)
	CLE_LIMITE = "Hollyquill_Noel2026",
	MARQUE = "WINTER 2026",       -- écrit sur chaque exemplaire (avec son numéro « #37 ») ; (2026-12-13, LOBBY v5) avant « CHRISTMAS 2026 »
}
function C.finNoel()
	local f = C.NOEL.FIN
	return DateTime.fromUniversalTime(f.annee, f.mois, f.jour, f.heure, 0, 0).UnixTimestamp
end
function C.noelActif(maintenant)
	return (maintenant or os.time()) < C.finNoel()
end

---------------------------------------------------------------------------
-- (2026-12-23) SAISONS (dates : ReplicatedStorage.Saison, le SEUL endroit à régler). Le VIP dure la saison en cours ;
-- à la fin, ceux qui l'ont eu reçoivent le badge « VIP SEASON n ». d.vipSaisons = { ["1"] = true } : saisons où il l'a.
---------------------------------------------------------------------------
C.SAISONS = require(script.Parent:WaitForChild("Saison"))
local enStudio = game:GetService("RunService"):IsStudio()
-- { n, debut, fin } en heures unix ; debut et fin = nil tant que la date n'est pas écrite. Studio seulement : l'attribut
-- ReplicatedStorage « TestSaison » = heure unix de DÉBUT de la saison 1 (tests : fin de saison, reconnexion) ; 0 = pas
-- commencée. Sans cet attribut et sans date écrite, la saison 1 est « en cours depuis ce matin » DANS STUDIO, pour que la page
-- VIP se voie ; dans le vrai jeu, sans date : pas de VIP en vente.
local function dates(s)
	local a, m, j = string.match(tostring(s.DEBUT or ""), "^(%d%d%d%d)%-(%d%d?)%-(%d%d?)$")
	local debut
	if a then
		local ok, t = pcall(function()
			return DateTime.fromUniversalTime(tonumber(a), tonumber(m), tonumber(j), 0, 0, 0).UnixTimestamp
		end)
		debut = ok and t or nil
	end
	if enStudio and s.NUMERO == 1 then
		local test = tonumber(script.Parent:GetAttribute("TestSaison"))
		if test then debut = test > 0 and test or nil else debut = debut or (os.time() // 86400 * 86400) end
	end
	return { n = s.NUMERO, debut = debut, fin = debut and debut + math.max(1, tonumber(s.JOURS) or 60) * 86400 or nil,
		jours = math.max(1, tonumber(s.JOURS) or 60) }
end
function C.saison(n)
	for _, s in ipairs(C.SAISONS) do
		if s.NUMERO == tonumber(n) then return dates(s) end
	end
	return nil
end
-- la saison EN COURS, ou nil. maintenant = os.time() côté serveur, workspace:GetServerTimeNow() côté client
function C.saisonActuelle(maintenant)
	maintenant = maintenant or os.time()
	for _, s in ipairs(C.SAISONS) do
		local d = dates(s)
		if d.debut and maintenant >= d.debut and maintenant < d.fin then return d end
	end
	return nil
end
-- la prochaine saison pas encore commencée (date écrite ou non), ou nil
function C.saisonProchaine(maintenant)
	maintenant = maintenant or os.time()
	for _, s in ipairs(C.SAISONS) do
		local d = dates(s)
		if not d.debut or d.debut > maintenant then return d end
	end
	return nil
end
-- saisons FINIES (leurs badges sont à donner)
function C.saisonsFinies(maintenant)
	maintenant = maintenant or os.time()
	local l = {}
	for _, s in ipairs(C.SAISONS) do
		local d = dates(s)
		if d.fin and maintenant >= d.fin then table.insert(l, d) end
	end
	return l
end
-- badges « VIP SEASON n » : l'image (faite maison, blender/vip) ; une saison sans image a un dessin de secours
-- (saison suivante : blender/vip/vip_images.py fait le badge n ; envoyer les 2 images sur Roblox et ajouter leurs ID ici)
C.BADGES_VIP = { [1] = 89924084214923 }       -- 512 px : boutique, fête du badge
C.BADGES_VIP_PETIT = { [1] = 91549472030817 } -- 128 px : au-dessus de la tête (plus net en tout petit)
function C.nomBadge(n) return "VIP SEASON " .. tostring(n) end

---------------------------------------------------------------------------
-- (2026-12-23, demande du user) TITRES au-dessus de la tête (lobby) et dans le chat. On montre TOUS ceux que le joueur a et n'a pas
-- retirés (INVENTORY > TITLES) : le VIP s'affiche EN PLUS de OWNER ou ADMIN. Attributs du joueur posés par le serveur : « Titre »
-- (son rôle, ArenaServer), « VIP » et « TitresCaches » = ceux qu'il a retirés, « OWNER,VIP » (Economie, d.titresOff).
---------------------------------------------------------------------------
C.TITRES = { "OWNER", "ADMIN", "VIP" } -- du plus haut au plus bas = de gauche à droite au-dessus de la tête
function C.titresPossedes(pl)
	local l, role = {}, pl:GetAttribute("Titre")
	if role == "OWNER" or role == "ADMIN" then table.insert(l, role) end
	if pl:GetAttribute("VIP") == true then table.insert(l, "VIP") end
	return l
end
function C.titreCache(pl, id)
	local caches = pl:GetAttribute("TitresCaches")
	return type(caches) == "string" and table.find(string.split(caches, ","), id) ~= nil
end
function C.titresMontres(pl)
	local l = {}
	for _, id in ipairs(C.titresPossedes(pl)) do
		if not C.titreCache(pl, id) then table.insert(l, id) end
	end
	return l
end
-- les mêmes en texte coloré (RichText) « [OWNER] [VIP]  » : chat du lobby et tableau des scores du match
C.COULEURS_TITRES = { OWNER = "#FF5A6B", ADMIN = "#8FC4FF", VIP = "#F2CF7E" }
function C.titresRiches(pl)
	local t = ""
	for _, id in ipairs(C.titresMontres(pl)) do
		t ..= string.format('<font color="%s"><b>[%s]</b></font> ', C.COULEURS_TITRES[id] or "#FFFFFF", id)
	end
	return t
end

-- (2026-12-23, demande du user) STATS DES BOTS au hasard, mais toujours les mêmes pour un même bot : tirées de son pseudo. Le
-- tableau des joueurs du lobby (JoueursServeur) et le profil (serveur, Echanges.profilBot) montrent donc le même palier.
C.PALIERS_BOTS = { 3, 35 }
local function graine(s)
	local h = 5381
	for i = 1, #s do h = (h * 33 + string.byte(s, i)) % 2147483647 end
	return h
end
function C.hasardBot(nom) return Random.new(graine(nom)) end -- 1er tirage = son palier
function C.palierBot(nom) return C.hasardBot(nom):NextInteger(C.PALIERS_BOTS[1], C.PALIERS_BOTS[2]) end
function C.appareilBot(nom)
	local x = Random.new(graine(nom .. "#appareil")):NextNumber()
	return (x < 0.5 and "tel") or (x < 0.93 and "pc") or "manette"
end
-- pseudos des bots du serveur en ce moment (attribut « BotsServeur », ServerScriptService.PartieAuto)
function C.botsServeur()
	local t = game:GetService("ReplicatedStorage"):GetAttribute("BotsServeur")
	return type(t) == "string" and t ~= "" and string.split(t, ",") or {}
end

-- (2026-12-13, LOBBY v5) LA LUCK (chance des caisses) : achetée en Robux (produits LUCK_*) ou donnée par l'admin.
-- Données du joueur : d.luck = { perm = x permanent | nil, temp = x temporaire | nil, fin = heure unix de fin du
-- temporaire | nil }. Luck active = la PLUS FORTE (le temporaire seulement s'il court encore ; (2026-12-23) le VIP de la
-- saison donne x2 tant que la saison dure ; la permanente est passée de x1,5 à x2 pour tous) ; jamais d'empilement ;
-- plafond MAX. Effet (C.chances) : la part de chaque rareté de rang >= RANG_MIN (LEGENDARY, MYTHIC,
-- LIMITED, SEASON 1) est multipliée par la luck ; la rareté la PLUS COMMUNE de la caisse paie la différence (puis la
-- suivante si elle ne suffit pas : jamais de part négative) ; total 100 %. MAX = 2 vérifié sur TOUTES les caisses (la
-- plus petite part restante : 9,2 %, 300 COINS de la CHRISTMAS CRATE X2 ; si seule la plus commune payait, le plafond
-- serait 2,45). Le serveur revérifie toutes les caisses au démarrage (Economie). Règle Roblox : une luck achetée est un
-- objet aléatoire payant (« modifie une probabilité ») : effet expliqué en chiffres avant l'achat, chances affichées =
-- chances appliquées pendant qu'elle est active, cachée et refusée dans les pays restreints. Calculs : ECONOMIE.md (v5).
C.LUCK = {
	MAX = 2,                 -- aucune luck au-dessus (achats, VIP ou admin)
	MULT_VIP = 2,            -- (2026-12-23) luck du VIP de la saison
	RANG_MIN = 5,            -- rang de C.RARETES à partir duquel la luck multiplie : LEGENDARY et au-dessus
	DUREE_MAX = 30 * 86400,  -- temps restant maximal d'une luck temporaire (les achats s'ajoutent jusque-là)
}
-- luck active (1 = aucune). luck = { perm, temp, fin, vip } (serveur : E.luckComplete ; client : la table publiée dans
-- l'attribut Lobby) ; vip = heure unix de fin du VIP (2026-12-23) ; maintenant = os.time() côté serveur,
-- workspace:GetServerTimeNow() côté client
function C.luckActive(luck, maintenant)
	if type(luck) ~= "table" then return 1 end
	local m = tonumber(luck.perm) or 1
	local t, fin, vip = tonumber(luck.temp), tonumber(luck.fin), tonumber(luck.vip)
	if t and fin and fin > (maintenant or os.time()) then m = math.max(m, t) end
	if vip and vip > (maintenant or os.time()) then m = math.max(m, C.LUCK.MULT_VIP) end
	return math.clamp(m, 1, C.LUCK.MAX)
end
-- « 2X LUCK », « 1.5X LUCK »
function C.texteLuck(m)
	m = tonumber(m) or 1
	if math.abs(m - math.floor(m + 0.5)) < 0.001 then return string.format("%dX LUCK", math.floor(m + 0.5)) end
	return string.format("%.1fX LUCK", m)
end
-- durée restante « 71:59:12 » (heures:minutes:secondes : aucune lettre, rien à traduire)
function C.formaterDuree(s)
	s = math.max(0, math.floor(tonumber(s) or 0))
	return string.format("%d:%02d:%02d", math.floor(s / 3600), math.floor((s % 3600) / 60), s % 60)
end

-- CHANCES d'une caisse pour un joueur. indispo(id) -> true si le SKIN ne peut pas sortir (pas installé, épuisé, unique
-- déjà possédé) ; jamais demandé pour un lot (un lot peut toujours sortir). Renvoie { { id, rarete, pct, lot }, ... }
-- (lot = true pour un lot, sinon nil) triée de la plus rare à la plus commune (skins avant lots), total 100.
-- (2026-12-13, LOBBY v5) luck = la luck du joueur (C.luckActive ; nil ou 1 = aucune) : voir C.LUCK plus haut.
function C.chances(caisseId, indispo, luck)
	local caisse = C.CAISSE[caisseId]
	if not caisse then return {} end
	local parRarete = {}
	for _, id in ipairs(caisse.objets) do
		local o = C.entree(id)
		if o and (C.LOT[id] or not (indispo and indispo(id))) then
			parRarete[o.rarete] = parRarete[o.rarete] or {}
			table.insert(parRarete[o.rarete], id)
		end
	end
	local total = 0
	for rar, pct in pairs(caisse.chances) do
		if parRarete[rar] then total += pct end
	end
	local res = {}
	if total <= 0 then return res end
	-- part de chaque rareté présente (total 100)
	local part = {}
	for rar in pairs(parRarete) do part[rar] = (caisse.chances[rar] or 0) * 100 / total end
	-- (2026-12-23) entrées à chance FIXE (caisse.fixe = { [id] = % écrit }, ex. le RGX : 4,5 % et 10 %) : leur chance ne
	-- dépend pas du nombre de skins de la même rareté ; les autres se partagent le reste. S'il ne reste QUE des entrées
	-- fixes dans une rareté, le surplus va à la rareté la plus commune.
	local fixe, sommeFixe, libres = caisse.fixe or {}, {}, {}
	for rar, ids in pairs(parRarete) do
		sommeFixe[rar], libres[rar] = 0, 0
		for _, id in ipairs(ids) do
			if fixe[id] then sommeFixe[rar] += fixe[id] * 100 / total else libres[rar] += 1 end
		end
	end
	local commune = nil
	for rar in pairs(part) do
		if libres[rar] > 0 and (not commune or C.RARETE[rar].rang < C.RARETE[commune].rang) then commune = rar end
	end
	if commune then
		for rar, p in pairs(part) do
			if libres[rar] == 0 and p > sommeFixe[rar] then
				part[rar] = sommeFixe[rar]
				part[commune] += p - sommeFixe[rar]
			end
		end
	end
	local sansLuck = table.clone(part)
	-- (2026-12-13, LOBBY v5) LUCK : raretés de rang >= C.LUCK.RANG_MIN multipliées ; la plus commune paie la différence
	-- (puis la suivante si elle ne suffit pas) ; en tout dernier recours (jamais avec C.LUCK.MAX), on renormalise
	luck = math.clamp(tonumber(luck) or 1, 1, C.LUCK.MAX)
	if luck > 1 then
		local enPlus, autres = 0, {}
		for rar, p in pairs(part) do
			if C.RARETE[rar].rang >= C.LUCK.RANG_MIN then
				part[rar] = p * luck
				enPlus += p * (luck - 1)
			elseif p > 0 then
				table.insert(autres, rar)
			end
		end
		table.sort(autres, function(a, b) return C.RARETE[a].rang < C.RARETE[b].rang end)
		for _, rar in ipairs(autres) do
			if enPlus <= 0 then break end
			local pris = math.min(enPlus, part[rar])
			part[rar] -= pris
			enPlus -= pris
		end
		if enPlus > 1e-9 then
			local s = 0
			for _, p in pairs(part) do s += p end
			for rar, p in pairs(part) do part[rar] = p * 100 / s end
		end
	end
	for rar, ids in pairs(parRarete) do
		-- k = effet de la luck sur cette rareté (1 sans luck) ; une entrée fixe le suit aussi (RGX : 4,5 % -> 9 %)
		local k = sansLuck[rar] > 0 and part[rar] / sansLuck[rar] or 0
		for _, id in ipairs(ids) do
			local pct
			if not fixe[id] then
				pct = math.max(0, part[rar] - sommeFixe[rar] * k) / libres[rar]
			elseif libres[rar] > 0 then
				pct = fixe[id] * 100 / total * k
			else
				pct = part[rar] * (fixe[id] * 100 / total) / sommeFixe[rar]
			end
			table.insert(res, { id = id, rarete = rar, pct = pct, lot = C.LOT[id] ~= nil or nil })
		end
	end
	table.sort(res, function(a, b)
		local ra, rb = C.RARETE[a.rarete].rang, C.RARETE[b.rarete].rang
		if ra ~= rb then return ra > rb end
		return C.entree(a.id).ordre < C.entree(b.id).ordre
	end)
	return res
end

-- (2026-12-13, LOBBY v5) chances PAR RARETÉ d'une caisse : { { rarete, pct, n (nombre d'entrées) }, ... } de la plus
-- rare à la plus commune (ex. fiche « DETAILS » de la luck : sans / avec)
function C.chancesParRarete(caisseId, indispo, luck)
	local par, liste = {}, {}
	for _, e in ipairs(C.chances(caisseId, indispo, luck)) do
		local r = par[e.rarete]
		if not r then
			r = { rarete = e.rarete, pct = 0, n = 0 }
			par[e.rarete] = r
			table.insert(liste, r)
		end
		r.pct += e.pct
		r.n += 1
	end
	return liste
end

-- affichage d'un pourcentage (0,52 % ; 4,6 % ; 12 %)
-- (2026-12-23) règle Roblox des objets aléatoires payants : au moins 4 décimales après le premier chiffre qui n'est pas zéro (les
-- zéros de la fin s'enlèvent) : 13,3333 % ; 4,5 % ; 0,2 %
function C.formaterPct(p)
	p = tonumber(p) or 0
	if p <= 0 then return "0%" end
	local dec = p >= 1 and 4 or math.min(8, 4 + math.ceil(-math.log10(p)))
	local t = string.gsub(string.format("%." .. dec .. "f", p), "0+$", "")
	t = string.gsub(t, "%.$", "")
	return t .. "%"
end

---------------------------------------------------------------------------
-- PASSE DE COMBAT (saison 1) : 50 paliers. Le NIVEAU du joueur = son palier. Palier 1 = offert à tous (ses deux
-- récompenses). coutPalier(n) = XP pour passer du palier n au palier n+1.
-- Récompenses : { t = "pieces", n = 100 } | { t = "objet", id = "Frontier" } | { t = "caisse", id = "Starter", n = 1 }
-- PISTE PREMIUM : (2026-12-23, demande du user) des caisses aussi. Acheté en Robux, le premium est donc un « objet aléatoire
-- payant » (règles Roblox) : la fiche d'achat montre TOUT ce qu'il contient et chaque chance avant de payer (fiche = true), et dans
-- les pays où c'est interdit chaque caisse est remplacée par son prix en pièces, écrit sur la case (C.recompensePasse).
---------------------------------------------------------------------------
-- (2026-12-12, LOBBY v2) PLUS LENT (le user trouvait la progression trop rapide) : avant 150 + 25 (n-1), 36 750 XP en
-- tout (~19 h de jeu) ; maintenant 150 + 75 (n-1) plafonné à 2 250, 79 800 XP en tout (~41 h de jeu, ~1 mois à 1 h
-- par jour). Les premiers paliers restent rapides (le 2 en ~1 partie) ; à la fin, ~1 palier par heure de jeu.
-- OBJECTIF = la récompense finale mise en avant dans le menu du passe : le WYRMFIRE, palier 50 de la piste premium.
C.PASSE = { NOM = "SEASON 1", PALIERS_MAX = 50, OBJECTIF = { piste = "P", palier = 50, id = "Wyrmfire" } }
function C.coutPalier(n)
	return math.min(150 + 75 * (math.max(1, n) - 1), 2250)
end
function C.xpTotalPour(palier)
	local t = 0
	for n = 1, palier - 1 do t += C.coutPalier(n) end
	return t
end
local function P(n) return { t = "pieces", n = n } end
local function O(id) return { t = "objet", id = id } end
local function K(id, n) return { t = "caisse", id = id, n = n or 1 } end
-- (2026-12-12) la 1re caisse arrive vite (palier 2) pour que les nouveaux ouvrent leur première caisse dès la 1re partie.
-- (2026-12-23, demande du user) 6 SKINS DU PASSE SEULEMENT (source = "passe" : aucune caisse, aucune vente, ni échange ni
-- revente) : gratuits SOLARIS (13), ECLIPSE (23) et le FROSTWYRM (30, EPIC) ; premium CRIMSONITE (8), SOVEREIGN (18) et
-- CHRONOS (37). Changer un palier déjà joué = une migration (Economie, versionPasse).
-- (2026-12-23, demande du user) des caisses à la place d'une partie des pièces. Aucun skin ne bouge, aucune caisse d'avant
-- n'est retirée, aucun palier ne vaut moins qu'avant (sauf les 500 pièces du 50, retirées exprès : LEGEND VAULT seule).
-- (2026-12-23, demande du user) les 4 Sheriffs COMMON sont partis dans les QUÊTES (paliers 3, 6, 10, 15) : des pièces et des caisses à
-- leur place. Pas de migration : celui qui avait déjà réclamé un de ces paliers garde son Sheriff.
C.PASSE.GRATUIT = {
	P(100), K("Starter"), P(300), K("Starter"), P(150), K("Starter", 2), K("Outlaw"), K("Starter"), P(200), K("Outlaw"),         -- 1-10
	K("Starter", 2), K("Outlaw"), O("Solaris"), P(300), K("Starter", 2), P(200), K("Starter"), K("Outlaw"), P(250), K("Bounty"),    -- 11-20
	P(250), K("Starter"), O("Eclipse"), K("Outlaw"), K("Starter", 2), P(300), K("Bounty"), K("Starter"), P(300), O("Frostwyrm"),  -- 21-30
	K("Outlaw"), P(300), K("Outlaw"), P(300), K("Starter", 2), P(350), K("Starter"), K("Outlaw"), P(350), K("Bounty"),            -- 31-40
	K("Starter", 2), K("Outlaw"), P(350), K("Starter", 2), K("Bounty"), P(400), K("Outlaw"), P(500), K("Outlaw"),                 -- 41-49
	K("Vault"),                                                                                                                    -- 50
}
-- premium : 5 CHRISTMAS CRATE (5, 15, 25, 35, 45), données toute la saison même après Noël (vendues avec le passe) ; le WYRMFIRE
-- seul au 50. Le palier 1 est offert à TOUS : jamais de caisse dessus. Jamais de STARTER ici (elle n'a pas de prix, donc pas de
-- remplacement en pièces dans les pays sans caisses : C.recompensePasse).
C.PASSE.PREMIUM = {
	P(150), K("Outlaw"), P(200), K("Outlaw"), K("Noel"), P(250), K("Bounty"), O("Crimsonite"), K("Outlaw"), P(600),               -- 1-10
	K("Outlaw"), P(250), K("Bounty"), K("Outlaw"), K("Noel"), K("Outlaw"), P(300), O("Sovereign"), K("Outlaw"), P(800),           -- 11-20
	K("Outlaw"), P(300), K("Bounty"), P(300), K("Noel"), P(350), K("Outlaw"), P(350), K("Outlaw"), P(1000),                       -- 21-30
	P(350), K("Outlaw"), P(350), K("Bounty"), K("Noel"), K("Outlaw"), O("Chronos"), P(400), K("Outlaw"), P(1200),                 -- 31-40
	K("Outlaw"), P(400), K("Bounty"), P(400), K("Noel"), K("Outlaw"), P(500), K("Vault"), P(500),                                 -- 41-49
	O("Wyrmfire"),                                                                                                                 -- 50
}
-- (2026-12-16) récompense du palier n de la piste ("F" ou "P") adaptée au Sheriff de départ choisi par le joueur (starter : ne sert
-- plus depuis que les COMMON sont dans les quêtes ; gardé au cas où l'un d'eux reviendrait dans le passe)
-- (2026-12-23) sansCaisses = true : pays où les objets aléatoires payants sont interdits (caisse premium -> son prix en pièces)
function C.recompensePasse(piste, n, starter, sansCaisses)
	local liste = (piste == "P") and C.PASSE.PREMIUM or C.PASSE.GRATUIT
	local r = liste[n]
	if piste == "P" and sansCaisses and type(r) == "table" and r.t == "caisse" then
		return P(C.CAISSE[r.id].prix * (r.n or 1))
	end
	if piste ~= "P" and type(r) == "table" and r.t == "objet" and type(starter) == "string" and starter ~= "Service" and r.id == starter then
		return O("Service")
	end
	return r
end

---------------------------------------------------------------------------
-- RÉCOMPENSES DE CONNEXION : 10 jours. Donnée à la première connexion de chaque jour (UTC). Un jour raté ne remet
-- rien à zéro (on reprend au jour suivant de la série). Après le 10e jour, on recommence au 1er.
-- (2026-12-12) le 10e jour donne la CHRISTMAS CRATE X2 pendant Noël TANT QU'IL RESTE des HOLLYQUILL ; sinon (Noël
-- fini, ou les 100 partis) la BOUNTY CRATE. Montants revus avec la nouvelle économie.
---------------------------------------------------------------------------
-- (2026-12-23, demande du user : « plus alléchant, qu'ils se disent : il faut que je revienne demain » ; le jour 10 ne change pas)
-- le lendemain d'un jour simple est TOUJOURS une caisse, et de plus en plus belle : STARTER, OUTLAW, 2 STARTER, BOUNTY (jour 7, le
-- gros cadeau du milieu : un skin RARE ou mieux), 2 OUTLAW. vedette = true : case mise en avant dans le menu.
-- Avant : 50, 75, STARTER, 100, 300 XP, 125, OUTLAW, 500 XP, 200.
C.CONNEXION = {
	P(150), K("Starter"), P(250), K("Outlaw"), { t = "lot", liste = { P(300), { t = "xp", n = 500 } } }, K("Starter", 2),
	{ t = "caisse", id = "Bounty", n = 1, vedette = true }, { t = "lot", liste = { P(500), { t = "xp", n = 1000 } } }, K("Outlaw", 2),
	-- (2026-12-12, LOBBY v3) pendant Noël (et tant qu'il reste des HOLLYQUILL) : 5 CHRISTMAS CRATE X2, sans pièces
	{ t = "lot", liste = { K("Bounty"), P(250) }, noel = { t = "lot", liste = { K("NoelX2", 5) } } },
}

---------------------------------------------------------------------------
-- (2026-12-22, demandes du user) SÉRIE DE KILLS CUMULÉE : elle continue de partie en partie et s'arrête à la mort (en
-- match normal ; le mode classé n'y touche pas). Perdue, elle peut être remise là où elle était (produit
-- RESTORE_STREAK). Montrée par la grosse flamme à gauche de l'écran (StarterPlayerScripts.FlammeSerie).
---------------------------------------------------------------------------
C.SERIE = {
	MIN_RESTAURER = 3,       -- une série plus petite ne se rachète pas (rien n'est proposé)
	DUREE_RACHAT = 60,       -- (2026-12-23) secondes après la mort pour la racheter ; après, elle est vraiment perdue
	PARTIES_MIN = 3,         -- (2026-12-25, demande du user) rien n'est proposé à un nouveau : il faut avoir fini ce nombre de matchs
	PALIERS = { 1, 5, 10, 25, 50, 100 }, -- la flamme change de couleur à chaque palier
}

---------------------------------------------------------------------------
-- PRODUITS ROBUX (créés par Open Cloud ; leurs ID sont dans C.ID_PRODUITS). Rien qui aide à gagner un combat.
-- type : "pieces" (n), "premium", "premiumPlus" (+ paliers), "paliers" (n), "caisse" (id), "pack" (lot), "gamepass",
-- (2026-12-13, LOBBY v5) "luck" (mult + duree en secondes, ou perm = true ; aleatoire : règles Roblox), "couleur"
-- (objet = id de la couleur ; 10 R$, jamais aléatoire, il faut le skin de base). description = texte anglais de la
-- page d'achat Roblox (créée par Open Cloud : docs/lobby_v5/economie/PRODUITS.md).
-- (2026-12-22) "streak" : remet la série de kills perdue (d.seriePerdue) ; l'achat ne se lance que s'il y en a une.
-- (2027-01-02) "bundle" (bundle = id dans C.BUNDLES) : un Sheriff et son couteau.
-- unique = true : une seule fois par joueur. fiche = true : contenu et chances montrés avant l'achat. aleatoire = true : contient un objet au hasard (règles Roblox : chances
-- affichées avant l'achat, caché dans les pays où c'est interdit).
-- retire = true (2026-12-12, LOBBY v4) : plus proposé nulle part (Et.produitVisible) ; gardé pour honorer un achat en
-- cours. CAISSE_STARTER : la STARTER n'est plus vendue (donne quand même la caisse si un achat arrive).
---------------------------------------------------------------------------
C.PRODUITS = {
	-- (2026-12-22, demande du user) PRIX DE LANCEMENT : tout baisse d'environ 50 à 75 % (sauf la série 25 R$ et les
	-- couleurs 10 R$, décidées par le user). Packs : 32 à 45 pièces par Robux. Caisses : toujours un peu moins chères
	-- que les pièces qu'il faudrait acheter. Raisons et ancienne grille : docs/lobby/ECONOMIE.md (2026-12-22).
	-- Changer un prix ici = le changer AUSSI sur Roblox (Creator Hub ou Open Cloud), sinon l'affichage ment.
	{ cle = "COINS_1", nom = "Pocket of Coins", type = "pieces", n = 800, robux = 25 },
	{ cle = "COINS_2", nom = "Bag of Coins", type = "pieces", n = 1700, robux = 49 },
	{ cle = "COINS_3", nom = "Sack of Coins", type = "pieces", n = 3600, robux = 99 },
	{ cle = "COINS_4", nom = "Chest of Coins", type = "pieces", n = 8500, robux = 199 },
	{ cle = "COINS_5", nom = "Mountain of Coins", type = "pieces", n = 18000, robux = 399 },
	{ cle = "PASS_PREMIUM", nom = "Premium Pass", type = "premium", robux = 149, unique = true, fiche = true },
	{ cle = "PASS_PREMIUM_PLUS", nom = "Premium Pass + 10 Tiers", type = "premiumPlus", n = 10, robux = 229, unique = true, aleatoire = true },
	{ cle = "PALIER_1", nom = "+1 Tier", type = "paliers", n = 1, robux = 15, aleatoire = true },
	{ cle = "PALIER_10", nom = "+10 Tiers", type = "paliers", n = 10, robux = 99, aleatoire = true },
	{ cle = "CAISSE_STARTER", nom = "Starter Crate", type = "caisse", id = "Starter", robux = 20, aleatoire = true, retire = true },
	{ cle = "CAISSE_OUTLAW", nom = "Outlaw Crate", type = "caisse", id = "Outlaw", robux = 35, aleatoire = true },
	{ cle = "CAISSE_BOUNTY", nom = "Bounty Crate", type = "caisse", id = "Bounty", robux = 89, aleatoire = true },
	{ cle = "CAISSE_VAULT", nom = "Legend Vault", type = "caisse", id = "Vault", robux = 179, aleatoire = true },
	{ cle = "CAISSE_NOEL", nom = "Christmas Crate", type = "caisse", id = "Noel", robux = 249, aleatoire = true },
	{ cle = "STARTER_PACK", nom = "Starter Pack", type = "pack", robux = 25, unique = true, aleatoire = true,
		-- (2026-12-12, LOBBY v4) le couteau Rookie (supprimé) est remplacé par 1 000 pièces de plus
		liste = { P(2500), K("Outlaw") } },
	{ cle = "X2_COINS", nom = "2X Coins", type = "gamepass", robux = 129 },
	-- (2026-12-13, LOBBY v5) LUCK des caisses (C.LUCK). Temporaires x2 (temps réel, s'ajoutent jusqu'à 30 jours) et une
	-- permanente x2 (2026-12-23, demande du user ; avant x1,5 : ceux qui l'avaient sont passés à x2 ; une fois : cachée
	-- quand on l'a). Pas d'empilement : la plus forte s'applique.
	{ cle = "LUCK_3H", nom = "2X Luck - 3 Hours", type = "luck", mult = 2, duree = 3 * 3600, robux = 9, aleatoire = true,
		description = "2X LUCK for 3 hours: in every crate, the chance of each LEGENDARY, MYTHIC and LIMITED prize is doubled (the most common prize of the crate gets less). The game shows the new odds while it is active. The timer keeps running when you are offline. Lucks do not add up: the strongest one is used. Buying more time adds to the time left (30 days max)." },
	{ cle = "LUCK_1D", nom = "2X Luck - 1 Day", type = "luck", mult = 2, duree = 86400, robux = 19, aleatoire = true,
		description = "2X LUCK for 24 hours: in every crate, the chance of each LEGENDARY, MYTHIC and LIMITED prize is doubled (the most common prize of the crate gets less). The game shows the new odds while it is active. The timer keeps running when you are offline. Lucks do not add up: the strongest one is used. Buying more time adds to the time left (30 days max)." },
	{ cle = "LUCK_3D", nom = "2X Luck - 3 Days", type = "luck", mult = 2, duree = 3 * 86400, robux = 39, aleatoire = true,
		description = "2X LUCK for 3 days: in every crate, the chance of each LEGENDARY, MYTHIC and LIMITED prize is doubled (the most common prize of the crate gets less). The game shows the new odds while it is active. The timer keeps running when you are offline. Lucks do not add up: the strongest one is used. Buying more time adds to the time left (30 days max)." },
	{ cle = "LUCK_PERM", nom = "2X Luck - Forever", type = "luck", mult = 2, perm = true, robux = 129, aleatoire = true,
		description = "2X LUCK forever: in every crate, the chance of each LEGENDARY, MYTHIC and LIMITED prize is doubled (the most common prize of the crate gets less). The game shows the new odds. Lucks do not add up: with this one, the timed lucks and the luck of the VIP change nothing." },
	-- (2026-12-23, demande du user) VIP DE LA SAISON (developer product : un game pass ne peut pas expirer) : titre au lobby,
	-- tag du chat, luck x2, pièces x2 et XP x2 jusqu'à la fin de la saison, puis le badge « VIP SEASON n » à vie. En vente
	-- seulement pendant une saison. Pays où les objets aléatoires payants sont interdits : vendu SANS la luck (elle ne s'y
	-- applique jamais, et la page le dit). L'ancien game pass (C.VIP_ANCIEN) donne le VIP de la saison 1.
	{ cle = "VIP", nom = "VIP - Season 1", type = "vip", robux = 149,
		description = "VIP for Season 1 (60 days, it ends with the season: the end date is shown in the game). 2X coins and 2X XP from your matches, 2X LUCK in crates (the chance of each LEGENDARY, MYTHIC and LIMITED prize is doubled; not available in some countries), a golden VIP title in the lobby and a VIP chat tag. When the season ends you keep the VIP SEASON 1 badge forever. No advantage in fights." },
	-- (2026-12-13, LOBBY v5) COULEURS DE SKIN : 10 R$ chacune, il faut le skin de base (C.OBJETS : base, produit)
	{ cle = "COULEUR_RGX_Crimson", nom = "RGX Crimson", type = "couleur", objet = "RGX_Crimson", robux = 10, unique = true,
		description = "The Crimson color of the RGX revolver. You need the RGX Cyber first. Yours forever, nothing random." },
	{ cle = "COULEUR_RGX_Cobalt", nom = "RGX Cobalt", type = "couleur", objet = "RGX_Cobalt", robux = 10, unique = true,
		description = "The Cobalt color of the RGX revolver. You need the RGX Cyber first. Yours forever, nothing random." },
	{ cle = "COULEUR_RGX_Gold", nom = "RGX Gold", type = "couleur", objet = "RGX_Gold", robux = 10, unique = true,
		description = "The Gold color of the RGX revolver. You need the RGX Cyber first. Yours forever, nothing random." },
	{ cle = "COULEUR_RGX_Violet", nom = "RGX Violet", type = "couleur", objet = "RGX_Violet", robux = 10, unique = true,
		description = "The Violet color of the RGX revolver. You need the RGX Cyber first. Yours forever, nothing random." },
	-- (2026-12-22) remettre sa série de kills là où elle était avant la mort
	{ cle = "RESTORE_STREAK", nom = "Restore Kill Streak", type = "streak", robux = 25,
		description = "Brings your lost kill streak back to where it was before you were eliminated. Just for the streak: it gives no advantage in matches." },
}
-- ID Roblox des produits (developer products ; X2_COINS = game pass). 0 = pas encore créé.
-- Créés le 2026-12-11 par Open Cloud (expérience 10780163284), avec l'icône et une description en anglais.
C.ID_PRODUITS = {
	COINS_1 = 3743167187, COINS_2 = 3743167280, COINS_3 = 3743167307, COINS_4 = 3743167333, COINS_5 = 3743167451,
	PASS_PREMIUM = 3743167476, PASS_PREMIUM_PLUS = 3743167500, PALIER_1 = 3743167633, PALIER_10 = 3743167664,
	CAISSE_STARTER = 3743167693, CAISSE_OUTLAW = 3743167858, CAISSE_BOUNTY = 3743167880, CAISSE_VAULT = 3743167911,
	CAISSE_NOEL = 3743167937, STARTER_PACK = 3743167959,
	X2_COINS = 2118320332, -- game pass
	-- (2026-12-13, LOBBY v5) créés par le pilote (Open Cloud) d'après docs/lobby_v5/economie/PRODUITS.md ; VIP = game pass
	LUCK_3H = 3744874618, LUCK_1D = 3744874768, LUCK_3D = 3744874786, LUCK_PERM = 3744874803,
	VIP = 3750276757, -- (2026-12-23) VIP de la saison 1 (developer product)
	COULEUR_RGX_Crimson = 3744874974, COULEUR_RGX_Cobalt = 3744874989, COULEUR_RGX_Gold = 3744875014, COULEUR_RGX_Violet = 3744875033,
	RESTORE_STREAK = 3750151785, -- (2026-12-22)
}
C.VIP_ANCIEN = 2121941676 -- (2026-12-23) l'ancien game pass VIP, plus en vente : ses acheteurs ont le VIP de la saison 1
-- (2026-12-23) les produits des couleurs de PalettesCouleurs (même prix et mêmes règles que celles du RGX)
for _, p in ipairs(PALETTES.LISTE) do
	local b = C.OBJET[p.base]
	if b then
		table.insert(C.PRODUITS, { cle = "COULEUR_" .. p.id, nom = p.nom, type = "couleur", objet = p.id, robux = 10, unique = true,
			description = "The " .. p.court .. " color of the " .. b.nom .. (b.type == "couteau" and " knife" or " revolver") .. (b.bundle and " and its knife" or "") .. ". You need the " .. b.nom
				.. (C.paireDe(b.id) and (b.type == "couteau" and " knife" or " revolver") or "") .. " first. Yours forever, nothing random." })
		C.ID_PRODUITS["COULEUR_" .. p.id] = p.produit
	end
end
-- (2026-12-31, mission COUTEAUX) les 4 camouflages du couteau Classic, 10 R$ (produits créés le 31 décembre ; 0 = « Coming soon »)
for _, x in ipairs({ { "K_OilSlick", 3756744324 }, { "K_Dazzle", 3756744355 }, { "K_Doodle", 3756744380 }, { "K_Wildflower", 3756744401 } }) do
	local id, produit = x[1], x[2]
	table.insert(C.PRODUITS, { cle = "COULEUR_" .. id, nom = C.OBJET[id].nom, type = "couleur", objet = id, robux = 10, unique = true,
		description = "The " .. C.OBJET[id].nom .. " look for the Classic knife, the one everybody has. Yours forever, nothing random." })
	C.ID_PRODUITS["COULEUR_" .. id] = produit
end
---------------------------------------------------------------------------
-- (2027-01-02, demande du user) LES BUNDLES EN ROBUX : le Sheriff ET son couteau, d'un seul achat, rien d'aléatoire (permis dans tous
-- les pays). Prix de lancement, exprès bas. Ils sortent aussi des caisses, une moitié à la fois. En vente dès leur date (C.SORTIES).
-- Une moitié déjà à lui arrive en double (à échanger ou à vendre, l'écran le dit avant) ; les deux à lui : plus proposé.
-- Le stand du lobby, la boutique (onglet BUNDLES) et le serveur (A.AcheterBundle, appliquerProduit) lisent cette liste. Ajouter un
-- bundle = une ligne ici + son produit Roblox au MÊME prix. Ordre = celui de l'écran.
---------------------------------------------------------------------------
C.BUNDLES = {
	{ id = "Andromeda",  robux = 249, produit = 3758726294 },
	{ id = "Switchback", robux = 149, produit = 3758726306 },
	{ id = "Blackthorn", robux = 79,  produit = 3758726321 },
}
C.BUNDLE = {}
for i, b in ipairs(C.BUNDLES) do
	local o = C.OBJET[b.id]
	b.ordre, b.sheriff, b.couteau, b.rarete, b.nom, b.cle = i, b.id, o.paire, o.rarete, string.upper(o.nom), "BUNDLE_" .. b.id
	C.BUNDLE[b.id] = b
	table.insert(C.PRODUITS, { cle = b.cle, nom = b.nom .. " BUNDLE", type = "bundle", bundle = b.id, robux = b.robux,
		description = "The " .. o.nom .. " revolver and the " .. o.nom .. " knife, together. Yours forever, nothing random. Looks only: no advantage in matches. If you already have one of them, you get a second copy to trade or sell." })
	C.ID_PRODUITS[b.cle] = b.produit
end
C.PRODUIT = {}
for _, p in ipairs(C.PRODUITS) do C.PRODUIT[p.cle] = p end
function C.produitParId(idRoblox)
	for cle, id in pairs(C.ID_PRODUITS) do
		-- (2026-12-13, LOBBY v5) les ID de game pass (2X COINS, VIP) ne sont jamais des reçus de produits
		if id ~= 0 and id == idRoblox and C.PRODUIT[cle] and C.PRODUIT[cle].type ~= "gamepass" then return C.PRODUIT[cle] end
	end
	return nil
end

---------------------------------------------------------------------------
-- MODE CLASSÉ : duel 1 contre 1 entre vrais joueurs (jamais de bots), premier à 7 kills (4 min max ; égalité = nul).
-- Points (RP) façon Elo : on gagne plus en battant plus fort que soi, on perd des points en perdant.
---------------------------------------------------------------------------
C.CLASSE = {
	RP_DEPART = 1000,
	K = 40, K_PLACEMENT = 60, PLACEMENT = 5,   -- les 5 premiers duels bougent plus (on trouve vite son niveau)
	PALIER_MIN = 5,                             -- débloqué au palier 5 du passe
	KILLS_VICTOIRE = 7, DUREE = 240,
	MEME_ADVERSAIRE_MAX = 3,                    -- plus de 3 duels en 1 h contre le même joueur : plus de RP ni de récompenses
	-- (2026-12-12) RÉGLAGE FACILE : le classé est FERMÉ jusqu'à cette date (heure UNIVERSELLE, UTC), avec un compte à
	-- rebours partout (« RANKED OPENS IN 10 DAYS »). (2026-12-23, le user : « remets en ouverture dans 15 jours »)
	-- 2027-01-07 17:00 UTC (18:00 en France). Les admins peuvent y entrer avant (tests).
	OUVERTURE = { annee = 2027, mois = 1, jour = 7, heure = 17 },
}
function C.classeOuverture()
	local o = C.CLASSE.OUVERTURE
	return DateTime.fromUniversalTime(o.annee, o.mois, o.jour, o.heure, 0, 0).UnixTimestamp
end
C.RANGS = {
	{ id = "IRON",       nom = "IRON",       min = 0,    couleur = c3(140, 132, 126) },
	{ id = "BRONZE",     nom = "BRONZE",     min = 700,  couleur = c3(205, 127, 70) },
	{ id = "SILVER",     nom = "SILVER",     min = 1000, couleur = c3(200, 210, 225) },
	{ id = "GOLD",       nom = "GOLD",       min = 1300, couleur = c3(255, 196, 50) },
	{ id = "PLATINUM",   nom = "PLATINUM",   min = 1600, couleur = c3(80, 225, 210) },
	{ id = "DIAMOND",    nom = "DIAMOND",    min = 1900, couleur = c3(110, 170, 255) },
	{ id = "SIXSHOOTER", nom = "SIXSHOOTER", min = 2200, couleur = c3(255, 70, 90) },
}
-- rang d'un nombre de RP : { id, nom, division ("III", "II", "I" ou ""), couleur, min, prochain (RP du palier suivant
-- ou nil), indice (1..#RANGS), texte ("GOLD II") }
function C.rangDe(rp)
	rp = math.max(0, math.floor(rp or 0))
	local i = 1
	for k, r in ipairs(C.RANGS) do
		if rp >= r.min then i = k end
	end
	local r = C.RANGS[i]
	local suivant = C.RANGS[i + 1]
	local division, minDiv, prochain = "", r.min, suivant and suivant.min or nil
	if suivant then
		-- 3 divisions égales (III -> II -> I)
		local taille = (suivant.min - r.min) / 3
		local d = math.clamp(math.floor((rp - r.min) / taille), 0, 2)
		division = ({ "III", "II", "I" })[d + 1]
		minDiv = math.floor(r.min + d * taille)
		prochain = math.floor(r.min + (d + 1) * taille)
	end
	return { id = r.id, nom = r.nom, division = division, couleur = r.couleur, min = minDiv, prochain = prochain, indice = i,
		texte = division ~= "" and (r.nom .. " " .. division) or r.nom }
end
-- Elo : variation des RP de A (score 1 = victoire, 0,5 = nul, 0 = défaite)
function C.variationElo(rpA, rpB, score, k)
	local attendu = 1 / (1 + 10 ^ ((rpB - rpA) / 400))
	return math.floor(k * (score - attendu) + 0.5)
end

---------------------------------------------------------------------------
-- OUTILS
---------------------------------------------------------------------------
function C.formater(n)
	local s = tostring(math.floor(n or 0))
	local neg = string.sub(s, 1, 1) == "-"
	if neg then s = string.sub(s, 2) end
	local r = s:reverse():gsub("(%d%d%d)", "%1,"):reverse()
	if r:sub(1, 1) == "," then r = r:sub(2) end
	return (neg and "-" or "") .. r
end
-- texte court d'une récompense (« 250 COINS », « STARTER CRATE », « FRONTIER », « +250 XP »)
function C.texteRecompense(r)
	if type(r) ~= "table" then return "" end
	if r.t == "pieces" then return C.formater(r.n) .. " COINS" end
	if r.t == "xp" then return "+" .. C.formater(r.n) .. " XP" end
	if r.t == "caisse" then
		local c = C.CAISSE[r.id]
		return ((r.n or 1) > 1 and (r.n .. "x ") or "") .. (c and c.nom or r.id)
	end
	if r.t == "objet" then
		local o = C.OBJET[r.id]
		return o and string.upper(o.nom) or r.id
	end
	-- (2026-12-13, LOBBY v5) lignes des achats de luck ({ t = "luck", m }) et du VIP ({ t = "vip" })
	if r.t == "luck" then return C.texteLuck(r.m) end
	if r.t == "vip" then return r.n and ("VIP - SEASON " .. r.n) or "VIP" end
	if r.t == "badge" then return C.nomBadge(r.n) end -- (2026-12-23) badge de saison
	if r.t == "streak" then return tostring(r.n or 0) .. " KILL STREAK" end -- (2026-12-22) série restaurée
	if r.t == "lot" then
		local morceaux = {}
		for _, x in ipairs(r.liste) do table.insert(morceaux, C.texteRecompense(x)) end
		return table.concat(morceaux, " + ")
	end
	return ""
end
-- nom affiché d'un couteau (id de skin de Sheriff, id de couteau seul, ou le Classic)
function C.nomCouteau(id)
	if id == nil or id == C.COUTEAU_CLASSIC then return C.NOM_COUTEAU_CLASSIC end
	local o = C.OBJET[id]
	return o and o.nom or tostring(id)
end
-- (2027-01-01, mission BUNDLES) le Sheriff et le couteau d'un bundle portent le même nom : quand il faut savoir LEQUEL (achat, « GET ...
-- FIRST », cadeau), « LAST TRAIN KNIFE » ou « LAST TRAIN SHERIFF » (traduits aussi dans une phrase, voir Traduction) ; sinon le nom tel quel
function C.nomPrecis(id)
	local o = id ~= nil and C.OBJET[id] or nil
	if not o then return tostring(id) end
	if not C.paireDe(id) then return o.nom end
	return string.upper(o.nom) .. (o.type == "couteau" and " KNIFE" or " SHERIFF")
end
-- (2026-12-12, LOBBY v4) entrées d'une caisse : un skin (C.OBJET) ou un lot (C.LOT ; docs/lobby_v4/menage/FORMAT_LOTS.md)
function C.estLot(id)
	return id ~= nil and C.LOT[id] ~= nil
end
function C.entree(id)
	if id == nil then return nil end
	return C.OBJET[id] or C.LOT[id]
end
-- texte affiché d'une entrée de caisse, en MAJUSCULES (« GAIA », « 2,500 COINS », « +750 XP », « BOUNTY CRATE »)
function C.nomEntree(id)
	local o = id ~= nil and C.OBJET[id] or nil
	if o then return string.upper(o.nom) end
	local l = id ~= nil and C.LOT[id] or nil
	return l and C.texteRecompense(l.r) or tostring(id)
end
-- (2026-12-22, demandes du user) NUMÉRO d'un exemplaire : juste « #37 » (plus jamais « #37 / 100 ») ; numéro 0 =
-- exemplaire d'ADMIN, hors des 100 : « #000 ».
function C.texteNumero(numero)
	numero = math.floor(tonumber(numero) or 0)
	return numero <= 0 and "#000" or ("#" .. numero)
end
-- marque d'un exemplaire numéroté (« WINTER 2026  #37 »)
function C.texteExemplaire(numero)
	return C.NOEL.MARQUE .. "  " .. C.texteNumero(numero)
end
-- range des numéros du plus petit au plus grand, les #000 à la fin (le 1er de la liste est celui qu'on affiche)
function C.trierNumeros(l)
	table.sort(l, function(a, b)
		return (a == 0 and math.huge or a) < (b == 0 and math.huge or b)
	end)
	return l
end
-- noms des lots (C.texteRecompense a besoin de C.CAISSE : rempli ici, à la fin)
for _, l in ipairs(C.LOTS) do l.nom = C.texteRecompense(l.r) end

---------------------------------------------------------------------------
-- (2026-12-19) DOUBLONS ET ÉCHANGES ENTRE JOUEURS (demande du user ; serveur : ServerScriptService.Echanges + Economie ;
-- client : ClientLobby.Echanges ; détails : docs/echanges/ECHANGES.md)
-- Un objet a des PARTIES : "S" = le Sheriff d'un skin de Sheriff, "K" = un couteau (couteau seul, ou le couteau d'un
-- bundle comme le HOLLYQUILL : son Sheriff et son couteau s'échangent SÉPARÉMENT, ou ensemble). Chaque partie a un
-- NOMBRE d'exemplaires : un skin déjà possédé qui ressort d'une caisse est GARDÉ (doublon), pour l'échanger ou le vendre.
-- Ne s'échangent JAMAIS (décision du user) : les 5 Sheriffs de départ, les skins du passe de combat (Wyrmfire), le
-- couteau Classic. Pas de pièces dans un échange (que des skins).
---------------------------------------------------------------------------
-- (2026-12-23, demande du user) LE STAND « FREE CRATE » : UNE OUTLAW CRATE par compte. LIKE : aucun jeu ne peut le vérifier.
-- LIKE_COMPTE = false : il reste montré mais ne compte pas pour la caisse, car les Roblox Terms of Use (textes des créateurs) disent
-- « You may not artificially manipulate the user review system for your UGC » : récompenser un like y tombe très probablement.
-- FAVORI : fenêtre officielle de Roblox, avec sa réponse. (2027-01-02, demande du user) plus d'étape « INVITE A FRIEND ».
-- PARTIES_MIN (2027-01-02, demande du user) : matchs à FINIR avant la caisse, comptés par le serveur (d.parties). Sans ça, des comptes
-- neufs créés exprès la prenaient sans jouer, puis échangeaient leur skin vers le compte principal.
C.SOUTIEN = { CAISSE = "Outlaw", LIKE_COMPTE = false, PARTIES_MIN = 1 }
-- étapes à faire, dans l'ordre du menu
function C.etapesSoutien()
	return C.SOUTIEN.LIKE_COMPTE and { "match", "like", "favori" } or { "match", "favori" }
end
C.ECHANGE = {
	MAX_OBJETS = 8,          -- objets au plus de chaque côté d'un échange
	DEMANDE_EXPIRE = 20,     -- s pour accepter une demande d'échange
	COMPTE = 5,              -- s de compte à rebours quand les deux ont accepté (chacun peut encore annuler)
	ATTENTE_DEMANDE = 6,     -- s entre deux demandes au même joueur (pas de harcèlement)
	HISTORIQUE = 20,         -- derniers échanges gardés dans la sauvegarde du joueur
	PARTIES_MIN = 0,         -- (2026-12-30, demande du user) échanges ouverts à tous tout de suite (avant : 10 parties finies, contre
	                         -- les comptes multiples ; remettre un nombre ici suffit à le rétablir)
	DISTANCE_CLIC = 90,      -- studs : on ne clique pas sur un avatar plus loin que ça
}
-- partie principale d'un objet : "K" pour un couteau seul, "S" pour un skin de Sheriff (nil : pas un objet)
function C.partiePrincipale(id)
	local o = id ~= nil and C.OBJET[id] or nil
	if not o then return nil end
	return o.type == "couteau" and "K" or "S"
end
-- la partie g ("S" / "K") existe-t-elle pour cet objet ? (K d'un skin de Sheriff : seulement un bundle avec son couteau)
function C.partieExiste(g, id)
	local o = id ~= nil and C.OBJET[id] or nil
	if not o then return false end
	if g == C.partiePrincipale(id) then return true end
	return g == "K" and o.type == "sheriff" and o.couteau == true
end
-- cette partie d'objet peut-elle s'échanger entre joueurs ?
function C.echangeable(g, id)
	if not C.partieExiste(g, id) then return false end
	if C.estStarter(id) or id == C.COUTEAU_CLASSIC then return false end
	local o = C.OBJET[id]
	-- (2026-12-23) une couleur suit son skin de base : les couleurs du Frostwyrm et du Wyrmfire (passe) ne s'échangent pas
	local b = o.base and C.OBJET[o.base] or o
	return o.source ~= "depart" and o.source ~= "passe" and b.source ~= "passe"
end
-- pièces pour vendre UN doublon de cette partie (nil = ne se vend pas : skins de départ et du passe, couleurs à 10 R$,
-- exemplaires LIMITED qui ne se vendent pas)
function C.prixVente(g, id)
	if not C.echangeable(g, id) then return nil end
	local o = C.OBJET[id]
	if o.source == "couleur" then return nil end
	local r = C.RARETE[o.rarete]
	return r and r.vente or nil
end
-- clé d'une partie (« S:Gaia », « K:Hollyquill ») : nombres et numéros publiés au client (attribut Lobby : nb, num)
function C.clePartie(g, id)
	return tostring(g) .. ":" .. tostring(id)
end

return C
