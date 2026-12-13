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
	-- (2026-12-13, LOBBY v5) NOUVELLE ÉCHELLE (demande du user) : COMMON, RARE, VERY RARE, EPIC, LEGENDARY, MYTHIC (+ LIMITED
	-- et SEASON 1 à part). Mêmes rangs 1..8 qu'avant (STANDARD -> COMMON, UNCOMMON -> RARE, RARE -> VERY RARE) : les tables
	-- par rang (ouverture des caisses) et les chances des caisses ne bougent pas. Couleurs : une par rareté, la progression
	-- se sent (gris, vert, bleu, violet, or, rouge) ; avant, UNCOMMON et MYTHIC étaient tous les deux verts.
	{ id = "COMMON",    nom = "COMMON",    couleur = Color3.fromRGB(160, 168, 182), prixEq = 0,     doublon = 20,   direct = 300 },
	{ id = "RARE",      nom = "RARE",      couleur = Color3.fromRGB(60, 205, 95),   prixEq = 300,   doublon = 50,   direct = 750 },
	{ id = "VERY_RARE", nom = "VERY RARE", couleur = Color3.fromRGB(50, 135, 255),  prixEq = 1000,  doublon = 120,  direct = 2000 },
	{ id = "EPIC",      nom = "EPIC",      couleur = Color3.fromRGB(165, 85, 255),  prixEq = 3000,  doublon = 350,  direct = 5000 },
	-- (2026-12-12, LOBBY v4) doublon LEGENDARY 900 -> 2 500 et MYTHIC 2 000 -> 5 000 : un skin en double ne vaut jamais
	-- moins que le lot de pièces de la même rareté dans la même caisse (2,500 COINS / 5,000 COINS)
	{ id = "LEGENDARY", nom = "LEGENDARY", couleur = Color3.fromRGB(255, 170, 30),  prixEq = 8000,  doublon = 2500, direct = 12000 },
	{ id = "MYTHIC",    nom = "MYTHIC",    couleur = Color3.fromRGB(255, 45, 70),   prixEq = 12000, doublon = 5000, direct = 25000 },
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
-- source : d'où il vient (affiché dans l'inventaire) : "depart", "passe", "caisse", "noel", "offre".
-- bundle = true : Sheriff + couteau à lui (Hollyquill).
-- (2026-12-12, LOBBY v4) MÉNAGE (demande du user, « pour l'instant ») : restent les 10 revolvers et les 4 couleurs du
-- RGX, et 2 couteaux : le Classic (tout le monde) et celui du bundle HOLLYQUILL. Les camos, les couteaux seuls et les
-- couteaux assortis (Gaia, Water Gun, RGX : ils prennent le Classic) sont supprimés ; leurs sources Blender et leurs
-- docs restent dans le dépôt. D'autres skins viendront plus tard (les types « couteau » et couteau = true restent prêts).
---------------------------------------------------------------------------
local c3 = Color3.fromRGB
C.OBJETS = {
	-- SHERIFF : de départ et skins de base (passe gratuit)
	{ id = "Service",  type = "sheriff", nom = "Service",  rarete = "COMMON", source = "depart" },
	{ id = "Frontier", type = "sheriff", nom = "Frontier", rarete = "COMMON", source = "passe" },
	{ id = "Marshal",  type = "sheriff", nom = "Marshal",  rarete = "RARE", source = "passe" },
	{ id = "Ironclad", type = "sheriff", nom = "Ironclad", rarete = "RARE", source = "passe" },
	{ id = "Tactical", type = "sheriff", nom = "Tactical", rarete = "VERY_RARE", source = "passe" },
	-- skins des caisses : Gaia, le RGX (RGX Cyber) et ses 4 couleurs, le Water Gun
	{ id = "Gaia",        type = "sheriff", nom = "Gaia",        rarete = "LEGENDARY", source = "caisse" },
	{ id = "RGX_Green",   type = "sheriff", nom = "RGX Cyber",   rarete = "MYTHIC", source = "caisse" },
	{ id = "RGX_Crimson", type = "sheriff", nom = "RGX Crimson", rarete = "MYTHIC", source = "caisse" },
	{ id = "RGX_Cobalt",  type = "sheriff", nom = "RGX Cobalt",  rarete = "MYTHIC", source = "caisse" },
	{ id = "RGX_Gold",    type = "sheriff", nom = "RGX Gold",    rarete = "MYTHIC", source = "caisse" },
	{ id = "RGX_Violet",  type = "sheriff", nom = "RGX Violet",  rarete = "MYTHIC", source = "caisse" },
	{ id = "WaterGun",    type = "sheriff", nom = "Water Gun",   rarete = "MYTHIC", source = "caisse" },
	-- (2026-12-12) le WYRMFIRE ne s'obtient QUE au palier 50 de la piste PREMIUM du passe (ni caisse, ni skin shop,
	-- ni offre ; acheter des paliers en Robux pour y arriver reste permis). Ceux qui l'ont déjà le gardent.
	{ id = "Wyrmfire",    type = "sheriff", nom = "Wyrmfire",    rarete = "SEASON1", source = "passe" },
	-- NOËL 2026 (CHRISTMAS CRATE seulement, jusqu'à la fin de l'événement)
	{ id = "Hollyquill", type = "sheriff", nom = "Hollyquill", rarete = "LIMITED",   source = "noel", couteau = true, bundle = true, limite = "Hollyquill" },

	-- COUTEAUX SEULS (type « couteau ») : aucun pour l'instant (LOBBY v4). Format prêt : look = { garde, matGarde,
	-- refletGarde, manche, matManche, stries, matStries, plaquettes, matPlaquettes, vis, matVis, lame, matLame,
	-- refletLame, transLame } (ArenaServer, boucle « COUTEAUX SEULS »).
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
-- (2026-12-12, LOBBY v4) LOTS : ce qui sort d'une caisse et n'est pas un skin (pièces, XP, une autre caisse).
-- Format STABLE : docs/lobby_v4/menage/FORMAT_LOTS.md. id « L_... » ; rarete = celle du lot ; r = une récompense au
-- format du passe ({ t = "pieces", n } / { t = "xp", n } / { t = "caisse", id, n } ; jamais objet ni lot). Jamais
-- sauvegardés chez le joueur (ils deviennent tout de suite des pièces, de l'XP ou une caisse) : renommables sans
-- migration. Rempli au chargement : type = "lot", ordre = 1000 + i (après les skins), nom (en bas du module).
-- RÈGLE DES RARETÉS (la même partout) : pièces < 200 COMMON, < 500 RARE, < 1 000 VERY RARE, < 2 500 EPIC,
-- < 5 000 LEGENDARY, sinon MYTHIC ; XP 300 / 750 / 1 500 = COMMON / RARE / VERY RARE ; caisses : OUTLAW EPIC,
-- BOUNTY LEGENDARY, LEGEND VAULT MYTHIC. Un lot ne donne jamais une caisse de Noël ni la STARTER (pas vendue).
---------------------------------------------------------------------------
local function lot(id, rarete, r) return { id = id, rarete = rarete, r = r } end
C.LOTS = {
	lot("L_CRATE_Vault",  "MYTHIC",    { t = "caisse", id = "Vault", n = 1 }),
	lot("L_CRATE_Bounty", "LEGENDARY", { t = "caisse", id = "Bounty", n = 1 }),
	lot("L_CRATE_Outlaw", "EPIC",      { t = "caisse", id = "Outlaw", n = 1 }),
	lot("L_COINS_5000",   "MYTHIC",    { t = "pieces", n = 5000 }),
	lot("L_COINS_4000",   "LEGENDARY", { t = "pieces", n = 4000 }),
	lot("L_COINS_2500",   "LEGENDARY", { t = "pieces", n = 2500 }),
	lot("L_COINS_2000",   "EPIC",      { t = "pieces", n = 2000 }),
	lot("L_COINS_1500",   "EPIC",      { t = "pieces", n = 1500 }),
	lot("L_COINS_1000",   "EPIC",      { t = "pieces", n = 1000 }),
	lot("L_COINS_750",    "VERY_RARE", { t = "pieces", n = 750 }),
	lot("L_COINS_600",    "VERY_RARE", { t = "pieces", n = 600 }),
	lot("L_COINS_300",    "RARE",      { t = "pieces", n = 300 }),
	lot("L_COINS_100",    "COMMON",    { t = "pieces", n = 100 }),
	lot("L_XP_1500",      "VERY_RARE", { t = "xp", n = 1500 }),
	lot("L_XP_750",       "RARE",      { t = "xp", n = 750 }),
	lot("L_XP_300",       "COMMON",    { t = "xp", n = 300 }),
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
-- (2026-12-12, LOBBY v4) ménage des skins : Gaia, les RGX et le Water Gun gardent EXACTEMENT leurs chances d'avant
-- (Outlaw : Gaia 1 % ; Bounty : Gaia 4,5 %, chaque RGX / Water Gun 0,71 % ; Vault : Gaia 10 %, chaque RGX / Water Gun
-- 2,86 % ; Noël : HOLLYQUILL 0,2 %, X2 0,4 %) ; les trous sont remplis par des LOTS. Calculs : docs/lobby/ECONOMIE.md.
-- gagnable = true : jamais achetable (ni pièces ni Robux), seulement gagnée (cadeau du 10e jour) ; cachée sans en avoir.
-- base = id de la caisse dont elle prend le modèle 3D et l'image (avec un badge « X2 »).
C.CAISSES = {
	-- (2026-12-12, LOBBY v4) STARTER : plus vendue (sans skin, l'acheter serait une loterie de pièces) ; un cadeau du
	-- passe gratuit (12 en tout) et de la connexion (jour 3) : pièces, XP (avance le passe) ou une vraie caisse.
	{ id = "Starter", nom = "STARTER CRATE", couleur = c3(80, 195, 110),
		accroche = "Coins, XP and crates", chances = { LEGENDARY = 0.5, EPIC = 3.5, VERY_RARE = 12, RARE = 32, COMMON = 52 },
		objets = { "L_CRATE_Bounty", "L_CRATE_Outlaw", "L_COINS_600", "L_XP_1500", "L_COINS_300", "L_XP_750", "L_COINS_100", "L_XP_300" } },
	{ id = "Outlaw", nom = "OUTLAW CRATE", prix = 1500, produit = "CAISSE_OUTLAW", couleur = c3(70, 140, 255),
		accroche = "Chance of GAIA", chances = { LEGENDARY = 2, EPIC = 10, VERY_RARE = 30, RARE = 58 },
		objets = { "Gaia", "L_CRATE_Bounty", "L_COINS_1000", "L_COINS_600", "L_COINS_300" } },
	{ id = "Bounty", nom = "BOUNTY CRATE", prix = 4000, produit = "CAISSE_BOUNTY", couleur = c3(165, 90, 245),
		-- (2026-12-13, LOBBY v5) les 4 couleurs du RGX sortent des caisses (10 Robux chacune, il faut le RGX Cyber) : chaque
		-- entrée qui reste garde EXACTEMENT sa chance (RGX Cyber, Water Gun, LEGEND VAULT : 0,714 % chacun) ; la part
		-- libérée (4 x 0,714 = 2,857 %) va au lot le plus commun de la caisse (750 COINS : 50 % -> 52,857 %).
		accroche = "Chance of a Mythic", chances = { MYTHIC = 5 * 3 / 7, LEGENDARY = 9, EPIC = 36, VERY_RARE = 50 + 5 * 4 / 7 },
		objets = { "RGX_Green", "WaterGun", "L_CRATE_Vault",
			"Gaia", "L_COINS_2500", "L_COINS_1500", "L_COINS_750" } },
	{ id = "Vault", nom = "LEGEND VAULT", prix = 10000, produit = "CAISSE_VAULT", couleur = c3(255, 165, 40),
		-- (2026-12-13, LOBBY v5) sans les 4 couleurs du RGX : RGX Cyber, Water Gun et 5,000 COINS gardent 2,857 % chacun ;
		-- la part libérée (11,43 %) va aux lots les plus communs (2,000 et 1,500 COINS : 25 % -> 30,71 % chacun).
		accroche = "Best Mythic odds", chances = { MYTHIC = 20 * 3 / 7, LEGENDARY = 30, EPIC = 50 + 20 * 4 / 7 },
		objets = { "RGX_Green", "WaterGun", "L_COINS_5000",
			"Gaia", "L_COINS_4000", "L_COINS_2500", "L_COINS_2000", "L_COINS_1500" } },
	-- NOËL 2026 : seule source du bundle HOLLYQUILL (100 exemplaires dans tout le jeu). evenement = "noel".
	-- (2026-12-12) TRÈS TRÈS RARE (demande du user) : 15 000 pièces ou 799 R$, HOLLYQUILL 0,2 % (avant 1 500 / 119 R$ / 0,5 %).
	-- (2026-12-12, LOBBY v4) le HOLLYQUILL est le seul skin ; le reste : une vraie caisse 1 fois sur 4 (LEGEND VAULT 4 %,
	-- BOUNTY 12 %, OUTLAW 10 %) et des pièces. Quand les 100 sont partis, sa part revient aux autres (chances affichées).
	{ id = "Noel", nom = "CHRISTMAS CRATE", prix = 15000, produit = "CAISSE_NOEL", couleur = c3(255, 46, 86), evenement = "noel",
		accroche = "Only 100 HOLLYQUILL in the whole game", chances = { LIMITED = 0.2, MYTHIC = 4, LEGENDARY = 12, EPIC = 20, VERY_RARE = 30, RARE = 33.8 },
		objets = { "Hollyquill", "L_CRATE_Vault", "L_CRATE_Bounty", "L_CRATE_Outlaw", "L_COINS_1500", "L_COINS_750", "L_COINS_600", "L_COINS_300" } },
	-- CHRISTMAS CRATE X2 : le cadeau du 10e jour pendant Noël. Mêmes entrées, chances propres (affichées) : HOLLYQUILL
	-- x2 (0,4 %) et LEGEND VAULT x2 (8 %), le reste pareil, moins de 300 COINS. Jamais achetable.
	{ id = "NoelX2", nom = "CHRISTMAS CRATE X2", gagnable = true, x2 = true, base = "Noel", couleur = c3(255, 196, 70), evenement = "noel",
		accroche = "2X HOLLYQUILL CHANCE", chances = { LIMITED = 0.4, MYTHIC = 8, LEGENDARY = 12, EPIC = 20, VERY_RARE = 30, RARE = 29.6 },
		objets = { "Hollyquill", "L_CRATE_Vault", "L_CRATE_Bounty", "L_CRATE_Outlaw", "L_COINS_1500", "L_COINS_750", "L_COINS_600", "L_COINS_300" } },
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
	MARQUE = "WINTER 2026",       -- écrit sur chaque exemplaire (avec son numéro « #37 / 100 ») ; (2026-12-13, LOBBY v5) avant « CHRISTMAS 2026 »
}
function C.finNoel()
	local f = C.NOEL.FIN
	return DateTime.fromUniversalTime(f.annee, f.mois, f.jour, f.heure, 0, 0).UnixTimestamp
end
function C.noelActif(maintenant)
	return (maintenant or os.time()) < C.finNoel()
end

-- CHANCES d'une caisse pour un joueur. indispo(id) -> true si le SKIN ne peut pas sortir (pas installé, épuisé, unique
-- déjà possédé) ; jamais demandé pour un lot (un lot peut toujours sortir). Renvoie { { id, rarete, pct, lot }, ... }
-- (lot = true pour un lot, sinon nil) triée de la plus rare à la plus commune (skins avant lots), total 100.
function C.chances(caisseId, indispo)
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
	for rar, ids in pairs(parRarete) do
		local pct = (caisse.chances[rar] or 0) * 100 / total
		for _, id in ipairs(ids) do
			table.insert(res, { id = id, rarete = rar, pct = pct / #ids, lot = C.LOT[id] ~= nil or nil })
		end
	end
	table.sort(res, function(a, b)
		local ra, rb = C.RARETE[a.rarete].rang, C.RARETE[b.rarete].rang
		if ra ~= rb then return ra > rb end
		return C.entree(a.id).ordre < C.entree(b.id).ordre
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
-- (2026-12-12) la 1re caisse arrive vite (palier 2) pour que les nouveaux ouvrent leur première caisse dès la 1re partie.
-- (2026-12-12, LOBBY v4) les 5 paliers qui donnaient un skin supprimé : 14 = 250 pièces, 20 = BOUNTY CRATE (une BOUNTY
-- tous les 10 paliers : 20, 30, 40, puis la VAULT au 50), 25 / 35 / 44 = 2 STARTER CRATE. En tout : 5 950 pièces,
-- 12 STARTER, 5 OUTLAW, 3 BOUNTY, 1 LEGEND VAULT et les 4 skins de base.
C.PASSE.GRATUIT = {
	P(50), K("Starter"), O("Frontier"), P(75), P(75), O("Marshal"), P(100), K("Starter"), P(100), O("Ironclad"),        -- 1-10
	P(100), K("Outlaw"), P(125), P(250), O("Tactical"), P(125), K("Starter"), P(150), P(150), K("Bounty"),             -- 11-20
	P(150), K("Starter"), P(175), K("Outlaw"), K("Starter", 2), P(175), P(200), K("Starter"), P(200), K("Bounty"),      -- 21-30
	P(200), P(225), K("Outlaw"), P(225), K("Starter", 2), P(250), K("Starter"), P(250), P(250), K("Bounty"),            -- 31-40
	P(275), K("Outlaw"), P(275), K("Starter", 2), P(300), P(300), K("Outlaw"), P(350), P(350),                          -- 41-49
	{ t = "lot", liste = { K("Vault"), P(500) } },                                                                     -- 50
}
-- premium : le WYRMFIRE seul au 50 (le grand objectif).
-- (2026-12-12, LOBBY v4) les 8 paliers qui donnaient un skin supprimé donnent des pièces (5 400 de plus : 12 000 en
-- tout) ; toujours AUCUNE caisse ni XP sur la piste premium (rien d'aléatoire acheté avec des Robux).
C.PASSE.PREMIUM = {
	P(150), P(50), P(50), P(75), P(300), P(75), P(75), P(100), P(100), P(600),                                         -- 1-10
	P(100), P(100), P(100), P(125), P(400), P(125), P(125), P(125), P(150), P(800),                                    -- 11-20
	P(150), P(150), P(150), P(150), P(400), P(150), P(150), P(175), P(175), P(1000),                                   -- 21-30
	P(175), P(175), P(175), P(175), P(500), P(200), P(200), P(200), P(200), P(1200),                                   -- 31-40
	P(200), P(200), P(225), P(225), P(600), P(225), P(250), P(250), P(250),                                            -- 41-49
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
-- retire = true (2026-12-12, LOBBY v4) : plus proposé nulle part (Et.produitVisible) ; gardé pour honorer un achat en
-- cours. CAISSE_STARTER : la STARTER n'est plus vendue (donne quand même la caisse si un achat arrive).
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
	{ cle = "CAISSE_STARTER", nom = "Starter Crate", type = "caisse", id = "Starter", robux = 20, aleatoire = true, retire = true },
	{ cle = "CAISSE_OUTLAW", nom = "Outlaw Crate", type = "caisse", id = "Outlaw", robux = 99, aleatoire = true },
	{ cle = "CAISSE_BOUNTY", nom = "Bounty Crate", type = "caisse", id = "Bounty", robux = 249, aleatoire = true },
	{ cle = "CAISSE_VAULT", nom = "Legend Vault", type = "caisse", id = "Vault", robux = 599, aleatoire = true },
	{ cle = "CAISSE_NOEL", nom = "Christmas Crate", type = "caisse", id = "Noel", robux = 799, aleatoire = true },
	{ cle = "STARTER_PACK", nom = "Starter Pack", type = "pack", robux = 99, unique = true, aleatoire = true,
		-- (2026-12-12, LOBBY v4) le couteau Rookie (supprimé) est remplacé par 1 000 pièces de plus
		liste = { P(2500), K("Outlaw") } },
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
-- marque d'un exemplaire numéroté (« WINTER 2026  #37 / 100 »)
function C.texteExemplaire(numero)
	return C.NOEL.MARQUE .. "  #" .. tostring(numero) .. " / " .. tostring(C.NOEL.LIMITE)
end
-- noms des lots (C.texteRecompense a besoin de C.CAISSE : rempli ici, à la fin)
for _, l in ipairs(C.LOTS) do l.nom = C.texteRecompense(l.r) end

return C
