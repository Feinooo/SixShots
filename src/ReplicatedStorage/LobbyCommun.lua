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
	PIECES_KILL = 5, PIECES_TETE = 2,       -- + 2 si headshot (avant 10 + 5)
	KILLS_PAYES_MAX = 20,                   -- au-delà, les kills d'une partie ne rapportent plus de pièces ni d'XP (anti-farm)
	PIECES_FIN = 20,                        -- partie finie (présent au moins PRESENCE_MIN secondes dans le match)
	PIECES_PLACE = { 30, 20, 10 },          -- 1er, 2e, 3e
	XP_KILL = 15, XP_TETE = 5,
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
	-- game pass 2X COINS : multiplie les pièces gagnées EN JOUANT (pas celles du passe, des récompenses ou des doublons)
	MULT_X2 = 2,
}

---------------------------------------------------------------------------
-- RARETÉS (de la plus commune à la plus rare). prixEq = l'ancien « prix » de la rareté (les vieux menus et la carte
-- d'arme du HUD colorent par prix) ; doublon = pièces rendues pour un objet déjà possédé.
---------------------------------------------------------------------------
C.RARETES = {
	-- (2026-12-12) doublons et skin shop recalés sur la nouvelle économie (pièces plus rares, caisses plus chères)
	{ id = "STANDARD",  nom = "STANDARD",  couleur = Color3.fromRGB(125, 132, 146), prixEq = 0,     doublon = 20,   direct = 300 },
	{ id = "UNCOMMON",  nom = "UNCOMMON",  couleur = Color3.fromRGB(80, 195, 110),  prixEq = 300,   doublon = 50,   direct = 750 },
	{ id = "RARE",      nom = "RARE",      couleur = Color3.fromRGB(70, 140, 255),  prixEq = 1000,  doublon = 120,  direct = 2000 },
	{ id = "EPIC",      nom = "EPIC",      couleur = Color3.fromRGB(165, 90, 245),  prixEq = 3000,  doublon = 350,  direct = 5000 },
	{ id = "LEGENDARY", nom = "LEGENDARY", couleur = Color3.fromRGB(255, 165, 40),  prixEq = 8000,  doublon = 900,  direct = 12000 },
	{ id = "MYTHIC",    nom = "MYTHIC",    couleur = Color3.fromRGB(43, 255, 110),  prixEq = 12000, doublon = 2000, direct = 25000 },
	-- au-dessus de tout : HOLLYQUILL seul (100 exemplaires numérotés). Dégradé rouge / or / vert sapin.
	{ id = "LIMITED",   nom = "LIMITED",   couleur = Color3.fromRGB(255, 46, 86),   prixEq = 20000, doublon = 0,    direct = nil,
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
--                  couteau assorti (débloqué en même temps, choisissable à part dans l'inventaire). Tous les skins
--                  dont le Knife_<id> diffère du Classic l'ont (vérifié en jeu le 2026-12-11) : avant le lobby, le
--                  couteau suivait le skin, donc un ancien joueur garde le couteau qu'il voyait.
-- type "couteau" : un skin de couteau seul (camo du couteau de base : couleurs et matières, mêmes animations, même
--                  portée, même touché). look = l'apparence (lue par le serveur pour fabriquer Knife_<id>).
-- source : d'où il vient (affiché dans l'inventaire) : "depart", "passe", "caisse", "noel", "offre".
-- bundle = true : Sheriff + couteau à lui (Hollyquill).
---------------------------------------------------------------------------
local c3 = Color3.fromRGB
C.OBJETS = {
	-- SHERIFF : de départ et skins de base (passe gratuit)
	{ id = "Service",  type = "sheriff", nom = "Service",  rarete = "STANDARD", source = "depart" },
	{ id = "Frontier", type = "sheriff", nom = "Frontier", rarete = "STANDARD", source = "passe" },
	{ id = "Marshal",  type = "sheriff", nom = "Marshal",  rarete = "UNCOMMON", source = "passe" },
	{ id = "Ironclad", type = "sheriff", nom = "Ironclad", rarete = "UNCOMMON", source = "passe" },
	{ id = "Tactical", type = "sheriff", nom = "Tactical", rarete = "RARE",     source = "passe" },
	-- camos du RGX (caisses) ; ceux du passe
	{ id = "Stock",    type = "sheriff", nom = "Stock",      rarete = "STANDARD",  source = "caisse" },
	{ id = "Tan",      type = "sheriff", nom = "Desert Tan", rarete = "UNCOMMON",  source = "caisse", couteau = true },
	{ id = "Arctic",   type = "sheriff", nom = "Arctic",     rarete = "UNCOMMON",  source = "caisse", couteau = true },
	{ id = "Carbon",   type = "sheriff", nom = "Carbon",     rarete = "RARE",      source = "caisse", couteau = true },
	{ id = "Heritage", type = "sheriff", nom = "Heritage",   rarete = "RARE",      source = "caisse", couteau = true },
	{ id = "Sunset",   type = "sheriff", nom = "Sunset",     rarete = "RARE",      source = "passe", couteau = true },
	{ id = "Gold",     type = "sheriff", nom = "Gold",       rarete = "EPIC",      source = "caisse", couteau = true },
	{ id = "Sakura",   type = "sheriff", nom = "Sakura",     rarete = "EPIC",      source = "passe", couteau = true },
	{ id = "Jade",     type = "sheriff", nom = "Jade",       rarete = "EPIC",      source = "passe", couteau = true },
	{ id = "Cyber",    type = "sheriff", nom = "Cyber",      rarete = "EPIC",      source = "caisse", couteau = true },
	{ id = "Damascus", type = "sheriff", nom = "Damascus",   rarete = "EPIC",      source = "passe", couteau = true },
	{ id = "Void",     type = "sheriff", nom = "Void",       rarete = "LEGENDARY", source = "caisse", couteau = true },
	{ id = "Obsidian", type = "sheriff", nom = "Obsidian Ember", rarete = "LEGENDARY", source = "passe", couteau = true },
	{ id = "Gaia",     type = "sheriff", nom = "Gaia",       rarete = "LEGENDARY", source = "caisse", couteau = true },
	{ id = "RGX_Green",   type = "sheriff", nom = "RGX Cyber",   rarete = "MYTHIC", source = "caisse", couteau = true },
	{ id = "RGX_Crimson", type = "sheriff", nom = "RGX Crimson", rarete = "MYTHIC", source = "caisse", couteau = true },
	{ id = "RGX_Cobalt",  type = "sheriff", nom = "RGX Cobalt",  rarete = "MYTHIC", source = "caisse", couteau = true },
	{ id = "RGX_Gold",    type = "sheriff", nom = "RGX Gold",    rarete = "MYTHIC", source = "caisse", couteau = true },
	{ id = "RGX_Violet",  type = "sheriff", nom = "RGX Violet",  rarete = "MYTHIC", source = "caisse", couteau = true },
	{ id = "WaterGun",    type = "sheriff", nom = "Water Gun",   rarete = "MYTHIC", source = "caisse", couteau = true },
	-- (2026-12-12) le WYRMFIRE ne s'obtient QUE au palier 50 de la piste PREMIUM du passe (ni caisse, ni skin shop,
	-- ni offre ; acheter des paliers en Robux pour y arriver reste permis). Ceux qui l'ont déjà le gardent.
	{ id = "Wyrmfire",    type = "sheriff", nom = "Wyrmfire",    rarete = "SEASON1", source = "passe" },
	-- NOËL 2026 (CHRISTMAS CRATE seulement, jusqu'à la fin de l'événement)
	{ id = "CandyCane",  type = "sheriff", nom = "Candy Cane", rarete = "EPIC",      source = "noel", couteau = true },
	{ id = "Frostbite",  type = "sheriff", nom = "Frostbite",  rarete = "LEGENDARY", source = "noel", couteau = true },
	{ id = "Hollyquill", type = "sheriff", nom = "Hollyquill", rarete = "LIMITED",   source = "noel", couteau = true, bundle = true, limite = "Hollyquill" },

	-- COUTEAUX SEULS (camos du couteau de base). Zones : garde (garde + anneau + capot), manche, stries, plaquettes,
	-- vis, lame (plat de la lame : couleur unie à la place du dégradé rose ; mat/reflet/trans), corps (le reste).
	-- caisses
	{ id = "K_Graphite", type = "couteau", nom = "Graphite", rarete = "STANDARD", source = "caisse", look = {
		garde = c3(74, 77, 84), matGarde = "Metal", manche = c3(28, 29, 32), plaquettes = c3(54, 56, 62), matPlaquettes = "Metal",
		vis = c3(160, 162, 168), lame = c3(132, 136, 144), matLame = "Metal", refletLame = 0.2 } },
	{ id = "K_Olive", type = "couteau", nom = "Field Olive", rarete = "STANDARD", source = "caisse", look = {
		garde = c3(98, 106, 64), matGarde = "Metal", manche = c3(54, 58, 38), matManche = "Fabric", stries = c3(40, 43, 28),
		plaquettes = c3(82, 88, 52), matPlaquettes = "SmoothPlastic", vis = c3(150, 146, 120), lame = c3(146, 148, 138), matLame = "Metal", refletLame = 0.12 } },
	{ id = "K_Navy", type = "couteau", nom = "Navy", rarete = "UNCOMMON", source = "caisse", look = {
		garde = c3(38, 66, 132), matGarde = "Metal", refletGarde = 0.12, manche = c3(20, 26, 44), plaquettes = c3(46, 78, 150),
		matPlaquettes = "SmoothPlastic", vis = c3(196, 200, 210), lame = c3(176, 188, 208), matLame = "Metal", refletLame = 0.25 } },
	{ id = "K_Rust", type = "couteau", nom = "Rustbelt", rarete = "UNCOMMON", source = "caisse", look = {
		garde = c3(170, 86, 42), matGarde = "CorrodedMetal", manche = c3(62, 40, 28), matManche = "Wood", stries = c3(44, 28, 20), matStries = "Wood",
		plaquettes = c3(124, 64, 32), matPlaquettes = "CorrodedMetal", vis = c3(120, 96, 80), lame = c3(156, 120, 98), matLame = "Metal", refletLame = 0.08 } },
	{ id = "K_Bone", type = "couteau", nom = "Bone", rarete = "UNCOMMON", source = "caisse", look = {
		garde = c3(198, 188, 160), matGarde = "Metal", manche = c3(232, 224, 204), matManche = "Marble", stries = c3(190, 180, 156),
		plaquettes = c3(242, 236, 220), matPlaquettes = "Marble", vis = c3(120, 100, 80), lame = c3(214, 216, 220), matLame = "Metal", refletLame = 0.3 } },
	{ id = "K_Cobra", type = "couteau", nom = "Cobra", rarete = "RARE", source = "caisse", look = {
		garde = c3(28, 162, 92), matGarde = "Metal", refletGarde = 0.15, manche = c3(16, 18, 16), stries = c3(30, 120, 70),
		plaquettes = c3(44, 204, 112), matPlaquettes = "Marble", vis = c3(230, 210, 120), lame = c3(28, 30, 28), matLame = "Metal", refletLame = 0.35 } },
	{ id = "K_Ruby", type = "couteau", nom = "Ruby", rarete = "RARE", source = "caisse", look = {
		garde = c3(214, 168, 64), matGarde = "Metal", refletGarde = 0.25, manche = c3(92, 16, 26), plaquettes = c3(196, 22, 52),
		matPlaquettes = "Glass", vis = c3(240, 200, 100), lame = c3(176, 22, 46), matLame = "Metal", refletLame = 0.28 } },
	{ id = "K_Glacier", type = "couteau", nom = "Glacier", rarete = "RARE", source = "caisse", look = {
		garde = c3(150, 206, 255), matGarde = "Metal", refletGarde = 0.2, manche = c3(30, 52, 84), plaquettes = c3(200, 236, 255),
		matPlaquettes = "Ice", vis = c3(230, 244, 255), lame = c3(186, 224, 255), matLame = "Ice", refletLame = 0.3 } },
	{ id = "K_Toxic", type = "couteau", nom = "Toxic", rarete = "EPIC", source = "caisse", look = {
		garde = c3(126, 255, 64), matGarde = "SmoothPlastic", manche = c3(22, 24, 22), stries = c3(60, 140, 40),
		plaquettes = c3(70, 255, 96), matPlaquettes = "Neon", vis = c3(126, 255, 64), lame = c3(32, 36, 32), matLame = "Metal", refletLame = 0.3 } },
	{ id = "K_Royal", type = "couteau", nom = "Royal", rarete = "EPIC", source = "caisse", look = {
		garde = c3(244, 194, 62), matGarde = "Metal", refletGarde = 0.3, manche = c3(62, 22, 104), stries = c3(40, 14, 70),
		plaquettes = c3(114, 42, 196), matPlaquettes = "Marble", vis = c3(255, 220, 120), lame = c3(96, 44, 168), matLame = "Metal", refletLame = 0.25 } },
	{ id = "K_Inferno", type = "couteau", nom = "Inferno", rarete = "LEGENDARY", source = "caisse", look = {
		garde = c3(34, 28, 28), matGarde = "Basalt", manche = c3(22, 20, 20), stries = c3(255, 96, 20), matStries = "Neon",
		plaquettes = c3(255, 112, 22), matPlaquettes = "Neon", vis = c3(255, 160, 50), matVis = "Neon", lame = c3(44, 32, 28), matLame = "Basalt", refletLame = 0 } },
	{ id = "K_Gilded", type = "couteau", nom = "Gilded Edge", rarete = "LEGENDARY", source = "caisse", look = {
		garde = c3(255, 204, 84), matGarde = "Foil", manche = c3(20, 18, 16), stries = c3(160, 120, 40),
		plaquettes = c3(30, 26, 22), matPlaquettes = "Marble", vis = c3(255, 230, 150), lame = c3(255, 200, 80), matLame = "Foil", refletLame = 0.3 } },
	{ id = "K_Phantom", type = "couteau", nom = "Phantom", rarete = "MYTHIC", source = "caisse", look = {
		garde = c3(70, 232, 255), matGarde = "Neon", manche = c3(228, 240, 255), matManche = "SmoothPlastic", stries = c3(120, 200, 230),
		plaquettes = c3(96, 240, 255), matPlaquettes = "Neon", vis = c3(220, 250, 255), lame = c3(220, 244, 255), matLame = "Glass", refletLame = 0.2, transLame = 0.35 } },
	-- passe gratuit
	{ id = "K_Ranger", type = "couteau", nom = "Ranger", rarete = "UNCOMMON", source = "passe", look = {
		garde = c3(86, 70, 46), matGarde = "Metal", manche = c3(64, 84, 52), matManche = "Fabric", stries = c3(46, 62, 38),
		plaquettes = c3(110, 82, 50), matPlaquettes = "Wood", vis = c3(170, 150, 110), lame = c3(150, 154, 150), matLame = "Metal", refletLame = 0.15 } },
	{ id = "K_Sandstorm", type = "couteau", nom = "Sandstorm", rarete = "UNCOMMON", source = "passe", look = {
		garde = c3(202, 172, 120), matGarde = "Sand", manche = c3(150, 120, 80), stries = c3(110, 88, 60),
		plaquettes = c3(214, 186, 136), matPlaquettes = "Sandstone", vis = c3(90, 70, 50), lame = c3(210, 196, 170), matLame = "Metal", refletLame = 0.15 } },
	{ id = "K_Midnight", type = "couteau", nom = "Midnight", rarete = "RARE", source = "passe", look = {
		garde = c3(26, 30, 56), matGarde = "Metal", refletGarde = 0.2, manche = c3(12, 14, 24), stries = c3(80, 110, 220), matStries = "Neon",
		plaquettes = c3(36, 42, 80), matPlaquettes = "Glass", vis = c3(140, 170, 255), lame = c3(30, 34, 60), matLame = "Metal", refletLame = 0.35 } },
	{ id = "K_Ember", type = "couteau", nom = "Ember", rarete = "RARE", source = "passe", look = {
		garde = c3(190, 44, 30), matGarde = "Metal", refletGarde = 0.15, manche = c3(32, 22, 20), stries = c3(255, 120, 40),
		plaquettes = c3(224, 82, 30), matPlaquettes = "SmoothPlastic", vis = c3(255, 180, 90), lame = c3(120, 40, 30), matLame = "Metal", refletLame = 0.25 } },
	-- passe premium
	{ id = "K_Sovereign", type = "couteau", nom = "Sovereign", rarete = "RARE", source = "passe", look = {
		garde = c3(240, 196, 80), matGarde = "Metal", refletGarde = 0.3, manche = c3(238, 238, 242), matManche = "Marble", stries = c3(210, 210, 216),
		plaquettes = c3(250, 250, 252), matPlaquettes = "Marble", vis = c3(255, 214, 110), lame = c3(226, 230, 236), matLame = "Metal", refletLame = 0.4 } },
	{ id = "K_Venom", type = "couteau", nom = "Venom", rarete = "EPIC", source = "passe", look = {
		garde = c3(110, 40, 170), matGarde = "Metal", refletGarde = 0.15, manche = c3(26, 18, 34), stries = c3(120, 255, 60), matStries = "Neon",
		plaquettes = c3(140, 60, 210), matPlaquettes = "Glass", vis = c3(150, 255, 90), lame = c3(60, 24, 92), matLame = "Metal", refletLame = 0.3 } },
	{ id = "K_Nebula", type = "couteau", nom = "Nebula", rarete = "EPIC", source = "passe", look = {
		garde = c3(60, 220, 255), matGarde = "Metal", refletGarde = 0.2, manche = c3(30, 16, 60), stries = c3(170, 80, 255),
		plaquettes = c3(150, 70, 255), matPlaquettes = "Neon", vis = c3(120, 240, 255), lame = c3(70, 40, 140), matLame = "Glass", refletLame = 0.3 } },
	{ id = "K_Solar", type = "couteau", nom = "Solar Flare", rarete = "LEGENDARY", source = "passe", look = {
		garde = c3(255, 150, 30), matGarde = "Neon", manche = c3(40, 24, 16), stries = c3(255, 210, 60), matStries = "Neon",
		plaquettes = c3(255, 186, 40), matPlaquettes = "Foil", vis = c3(255, 240, 160), lame = c3(255, 176, 60), matLame = "Foil", refletLame = 0.35 } },
	-- Noël 2026 (CHRISTMAS CRATE)
	{ id = "K_Peppermint", type = "couteau", nom = "Peppermint", rarete = "UNCOMMON", source = "noel", look = {
		garde = c3(220, 30, 44), matGarde = "SmoothPlastic", manche = c3(246, 246, 248), stries = c3(220, 30, 44),
		plaquettes = c3(250, 250, 252), matPlaquettes = "SmoothPlastic", vis = c3(220, 30, 44), lame = c3(236, 238, 242), matLame = "Metal", refletLame = 0.35 } },
	{ id = "K_Gingerbread", type = "couteau", nom = "Gingerbread", rarete = "UNCOMMON", source = "noel", look = {
		garde = c3(250, 248, 240), matGarde = "SmoothPlastic", manche = c3(156, 92, 46), matManche = "Sand", stries = c3(250, 248, 240),
		plaquettes = c3(176, 108, 56), matPlaquettes = "Sand", vis = c3(230, 40, 60), lame = c3(196, 128, 70), matLame = "SmoothPlastic", refletLame = 0 } },
	{ id = "K_Tinsel", type = "couteau", nom = "Tinsel", rarete = "RARE", source = "noel", look = {
		garde = c3(255, 210, 90), matGarde = "Foil", manche = c3(200, 206, 214), matManche = "Foil", stries = c3(255, 210, 90),
		plaquettes = c3(230, 236, 244), matPlaquettes = "Foil", vis = c3(255, 80, 90), lame = c3(224, 230, 238), matLame = "Foil", refletLame = 0.3 } },
	{ id = "K_Evergreen", type = "couteau", nom = "Evergreen", rarete = "RARE", source = "noel", look = {
		garde = c3(200, 36, 48), matGarde = "Metal", refletGarde = 0.15, manche = c3(22, 70, 40), stries = c3(14, 50, 28),
		plaquettes = c3(30, 110, 60), matPlaquettes = "Marble", vis = c3(255, 210, 90), lame = c3(28, 96, 54), matLame = "Metal", refletLame = 0.25 } },
	{ id = "K_Aurora", type = "couteau", nom = "Aurora", rarete = "EPIC", source = "noel", look = {
		garde = c3(60, 255, 200), matGarde = "Neon", manche = c3(20, 26, 48), stries = c3(170, 110, 255),
		plaquettes = c3(120, 90, 255), matPlaquettes = "Neon", vis = c3(180, 255, 240), lame = c3(80, 200, 220), matLame = "Glass", refletLame = 0.3, transLame = 0.15 } },
	-- offre de départ (STARTER PACK, Robux, une seule fois)
	{ id = "K_Rookie", type = "couteau", nom = "Rookie", rarete = "RARE", source = "offre", look = {
		garde = c3(255, 202, 24), matGarde = "SmoothPlastic", manche = c3(30, 34, 48), stries = c3(56, 204, 255),
		plaquettes = c3(56, 204, 255), matPlaquettes = "SmoothPlastic", vis = c3(255, 202, 24), lame = c3(200, 206, 214), matLame = "Metal", refletLame = 0.3 } },
}
C.OBJET = {}
for i, o in ipairs(C.OBJETS) do
	o.ordre = i
	C.OBJET[o.id] = o
end
-- le couteau de base (« Classic ») : tout le monde l'a ; c'est le couteau des skins de base (Knife_Service)
C.COUTEAU_CLASSIC = "Service"
C.NOM_COUTEAU_CLASSIC = "Classic"

---------------------------------------------------------------------------
-- CAISSES. chances = % par rareté ; chaque objet d'une rareté a la même part. Un objet indisponible (pas installé,
-- épuisé, ou unique et déjà possédé) sort de la liste : sa part revient aux autres (C.chances). Toujours 100 %.
-- prix en pièces ; produit = clé du produit Robux (C.PRODUITS) qui ouvre la même caisse.
---------------------------------------------------------------------------
-- (2026-12-12, LOBBY v2) prix revus (Starter 250 -> 300, Outlaw 800 -> 1 500, Bounty 2 000 -> 4 000, Vault 5 000 ->
-- 10 000) ; le Wyrmfire sort des caisses (passe premium seulement) ; la CHRISTMAS CRATE devient très très rare.
-- gagnable = true : jamais achetable (ni pièces ni Robux), seulement gagnée (cadeau du 10e jour).
-- base = id de la caisse dont elle prend le modèle 3D et l'image (avec un badge « X2 »).
C.CAISSES = {
	{ id = "Starter", nom = "STARTER CRATE", prix = 300, produit = "CAISSE_STARTER", couleur = c3(80, 195, 110),
		accroche = "A great first crate", chances = { STANDARD = 45, UNCOMMON = 35, RARE = 17, EPIC = 3 },
		objets = { "Stock", "K_Graphite", "K_Olive", "Tan", "Arctic", "K_Navy", "K_Rust", "K_Bone",
			"Carbon", "Heritage", "K_Cobra", "K_Ruby", "K_Glacier", "Gold", "Cyber", "K_Toxic", "K_Royal" } },
	{ id = "Outlaw", nom = "OUTLAW CRATE", prix = 1500, produit = "CAISSE_OUTLAW", couleur = c3(70, 140, 255),
		accroche = "Rare and Epic skins", chances = { UNCOMMON = 40, RARE = 38, EPIC = 18, LEGENDARY = 4 },
		objets = { "Tan", "Arctic", "K_Navy", "K_Rust", "K_Bone", "Carbon", "Heritage", "K_Cobra", "K_Ruby", "K_Glacier",
			"Gold", "Cyber", "K_Toxic", "K_Royal", "Void", "Gaia", "K_Inferno", "K_Gilded" } },
	{ id = "Bounty", nom = "BOUNTY CRATE", prix = 4000, produit = "CAISSE_BOUNTY", couleur = c3(165, 90, 245),
		accroche = "Chance of a Mythic", chances = { RARE = 40, EPIC = 37, LEGENDARY = 18, MYTHIC = 5 },
		objets = { "Carbon", "Heritage", "K_Cobra", "K_Ruby", "K_Glacier", "Gold", "Cyber", "K_Toxic", "K_Royal",
			"Void", "Gaia", "K_Inferno", "K_Gilded", "RGX_Green", "RGX_Crimson", "RGX_Cobalt", "RGX_Gold", "RGX_Violet",
			"WaterGun", "K_Phantom" } },
	{ id = "Vault", nom = "LEGEND VAULT", prix = 10000, produit = "CAISSE_VAULT", couleur = c3(255, 165, 40),
		accroche = "Epic or better, every time", chances = { EPIC = 40, LEGENDARY = 40, MYTHIC = 20 },
		objets = { "Gold", "Cyber", "K_Toxic", "K_Royal", "Void", "Gaia", "K_Inferno", "K_Gilded", "RGX_Green", "RGX_Crimson",
			"RGX_Cobalt", "RGX_Gold", "RGX_Violet", "WaterGun", "K_Phantom" } },
	-- NOËL 2026 : seule source du bundle HOLLYQUILL (100 exemplaires dans tout le jeu). evenement = "noel".
	-- (2026-12-12) TRÈS TRÈS RARE (demande du user) : 15 000 pièces ou 799 R$, HOLLYQUILL 0,2 % (avant 1 500 / 119 R$ / 0,5 %).
	{ id = "Noel", nom = "CHRISTMAS CRATE", prix = 15000, produit = "CAISSE_NOEL", couleur = c3(255, 46, 86), evenement = "noel",
		accroche = "Only 100 HOLLYQUILL in the whole game", chances = { LIMITED = 0.2, LEGENDARY = 5, EPIC = 15, RARE = 34.8, UNCOMMON = 45 },
		objets = { "Hollyquill", "Frostbite", "CandyCane", "K_Aurora", "K_Tinsel", "K_Evergreen", "K_Peppermint", "K_Gingerbread" } },
	-- CHRISTMAS CRATE X2 : le cadeau du 10e jour pendant Noël. Mêmes objets, chances propres (affichées) : HOLLYQUILL
	-- x2 (0,4 %) et FROSTBITE x2 (10 %), EPIC inchangé, moins de commun. Jamais achetable.
	{ id = "NoelX2", nom = "CHRISTMAS CRATE X2", gagnable = true, x2 = true, base = "Noel", couleur = c3(255, 196, 70), evenement = "noel",
		accroche = "2X HOLLYQUILL CHANCE", chances = { LIMITED = 0.4, LEGENDARY = 10, EPIC = 15, RARE = 34.6, UNCOMMON = 40 },
		objets = { "Hollyquill", "Frostbite", "CandyCane", "K_Aurora", "K_Tinsel", "K_Evergreen", "K_Peppermint", "K_Gingerbread" } },
}
C.CAISSE = {}
for i, c in ipairs(C.CAISSES) do
	c.ordre = i
	C.CAISSE[c.id] = c
