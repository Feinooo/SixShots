--[[
	SIX SHOTS — « ANDROMEDA », le SHERIFF (revolver MYTHIC, id Andromeda, 2027-01-02) : tout ce qui bouge et tout ce qui sonne.
	ModuleScript « AnimsSheriffAndromeda » dans ReplicatedStorage, branché par SkinsPremium (interface décrite là-bas). Jumeau du karambit
	(AnimsAndromeda) : mêmes teintes, même série. Direction artistique : docs/skins_v2/DIRECTION_ARTISTIQUE.md §2 ; modèle, pivots :
	blender/skins_v2/andromeda/sheriff/fiche.json ; moments : audio/skins_v2/andromeda/contacts.json (changer les deux ensemble).

	Son idée : un petit ciel tenu dans la main, réglé comme une horloge.
	  - LE GYROSCOPE vit dans le creux du croissant : la planète tourne sur son axe, les deux anneaux d'or chacun sur le sien. Un tir les affole, puis
	    ils se calment. Aux temps forts des sons ils se CALENT : tous les deux dans le même plan, net, autour de la planète ;
	  - LA GALAXIE des hanches tourne tout doucement, plus vite à chaque kill ;
	  - LES SIX PLANÈTES du barillet sont les munitions : celle qui tire s'éteint, sa voisine prend sa place ; à la recharge elles se rallument une à
	    une, chacune sur sa note ;
	  - LA SÉRIE : 1 le noyau s'allume ; 2 les bras de la galaxie des hanches ; 3 celle du croissant et la voie lactée du canon ; 4 les constellations
	    d'or de la carcasse ; 5 tout tourne, quelques étoiles dérivent.
	Règles du user : main droite SEULE, l'arme ne quitte jamais la main. Purement cosmétique : mêmes durées, mêmes délais, même trajet de la main à la
	sortie et à la recharge que les autres Sheriffs. En visée : aucune étoile, rien au-dessus de la mire.
	Les tables marquées « écrit par gestes.py » viennent de docs/skins_v2/gestes/andromeda/banc/gestes.py : changer là-bas, pas ici.
]]
local M = {}
local Color3 = require(game:GetService("ReplicatedStorage"):WaitForChild("CouleursSkins")).pour(script) -- couleurs à 10 Robux : voir CouleursSkins

local ReplicatedStorage = game:GetService("ReplicatedStorage")
local TweenService = game:GetService("TweenService")
local O = require(ReplicatedStorage:WaitForChild("OutilsPremium"))
local Tirs = require(game:GetService("ReplicatedStorage"):WaitForChild("TirsSkins")) -- le tir de chaque skin
local seg, in2, doux, outBack, cloche, pic, autour = O.seg, O.in2, O.doux, O.outBack, O.cloche, O.pic, O.autour
local nombre, suite, unique = O.nombre, O.suite, O.unique

---------------------------------------------------------------------------
-- SONS (faits maison : audio/skins_v2/andromeda) et IMAGES des particules
---------------------------------------------------------------------------
M.SONS = {
	tir = "rbxassetid://128598607431847", -- secours : détonation sous licence du Creator Store, tant que le tir de TirsSkins n'est pas chargé
	tirMeca = "rbxassetid://71266685461554",  -- SA_Tir_Meca
	vide = "rbxassetid://133839396283775",    -- SA_Vide
	sortie = "rbxassetid://92394706138458",   -- SA_Sortie (0,85 s)
	recharge = "rbxassetid://101437934773403", -- SA_Recharge (2,00 s)
	inspect = "rbxassetid://125587964343397", -- SA_Inspect (4,80 s)
	attenteRonde = "rbxassetid://72132506962816",      -- SA_Attente_A (2,40 s)
	attenteAlignement = "rbxassetid://71232941219087", -- SA_Attente_B (2,00 s)
	kills = { "rbxassetid://135602054679862", "rbxassetid://117644677499360", "rbxassetid://101835740126306", "rbxassetid://122992596160562",
		"rbxassetid://133783688093565" }, -- SA_Kill_1..5
}
local VOL = { tir = 3.0, tirMeca = 0.9, vide = 0.55, sortie = 1.0, recharge = 1.0, inspect = 1.1, attenteRonde = 0.55, attenteAlignement = 0.65, kill = 1.25 }
local P = O.PSE
local B = O.banque("SheriffAndromeda", M.SONS, VOL, {
	vide = { { 0, P.CLIC, 0.6, 0.9, 0.2 } },
	sortie = { { 0.05, P.WHOOSH, 0.3, 0.7, 0.3 }, { 0.40, P.CLUNK, 0.5, 0.8, 0.3 }, { 0.588, P.CLIC, 0.35, 0.9, 0.15 } },
	recharge = { { 0.10, P.CLAC, 0.45, 0.95, 0.3 }, { 0.80, P.CLIC, 0.35, 0.85, 0.12 }, { 0.90, P.CLIC, 0.35, 0.9, 0.12 },
		{ 1.00, P.CLIC, 0.35, 0.95, 0.12 }, { 1.10, P.CLIC, 0.35, 1.0, 0.12 }, { 1.20, P.CLIC, 0.35, 1.05, 0.12 },
		{ 1.30, P.CLIC, 0.35, 1.1, 0.12 }, { 1.36, P.CLUNK, 0.55, 0.85, 0.3 }, { 1.80, P.CLIC, 0.35, 0.95, 0.15 } },
	inspect = { { 0.0, P.WHOOSH, 0.2, 0.7, 0.4 }, { 1.32, P.CLIC, 0.3, 0.9, 0.2 }, { 3.95, P.CLUNK, 0.3, 0.9, 0.3 }, { 4.25, P.CLUNK, 0.35, 0.9, 0.3 } },
})
function M.son(cle, volume, vitesse)
	if cle == "vide" then M.videT = os.clock() end
	return B.son(cle, volume, vitesse)
end
-- la montée des cinq kills est DANS les fichiers : même Volume pour tous (la banque en ajoute 15 % à partir du 5e, on les retire)
function M.sonKill(rang, volume)
	local n = math.max(1, math.floor(tonumber(rang) or 1))
	return B.kill(n, (volume or 0.8) / (n >= 5 and 1.15 or 1))
end

M.IMAGES = {
	etoile = "rbxassetid://101736572569301",  -- AN_Etoile (docs/skins_v2/finishers/event_horizon) : l'étoile à quatre branches
	eclat = "rbxassetid://115614252751258",   -- PI_Poussiere : un éclat net ; remplace l'étoile si son identifiant est remis à 0
	eclair = "rbxassetid://131552552266718", flamme = "rbxassetid://77684785687958", lueur = "rbxassetid://116346130098554",
}
local IMG = M.IMAGES
local ETOILE = IMG.etoile ~= "rbxassetid://0" and IMG.etoile or IMG.eclat

-- les teintes du ciel (celles du karambit et du finisher)
local BRAS = Color3.fromRGB(96, 168, 226)
local ROSE = Color3.fromRGB(232, 118, 150)
local NOYAU = Color3.fromRGB(255, 226, 178)
local OR = Color3.fromRGB(244, 206, 128)
local LOINTAINE = Color3.fromRGB(176, 206, 235)
M.TRAINEE = BRAS

---------------------------------------------------------------------------
-- RÉGLAGES DE LA SÉRIE (0, 1, 2, 3, 4, 5 kills et plus)
---------------------------------------------------------------------------
-- force des cartes émissives (EmissiveStrength), par groupe de pièces
local FORCES = {
	Hanches = { [0] = 0.20, 0.40, 1.45, 1.55, 1.60, 1.90 },   -- Galaxie_G, Galaxie_D
	Croissant = { [0] = 0.15, 0.25, 0.40, 1.50, 1.60, 1.85 }, -- la grande galaxie
	Voie = { [0] = 0.10, 0.10, 0.20, 1.10, 1.20, 1.45 },      -- Corps_Canon, Barillet
	Etoiles = { [0] = 0.10, 0.10, 0.15, 0.25, 0.75, 0.90 },   -- Corps_Carcasse, Corps_Crosse : les petites étoiles du fond
	Planete = { [0] = 0.30, 0.40, 0.50, 0.60, 0.75, 1.00 },   -- celle du gyroscope
	Munition = { [0] = 0.40, 0.45, 0.50, 0.60, 0.70, 0.85 },  -- une planète du barillet, chargée
}
-- clarté de la peinture (SurfaceAppearance.Color) : un ciel éteint est plus sombre, sinon rien ne se voit s'allumer en plein jour
local CLARTE = { Hanches = { [0] = 0.68, 0.74, 1, 1, 1, 1 }, Croissant = { [0] = 0.84, 0.84, 0.86, 1, 1, 1 } }
local GROUPES = { Galaxie_G = "Hanches", Galaxie_D = "Hanches", Corps_Croissant = "Croissant", Corps_Canon = "Voie", Barillet = "Voie", Corps_Carcasse = "Etoiles", Corps_Crosse = "Etoiles",
	Planete = "Planete" }
local LUMIERE = { [0] = 0.10, 0.20, 0.30, 0.45, 0.60, 0.90 } -- la petite lumière du gyroscope (1,3 stud ; tout à 0 = coupée)
-- degrés par seconde, au repos : { anneau 1, anneau 2, planète }, et la galaxie
local VITESSES = { [0] = { 30, -21, 26 }, { 42, -30, 40 }, { 54, -39, 56 }, { 70, -50, 74 }, { 90, -64, 96 }, { 165, -118, 180 } }
local GALAXIE = { [0] = 5, 7, 10, 14, 18, 34 }
-- l'élan d'un tir et d'un kill : { degrés par seconde, retour au calme (s) } ; en visée, les deux tiers
local ELAN_TIR = { 820, 0.16 }
local ELAN = { { 900, 0.22 }, { 1050, 0.26 }, { 1200, 0.32 }, { 1350, 0.40 }, { 1550, 0.62 } }
local TOURBILLON = { 90, 130, 180, 230, 330 } -- la galaxie, au kill (degrés par seconde)
-- au kill, les étoiles du coeur de la galaxie s'ouvrent en deux bras : { moment, étoiles par bras, rayon (studs de l'outil) }
local SPIRALES = { { { 0, 2, 0.34 } }, { { 0, 3, 0.42 } }, { { 0, 4, 0.50 } }, { { 0, 5, 0.57 } }, { { 0, 5, 0.50 }, { 0.33, 8, 0.66 } } }
local NOTES = { {}, { 0.075 }, { 0.07, 0.14 }, { 0.064, 0.13, 0.195 }, { 0.06, 0.12, 0.179, 0.24, 0.33 } } -- à chaque note, le ciel bat
local CONSTELLATION = { 0.30, 0.349, 0.40, 0.45 } -- au 4e kill : les étoiles d'or s'allument par groupes
local DERIVE = { [5] = 0.75 } -- à 5 kills : une étoile dérive toutes les ... s
local CHUTE = 4.2 -- crans par seconde quand la série retombe (mort : 1,2 s)

---------------------------------------------------------------------------
-- GÉOMÉTRIE (fiche.json et banc/points.py, en mètres ; axes de Roblox : X droite, Y haut, -Z la bouche = (-x, z, y) de Blender)
---------------------------------------------------------------------------
local REF_G, REF_D = Vector3.new(-0.012469, 0.0465, 0.0266), Vector3.new(0.012469, 0.0465, 0.0266) -- Marqueur_AxeGalaxie_G / _D : l'échelle et l'origine de l'outil
local GYRO = Vector3.new(0, 0.0327, -0.112)
local function axe(x, y, z) return Vector3.new(-x, z, y).Unit end
local AXES = { axe(0.036018, 0.99501, 0.093048), axe(0.458882, 0.195025, 0.866829), axe(0.359193, -0.099776, 0.927915) } -- anneau 1, anneau 2, planète
local PLANS = { axe(0.359193, -0.099776, 0.927915), axe(0.797769, 0.339052, -0.498606) } -- la normale de chaque anneau dans la pose modelée
local AXE_GALAXIE = { G = axe(0.989541, 0.133588, 0.054425), D = axe(-0.989541, 0.133588, 0.054425) }
local CARTOUCHE = 0.0427 -- sa longueur
-- le noyau des galaxies : { place, normale, diamètre }
local NOYAUX = { HancheG = { Vector3.new(-0.01385, 0.0468, 0.02672), AXE_GALAXIE.G, 0.0034 }, HancheD = { Vector3.new(0.01385, 0.0468, 0.02672), AXE_GALAXIE.D, 0.0034 },
	CroissantG = { Vector3.new(-0.00445, 0.00136, -0.11777), -Vector3.xAxis, 0.0030 }, CroissantD = { Vector3.new(0.00445, 0.00136, -0.11777), Vector3.xAxis, 0.0030 } }
-- les noeuds des constellations d'or (flanc gauche ; la première est aussi à droite), dans l'ordre où ils s'allument
local GRANDE = { Vector3.new(-0.01056, 0.00691, 0.03028), Vector3.new(-0.01152, 0.01355, 0.02666), Vector3.new(-0.01008, 0.01497, 0.03572), Vector3.new(-0.00868, 0.00872, 0.03806),
	Vector3.new(-0.00983, 0.02018, 0.03673), Vector3.new(-0.00915, 0.02513, 0.03845), Vector3.new(-0.00757, 0.02971, 0.04045) }
local PETITE = { Vector3.new(-0.01285, 0.00982, -0.01804), Vector3.new(-0.01285, 0.01645, -0.01398), Vector3.new(-0.01398, 0.01140, -0.00774), Vector3.new(-0.01285, 0.00959, -0.00227),
	Vector3.new(-0.01285, 0.01637, 0.00241), Vector3.new(-0.01285, 0.01103, 0.00631) } -- (la troisième est la vis dorée, qui dépasse)
local SEMIS = { Vector3.new(-0.0055, 0.01197, -0.08859), Vector3.new(-0.0055, -0.00386, -0.09557), Vector3.new(-0.0055, -0.00157, -0.13716), Vector3.new(-0.0055, 0.00280, -0.14624) } -- étoiles du croissant
local ETINCELLES = { Vector3.new(-0.0055, -0.00386, -0.09557), Vector3.new(-0.0190, 0.0570, -0.0150), Vector3.new(-0.0165, 0.0380, 0.0300) } -- au tir
local ANNEAU = { Vector3.new(0, -0.0975, 0.069), 0.0139 } -- l'anneau d'or de la crosse : centre, rayon

---------------------------------------------------------------------------
-- MOMENTS (s depuis le début du geste ; recharge : s sur 2,00) = audio/skins_v2/andromeda/contacts.json
---------------------------------------------------------------------------
local SORTIE = { anneaux = 0.08, cale = 0.40, chien = 0.588 }
local RECH = { ejection = 0.18, cache = 0.30, chargement = 0.40, pas = 0.05, ferme = 0.68, pret = 0.94 } -- (fractions, comme les autres)
local DOUILLES = { 0.360, 0.402, 0.449, 0.497, 0.550, 0.600 }
local RTEMPS = { loquet = 0.10, planete = 0.80, pas = 0.10, ferme = 1.36, ciel = 1.499, chien = 1.800 }
local INSP = { duree = 4.8, anneaux = 0.50, cale = 1.32, etoiles = { 1.60, 1.78, 1.94, 2.08 }, galaxie = 2.34, planetes = { 2.75, 2.82, 2.90, 2.99, 3.10, 3.24 }, barillet = { 2.75, 3.57 }, anneau = 3.64, paume = 3.95, calee = 4.25 }
local RONDE = { passes = { 0.453, 1.003, 1.503 }, demi = 0.17, cale = 1.95 }
local ALIGNEMENT = { debut = 0.30, or1 = 0.70, or2 = 1.38 }
local CHIEN = 0.42 -- angle du chien armé (radians)

M.SORTIE, M.INSPECT = "sortieSheriffAndromeda", "inspectionSheriffAndromeda"
M.ATTENTES = { "attenteSheriffAndromedaRonde", "attenteSheriffAndromedaAlignement" }