end

-- ÉVÉNEMENT DE NOËL 2026 : RÉGLAGE FACILE de la date de fin (heure UNIVERSELLE, UTC). Après cette date, la CHRISTMAS
-- CRATE n'est plus vendue ni donnée ; celles déjà gagnées (pas encore ouvertes) restent ouvrables.
C.NOEL = {
	FIN = { annee = 2027, mois = 1, jour = 6, heure = 0 }, -- = la nuit du 5 au 6 janvier 2027 (00:00 UTC)
	LIMITE = 100,                 -- exemplaires de HOLLYQUILL dans tout le jeu (tous serveurs)
	CLE_LIMITE = "Hollyquill_Noel2026",
	MARQUE = "CHRISTMAS 2026",    -- écrit sur chaque exemplaire (avec son numéro « #37 / 100 »)
}
function C.finNoel()
	local f = C.NOEL.FIN
	return DateTime.fromUniversalTime(f.annee, f.mois, f.jour, f.heure, 0, 0).UnixTimestamp
end
function C.noelActif(maintenant)
	return (maintenant or os.time()) < C.finNoel()
end

-- CHANCES d'une caisse pour un joueur. indispo(id) -> true si l'objet ne peut pas sortir (pas installé, épuisé,
-- unique déjà possédé). Renvoie { { id, rarete, pct }, ... } triée de la plus rare à la plus commune, total 100.
function C.chances(caisseId, indispo)
	local caisse = C.CAISSE[caisseId]
	if not caisse then return {} end
	local parRarete = {}
	for _, id in ipairs(caisse.objets) do
		local o = C.OBJET[id]
		if o and not (indispo and indispo(id)) then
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
	for rar, ids in pairs(parRarete) do
		local pct = (caisse.chances[rar] or 0) * 100 / total
		for _, id in ipairs(ids) do
			table.insert(res, { id = id, rarete = rar, pct = pct / #ids })
		end
	end
	table.sort(res, function(a, b)
		local ra, rb = C.RARETE[a.rarete].rang, C.RARETE[b.rarete].rang
		if ra ~= rb then return ra > rb end
		return C.OBJET[a.id].ordre < C.OBJET[b.id].ordre
	end)
	return res
end

-- affichage d'un pourcentage (0,52 % ; 4,6 % ; 12 %)
function C.formaterPct(p)
	if p < 1 then return string.format("%.2f%%", p) end
	if p < 10 then return string.format("%.1f%%", p) end
	return (string.gsub(string.format("%.1f%%", p), "%.0%%", "%%"))
end

---------------------------------------------------------------------------
-- PASSE DE COMBAT (saison 1) : 50 paliers. Le NIVEAU du joueur = son palier. Palier 1 = offert à tous (ses deux
-- récompenses). coutPalier(n) = XP pour passer du palier n au palier n+1.
-- Récompenses : { t = "pieces", n = 100 } | { t = "objet", id = "Frontier" } | { t = "caisse", id = "Starter", n = 1 }
-- PISTE PREMIUM : aucune caisse (rien d'aléatoire acheté avec des Robux).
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
-- (2026-12-12) gratuit : moins de caisses (6 Starter, 5 Outlaw, 2 Bounty + la Vault au 50) ; la 1re caisse arrive vite
-- (palier 2) pour que les nouveaux ouvrent leur première caisse dès la 1re partie.
C.PASSE.GRATUIT = {
	P(50), K("Starter"), O("Frontier"), P(75), P(75), O("Marshal"), P(100), K("Starter"), P(100), O("Ironclad"),        -- 1-10
	P(100), K("Outlaw"), P(125), O("K_Ranger"), O("Tactical"), P(125), K("Starter"), P(150), P(150), O("Sunset"),     -- 11-20
	P(150), K("Starter"), P(175), K("Outlaw"), O("K_Sandstorm"), P(175), P(200), K("Starter"), P(200), K("Bounty"),   -- 21-30
	P(200), P(225), K("Outlaw"), P(225), O("K_Midnight"), P(250), K("Starter"), P(250), P(250), K("Bounty"),          -- 31-40
	P(275), K("Outlaw"), P(275), O("K_Ember"), P(300), P(300), K("Outlaw"), P(350), P(350),                           -- 41-49
	{ t = "lot", liste = { K("Vault"), P(500) } },                                                                     -- 50
}
-- premium : le WYRMFIRE seul au 50 (le grand objectif) ; Obsidian Ember passe au 40, Damascus au 30, Jade au 20.
C.PASSE.PREMIUM = {
	P(150), P(50), P(50), P(75), O("K_Sovereign"), P(75), P(75), P(100), P(100), O("Sakura"),                         -- 1-10
	P(100), P(100), P(100), P(125), O("K_Venom"), P(125), P(125), P(125), P(150), O("Jade"),                          -- 11-20
	P(150), P(150), P(150), P(150), P(400), P(150), P(150), P(175), P(175), O("Damascus"),                            -- 21-30
	P(175), P(175), P(175), P(175), O("K_Nebula"), P(200), P(200), P(200), P(200), O("Obsidian"),                     -- 31-40
	P(200), P(200), P(225), P(225), O("K_Solar"), P(225), P(250), P(250), P(250),                                     -- 41-49
	O("Wyrmfire"),                                                                                                     -- 50
}

---------------------------------------------------------------------------
-- RÉCOMPENSES DE CONNEXION : 10 jours. Donnée à la première connexion de chaque jour (UTC). Un jour raté ne remet
-- rien à zéro (on reprend au jour suivant de la série). Après le 10e jour, on recommence au 1er.
-- (2026-12-12) le 10e jour donne la CHRISTMAS CRATE X2 pendant Noël TANT QU'IL RESTE des HOLLYQUILL ; sinon (Noël
-- fini, ou les 100 partis) la BOUNTY CRATE. Montants revus avec la nouvelle économie.
---------------------------------------------------------------------------
C.CONNEXION = {
	P(50), P(75), K("Starter"), P(100), { t = "xp", n = 300 }, P(125), K("Outlaw"), { t = "xp", n = 500 }, P(200),
	-- (2026-12-12, LOBBY v3) pendant Noël (et tant qu'il reste des HOLLYQUILL) : 5 CHRISTMAS CRATE X2, sans pièces
	{ t = "lot", liste = { K("Bounty"), P(250) }, noel = { t = "lot", liste = { K("NoelX2", 5) } } },
}

---------------------------------------------------------------------------
-- PRODUITS ROBUX (créés par Open Cloud ; leurs ID sont dans C.ID_PRODUITS). Rien qui aide à gagner un combat.
-- type : "pieces" (n), "premium", "premiumPlus" (+ paliers), "paliers" (n), "caisse" (id), "pack" (lot), "gamepass".
-- unique = true : une seule fois par joueur. aleatoire = true : contient un objet au hasard (règles Roblox : chances
-- affichées avant l'achat, caché dans les pays où c'est interdit).
---------------------------------------------------------------------------
C.PRODUITS = {
	-- (2026-12-12) packs plus gros et caisses du haut plus chères en Robux : ~16 à 20 pièces par Robux partout, pour
	-- que « acheter des pièces » et « acheter la caisse » restent cohérents avec les nouveaux prix en pièces.
	{ cle = "COINS_1", nom = "Pocket of Coins", type = "pieces", n = 800, robux = 49 },
	{ cle = "COINS_2", nom = "Bag of Coins", type = "pieces", n = 1700, robux = 99 },
	{ cle = "COINS_3", nom = "Sack of Coins", type = "pieces", n = 3600, robux = 199 },
	{ cle = "COINS_4", nom = "Chest of Coins", type = "pieces", n = 8500, robux = 449 },
	{ cle = "COINS_5", nom = "Mountain of Coins", type = "pieces", n = 18000, robux = 899 },
	{ cle = "PASS_PREMIUM", nom = "Premium Pass", type = "premium", robux = 399, unique = true },
	{ cle = "PASS_PREMIUM_PLUS", nom = "Premium Pass + 10 Tiers", type = "premiumPlus", n = 10, robux = 649, unique = true, aleatoire = true },
	{ cle = "PALIER_1", nom = "+1 Tier", type = "paliers", n = 1, robux = 35, aleatoire = true },
	{ cle = "PALIER_10", nom = "+10 Tiers", type = "paliers", n = 10, robux = 279, aleatoire = true },
	{ cle = "CAISSE_STARTER", nom = "Starter Crate", type = "caisse", id = "Starter", robux = 20, aleatoire = true },
	{ cle = "CAISSE_OUTLAW", nom = "Outlaw Crate", type = "caisse", id = "Outlaw", robux = 99, aleatoire = true },
	{ cle = "CAISSE_BOUNTY", nom = "Bounty Crate", type = "caisse", id = "Bounty", robux = 249, aleatoire = true },
	{ cle = "CAISSE_VAULT", nom = "Legend Vault", type = "caisse", id = "Vault", robux = 599, aleatoire = true },
	{ cle = "CAISSE_NOEL", nom = "Christmas Crate", type = "caisse", id = "Noel", robux = 799, aleatoire = true },
	{ cle = "STARTER_PACK", nom = "Starter Pack", type = "pack", robux = 99, unique = true, aleatoire = true,
		liste = { P(1500), K("Outlaw"), O("K_Rookie") } },
	{ cle = "X2_COINS", nom = "2X Coins", type = "gamepass", robux = 299 },
}
-- ID Roblox des produits (developer products ; X2_COINS = game pass). 0 = pas encore créé.
-- Créés le 2026-12-11 par Open Cloud (expérience 10780163284), avec l'icône et une description en anglais.
C.ID_PRODUITS = {
	COINS_1 = 3743167187, COINS_2 = 3743167280, COINS_3 = 3743167307, COINS_4 = 3743167333, COINS_5 = 3743167451,
	PASS_PREMIUM = 3743167476, PASS_PREMIUM_PLUS = 3743167500, PALIER_1 = 3743167633, PALIER_10 = 3743167664,
	CAISSE_STARTER = 3743167693, CAISSE_OUTLAW = 3743167858, CAISSE_BOUNTY = 3743167880, CAISSE_VAULT = 3743167911,
	CAISSE_NOEL = 3743167937, STARTER_PACK = 3743167959,
	X2_COINS = 2118320332, -- game pass
}
C.PRODUIT = {}
for _, p in ipairs(C.PRODUITS) do C.PRODUIT[p.cle] = p end
function C.produitParId(idRoblox)
	for cle, id in pairs(C.ID_PRODUITS) do
		if id ~= 0 and id == idRoblox then return C.PRODUIT[cle] end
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
	-- rebours partout (« RANKED OPENS IN 10 DAYS »). Proposé : 2026-12-23 17:00 UTC (18:00 en France), à confirmer
	-- par le user. Les admins peuvent y entrer avant (tests).
	OUVERTURE = { annee = 2026, mois = 12, jour = 23, heure = 17 },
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
-- marque d'un exemplaire numéroté (« CHRISTMAS 2026  #37 / 100 »)
function C.texteExemplaire(numero)
	return C.NOEL.MARQUE .. "  #" .. tostring(numero) .. " / " .. tostring(C.NOEL.LIMITE)
end

return C