---------------------------------------------------------------------------
-- GESTES (format d'ArenaJeu : { moment 0..1, x, y, z, tangage, lacet, roulis [, courbe] }) : la main DROITE seulement
---------------------------------------------------------------------------
M.GESTES = {
	-- SORTIE (0,85 s) : le trajet de la main des autres Sheriffs premium. Les anneaux s'ouvrent en grand et se CALENT (0,40), le ciel s'allume ; le chien
	-- s'arme (0,588)
	sortieSheriffAndromeda = {
		duree = 0.85, bloque = 0.40, cale = 0.47, chien = 0.588,
		droite = {
			{ 0.00, 0.20, -1.42, 0.34, 0.92, 0.16, 0.34, "vif" },
			{ 0.20, 0.10, -0.52, 0.18, 0.78, 0.14, 0.26 },
			{ 0.33, 0.01, 0.055, 0.03, 0.36, 0.05, 0.10, "lent" },
			{ 0.47, 0.00, -0.036, 0.022, -0.050, 0.00, -0.02, "vif" }, -- calée en main (0,40 s)
			{ 0.62, 0.00, 0.012, 0.00, 0.020, 0.00, 0.008, "tenu" },
			{ 0.82, 0, -0.003, 0, -0.004, 0, 0 },
			{ 1.00, 0, 0, 0, 0, 0, 0 },
		},
		camera = {
			{ 0.00, 0, 0, 0, 0, 0, 0 },
			{ 0.33, 0, 0, 0, 0.005, 0, 0.003 },
			{ 0.48, 0, 0, 0, -0.008, 0, -0.002, "vif" },
			{ 0.70, 0, 0, 0, 0, 0, 0, "tenu" },
			{ 1.00, 0, 0, 0, 0, 0, 0 },
		},
	},
	--<GESTES écrit par gestes.py>
	-- INSPECTION (V, 4,80 s), « LE TOUR DU CIEL », main droite SEULE : le gyroscope de près, ses anneaux s'élancent (0,50) et se calent autour de la
	-- planète (1,32) ; le croissant se couche dans la lumière, quatre étoiles s'y allument (1,60 -> 2,08) ; sa galaxie tourne (2,34) ; trois quarts
	-- arrière, le barillet fait un tour qui ralentit, une planète par note (2,75 -> 3,24) ; un tour autour de l'index (3,45 -> 3,93), un reflet court
	-- sur l'anneau d'or de la crosse ; dans la paume, flanc droit (3,95) ; calée (4,25)
	inspectionSheriffAndromeda = {
		duree = 4.8,
		barillet = { debut = 0, fin = 1, tours = 0 }, -- (le module fait tourner le barillet lui-même : voir tournerBarillet)
		tour = { debut = 0.7188, fin = 0.8188, tours = 1, souple = true },
		droite = {
			{ 0, 0, 0, 0, 0, 0, 0 }, { 0.0069, -0.0615, 0.0652, 0.0937, 0.002, 0.1066, -0.0414 }, { 0.0139, -0.1428, 0.1511, 0.2169, 0.0046, 0.247, -0.0958 },
			{ 0.0208, -0.2303, 0.2437, 0.3496, 0.0074, 0.3982, -0.1544 }, { 0.0278, -0.315, 0.3333, 0.4782, 0.0101, 0.5446, -0.2113 }, { 0.0347, -0.391, 0.414, 0.594, 0.0126, 0.6764, -0.2625 },
			{ 0.0417, -0.4554, 0.4825, 0.6926, 0.0146, 0.7886, -0.306 }, { 0.0486, -0.5072, 0.5378, 0.7724, 0.0163, 0.8792, -0.3413 }, { 0.0556, -0.5469, 0.5804, 0.8339, 0.0176, 0.9489, -0.3686 },
			{ 0.0625, -0.5758, 0.6116, 0.8792, 0.0185, 1.0002, -0.3886 }, { 0.0694, -0.5957, 0.6333, 0.9108, 0.0192, 1.0358, -0.4026 }, { 0.0764, -0.6086, 0.6474, 0.9314, 0.0196, 1.0591, -0.4118 },
			{ 0.0833, -0.6162, 0.6557, 0.9437, 0.0199, 1.0729, -0.4172 }, { 0.0903, -0.6196, 0.6595, 0.9493, 0.02, 1.0792, -0.4197 }, { 0.0972, -0.6203, 0.6603, 0.9505, 0.02, 1.0805, -0.4202 },
			{ 0.1042, -0.6224, 0.6626, 0.9539, 0.0201, 1.0844, -0.4217 }, { 0.1111, -0.6263, 0.667, 0.9603, 0.0202, 1.0916, -0.4246 }, { 0.1181, -0.6315, 0.6727, 0.9689, 0.0204, 1.1012, -0.4284 },
			{ 0.125, -0.6376, 0.6794, 0.979, 0.0207, 1.1125, -0.4328 }, { 0.1319, -0.644, 0.6863, 0.9896, 0.0211, 1.1244, -0.4374 }, { 0.1389, -0.6503, 0.6929, 0.9999, 0.0216, 1.136, -0.4419 },
			{ 0.1458, -0.6559, 0.6987, 1.0092, 0.0221, 1.1464, -0.4459 }, { 0.1528, -0.6605, 0.7033, 1.0169, 0.0228, 1.1551, -0.4491 }, { 0.1597, -0.6638, 0.7063, 1.0226, 0.0234, 1.1615, -0.4514 },
			{ 0.1667, -0.6656, 0.7077, 1.0261, 0.0241, 1.1653, -0.4527 }, { 0.1736, -0.6658, 0.7074, 1.0273, 0.0248, 1.1666, -0.453 }, { 0.1806, -0.6645, 0.7056, 1.0264, 0.0254, 1.1653, -0.4523 },
			{ 0.1875, -0.6617, 0.7024, 1.0237, 0.0259, 1.1619, -0.4509 }, { 0.1944, -0.6576, 0.6983, 1.0195, 0.0263, 1.1567, -0.4488 }, { 0.2014, -0.6526, 0.6934, 1.0142, 0.0266, 1.1502, -0.4464 },
			{ 0.2083, -0.6468, 0.6883, 1.0085, 0.0267, 1.143, -0.4439 }, { 0.2153, -0.6406, 0.6832, 1.0028, 0.0267, 1.1357, -0.4414 }, { 0.2222, -0.6342, 0.6786, 0.9975, 0.0264, 1.1287, -0.4393 },
			{ 0.2292, -0.628, 0.6746, 0.993, 0.0259, 1.1225, -0.4376 }, { 0.2361, -0.6222, 0.6715, 0.9896, 0.0253, 1.1174, -0.4365 }, { 0.2431, -0.6169, 0.6694, 0.9873, 0.0246, 1.1135, -0.436 },
			{ 0.25, -0.6123, 0.6681, 0.9862, 0.0237, 1.1109, -0.436 }, { 0.2569, -0.6084, 0.6677, 0.9861, 0.0228, 1.1094, -0.4365 }, { 0.2639, -0.6053, 0.6679, 0.9867, 0.0219, 1.1089, -0.4373 },
			{ 0.2708, -0.6029, 0.6685, 0.9877, 0.0212, 1.109, -0.4383 }, { 0.2778, -0.6013, 0.656, 0.9988, 0.0023, 1.1193, -0.4259 }, { 0.2847, -0.6003, 0.6541, 1.0014, -0.0014, 1.1216, -0.4241 },
			{ 0.2917, -0.6, 0.6565, 1.0001, 0.0014, 1.1201, -0.4265 }, { 0.2986, -0.5948, 0.6636, 1.0026, 0.0038, 1.1204, -0.4339 }, { 0.3056, -0.5769, 0.6801, 1.0163, 0, 1.1274, -0.4515 },
			{ 0.3125, -0.5452, 0.7064, 1.0421, -0.0125, 1.1419, -0.4794 }, { 0.3194, -0.506, 0.7365, 1.0746, -0.0308, 1.1596, -0.5106 }, { 0.3264, -0.471, 0.7609, 1.1042, -0.048, 1.1737, -0.5345 },
			{ 0.3333, -0.4487, 0.7751, 1.1229, -0.0574, 1.1795, -0.5467 }, { 0.3403, -0.4402, 0.7859, 1.1298, -0.05, 1.18, -0.542 }, { 0.3472, -0.4394, 0.7848, 1.1305, -0.0527, 1.18, -0.5443 },
			{ 0.3542, -0.437, 0.7834, 1.1325, -0.0578, 1.1801, -0.5485 }, { 0.3611, -0.4333, 0.7838, 1.1359, -0.0617, 1.1807, -0.5521 }, { 0.3681, -0.429, 0.7864, 1.1404, -0.0633, 1.1825, -0.5538 },
			{ 0.375, -0.4245, 0.7951, 1.1458, -0.0554, 1.1856, -0.5481 }, { 0.3819, -0.4202, 0.7976, 1.1516, -0.0579, 1.1898, -0.5506 }, { 0.3889, -0.4164, 0.7978, 1.1574, -0.0635, 1.1944, -0.5551 },
			{ 0.3958, -0.4132, 0.7976, 1.1628, -0.0681, 1.198, -0.5585 }, { 0.4028, -0.4104, 0.7982, 1.1673, -0.0687, 1.1994, -0.5579 }, { 0.4097, -0.4078, 0.8043, 1.1704, -0.0569, 1.1971, -0.5466 },
			{ 0.4167, -0.4052, 0.8021, 1.172, -0.0554, 1.1903, -0.5426 }, { 0.4236, -0.4025, 0.7974, 1.1719, -0.0548, 1.1787, -0.5385 }, { 0.4306, -0.3996, 0.7922, 1.1704, -0.0521, 1.163, -0.5322 },
			{ 0.4375, -0.3967, 0.7943, 1.1678, -0.0361, 1.1447, -0.5149 }, { 0.4444, -0.3939, 0.7903, 1.1648, -0.0303, 1.1264, -0.5061 }, { 0.4514, -0.3916, 0.7849, 1.162, -0.029, 1.111, -0.5016 },
			{ 0.4583, -0.3902, 0.7808, 1.1603, -0.0297, 1.1017, -0.5001 }, { 0.4653, -0.3897, 0.7797, 1.1597, -0.0294, 1.0983, -0.4991 }, { 0.4722, -0.387, 0.7758, 1.1557, -0.0225, 1.078, -0.4892 },
			{ 0.4792, -0.3811, 0.7664, 1.1454, -0.0062, 1.0305, -0.466 }, { 0.4861, -0.3721, 0.75, 1.1266, 0.0213, 0.9498, -0.4267 }, { 0.4931, -0.3439, 0.7017, 1.1407, 0.0309, 0.7869, -0.4132 },
			{ 0.5, -0.3272, 0.6683, 1.1156, 0.0711, 0.6408, -0.3562 }, { 0.5069, -0.3144, 0.6398, 1.0787, 0.1204, 0.5016, -0.2866 }, { 0.5139, -0.304, 0.6161, 1.0425, 0.1672, 0.3792, -0.2211 },
			{ 0.5208, -0.297, 0.5996, 1.0118, 0.2059, 0.2872, -0.1676 }, { 0.5278, -0.2934, 0.5912, 0.9888, 0.2339, 0.2307, -0.1294 }, { 0.5347, -0.2929, 0.5895, 0.973, 0.2517, 0.2057, -0.1055 },
			{ 0.5417, -0.2948, 0.5922, 0.963, 0.2609, 0.2044, -0.093 }, { 0.5486, -0.2972, 0.5957, 0.9558, 0.2665, 0.2097, -0.0851 }, { 0.5556, -0.2981, 0.5972, 0.9501, 0.2724, 0.2079, -0.0774 },
			{ 0.5625, -0.2975, 0.5965, 0.9474, 0.2775, 0.1997, -0.0714 }, { 0.5694, -0.296, 0.5948, 0.9478, 0.2823, 0.1885, -0.0667 }, { 0.5764, -0.2944, 0.5876, 0.9503, 0.2796, 0.1782, -0.0527 },
			{ 0.5833, -0.293, 0.5891, 0.9558, 0.2873, 0.1706, -0.0531 }, { 0.5903, -0.2917, 0.5875, 0.9645, 0.289, 0.1668, -0.0455 }, { 0.5972, -0.2908, 0.5914, 0.9761, 0.2958, 0.1671, -0.0508 },
			{ 0.6042, -0.2901, 0.5978, 0.9899, 0.3036, 0.1715, -0.0618 }, { 0.6111, -0.2897, 0.5968, 1.0048, 0.2996, 0.179, -0.0543 }, { 0.6181, -0.2894, 0.6042, 1.0193, 0.3051, 0.1884, -0.0695 },
			{ 0.625, -0.2891, 0.6053, 1.0319, 0.3011, 0.1982, -0.066 }, { 0.6319, -0.2888, 0.6094, 1.0412, 0.3009, 0.2067, -0.0744 }, { 0.6389, -0.2883, 0.6157, 1.0462, 0.3039, 0.2127, -0.0917 },
			{ 0.6458, -0.2875, 0.6186, 1.0462, 0.3034, 0.2151, -0.1003 }, { 0.6528, -0.2865, 0.6135, 1.0413, 0.2935, 0.2135, -0.0831 }, { 0.6597, -0.2853, 0.6161, 1.032, 0.2953, 0.2082, -0.0966 },
			{ 0.6667, -0.2839, 0.6168, 1.0198, 0.2958, 0.1999, -0.1048 }, { 0.6736, -0.2825, 0.6147, 1.0063, 0.2936, 0.1901, -0.1037 }, { 0.6806, -0.2813, 0.6066, 0.9938, 0.2839, 0.1807, -0.0776 },
			{ 0.6875, -0.2804, 0.6078, 0.9844, 0.2865, 0.1735, -0.0882 }, { 0.6944, -0.28, 0.6099, 0.9801, 0.2899, 0.1701, -0.0995 }, { 0.7014, -0.2781, 0.6062, 0.9596, 0.2875, 0.1544, -0.0966 },
			{ 0.7083, -0.2684, 0.5873, 0.8578, 0.2749, 0.0818, -0.08 }, { 0.7153, -0.2486, 0.5478, 0.646, 0.2481, -0.0621, -0.0453 }, { 0.7222, -0.2239, 0.4947, 0.3625, 0.211, -0.2541, 0.0025 },
			{ 0.7292, -0.2052, 0.445, 0.1023, 0.1753, -0.4373, 0.0498 }, { 0.7361, -0.1985, 0.4133, -0.0578, 0.1511, -0.5616, 0.0833 }, { 0.7431, -0.1997, 0.401, -0.1158, 0.1409, -0.6154, 0.0986 },
			{ 0.75, -0.2005, 0.3988, -0.125, 0.1389, -0.6256, 0.1017 }, { 0.7569, -0.204, 0.3931, -0.1478, 0.1335, -0.6545, 0.1105 }, { 0.7639, -0.2132, 0.3859, -0.1675, 0.1259, -0.6947, 0.1237 },
			{ 0.7708, -0.2301, 0.3811, -0.1638, 0.1185, -0.7331, 0.138 }, { 0.7778, -0.2545, 0.3803, -0.1308, 0.1128, -0.7632, 0.1517 }, { 0.7847, -0.2834, 0.3834, -0.0774, 0.1087, -0.7853, 0.1646 },
			{ 0.7917, -0.3125, 0.3888, -0.0205, 0.1056, -0.8035, 0.1768 }, { 0.7986, -0.3372, 0.3944, 0.0247, 0.103, -0.8203, 0.188 }, { 0.8056, -0.3539, 0.3985, 0.0514, 0.1009, -0.8342, 0.1966 },
			{ 0.8125, -0.36, 0.4, 0.06, 0.1, -0.84, 0.2 }, { 0.8194, -0.3922, 0.4099, 0.1052, 0.0959, -0.8694, 0.2182 }, { 0.8264, -0.48, 0.3906, 0.2479, 0.0183, -0.9366, 0.2779 },
			{ 0.8333, -0.5665, 0.4345, 0.3797, 0.0181, -0.9964, 0.323 }, { 0.8403, -0.5992, 0.4619, 0.427, 0.032, -1.0194, 0.3378 }, { 0.8472, -0.6474, 0.5109, 0.4714, 0.0553, -1.0845, 0.3607 },
			{ 0.8542, -0.6, 0.4923, 0.4217, 0.0702, -1.02, 0.3317 }, { 0.8611, -0.5229, 0.4348, 0.3666, 0.0681, -0.889, 0.2877 }, { 0.8681, -0.2626, 0.2155, 0.1861, 0.0294, -0.4465, 0.1444 },
			{ 0.875, -0.0403, 0.028, 0.0319, -0.004, -0.0684, 0.0221 }, { 0.8819, 0.0415, -0.0835, -0.0115, -0.073, 0.0705, -0.0115 }, { 0.8889, 0, -0.0489, 0.0173, -0.0671, 0, 0.0115 },
			{ 0.8958, 0, -0.0388, 0.014, -0.0534, 0, 0.009 }, { 0.9028, 0, -0.0247, 0.0094, -0.0343, 0, 0.0056 }, { 0.9097, 0, -0.0109, 0.0048, -0.0154, 0, 0.0024 },
			{ 0.9167, 0, -0.0015, 0.0016, -0.0024, 0, 0.0003 }, { 0.9236, 0, 0.0008, 0.0007, 0.0011, 0, 0 }, { 0.9306, 0, 0.0018, 0.0001, 0.0026, 0, 0 },
			{ 0.9375, 0, 0.0021, -0.0001, 0.0032, 0, 0 }, { 0.9444, 0, 0.0022, -0.0002, 0.0034, 0, 0 }, { 0.9514, 0, 0.0021, -0.0003, 0.0033, 0, 0 },
			{ 0.9583, 0, 0.0019, -0.0003, 0.0029, 0, 0 }, { 0.9653, 0, 0.0016, -0.0003, 0.0024, 0, 0 }, { 0.9722, 0, 0.0012, -0.0002, 0.0018, 0, 0 },
			{ 0.9792, 0, 0.0008, -0.0001, 0.0013, 0, 0 }, { 0.9861, 0, 0.0005, -0.0001, 0.0007, 0, 0 }, { 0.9931, 0, 0.0002, 0, 0.0003, 0, 0 },
			{ 1, 0, 0, 0, 0, 0, 0 },
		},
	},
	-- ATTENTE « LA RONDE » (2,40 s) : l'anneau du dedans bascule trois fois (0,45 1,00 1,50), celui du dehors ferme la ronde (1,95)
	attenteSheriffAndromedaRonde = {
		duree = 2.4,
		bloque = 0, annulable = true,
		droite = {
			{ 0, 0, 0, 0, 0, 0, 0 }, { 0.0139, -0.0049, 0.0052, 0.0067, 0.0003, 0.009, -0.0038 }, { 0.0278, -0.0217, 0.023, 0.0294, 0.0012, 0.0394, -0.0166 },
			{ 0.0417, -0.0542, 0.0574, 0.0732, 0.003, 0.0981, -0.0414 }, { 0.0556, -0.1029, 0.109, 0.1388, 0.0057, 0.186, -0.0785 }, { 0.0694, -0.1625, 0.1722, 0.2191, 0.009, 0.2938, -0.124 },
			{ 0.0833, -0.2234, 0.2367, 0.3013, 0.0125, 0.4042, -0.1705 }, { 0.0972, -0.2754, 0.2917, 0.3718, 0.0156, 0.4993, -0.2103 }, { 0.1111, -0.3121, 0.3305, 0.4216, 0.0179, 0.567, -0.2384 },
			{ 0.125, -0.3324, 0.352, 0.4495, 0.0194, 0.6054, -0.2541 }, { 0.1389, -0.3398, 0.3598, 0.4597, 0.02, 0.6196, -0.2598 }, { 0.1528, -0.3387, 0.3624, 0.4616, 0.024, 0.6244, -0.2536 },
			{ 0.1667, -0.331, 0.3748, 0.4701, 0.0454, 0.6476, -0.2187 }, { 0.1806, -0.3308, 0.3789, 0.4739, 0.0502, 0.6554, -0.2123 }, { 0.1944, -0.3333, 0.3809, 0.4767, 0.0497, 0.6591, -0.2151 },
			{ 0.2083, -0.3372, 0.3822, 0.4795, 0.047, 0.6615, -0.2222 }, { 0.2222, -0.3422, 0.3831, 0.4824, 0.0427, 0.6632, -0.2324 }, { 0.2361, -0.348, 0.3838, 0.4856, 0.0375, 0.6648, -0.2445 },
			{ 0.25, -0.3541, 0.3848, 0.4891, 0.0323, 0.667, -0.257 }, { 0.2639, -0.3601, 0.3863, 0.4931, 0.0277, 0.6702, -0.2686 }, { 0.2778, -0.3656, 0.3887, 0.4977, 0.0246, 0.6752, -0.2781 },
			{ 0.2917, -0.3703, 0.3922, 0.5031, 0.0236, 0.6826, -0.284 }, { 0.3056, -0.3743, 0.3964, 0.5089, 0.0243, 0.6915, -0.2872 }, { 0.3194, -0.3782, 0.4005, 0.5146, 0.025, 0.7003, -0.2903 },
			{ 0.3333, -0.3817, 0.4043, 0.52, 0.0257, 0.7088, -0.2933 }, { 0.3472, -0.385, 0.4078, 0.525, 0.0265, 0.7169, -0.296 }, { 0.3611, -0.3879, 0.4108, 0.5295, 0.0273, 0.7244, -0.2984 },
			{ 0.375, -0.3903, 0.4134, 0.5334, 0.028, 0.7312, -0.3006 }, { 0.3889, -0.3852, 0.4249, 0.5425, 0.0463, 0.7195, -0.3316 }, { 0.4028, -0.3821, 0.4324, 0.5489, 0.0584, 0.7131, -0.3519 },
			{ 0.4167, -0.3825, 0.4339, 0.5511, 0.06, 0.7161, -0.3545 }, { 0.4306, -0.3836, 0.4332, 0.5515, 0.0587, 0.7208, -0.3518 }, { 0.4444, -0.3849, 0.4308, 0.5505, 0.0553, 0.7264, -0.3453 },
			{ 0.4583, -0.3862, 0.4272, 0.5483, 0.0504, 0.7322, -0.3363 }, { 0.4722, -0.3872, 0.4227, 0.5452, 0.045, 0.7374, -0.3259 }, { 0.4861, -0.3876, 0.4178, 0.5414, 0.0397, 0.7414, -0.3156 },
			{ 0.5, -0.3871, 0.4129, 0.5374, 0.0354, 0.7433, -0.3066 }, { 0.5139, -0.3856, 0.4086, 0.5334, 0.0326, 0.7426, -0.3001 }, { 0.5278, -0.383, 0.4052, 0.5297, 0.0321, 0.739, -0.2973 },
			{ 0.5417, -0.3799, 0.4019, 0.5259, 0.0319, 0.7343, -0.295 }, { 0.5556, -0.3767, 0.3984, 0.5219, 0.0317, 0.7292, -0.2927 }, { 0.5694, -0.3736, 0.3949, 0.5178, 0.0314, 0.7239, -0.2903 },
			{ 0.5833, -0.3705, 0.3915, 0.5138, 0.0312, 0.7187, -0.288 }, { 0.5972, -0.3606, 0.3978, 0.5159, 0.0484, 0.7312, -0.2566 }, { 0.6111, -0.3535, 0.401, 0.5164, 0.0595, 0.7381, -0.2357 },
			{ 0.625, -0.351, 0.3992, 0.5139, 0.0603, 0.7353, -0.2324 }, { 0.6389, -0.3501, 0.3965, 0.5112, 0.0582, 0.7305, -0.2343 }, { 0.6528, -0.3507, 0.3933, 0.5085, 0.0542, 0.7248, -0.24 },
			{ 0.6667, -0.3524, 0.3901, 0.5063, 0.0489, 0.7189, -0.2484 }, { 0.6806, -0.35, 0.3819, 0.4982, 0.0426, 0.7046, -0.2544 }, { 0.6944, -0.336, 0.3611, 0.4745, 0.0349, 0.6687, -0.251 },
			{ 0.7083, -0.3059, 0.3235, 0.4298, 0.0256, 0.6031, -0.2338 }, { 0.7222, -0.2582, 0.2683, 0.3625, 0.0154, 0.5059, -0.2005 }, { 0.7361, -0.1974, 0.2009, 0.2791, 0.0054, 0.3865, -0.1538 },
			{ 0.75, -0.1335, 0.1308, 0.1916, -0.0043, 0.2615, -0.104 }, { 0.7639, -0.0772, 0.0692, 0.1144, -0.0126, 0.1511, -0.0601 }, { 0.7778, -0.0359, 0.0244, 0.0576, -0.0182, 0.0702, -0.028 },
			{ 0.7917, -0.0116, -0.0017, 0.0241, -0.021, 0.0226, -0.009 }, { 0.8056, -0.0012, -0.0127, 0.0097, -0.0219, 0.0024, -0.0009 }, { 0.8194, 0.0209, -0.0348, -0.0216, -0.0217, -0.0407, 0.0163 },
			{ 0.8333, 0.0243, -0.0328, -0.0287, -0.0132, -0.0472, 0.0189 }, { 0.8472, 0.0122, -0.0149, -0.0145, -0.0038, -0.0238, 0.0095 }, { 0.8611, 0.0034, -0.0023, -0.0038, 0.002, -0.0066, 0.0026 },
			{ 0.875, 0.0003, 0.0023, -0.0003, 0.0044, -0.0007, 0.0003 }, { 0.8889, 0, 0.003, 0, 0.005, 0, 0 }, { 0.9028, 0, 0.0035, -0.0003, 0.0058, 0, 0 },
			{ 0.9167, 0, 0.0036, -0.0005, 0.0059, 0, 0 }, { 0.9306, 0, 0.0033, -0.0006, 0.0054, 0, 0 }, { 0.9444, 0, 0.0026, -0.0005, 0.0043, 0, 0 },
			{ 0.9583, 0, 0.0018, -0.0004, 0.003, 0, 0 }, { 0.9722, 0, 0.001, -0.0002, 0.0017, 0, 0 }, { 0.9861, 0, 0.0004, -0.0001, 0.0006, 0, 0 },
			{ 1, 0, 0, 0, 0, 0, 0 },
		},
	},
	-- ATTENTE « L'ALIGNEMENT » (2,00 s) : les deux anneaux trouvent leur place l'un après l'autre (0,70 1,38), un éclat d'or
	attenteSheriffAndromedaAlignement = {
		duree = 2,
		bloque = 0, annulable = true,
		droite = {
			{ 0, 0, 0, 0, 0, 0, 0 }, { 0.0167, -0.0029, 0.0033, 0.0059, 0.0005, 0.0081, -0.0033 }, { 0.0333, -0.0129, 0.0144, 0.0256, 0.0021, 0.0354, -0.0141 },
			{ 0.05, -0.0319, 0.0356, 0.063, 0.0053, 0.0871, -0.0348 }, { 0.0667, -0.0598, 0.0668, 0.1179, 0.01, 0.163, -0.065 }, { 0.0833, -0.0931, 0.1038, 0.1835, 0.0155, 0.2536, -0.1012 },
			{ 0.1, -0.1258, 0.1402, 0.2486, 0.021, 0.3439, -0.1373 }, { 0.1167, -0.1524, 0.1698, 0.3024, 0.0254, 0.4189, -0.1673 }, { 0.1333, -0.17, 0.1891, 0.3388, 0.0283, 0.4699, -0.1879 },
			{ 0.15, -0.1786, 0.1985, 0.357, 0.0298, 0.4958, -0.1983 }, { 0.1667, -0.1801, 0.2001, 0.3602, 0.03, 0.5003, -0.2001 }, { 0.1833, -0.181, 0.2011, 0.3621, 0.0302, 0.503, -0.2012 },
			{ 0.2, -0.1827, 0.203, 0.366, 0.0305, 0.5085, -0.2035 }, { 0.2167, -0.1853, 0.2057, 0.3716, 0.0309, 0.5166, -0.2067 }, { 0.2333, -0.1884, 0.2091, 0.3786, 0.0314, 0.5267, -0.2108 },
			{ 0.25, -0.192, 0.2129, 0.3869, 0.0321, 0.5385, -0.2157 }, { 0.2667, -0.1959, 0.217, 0.396, 0.0327, 0.5518, -0.2211 }, { 0.2833, -0.1999, 0.2213, 0.4057, 0.0335, 0.566, -0.2269 },
			{ 0.3, -0.204, 0.2256, 0.4158, 0.0342, 0.5809, -0.233 }, { 0.3167, -0.208, 0.2297, 0.4261, 0.035, 0.5961, -0.2393 }, { 0.3333, -0.2118, 0.2337, 0.4363, 0.0357, 0.6113, -0.2456 },
			{ 0.35, -0.2154, 0.2373, 0.4463, 0.0364, 0.6263, -0.2518 }, { 0.3667, -0.2188, 0.2307, 0.4618, 0.021, 0.6408, -0.2479 }, { 0.3833, -0.2218, 0.2348, 0.4702, 0.0233, 0.6546, -0.2547 },
			{ 0.4, -0.2246, 0.2397, 0.4773, 0.0275, 0.6675, -0.2624 }, { 0.4167, -0.2271, 0.2448, 0.4834, 0.0323, 0.6795, -0.2702 }, { 0.4333, -0.2293, 0.2493, 0.489, 0.0366, 0.6904, -0.2773 },
			{ 0.45, -0.2313, 0.2525, 0.4945, 0.0391, 0.7002, -0.2828 }, { 0.4667, -0.2331, 0.2541, 0.5, 0.0395, 0.7089, -0.2866 }, { 0.4833, -0.2346, 0.2555, 0.5048, 0.0397, 0.7164, -0.2898 },
			{ 0.5, -0.236, 0.2566, 0.5089, 0.0398, 0.7228, -0.2926 }, { 0.5167, -0.2372, 0.2576, 0.5123, 0.0399, 0.7281, -0.2949 }, { 0.5333, -0.2381, 0.2584, 0.5151, 0.04, 0.7324, -0.2967 },
			{ 0.55, -0.2389, 0.2591, 0.5172, 0.04, 0.7357, -0.2981 }, { 0.5667, -0.2395, 0.2596, 0.5188, 0.04, 0.7381, -0.2992 }, { 0.5833, -0.2399, 0.2599, 0.5197, 0.04, 0.7395, -0.2998 },
			{ 0.6, -0.24, 0.26, 0.52, 0.04, 0.74, -0.3 }, { 0.6167, -0.2411, 0.2609, 0.5227, 0.04, 0.7441, -0.3018 }, { 0.6333, -0.2446, 0.2639, 0.5304, 0.04, 0.7558, -0.3069 },
			{ 0.65, -0.2502, 0.2687, 0.5418, 0.0397, 0.7731, -0.3146 }, { 0.6667, -0.2564, 0.2736, 0.5529, 0.0391, 0.79, -0.3223 }, { 0.6833, -0.26, 0.2756, 0.5578, 0.0377, 0.7979, -0.3263 },
			{ 0.7, -0.2586, 0.253, 0.5635, 0.0068, 0.7997, -0.3431 }, { 0.7167, -0.252, 0.2445, 0.5479, 0.0041, 0.7774, -0.3345 }, { 0.7333, -0.2439, 0.2377, 0.5284, 0.0059, 0.7503, -0.3216 },
			{ 0.75, -0.24, 0.2373, 0.5176, 0.011, 0.7363, -0.3127 }, { 0.7667, -0.2348, 0.2359, 0.5037, 0.0165, 0.718, -0.3016 }, { 0.7833, -0.2162, 0.2193, 0.4619, 0.0187, 0.659, -0.2742 },
			{ 0.8, -0.1804, 0.1828, 0.3848, 0.0158, 0.5484, -0.2265 }, { 0.8167, -0.1307, 0.1293, 0.2801, 0.0075, 0.3969, -0.1634 }, { 0.8333, -0.0783, 0.0722, 0.1705, -0.0026, 0.2379, -0.0979 },
			{ 0.85, -0.0361, 0.0265, 0.082, -0.0103, 0.1096, -0.0451 }, { 0.8667, -0.0108, -0.0007, 0.0288, -0.0145, 0.0327, -0.0135 }, { 0.8833, -0.0008, -0.0112, 0.0077, -0.0159, 0.0025, -0.001 },
			{ 0.9, 0.0142, -0.026, -0.0246, -0.0167, -0.0433, 0.0178 }, { 0.9167, 0.0168, -0.0255, -0.0318, -0.0127, -0.0512, 0.0211 }, { 0.9333, 0.0102, -0.0152, -0.0195, -0.0073, -0.0312, 0.0128 },
			{ 0.95, 0.0041, -0.0063, -0.0076, -0.0033, -0.0124, 0.0051 }, { 0.9667, 0.0009, -0.0017, -0.0016, -0.0011, -0.0028, 0.0011 }, { 0.9833, 0.0001, -0.0002, -0.0001, -0.0002, -0.0002, 0.0001 },
			{ 1, 0, 0, 0, 0, 0, 0 },
		},
	},
	--</GESTES>
}

---------------------------------------------------------------------------
-- LE GYROSCOPE : trois angles (degrés) qui s'accumulent et ne reviennent jamais en arrière. Chacun est soit LIBRE (sa vitesse rejoint celle du repos),
-- soit mené par un SAUT (d'un angle à un autre, à un moment précis) puis tenu un instant. Un geste coupé rend les anneaux à leur élan : rien ne saute
---------------------------------------------------------------------------
-- l'angle où chaque anneau passe par le plan commun (modulo 180) : ce plan contient les deux axes
local COMMUN = AXES[1]:Cross(AXES[2]).Unit
local function angleVers(i)
	local n, u = PLANS[i], AXES[i]
	return math.deg(math.atan2(u:Dot(n:Cross(COMMUN)), n:Dot(COMMUN)))
end
local ALIGNE = { angleVers(1), angleVers(2) }
M.formules = { axes = AXES, plans = PLANS, commun = COMMUN, aligne = ALIGNE } -- (pour le banc)
local COURBE = {
	claque = function(u) return u * u * (1.7 - 0.7 * u) end, -- s'élance, arrive vite, s'arrête net
	freine = function(u) return u + 0.6 * u * (1 - u) end,   -- lancé d'un coup, ralentit, s'arrête net
	doux = doux,
}
local function saut(g, i, t0, t1, D, courbe, tenue, rebond, commun)
	if commun ~= false and ALIGNE[i] then -- arriver pile dans le plan commun, au demi-tour le plus proche du chemin demandé
		local but = g.a + D
		D += (ALIGNE[i] - but + 90) % 180 - 90
	end
	g.saut = { t0 = t0, t1 = t1, a0 = g.a, D = D, f = COURBE[courbe], tenue = tenue or 0, rebond = rebond or 0 }
end
local function liberer(g)
	g.saut = nil
	g.tenu = -9
end
local function avancer(g, dt, t, repos, tau)
	local s = g.saut
	if s then
		local u = math.min((t - s.t0) / (s.t1 - s.t0), 1)
		if u > 0 then
			local a = s.a0 + s.D * s.f(u)
			g.v = dt > 0 and math.clamp((a - g.a) / dt, -2400, 2400) or g.v
			g.a = a
			if u >= 1 then
				g.saut, g.v, g.tenu = nil, 0, s.t1 + s.tenue
				g.rebond, g.rebondT = s.rebond * (s.D > 0 and 1 or -1), s.t1
			end
			return
		end
	end
	if t < g.tenu then return end
	g.v = repos + (g.v - repos) * math.exp(-dt / tau)
	g.a += g.v * dt
end
local function angle(g, t) -- l'angle montré : le cran tremble un peu quand il se cale
	local x = g.rebond ~= 0 and t - g.rebondT or 9
	if x > 0.25 then g.rebond = 0 return g.a end
	return g.a + g.rebond * math.sin(x * 62) * math.exp(-x / 0.05)
end
local function poserCiel(w, t)
	for i = 1, 3 do
		local x = w.anneaux[i]
		if x then
			local cf = CFrame.fromAxisAngle(AXES[i], math.rad(angle(w.gyro[i], t) % 360))
			if i == 3 then cf = CFrame.Angles(0.10 * math.sin(t * 1.3), 0, 0.10 * math.cos(t * 1.3)) * cf end -- (elle flotte : son axe se balance)
			x.piece.o = autour(w.centreGyro, cf) * x.o0
		end
	end
	for c, x in pairs(w.galaxies) do
		x.piece.o = autour(x.centre, CFrame.fromAxisAngle(AXE_GALAXIE[c], math.rad((c == "G" and w.galaxie or -w.galaxie) % 360))) * x.o0
	end
end
-- le tour de barillet de l'inspection est fait ICI, par la place de repos des pièces : mené par le jeu (def.barillet), il sautait quand on relançait
-- l'inspection au milieu. Coupé, il finit sur sa lancée, au plus court
local function tournerBarillet(w, C, ti, dt)
	local b = w.tourB
	if ti and ti >= INSP.barillet[1] and ti < INSP.barillet[2] then
		b = 360 * (1 - (1 - seg(ti, INSP.barillet[1], INSP.barillet[2])) ^ 2)
	elseif b ~= 0 then
		local pas = (ti and 900 or 1900) * dt
		b = b < 180 and math.max(0, b - pas) or b + pas
		if b >= 360 then b = 0 end
	end
	if b == w.tourB then return end
	w.tourB = b
	local cf = autour(C, CFrame.Angles(0, 0, math.rad(b)))
	for _, x in ipairs(w.pieces6) do x.piece.o = b == 0 and x.o0 or cf * x.o0 end
end
local function affoler(w, v, tau)
	local k = 1 - 0.35 * w.ads
	for i, sens in ipairs({ 1, -0.75, 0.9 }) do
		local g = w.gyro[i]
		liberer(g)
		g.v = (math.abs(g.v) > v * k * 0.6 and g.v * 0.5 or 0) + sens * v * k
	end
	w.tau, w.tauT = tau, w.t
end

---------------------------------------------------------------------------
-- LES ÉTOILES : des hôtes fabriqués une fois, chacun une seule étoile à la fois, menés image par image dans le repère de la caméra
---------------------------------------------------------------------------
local N_ETOILES = 18
local RETICULE = 150 -- px à 1080p : rien plus près
local LOIN = CFrame.new(0, -500, 0)
local precharge = false
local function fabriquerEtoiles(w)
	local e = w.ech
	w.etoiles, w.tour = {}, 0
	w.tailles = {}
	for i, d in ipairs({ 0.17, 0.26, 0.38 }) do w.tailles[i] = { d = d, s = suite(0, 0.15 * d * e, 0.14, d * e, 0.45, 0.62 * d * e, 0.65, 0.85 * d * e, 1, 0) } end
	w.teintes = {}
	for i, c in ipairs({ NOYAU, BRAS, ROSE, OR, LOINTAINE }) do w.teintes[i] = ColorSequence.new(c:Lerp(Color3.new(1, 1, 1), 0.25), c) end
	for i = 1, N_ETOILES do
		local p = O.hote(LOIN, Vector3.new(0.05, 0.05, 0.05), w.modele)
		p.Name = "SheriffAndromedaEtoile"
		w.etoiles[i] = { p = p, fin = -9, v = O.emetteur(p, { Texture = ETOILE, LightEmission = 0.5, LightInfluence = 0, LockedToPart = true, Lifetime = nombre(0.4, 0.4), Speed = nombre(0, 0),
			SpreadAngle = Vector2.new(0, 0), Rotation = nombre(0, 0), Size = w.tailles[2].s, Color = w.teintes[1], Transparency = suite(0, 0, 0.75, 0.05, 1, 0.6) }) }
	end
	if not precharge then
		precharge = true
		local liste = {}
		for _, id in pairs(IMG) do if id ~= "rbxassetid://0" then table.insert(liste, id) end end
		task.spawn(function() pcall(function() O.precharger(w.etoiles[1].v, liste) end) end)
	end
end
local function focale(camera) return 540 / math.tan(math.rad(camera.FieldOfView / 2)) end
local function libre(c, d, k) -- une étoile de diamètre d en c (repère caméra, avant l'échelle de la vue) est-elle assez loin du réticule ?
	return c.Z < -0.6 and (math.sqrt(c.X * c.X + c.Y * c.Y) - d / 2) * k / -c.Z >= RETICULE
end
-- où est l'étoile s à l'âge a
local function placeEtoile(w, s, a)
	local u = a / s.vie
	if s.rayon then -- en spirale autour de s.point, dans le plan (s.px, s.py) de l'arme
		local r = s.rayon * (1 - (1 - u) ^ 2)
		local th = s.angle + s.tourne * (1 - (1 - u) ^ 2)
		return w.place * (s.point + (s.px * math.cos(th) + s.py * math.sin(th)) * r)
	elseif s.libre then -- lâchée en l'air
		return s.c + s.libre * (a * (1 - 0.35 * u))
	end
	return w.place * s.point
end
-- props : point (repère de l'outil) ; taille 1 à 3 ; teinte 1 à 5 ; vie ; libre = vitesse (repère caméra) ; rayon, angle, tourne, px, py = spirale
local function etoile(w, t, props)
	local camera = workspace.CurrentCamera
	if not (w.etoiles and w.place and camera) or w.ads > 0.1 then return false end
	w.tour = w.tour % N_ETOILES + 1
	local h = w.etoiles[w.tour]
	local s = props
	s.ne, s.fin, s.d = t, t + s.vie, w.tailles[s.taille].d
	s.c = s.libre and w.place * s.point or nil
	if not libre(placeEtoile(w, s, 0), s.d, focale(camera)) then return false end
	if t < h.fin then h.v:Clear() end
	h.s, h.fin = s, s.fin
	h.v.Lifetime = nombre(s.vie, s.vie)
	h.v.Size, h.v.Color = w.tailles[s.taille].s, w.teintes[s.teinte]
	h.p.CFrame = camera.CFrame * CFrame.new(placeEtoile(w, s, 0) * w.ech)
	h.v:Emit(1)
	return true
end
local function suivreEtoiles(w, t)
	if not (w.etoiles and w.place) then return end
	local camera, k
	for _, h in ipairs(w.etoiles) do
		if t < h.fin then
			camera = camera or workspace.CurrentCamera
			k = k or focale(camera)
			local c = placeEtoile(w, h.s, t - h.s.ne)
			h.p.CFrame = libre(c, h.s.d, k) and camera.CFrame * CFrame.new(c * w.ech) or LOIN -- (trop près du réticule : elle s'efface)
		end
	end
end
local function effacer(w)
	for _, h in ipairs(w.etoiles or {}) do
		if h.fin > 0 then
			h.v:Clear()
			h.fin = -9
		end
	end
end
-- deux bras de n étoiles s'ouvrent autour du coeur de la galaxie de la hanche : grosses et dorées dedans, petites et bleues dehors
local function spirale(w, t, n, rayon)
	local base = (w.galaxie or 0) * 0.0174533
	for i = 1, n do
		local u = i / n
		for bras = 0, 1 do
			etoile(w, t, { point = w.coeur, taille = u < 0.45 and 2 or 1, teinte = u < 0.30 and 1 or u < 0.65 and 2 or (i + bras) % 3 == 0 and 3 or 5, vie = 0.50 + 0.25 * rayon, rayon = rayon * (0.22 + 0.78 * u),
				angle = base + bras * math.pi - 2.1 * u, tourne = 2.4, px = w.px, py = w.py })
		end
	end
end

---------------------------------------------------------------------------
-- LES PETITES PIÈCES DE LUMIÈRE : le noyau des galaxies, les noeuds des constellations (néon ; posées sur la peinture)
---------------------------------------------------------------------------
local function voile(b, v) -- (jamais sous 0,06 : à peine transparente, une pièce échappe au contour noir de l'arme ; à 0 il reviendrait d'un coup)
	v = v < 0.02 and 1 or math.clamp(1 - 0.94 * v, 0.06, 1)
	if math.abs(v - b.tr) > 0.02 or (v == 1 and b.tr ~= 1) then
		b.tr = v
		b.p.Transparency = v
	end
end
local function fabriquerLueurs(w, vue)
	local e = w.S * w.ech
	w.noyaux, w.noeuds = {}, {}
	for nom, x in pairs(NOYAUX) do
		local p = O.piece(Vector3.new(0.0007, x[3], x[3]) * e, LOIN, NOYAU, Enum.Material.Neon, nil, Enum.PartType.Cylinder)
		p.Transparency = 1
		local n = x[2]
		local cote = n:Cross(Vector3.yAxis).Unit
		O.ajouterPiece(vue, p, "SheriffAndromedaNoyau" .. nom, CFrame.fromMatrix(w.pt(x[1]), n, cote:Cross(n), cote))
		table.insert(w.noyaux, { p = p, tr = 1, croissant = string.sub(nom, 1, 9) == "Croissant" })
	end
	local function noeud(c, groupe, grand)
		local d = (grand and 0.0021 or 0.0016) * e
		local p = O.piece(Vector3.new(d, d, d), LOIN, OR, Enum.Material.Neon, w.modele, Enum.PartType.Ball)
		p.Transparency = 1
		table.insert(w.noeuds, { p = p, tr = 1, groupe = groupe, o = CFrame.new(w.pt(c)) })
	end
	for i, c in ipairs(GRANDE) do
		local g = math.ceil(i / 2)
		noeud(c, g, i == 4)
		noeud(Vector3.new(-c.X - 0.0005, c.Y, c.Z), g, i == 4) -- (un peu plus enfoncé : vu de la hanche, il borde la silhouette)
	end
	for i, c in ipairs(PETITE) do noeud(c, math.ceil(i * 2 / 3), i == 2) end
end
-- les noeuds n'entrent dans la vue qu'au 4e kill : avant, le jeu n'a pas vingt petites pièces de plus à placer à chaque image
local function brancherNoeuds(w, vue)
	w.branches = true
	for i, b in ipairs(w.noeuds) do O.ajouterPiece(vue, b.p, "SheriffAndromedaNoeud" .. i, b.o) end
end

---------------------------------------------------------------------------
-- PRÉPARATION D'UNE VUE
---------------------------------------------------------------------------
local function preparer(info, vue, etat, t)
	local n = math.clamp(math.floor(tonumber(etat.serie) or 0), 0, 5)
	local w = {
		pistes = {}, faits = {}, barillet = {}, detente = {}, file = {}, gyro = {}, anneaux = {}, galaxies = {}, cartes = {}, planetes = {},
		pieces6 = {}, tourB = 0, angle = 0, galaxie = 0, vGalaxie = GALAXIE[n], tau = 0.3, tauT = -9, feu = n, eclat = 0, ciel = 1, chien = 0, killT = -99, killRang = 0, derive = t + 1, ads = 0, t = t,
		modele = vue.modele,
	}
	for i = 1, 3 do w.gyro[i] = { a = 0, v = VITESSES[n][i], tenu = -9, rebond = 0, rebondT = -9 } end
	local attr = vue.attributs or {}
	local function v3(x) return (typeof(x) == "Vector3") and x or nil end
	local vG, vD = v3(attr.AxeGalaxie_G), v3(attr.AxeGalaxie_D)
	w.S = vG and vD and (vD - vG).Magnitude / (REF_D - REF_G).Magnitude or 8.389
	w.o = (vG or Vector3.new(-0.1046, 0.5075, -0.0117)) - REF_G * w.S
	w.pt = function(p) return w.o + p * w.S end -- un point du modèle (mètres) dans le repère de l'outil
	w.long = CARTOUCHE * w.S
	w.centreGyro = v3(attr.AxePlanete) or w.pt(GYRO)
	w.coeur = w.pt(NOYAUX.HancheG[1]) + AXE_GALAXIE.G * (0.004 * w.S)
	w.px = AXE_GALAXIE.G:Cross(Vector3.yAxis).Unit
	w.py = w.px:Cross(AXE_GALAXIE.G)
	local centre = etat.centre
	local g = vue.axeGrue and centre and centre - vue.axeGrue or Vector3.yAxis
	w.dehors = Vector3.new(g.X, g.Y, 0).Unit -- barillet ouvert : du côté opposé à l'arme
	for nom, piece in pairs(info.pieces) do
		local p = piece.p
		if p then
			local i = ({ Anneau_1 = 1, Anneau_2 = 2, Planete = 3 })[nom]
			if i then
				piece.o0 = piece.o0 or piece.o
				w.anneaux[i] = { piece = piece, o0 = piece.o0 }
			elseif nom == "Galaxie_G" or nom == "Galaxie_D" then
				piece.o0 = piece.o0 or piece.o
				w.galaxies[string.sub(nom, 9)] = { piece = piece, o0 = piece.o0, centre = nom == "Galaxie_G" and (vG or w.pt(REF_G)) or (vD or w.pt(REF_D)) }
			elseif string.sub(nom, 1, 8) == "Barillet" then
				table.insert(w.barillet, nom)
				piece.o0 = piece.o0 or piece.o
				table.insert(w.pieces6, { piece = piece, o0 = piece.o0 })
			elseif string.sub(nom, 1, 7) == "Detente" then
				table.insert(w.detente, nom)
			end
			local groupe = GROUPES[nom]
			if groupe then
				pcall(function()
					local a = p:FindFirstChildOfClass("SurfaceAppearance")
					a.EmissiveStrength = 0 -- (en erreur : pas de carte, ou propriété refusée ; la pièce reste comme elle est)
					local c = { a = a, f = FORCES[groupe], lu = 0, groupe = groupe }
					table.insert(w.cartes, c)
					if a.Color and CLARTE[groupe] then c.clarte, c.gris = CLARTE[groupe], 1 end
				end)
			end
		end
	end
	w.cartouches = centre and O.chambres(info, centre, "Barillet_Cartouche_") or nil
	if w.cartouches then
		vue.cartouchesModele = true -- (ArenaJeu : pas de douilles « génériques » en plus)
		for k = 0, 5 do -- la planète i est le culot de la cartouche i : elle la suit partout
			local nom = "Barillet_Planete_" .. string.match(w.cartouches[k].piece.nom, "%d$")
			local piece = info.pieces[nom]
			if piece and piece.p then
				local x = { nom = nom, p = piece.p, l = 1, e = 0, lu = -1, sombre = -1 }
				pcall(function()
					local a = piece.p:FindFirstChildOfClass("SurfaceAppearance")
					a.EmissiveStrength = 0
					x.a = a
				end)
				pcall(function()
					if x.a.Color then x.teinte = true end
				end)
				w.planetes[k] = x
			end
		end
	end
	w.poignee = info.pieces.Handle
	local aG, ech = O.repere(info, "SheriffAndromedaGyro", w.centreGyro)
	if aG and vue.modele then
		w.ech = ech
		fabriquerEtoiles(w)
		fabriquerLueurs(w, vue)
		if LUMIERE[5] > 0 then
			w.lumiere = O.lumiere(aG, BRAS, 1.3)
			w.lueur = 0
		end
		M.chauffer(0.25)
	end
	if (etat.tir or 0) < (etat.sortie or 0) then w.faits.tir, w.faits.ecTir = etat.tir, etat.tir end -- (coup parti avant cette sortie : déjà entendu)
	info.premium = w
	return w
end

-- rangée, morte, autre arme : plus un son d'animation, plus une étoile (les pièces partent avec la vue)
function M.nettoyer(info)
	local w = info and info.premium
	if not w then return end
	for _, cle in ipairs({ "recharge", "inspect", "sortie", "attenteRonde", "attenteAlignement" }) do B.arreter(w, cle) end
	effacer(w)
	w.file = {}
end

-- KILL : les anneaux s'affolent, le ciel prend un cran, les étoiles s'ouvrent en spirale aux temps du son
function M.kill(info, rang)
	local w = info and info.premium
	if not w then return end
	w.killT = os.clock()
	w.killRang = math.max(1, math.floor(tonumber(rang) or 1))
end

---------------------------------------------------------------------------
-- LE CIEL : v = nombre de crans (0..5) ; les forces sont posées par pas de 0,05 (on n'y touche presque jamais)
---------------------------------------------------------------------------
local function rejoint(v, cible, tau, pas, dt) -- rejoint la cible en douceur et y arrive pour de bon
	local d = (cible - v) * (1 - math.exp(-dt / tau))
	if math.abs(d) < pas * dt then d = math.sign(cible - v) * math.min(pas * dt, math.abs(cible - v)) end
	return v + d
end
local function entre(f, v)
	local i = math.min(4, math.floor(v))
	return f[i] + (f[i + 1] - f[i]) * (v - i)
end
local function pas5(x) return math.floor(x * 20 + 0.5) / 20 end
local function eclairer(w, v, plus)
	v = math.clamp(v, 0, 5)
	for _, c in ipairs(w.cartes) do
		local x = pas5(math.clamp((entre(c.f, v) + 0.55 * w.eclat + (plus[c.groupe] or 0)) * w.ciel, 0, 2))
		if x ~= c.lu then
			c.lu = x
			c.a.EmissiveStrength = x
		end
		if c.clarte then
			local y = pas5(math.max(entre(c.clarte, v), math.min(1, entre(c.clarte, v) + (plus[c.groupe] or 0) * 0.3)) * (0.62 + 0.38 * w.ciel) + 0.2 * math.min(w.eclat, 1) * (1 - entre(c.clarte, v)))
			if y ~= c.gris then
				c.gris = y
				c.a.Color = Color3.new(y, y, math.min(1, y + 0.04))
			end
		end
	end
	local coeur = math.clamp(v, 0, 1)
	for _, b in ipairs(w.noyaux or {}) do
		voile(b, math.max(coeur, plus.Hanches and 1 or 0) * (0.35 + 0.65 * w.ciel))
	end
	if w.lumiere then
		local x = math.floor((entre(LUMIERE, v) + 0.8 * w.eclat) * w.ciel * (1 - 0.6 * w.ads) * 25 + 0.5) / 25
		if x ~= w.lueur then
			w.lueur = x
			w.lumiere.Brightness = x
		end
	end
end

---------------------------------------------------------------------------
-- CHAQUE IMAGE : décalage de chaque pièce (repère de l'outil)
---------------------------------------------------------------------------
function M.offsets(info, vue, etat, t)
	local w = info.premium or preparer(info, vue, etat, t)
	local vol = etat.volume or 0.8
	local dt = math.clamp(t - (w.tPrec or t), 0, 0.1)
	w.tPrec, w.t = t, t
	local ads = etat.ads or 0
	M.enVisee = ads > 0.5
	local ex = {}
	local serie = math.clamp(math.floor(tonumber(etat.serie) or 0), 0, 5)
	local s = etat.sortie and (t - etat.sortie) or 99
	local dtTir = t - (etat.tir or -99)
	if M.videT and math.abs((etat.tir or -99) - M.videT) < 0.1 then dtTir = 99 end -- (clic à vide : pas un tir)
	-- où est l'arme (repère caméra, avant l'échelle de la vue) : sa place à l'image d'avant
	w.place = w.poignee and w.poignee.dernier and w.poignee.dernier * w.poignee.o:Inverse() or nil
	if ads > 0.1 and w.ads <= 0.1 then effacer(w) end -- on vise : l'air est net
	w.ads = ads
	local G = w.gyro
	local ciel, tauCiel, plus, chien = 1, 0.06, {}, nil -- le ciel voulu (0 éteint, 1 allumé), ce qu'un geste y ajoute, le chien (nil = celui du jeu)
	local mene = nil -- le geste qui mène le gyroscope

	-- SORTIE ------------------------------------------------------------------
	if s >= 0 and s < 0.7 and unique(w, "sortie", etat.sortie) then B.anim(w, "sortie", vol, 1, 1.8) end
	if s >= 0 and s < 0.85 and not etat.recharge and not etat.inspect then
		mene = etat.sortie
		if unique(w, "anneauxSortie", etat.sortie) then
			local a = etat.sortie
			saut(G[1], 1, a + SORTIE.anneaux, a + SORTIE.cale, 420, "freine", 0.16, 7)
			saut(G[2], 2, a + SORTIE.anneaux, a + SORTIE.cale, -300, "freine", 0.16, -6)
			saut(G[3], 3, a, a + SORTIE.cale, 300, "freine", 0, 0)
			w.ciel = 0.25
		end
		if s < SORTIE.cale then
			ciel = 0.25
		elseif unique(w, "cale", etat.sortie) then
			w.ciel, w.eclat = 1, 0.9
			w.vGalaxie = 120
			etoile(w, t, { point = w.centreGyro + Vector3.new(-0.06, -0.06, 0.13), taille = 3, teinte = 4, vie = 0.40 })
		end
		if (etat.tir or -99) < etat.sortie then chien = CHIEN * outBack(seg(s, SORTIE.chien - 0.038, SORTIE.chien + 0.042), 1.1) end
	end

	-- TIR : les anneaux s'affolent ; la planète qui tire s'éteint, le barillet amène sa voisine
	if dtTir >= 0 and dtTir < 0.3 and unique(w, "tir", etat.tir) then
		if not Tirs.jouer("Andromeda", vol) then -- son tir à lui ; sinon (pas encore chargé) la détonation commune
			if B.pret(M.SONS.tir) then B.jouer(M.SONS.tir, VOL.tir * vol, 0.98 + math.random() * 0.04, 2) end
		end
		if B.pret(M.SONS.tirMeca) then B.jouer(M.SONS.tirMeca, VOL.tirMeca * vol, 1, 1) end
		affoler(w, ELAN_TIR[1], ELAN_TIR[2])
		w.eclat = math.max(w.eclat, 0.45)
		w.etincelles = 0
	end
	-- les trois étincelles du tir : le croissant, le barillet, la galaxie de la hanche (jamais en visée)
	if w.etincelles and dtTir < 0.6 then
		local m = ({ 0.291, 0.358, 0.430 })[w.etincelles + 1]
		if not m then
			w.etincelles = nil
		elseif dtTir >= m then
			w.etincelles += 1
			etoile(w, t, { point = w.pt(ETINCELLES[w.etincelles]), taille = 2, teinte = w.etincelles == 2 and 1 or 2, vie = 0.28 })
		end
	end

	-- KILL --------------------------------------------------------------------
	if w.killT > 0 and unique(w, "kill", w.killT) then
		local n = math.min(w.killRang, 5)
		affoler(w, ELAN[n][1], ELAN[n][2])
		w.eclat = 0.8 + 0.1 * n
		w.vGalaxie = TOURBILLON[n]
		w.file = {}
		for i, b in ipairs(SPIRALES[n]) do w.file[i] = { t = w.killT + b[1], fin = w.killT + b[1] + 1.1, n = b[2], rayon = b[3] } end
		w.notes = { n = NOTES[n], i = 1 }
		w.derive = t + 1.6
	end
	local N = w.notes
	while N and N.n[N.i] and t >= w.killT + N.n[N.i] do
		w.eclat = math.min(1.5, w.eclat + 0.35)
		if N.n[N.i] == 0.33 then w.vGalaxie, w.eclat = TOURBILLON[5] * 1.5, 1.5 end
		N.i += 1
	end
	-- (tué en visée : les étoiles sont retenues, elles partent quand on baisse l'arme, si c'est dans la seconde)
	while w.file[1] and (t >= w.file[1].fin or (t >= w.file[1].t and ads <= 0.1)) do
		local b = table.remove(w.file, 1)
		if t < b.fin then spirale(w, t, b.n, b.rayon) end
	end

	-- RECHARGE ----------------------------------------------------------------
	local pR, tR
	if etat.recharge then
		local duree = etat.rechargeDuree or 2
		pR = math.clamp((t - etat.recharge) / duree, 0, 1)
		tR = pR * 2
		mene = etat.recharge
		if pR < 1 and unique(w, "recharge", etat.recharge) then
			B.anim(w, "recharge", vol, 2 / duree, duree + 0.8)
			for i = 1, 3 do liberer(G[i]) end
		end
		-- le ciel s'éteint avec le barillet vide, les anneaux se calent quand il se ferme, tout se rallume d'un coup (1,50)
		if tR >= RTEMPS.loquet and tR < RTEMPS.ciel then
			ciel, tauCiel = 0.30 + 0.06 * math.clamp(math.floor((tR - RTEMPS.planete) / RTEMPS.pas + 1e-6) + 1, 0, 6), 0.05
		end
		if tR >= RTEMPS.ferme - 0.22 and tR < RTEMPS.ferme and unique(w, "anneauxRecharge", etat.recharge) then
			local a = etat.recharge + RTEMPS.ferme * duree / 2
			saut(G[1], 1, t, a, 260, "claque", 0.12, 7)
			saut(G[2], 2, t, a, -190, "claque", 0.12, -6)
		end
		if tR >= RTEMPS.ciel and tR < RTEMPS.ciel + 0.3 and unique(w, "ciel", etat.recharge) then
			w.ciel, w.eclat, w.vGalaxie = 1, 1.0, 150
		end
		chien = CHIEN * (1 - doux(seg(tR, 0.06, 0.22)) + outBack(seg(tR, RTEMPS.chien - 0.038, RTEMPS.chien + 0.042), 1.1))
	elseif w.faits.recharge then
		w.faits.recharge = nil
		B.arreter(w, "recharge")
	end

	-- INSPECTION --------------------------------------------------------------
	local ti = etat.inspect and (t - etat.inspect) * (INSP.duree / (etat.inspectDuree or INSP.duree)) or nil
	local passe = nil
	if ti then
		local duree = etat.inspectDuree or INSP.duree
		local a = etat.inspect
		mene = a
		if ti >= 0 and unique(w, "inspect", a) then
			B.anim(w, "inspect", vol, INSP.duree / duree, duree + 0.8)
			for i = 1, 3 do liberer(G[i]) end
			w.etoileI = 1
		end
		-- les anneaux s'élancent, se CALENT autour de la planète ; quatre étoiles du croissant ; la galaxie tourne ; six planètes, six notes
		if ti >= INSP.anneaux and ti < INSP.cale - 0.1 and unique(w, "anneauxInspection", a) then
			saut(G[1], 1, t, a + INSP.cale * duree / INSP.duree, 1080, "claque", 0.45, 8)
			saut(G[2], 2, t, a + INSP.cale * duree / INSP.duree, -720, "claque", 0.45, -7)
			saut(G[3], 3, t, a + INSP.cale * duree / INSP.duree, 400, "doux", 0, 0)
		end
		if ti >= INSP.cale and ti < INSP.cale + 0.2 and unique(w, "caleInspection", a) then w.eclat = math.max(w.eclat, 0.7) end
		local i = w.etoileI or 1
		if INSP.etoiles[i] and ti >= INSP.etoiles[i] then
			w.etoileI = i + 1
			if ti < INSP.etoiles[i] + 0.1 then
				etoile(w, t, { point = w.pt(SEMIS[i]), taille = 3, teinte = i == 3 and 1 or 5, vie = 0.55 })
				w.eclat = math.max(w.eclat, 0.25)
			end
		end
		local montre = seg(ti, INSP.etoiles[1], INSP.etoiles[4]) * (1 - doux(seg(ti, INSP.paume, INSP.calee)))
		if montre > 0 then
			plus.Croissant = math.max(0, 1.0 - entre(FORCES.Croissant, w.feu)) * montre
			plus.Hanches = math.max(0, 1.0 - entre(FORCES.Hanches, w.feu)) * montre
			plus.Voie = math.max(0, 0.7 - entre(FORCES.Voie, w.feu)) * montre
		end
		if ti >= INSP.galaxie and ti < INSP.galaxie + 0.2 and unique(w, "galaxieInspection", a) then
			w.vGalaxie, w.eclat = 420, 1.0
			spirale(w, t, 5, 0.52)
		end
		if ti >= INSP.planetes[1] and ti < INSP.planetes[6] + 0.4 then
			for k = 6, 1, -1 do
				if ti >= INSP.planetes[k] then
					if unique(w, "passe", a + k) then passe = k end
					break
				end
			end
		end
		-- l'anneau d'or de la crosse passe en haut pendant le tour : un reflet en fait le tour
		if ti >= INSP.anneau and ti < INSP.anneau + 0.1 and unique(w, "anneauCrosse", a) then
			etoile(w, t, { point = w.pt(ANNEAU[1]), taille = 2, teinte = 4, vie = 0.45, rayon = ANNEAU[2] * w.S, angle = -0.6, tourne = 3.6, px = Vector3.zAxis, py = Vector3.yAxis })
		end
	elseif w.faits.inspect then
		w.faits.inspect = nil
		B.arreter(w, "inspect")
	end

	-- ATTENTES ----------------------------------------------------------------
	local geste = etat.gesteDebut and etat.geste or nil
	local cle = (geste == M.ATTENTES[1] and "attenteRonde") or (geste == M.ATTENTES[2] and "attenteAlignement") or nil
	if cle and unique(w, "attente", etat.gesteDebut) then
		if w.attente then B.arreter(w, w.attente) end
		w.attente = cle
		-- (le geste revient toutes les 8 à 12 s ; son petit son, au plus une fois toutes les 40 s ; dans l'aperçu, à chaque clic)
		if etat.vitrine or os.clock() - (M.sonAttenteA or -100) > 40 then
			if not etat.vitrine then M.sonAttenteA = os.clock() end
			B.anim(w, cle, vol, 1, 3.2)
		end
	elseif not cle and w.attente then
		B.arreter(w, w.attente, 0.12)
		w.attente = nil
	end
	local a = cle and etat.gesteDebut or nil
	if a and dtTir > 0.5 and t - w.killT > 1 then
		local gA = t - a
		mene = a
		if cle == "attenteRonde" then
			-- trois passes : l'anneau d'or du dedans bascule d'un demi-tour, trois fois ; celui du dehors ferme la ronde (1,95)
			if gA < 0.1 and unique(w, "ronde0", a) then
				saut(G[1], 1, t, a + RONDE.passes[1] - RONDE.demi - 0.01, 30, "doux", 9, 0)
				saut(G[2], 2, t, a + RONDE.passes[1] - RONDE.demi - 0.01, -30, "doux", 9, 0)
			end
			for i, m in ipairs(RONDE.passes) do
				if gA >= m - RONDE.demi and gA < m and unique(w, "passe" .. i, a) then saut(G[1], 1, t, a + m + RONDE.demi, 180, "doux", 9, 3) end
				if gA >= m and gA < m + 0.1 and unique(w, "eclatPasse" .. i, a) then w.eclat = math.max(w.eclat, 0.35) end
			end
			if gA >= RONDE.cale - 0.24 and gA < RONDE.cale and unique(w, "fermeRonde", a) then
				saut(G[1], 1, t, a + RONDE.cale, 180, "claque", 0.25, 7)
				saut(G[2], 2, t, a + RONDE.cale, -180, "claque", 0.25, -7)
			end
			if gA >= RONDE.cale and gA < RONDE.cale + 0.1 and unique(w, "eclatRonde", a) then w.eclat = math.max(w.eclat, 0.7) end
		else
			-- l'alignement : tout ralentit ; l'anneau du dedans trouve sa place (0,70), celui du dehors la sienne (1,38), un éclat d'or
			if gA < 0.1 and unique(w, "align0", a) then
				saut(G[1], 1, a + ALIGNEMENT.debut, a + ALIGNEMENT.or1, 120, "claque", 1.0, 5)
				saut(G[2], 2, a + ALIGNEMENT.debut, a + ALIGNEMENT.or2, -230, "claque", 0.32, -6)
			end
			for i, m in ipairs({ ALIGNEMENT.or1, ALIGNEMENT.or2 }) do
				if gA >= m and gA < m + 0.1 and unique(w, "or" .. i, a) then
					w.eclat = math.max(w.eclat, i == 1 and 0.4 or 0.9)
					etoile(w, t, { point = w.centreGyro + Vector3.new(-0.06, i == 1 and -0.11 or -0.09, i == 1 and -0.09 or 0.13), taille = i == 1 and 2 or 3, teinte = 4, vie = 0.45 })
					if i == 2 then w.vGalaxie = 130 end
				end
			end
		end
	end

	-- un geste finit ou est coupé : les anneaux retrouvent leur élan
	if mene ~= w.mene then
		if w.mene and not mene then for i = 1, 3 do if G[i].saut then liberer(G[i]) elseif G[i].tenu > t + 0.1 then G[i].tenu = t + 0.05 end end end
		w.mene = mene
	end

	-- CE QUI TOURNE ------------------------------------------------------------
	local v = VITESSES[math.floor(w.feu + 0.5)]
	local tau = t - w.tauT < 2.5 and w.tau or 0.30
	for i = 1, 3 do avancer(G[i], dt, t, v[i] * (1 - 0.35 * ads), tau) end
	w.vGalaxie = GALAXIE[serie] + (w.vGalaxie - GALAXIE[serie]) * math.exp(-dt / 0.45)
	w.galaxie = (w.galaxie + w.vGalaxie * dt) % 360
	poserCiel(w, t)

	-- à 5 kills, quelques étoiles dérivent (jamais en visée)
	local chaque = DERIVE[serie]
	if not chaque or ads > 0.1 or ti or pR then
		w.derive = math.max(w.derive, t + 0.6)
	elseif t >= w.derive then
		w.derive = t + chaque * (0.8 + 0.4 * math.random())
		local k = math.random()
		local depart = k < 0.6 and w.coeur + (w.px * math.cos(k * 30) + w.py * math.sin(k * 30)) * 0.10 or w.centreGyro + Vector3.new(-0.05, -0.16, 0.06)
		etoile(w, t, { point = depart, taille = k < 0.35 and 2 or 1, teinte = 1 + math.floor(k * 97) % 5, vie = 1.5, libre = Vector3.new(0.13 + 0.10 * k, 0.07 - 0.16 * (k * 7 % 1), 0) })
	end
	suivreEtoiles(w, t)

	-- LES LUEURS ---------------------------------------------------------------
	if serie < w.feu then
		w.feu = math.max(serie, w.feu - CHUTE * dt) -- (à la mort : de 5 à 0 en 1,2 s)
	else
		w.feu = rejoint(w.feu, serie, 0.05, 1.2, dt)
	end
	w.ciel = rejoint(w.ciel, ciel, tauCiel, 0.6, dt)
	w.eclat = w.eclat > 0.01 and w.eclat * math.exp(-dt / 0.20) or 0
	eclairer(w, w.feu, plus)
	if w.noeuds and (w.feu > 3.01 or w.branches) then
		if not w.branches then brancherNoeuds(w, vue) end
		local depuis = w.killRang == 4 and t - w.killT or 99
		for i, b in ipairs(w.noeuds) do
			local x = math.clamp(w.feu - 3, 0, 1)
			if depuis < 1.2 then x = math.min(x, seg(depuis, CONSTELLATION[b.groupe] - 0.005, CONSTELLATION[b.groupe] + 0.02)) end
			if serie >= 5 then x *= 0.80 + 0.20 * math.sin(t * 2.2 + i * 1.9) end
			voile(b, x * (0.3 + 0.7 * w.ciel))
		end
		for i, m in ipairs(CONSTELLATION) do
			if depuis >= m and depuis < m + 0.1 and unique(w, "constellation" .. i, w.killT) then
				w.eclat = math.max(w.eclat, 0.5)
				etoile(w, t, { point = w.pt(GRANDE[({ 1, 3, 5, 7 })[i]] + Vector3.new(-0.003, 0, 0)), taille = 2, teinte = 4, vie = 0.45 })
			end
		end
	end

	-- LE CHIEN : le jeu l'abat et le réarme ; ici, ses moments à lui (sortie, recharge)
	if vue.axeChien then
		local d = 0
		if chien then
			d = chien - (vue.chien or 0)
		elseif dtTir > 0.1 then
			d = math.sign(w.chien) * math.max(0, math.abs(w.chien) - 6 * dt) -- (geste coupé : il rejoint sa place en moins de 0,1 s)
		end
		w.chien = d
		if math.abs(d) > 1e-4 then ex.Chien = autour(vue.axeChien, CFrame.Angles(d, 0, 0)) end
	end

	-- LE BARILLET, SES CARTOUCHES ET SES PLANÈTES --------------------------------
	local C = etat.centre
	if C then
		local cfBar = autour(C, CFrame.Angles(0, 0, O.barillet(w, etat, t)))
		tournerBarillet(w, C, ti, dt)
		for _, nom in ipairs(w.barillet) do ex[nom] = cfBar end
		if w.cartouches then
			local bas -- la verticale, vue du barillet ouvert : les douilles tombent pour de vrai
			for k = 0, 5 do
				local tiree, r = O.tiree(w, etat, k)
				local ch, pl = w.cartouches[k], w.planetes[k]
				local allumee, tauP = tiree and 0 or 1, 0.045
				local tr, decal, tourne = 0, nil, nil -- (une planète tirée reste dans sa chambre, éteinte : le joueur voit surtout celles qui viennent de tirer)
				if pR and pR >= RECH.ejection then
					local cale = RTEMPS.planete + RTEMPS.pas * r
					local part = DOUILLES[r + 1]
					allumee = tR < cale and 0 or 1
					if tR < part then
						tr = 0
					elseif tR < part + 0.30 then
						-- la cartouche glisse TOUTE ENTIÈRE hors de sa chambre (0,12 s), bascule vers l'extérieur et tombe ; il en reste une étoile
						local u, tombe = math.min((tR - part) / 0.12, 1), math.max(0, tR - part - 0.12)
						if not bas then
							local R = (w.place or CFrame.identity) * (vue.bascule or CFrame.identity) * cfBar
							bas = R:VectorToObjectSpace(Vector3.new(0, -1, 0))
						end
						decal = Vector3.new(0, 0, w.long * (1.04 * (0.55 * u + 0.45 * u * u) + 3.5 * tombe)) + bas * (12 * tombe ^ 2) + ch.radial * (0.5 * tombe)
						tourne = CFrame.fromAxisAngle(Vector3.zAxis:Cross(ch.radial).Unit, 5 * tombe)
						tr = seg(tR - part, 0.24, 0.30)
						if tR >= part + 0.20 and unique(w, "douille" .. r, etat.recharge) then
							etoile(w, t, { point = (vue.bascule or CFrame.identity) * cfBar * (ch.c0 + decal), taille = 1, teinte = r % 2 == 0 and 5 or 2, vie = 0.36, libre = Vector3.new(0.10, -0.5, 0) })
						end
					elseif tR < cale - 0.11 then
						tr = 1
					elseif tR < cale then
						-- une planète arrive de l'arrière, un peu par-dessus, s'aligne, et s'enfonce d'un coup : elle s'allume sur sa note
						local u = (tR - (cale - 0.11)) / 0.11
						local recul = 1.35 * (1 - in2(u)) -- (en longueurs de cartouche : au-dessus de 1, elle est encore dehors)
						local biais = math.max(0, recul - 1.02) / 0.33
						decal = Vector3.new(0, 0, w.long * recul) + w.dehors * (0.10 * biais)
						tourne = CFrame.fromAxisAngle(Vector3.zAxis:Cross(w.dehors).Unit, 0.35 * biais)
						tr = 1 - seg(u, 0, 0.25)
					elseif pl and unique(w, "planete" .. r, etat.recharge) then
						pl.l, pl.e = 1, 1
						etoile(w, t, { point = (vue.bascule or CFrame.identity) * cfBar * (ch.c0 + Vector3.new(0, 0, w.long * 0.75)), taille = 2, teinte = r % 3 == 0 and 1 or 2, vie = 0.34 })
					end
				elseif passe and (k - passe + 2 - math.floor((w.angle or 0) / math.rad(60) + 0.5)) % 6 == 0 then -- (celle qui arrive sous les yeux, en haut à gauche)
					if pl then pl.e = 1 end
				end
				if math.abs(ch.piece.p.Transparency - tr) > 0.01 then ch.piece.p.Transparency = tr end
				if decal then ex[ch.piece.nom] = cfBar * CFrame.new(ch.c0 + decal) * tourne * CFrame.new(-ch.c0) end
				if pl then
					if math.abs(pl.p.Transparency - tr) > 0.01 then pl.p.Transparency = tr end
					if decal then ex[pl.nom] = ex[ch.piece.nom] end
					if allumee == 0 and pl.l == 1 and not pR then pl.e = 1.2 end -- (celle qui tire : un éclat, puis plus rien)
					pl.l = rejoint(pl.l, allumee, tauP, 3, dt)
					pl.e = pl.e > 0.02 and pl.e * math.exp(-dt / 0.09) or 0
					local x = pas5((entre(FORCES.Munition, w.feu) + 0.25 * w.eclat) * pl.l + 1.1 * pl.e)
					if pl.a and x ~= pl.lu then
						pl.lu = x
						pl.a.EmissiveStrength = x
					end
					local noir = pas5(pl.l)
					if pl.teinte and noir ~= pl.sombre then
						pl.sombre = noir
						pl.a.Color = Color3.new(0.26 + 0.74 * noir, 0.28 + 0.72 * noir, 0.36 + 0.64 * noir)
					end
				end
			end
		end
	end

	-- détente
	local det = O.detente(t - (etat.tir or -99))
	if det > 0 and vue.axeDetente then
		local cf = autour(vue.axeDetente, CFrame.Angles(-math.rad(det), 0, 0))
		for _, nom in ipairs(w.detente) do ex[nom] = cf end
	end
	return ex
end

---------------------------------------------------------------------------
-- RECHARGE (2 s) : « on raccroche le ciel ». Le geste de toute l'arme est celui des autres Sheriffs premium (rien à y changer) :
--   0,10 le barillet bascule, le ciel baisse ; 0,36 -> 0,60 les planètes éteintes tombent en étoiles ; 0,80 -> 1,30 six planètes, six notes ;
--   1,36 il se ferme, les anneaux se calent ; 1,50 tout le ciel se rallume ; 1,80 le chien s'arme
---------------------------------------------------------------------------
function M.recharge(p)
	local ouvre = outBack(seg(p, 0.00, 0.08), 1.0) * (1 - doux(seg(p, 0.67, 0.74)))
	local leve = outBack(seg(p, 0.11, 0.19), 1.5) * (1 - doux(seg(p, 0.27, 0.36)))
	local verse = doux(seg(p, 0.29, 0.39)) * (1 - doux(seg(p, 0.64, 0.70)))
	local poids, coup = 0, 0
	for j = 0, 5 do
		local c = RECH.chargement + j * RECH.pas
		coup += cloche(p, c - 0.004, c + 0.038)
		poids += doux(seg(p, c - 0.01, c + 0.03)) / 6
	end
	poids *= 1 - doux(seg(p, 0.64, 0.70))
	local ferme = cloche(p, 0.655, 0.745)
	local redresse = cloche(p, 0.73, 0.90)
	local chien = cloche(p, 0.885, 0.915)
	local x = -0.17 * ouvre + 0.03 * leve - 0.03 * verse + 0.12 * ferme - 0.03 * redresse
	local y = 0.05 * ouvre + 0.15 * leve + 0.16 * verse - 0.014 * coup - 0.035 * poids + 0.035 * ferme + 0.045 * redresse
	local z = 0.07 * ouvre + 0.06 * leve + 0.09 * verse - 0.04 * redresse
	local rx = 0.16 * ouvre + 0.62 * leve - 0.54 * verse - 0.020 * coup + 0.06 * ferme + 0.16 * redresse - 0.06 * chien
	local ry = 0.17 * ouvre + 0.04 * leve + 0.24 * verse - 0.14 * ferme + 0.16 * redresse
	local rz = 0.78 * ouvre - 0.06 * leve - 0.08 * verse - 0.46 * ferme - 0.14 * redresse
	local bascule = outBack(seg(p, 0.03, 0.10), 1.4) * (1 - seg(p, RECH.ferme, RECH.ferme + 0.04))
	return CFrame.new(x, y, z) * CFrame.Angles(rx, ry, rz), bascule, 0
end

---------------------------------------------------------------------------
-- TIR : une étoile froide, blanche et bleue, et trois éclats ; tout a disparu en 0,3 s. Rien n'est créé pendant un tir : une réserve de bouches à
-- feu, faite avec la vue, sert à tour de rôle (une autre, pour les armes des autres joueurs, au premier de leurs tirs)
---------------------------------------------------------------------------
local RESERVE = {}
local DOSSIER = "SheriffAndromedaTirs"
local function bouche(k)
	local blanc = Color3.new(1, 1, 1)
	local p = O.hote(LOIN, Vector3.one * 0.05, nil)
	p.Name = "SheriffAndromedaTir"
	local b = { p = p }
	b.eclair = O.emetteur(p, {
		Texture = IMG.eclair, Color = ColorSequence.new(BRAS:Lerp(blanc, 0.45), BRAS), LightEmission = 0.5, Lifetime = nombre(0.07, 0.09), Speed = nombre(0.5 * k, 0.5 * k),
		EmissionDirection = Enum.NormalId.Front, Rotation = nombre(0, 360), RotSpeed = nombre(-90, 90), Transparency = suite(0, 0.05, 0.4, 0.3, 1, 1),
	})
	b.etoile = O.emetteur(p, { -- l'étoile à quatre branches, droite : la signature
		Texture = ETOILE, Color = ColorSequence.new(blanc, BRAS), LightEmission = 0.5, Lifetime = nombre(0.10, 0.10), Speed = nombre(0, 0), Rotation = nombre(0, 0),
		Transparency = suite(0, 0, 0.5, 0.15, 1, 1),
	})
	b.flamme = O.emetteur(p, {
		Texture = IMG.flamme, Color = ColorSequence.new(BRAS, BRAS:Lerp(ROSE, 0.35)), LightEmission = 0.6, Lifetime = nombre(0.08, 0.12), Speed = nombre(1.5 * k, 3 * k),
		EmissionDirection = Enum.NormalId.Front, SpreadAngle = Vector2.new(20, 20), Rotation = nombre(-40, 40), Transparency = suite(0, 0.25, 0.5, 0.4, 1, 1),
	})
	b.lueur = O.emetteur(p, {
		Texture = IMG.lueur, Color = ColorSequence.new(BRAS:Lerp(blanc, 0.3), BRAS), LightEmission = 0.5, Lifetime = nombre(0.06, 0.06), Speed = nombre(0, 0), Transparency = suite(0, 0.35, 1, 1),
	})
	b.eclats = O.emetteur(p, {
		Texture = ETOILE, Color = ColorSequence.new(blanc, BRAS), LightEmission = 0.7, Lifetime = nombre(0.18, 0.30), Speed = nombre(7 * k, 14 * k),
		EmissionDirection = Enum.NormalId.Front, SpreadAngle = Vector2.new(30, 30), Drag = 5, Rotation = nombre(0, 90),
		Size = suite(0, 0.24 * k, 1, 0), Transparency = suite(0, 0, 0.7, 0.2, 1, 1),
	})
	b.tailles = {}
	for i, g in ipairs({ 1, 0.55 }) do -- en visée la bouche est juste sous la cible : tout est plus petit
		b.tailles[i] = { eclair = suite(0, 0.7 * k * g, 0.4, 1.25 * k * g, 1, 1.4 * k * g), etoile = suite(0, 0.9 * k * g, 0.35, 2.1 * k * g, 1, 0.5 * k * g),
			flamme = suite(0, 0.35 * k * g, 0.5, 0.60 * k * g, 1, 0.2 * k * g), lueur = suite(0, 0.6 * k * g, 1, 0.95 * k * g) }
	end
	b.lumiere = O.lumiere(p, BRAS:Lerp(blanc, 0.4), 9 * math.max(k, 0.4))
	b.eteint = TweenService:Create(b.lumiere, TweenInfo.new(0.12), { Brightness = 0 })
	return b
end
function M.chauffer(k)
	local r = RESERVE[k]
	if r and r.dossier.Parent then return r end
	r = { tour = 0, n = k < 1 and 2 or 4 }
	r.dossier = Instance.new("Folder")
	r.dossier.Name = DOSSIER
	r.dossier.Parent = workspace
	for i = 1, r.n do
		r[i] = bouche(k)
		r[i].p.Parent = r.dossier
	end
	RESERVE[k] = r
	return r
end
function M.tir(position, direction, echelle, _parent)
	local k = echelle or 1
	local vise = k < 1 and M.enVisee
	local dir = (typeof(direction) == "Vector3" and direction.Magnitude > 1e-3) and direction.Unit or Vector3.zAxis
	local r = M.chauffer(k)
	r.tour = r.tour % r.n + 1
	local b = r[r.tour]
	b.p.CFrame = CFrame.lookAt(position, position + dir)
	local g = vise and 2 or 1
	if b.g ~= g then
		b.g = g
		for nom, taille in pairs(b.tailles[g]) do b[nom].Size = taille end
	end
	b.eclair:Emit(1)
	b.etoile:Emit(1)
	b.flamme:Emit(2)
	b.lueur:Emit(1)
	if not vise then b.eclats:Emit(3) end
	b.lumiere.Brightness = 2.6
	b.eteint:Play()
end
-- tir d'un AUTRE joueur : le tir commun à tous suffit (équité, voir TirsSkins) ; rien de plus ici
function M.tirDistant(_position, _volume)
	return false
end

return M
