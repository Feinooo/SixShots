--[[
	SIX SHOTS — « LAST TRAIN », le SHERIFF (revolver MYTHIC, id LastTrain, 2027-01-01) : tout ce qui bouge et tout ce qui sonne.
	ModuleScript « AnimsSheriffLastTrain » dans ReplicatedStorage, branché par SkinsPremium (interface décrite là-bas). Jumeau du couteau
	(AnimsLastTrain) : mêmes couleurs de foyer, même vapeur, même série. Direction artistique : docs/bundles/DIRECTION_ARTISTIQUE.md §3 ; modèle et
	formules des bielles : blender/bundles/lasttrain/sheriff/fiche.json ; moments : audio/bundles/lasttrain/contacts.json (changer les deux ensemble).

	Son idée : la dernière locomotive à vapeur, devenue revolver. Le canon est la chaudière, le foyer est dans la main.
	  - LE TRAIN DE ROUES : un seul angle (w.a) mène les 6 roues, les 4 bielles et les 2 coulisses, par les formules de la fiche. Il ne tourne que
	    quand l'arme TRAVAILLE : un quart de tour par balle, un tour et demi à la sortie, un coup de fouet au kill. Il s'arrête toujours sur un
	    quart de tour et n'est jamais ramené en arrière : rien ne saute, rien ne dérive. « Un tchouf = un quart de tour », comme les vraies ;
	  - LE FOYER (trois vitres en néon) et son reflet (carte émissive de la carcasse) montent d'un cran par kill ; à 5 il bat ;
	  - LA VAPEUR : des bouffées courtes, à la cheminée si elle est à plus de 150 px du réticule, sinon à la soupape (bord droit du toit de la
	    cabine, près de la main). À la hanche la cheminée est à 68 px du réticule : au repos, c'est donc la soupape qui souffle. Rien en visée ;
	  - L'INSPECTION : deux rails de lumière sous les roues, cinq « tchouf », plein régime, freinage, un tour, le levier, le jet.
	Règles du user : main droite SEULE, l'arme ne quitte jamais la main ; rien ne pend. Purement cosmétique : mêmes durées, mêmes délais, même trajet
	de la main à la sortie et à la recharge que les autres Sheriffs.
	Les tables marquées « écrit par gestes.py » viennent de docs/bundles/gestes/lasttrain/banc/gestes.py : changer là-bas, pas ici.
]]
local M = {}
local Color3 = require(game:GetService("ReplicatedStorage"):WaitForChild("CouleursSkins")).pour(script) -- couleurs à 10 Robux : voir CouleursSkins

local ReplicatedStorage = game:GetService("ReplicatedStorage")
local TweenService = game:GetService("TweenService")
local O = require(ReplicatedStorage:WaitForChild("OutilsPremium"))
local Tirs = require(game:GetService("ReplicatedStorage"):WaitForChild("TirsSkins")) -- (2027-01-02) le tir de chaque skin
local seg, out3, in2, doux, outBack, cloche, pic, autour = O.seg, O.out3, O.in2, O.doux, O.outBack, O.cloche, O.pic, O.autour
local nombre, suite, unique, emettre = O.nombre, O.suite, O.unique, O.emettre

---------------------------------------------------------------------------
-- SONS (faits maison : audio/bundles/lasttrain) et IMAGES des particules (déjà en ligne : Pirate et finisher du couteau LAST TRAIN)
---------------------------------------------------------------------------
M.SONS = {
	tir = "rbxassetid://128598607431847", -- détonation sous licence du Creator Store (AS_gun_shot-02), comme les autres premium
	tirCouche = "rbxassetid://111387248347874", -- SL_Tir_Couche
	tirMeca = "rbxassetid://86006634765459",    -- SL_Tir_Meca
	vide = "rbxassetid://74311662121787",       -- SL_Vide
	sortie = "rbxassetid://88718713732438",     -- SL_Sortie (0,85 s)
	recharge = "rbxassetid://94774408322546",   -- SL_Recharge (2,00 s)
	inspect = "rbxassetid://129271381588527",   -- SL_Inspect (4,80 s)
	attenteSoupape = "rbxassetid://114454976866202", -- SL_Attente_Soupape (1,80 s)
	attenteGare = "rbxassetid://103407909800949",    -- SL_Attente_Gare (2,40 s)
	kills = { "rbxassetid://79779528866149", "rbxassetid://125656626906277", "rbxassetid://107354128687380", "rbxassetid://105039902709387",
		"rbxassetid://130026361638734" }, -- SL_Kill_1..5
}
local VOL = { tir = 3.0, tirCouche = 3.0, tirMeca = 1.0, vide = 0.6, sortie = 0.9, recharge = 1.0, inspect = 0.85,
	attenteSoupape = 0.8, attenteGare = 0.8, kill = 1.25 }
local P = O.PSE
local B = O.banque("SheriffLastTrain", M.SONS, VOL, {
	vide = { { 0, P.CLIC, 0.6, 0.9, 0.2 } },
	sortie = { { 0.05, P.WHOOSH, 0.3, 0.7, 0.3 }, { 0.40, P.CLUNK, 0.5, 0.8, 0.3 }, { 0.588, P.CLIC, 0.35, 0.9, 0.15 } },
	recharge = { { 0.10, P.CLAC, 0.45, 0.95, 0.3 }, { 0.80, P.CLIC, 0.35, 0.85, 0.12 }, { 0.90, P.CLIC, 0.35, 0.9, 0.12 },
		{ 1.00, P.CLIC, 0.35, 0.95, 0.12 }, { 1.10, P.CLIC, 0.35, 1.0, 0.12 }, { 1.20, P.CLIC, 0.35, 1.05, 0.12 },
		{ 1.30, P.CLIC, 0.35, 1.1, 0.12 }, { 1.36, P.CLUNK, 0.55, 0.85, 0.3 }, { 1.80, P.CLIC, 0.35, 0.95, 0.15 } },
	inspect = { { 0.0, P.WHOOSH, 0.2, 0.7, 0.4 }, { 2.20, P.CLAC, 0.25, 0.8, 0.3 }, { 3.65, P.CLIC, 0.3, 0.9, 0.15 }, { 4.35, P.CLUNK, 0.35, 0.9, 0.3 } },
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
	vapeur = "rbxassetid://75562094751698",   -- PI_Fumee (la vapeur du couteau LAST TRAIN) : les jets, les douilles
	bouffee = "rbxassetid://124907795471858", -- LT_Bouffee (finisher du couteau) : un petit nuage rond et net, qui se lit de loin
	anneau = "rbxassetid://80901117081598",   -- LT_Rond (le rond de vapeur d'ALL ABOARD)
	eclair = "rbxassetid://131552552266718", flamme = "rbxassetid://77684785687958", lueur = "rbxassetid://116346130098554",
	braise = "rbxassetid://115614252751258",  -- PI_Poussiere : un éclat net
}
local IMG = M.IMAGES

-- le foyer par nombre de kills (les mêmes que le couteau ; sourdes exprès : le néon du jeu pousse l'orange vers le jaune citron)
local FEU = { [0] = Color3.fromRGB(70, 16, 6), Color3.fromRGB(124, 30, 10), Color3.fromRGB(168, 46, 12), Color3.fromRGB(204, 70, 16),
	Color3.fromRGB(224, 98, 22), Color3.fromRGB(235, 128, 34) }
local VAPEUR = Color3.fromRGB(246, 249, 255)
local FUMEE = Color3.fromRGB(206, 212, 222) -- les douilles chaudes
local CREME = Color3.fromRGB(255, 226, 168) -- le cœur de l'éclat du tir, des étincelles
M.TRAINEE = FEU[3]

---------------------------------------------------------------------------
-- RÉGLAGES DE LA SÉRIE (0, 1, 2, 3, 4, 5 kills et plus)
---------------------------------------------------------------------------
local REFLET = { [0] = 0, 0.10, 0.20, 0.32, 0.42, 0.55 }  -- lueur du feu sur la cabine (carte émissive de Corps_Carcasse)
local LUMIERE = { [0] = 0, 0.10, 0.22, 0.40, 0.60, 0.85 } -- lueur du feu sur la main et la crosse (une petite lumière de 1,4 stud ; 0 partout = coupée)
local CADENCE = { [0] = 0, 0.3, 0.6, 1.0, 1.5, 2.2 }      -- tours par seconde du couteau : ici, le battement du foyer à 5 ; et les roues si CONTINU
local CONTINU = false -- true : les roues tournent sans arrêt au repos, comme celles du couteau. false : seulement quand l'arme travaille
-- au kill : coup de fouet (3 tours/s), de plus en plus long : { quarts de tour, freinage (s) }
local FOUET = { { 6, 0.11 }, { 8, 0.17 }, { 11, 0.25 }, { 15, 0.38 }, { 20, 0.55 } }
local FOUET_V = 1080 -- degrés par seconde
-- au kill : les bouffées, aux temps du son { moment, taille, "sifflet" = un jet droit vers le haut } ; les escarbilles qui sautent du foyer
local BOUFFEES = { { { 0, 1 } }, { { 0, 2 } }, { { 0, 2 }, { 0.205, 2 } }, { { 0, 3 }, { 0.105, 2 }, { 0.270, 3 } },
	{ { 0, 3 }, { 0.090, 2 }, { 0.234, 3 }, { 0.350, 3, "sifflet" } } }
local BRAISES = { 0, 2, 5, 9, 14 }
-- au repos, à partir de 3 kills, la pression donne un coup de piston de temps en temps : { toutes les ... s, quarts de tour, bouffée }
local PISTON = { [3] = { 4.2, 1 }, [4] = { 3.2, 2 }, [5] = { 2.5, 4, 1 } }
local PAR_BALLE = { [0] = 1, 1, 1, 1, 2, 3 } -- quarts de tour à chaque tir
local CHUTE = 4.2 -- crans par seconde quand la série retombe (mort : 1,2 s)

---------------------------------------------------------------------------
-- GÉOMÉTRIE (fiche.json, en mètres ; axes de Roblox : X droite, Y haut, -Z la bouche = (-x, z, y) de Blender)
---------------------------------------------------------------------------
local REF = Vector3.new(-0.0175, 0.0345, -0.089) -- Marqueur_AxeRoue_G_1, pour retrouver l'échelle et l'origine de l'outil
local ROUES = { { y = 0.0345, z = -0.089, k = 1 }, { y = 0.0345, z = -0.127, k = 1 }, { y = 0.027, z = -0.163, k = 1.85227 } } -- (k : la porteuse, plus petite)
local MANETON, BIELLE = 0.009, 0.034                     -- rayon des manetons, longueur de la bielle motrice
local REPOS = { G = math.rad(-38), D = math.rad(52) }    -- angle du maneton dans la pose modelée : les deux flancs à 90° l'un de l'autre
local COTE = { G = -1, D = 1 }
local R_ROUE = 0.0163
local CARTOUCHE = 0.0433 -- sa longueur
local CHEMINEE = Vector3.new(0, 0.0925, -0.210)
local SOUPAPE = Vector3.new(0.0150, 0.0850, 0.0060)      -- sous le bord droit du toit de la cabine
local CYLINDRE = Vector3.new(0.0235, 0.0345, -0.1880)    -- purge du cylindre à vapeur droit
local DOS = Vector3.new(0, 0.0540, 0.0330)               -- entre les deux vitres du foyer, face au joueur
local FREIN = { Vector3.new(-0.0180, 0.0185, -0.0890), Vector3.new(-0.0180, 0.0185, -0.1270) } -- là où les roues gauches touchent le rail
local LEVIER = { arme = 0.42, fond = 0.50 }              -- angles du levier (le chien), en radians

---------------------------------------------------------------------------
-- LA VAPEUR (les réglages du couteau). Longueurs en studs de l'outil, réduites par l'échelle de la vue au moment de fabriquer les émetteurs
---------------------------------------------------------------------------
local RETICULE = 150 -- px à 1080p : rien plus près
local PORTEE = 0.33  -- une bouffée s'arrête là (couchée par la vitesse, à l'inspection : deux fois plus loin)
local PORTEE_T = 0.22 -- (s) le temps qu'elle met à se détacher de l'arme
-- { diamètre au départ, à la fin, volutes, transparence } (plus grandes et plus franches que celles du couteau : sur le canon, elles sont plus loin de l'œil)
local TAILLES = { { 0.12, 0.26, 1, 0.45 }, { 0.17, 0.42, 2, 0.35 }, { 0.20, 0.50, 3, 0.30 } }
local VERS = { D = { Vector3.new(0.64, 0.768, 0), Vector3.new(0.90, 0.436, 0), Vector3.new(1, 0, 0) },     -- à droite du réticule : vers le haut à droite
	G = { Vector3.new(-0.12, 0.993, 0), Vector3.new(-0.64, 0.768, 0), Vector3.new(-0.90, 0.436, 0) } }      -- à gauche : tout droit, puis à gauche
VERS.C = { true, VERS.G[1], VERS.G[2] } -- couchée par la vitesse (true), sinon tout droit, sinon à gauche
local N_HOTES = 6
-- les jets { vitesse (studs/s), diamètre au départ, à la fin, portée [, salves, pas] } : la soupape, la purge du cylindre à l'inspection, le sifflet du 5e kill (une colonne)
local JETS = { soupape = { 2.1, 0.08, 0.34, 0.36 }, purge = { 4.6, 0.10, 0.50, 0.66 }, sifflet = { 5.0, 0.10, 0.34, 0.80, 7, 0.03 } }

---------------------------------------------------------------------------
-- MOMENTS (s depuis le début du geste ; recharge : s sur 2,00) = audio/bundles/lasttrain/contacts.json
---------------------------------------------------------------------------
-- roues : { moment, quarts de tour, courbe du segment qui suit }
local SORTIE = { choc = 0.399, bouffee = 0.420, levier = 0.588, roues = { { 0.05, 0, "lin" }, { 0.40, 4.5, "lin" }, { 0.48, 5.3, "mi" }, { 0.660, 6 } } }
local RECH = { ejection = 0.18, cache = 0.30, chargement = 0.40, pas = 0.05, ferme = 0.68, pret = 0.94 } -- (fractions, comme les autres)
local DOUILLES = { 0.360, 0.404, 0.452, 0.497, 0.551, 0.600 }
local RTEMPS = { loquet = 0.10, pelletee = 0.80, pas = 0.10, clac = 1.359, tchouf = { 1.422, 1.600 }, levier = 1.800,
	roues = { { 1.422, 0, "vif" }, { 1.600, 2, "vif" }, { 1.740, 4 } } }
local INSP = { duree = 4.8, rails = 0.500, tchouf = { 0.702, 1.001, 1.241, 1.421, 1.571 }, regime = { 1.695, 1.803, 1.905, 2.001, 2.091 }, frein = 2.200,
	arret = 2.600, paume = 3.400, levier = 3.650, jet = 3.700, calee = 4.349,
	roues = { { 0.702, 0, "vif" }, { 1.001, 1, "vif" }, { 1.241, 2, "mi" }, { 1.421, 3, "mi" }, { 1.571, 4, "lin" }, { 1.695, 5, "lin" }, { 1.803, 6, "lin" },
		{ 1.905, 7, "lin" }, { 2.001, 8, "lin" }, { 2.091, 9, "lin" }, { 2.200, 10.2, "mi" }, { 2.600, 12 } } }
local SOUP = { monte = 0.30, pschit = 0.900, retombe = 1.149 }
local GARE = { anneau = 0.401, cloche = 0.452, roues = { { 0.95, 0, "lent" }, { 1.200, -2, "lin" }, { 1.300, -2, "lent" }, { 1.550, 0 } } }

M.SORTIE, M.INSPECT = "sortieSheriffLastTrain", "inspectionSheriffLastTrain"
M.ATTENTES = { "attenteSheriffLastTrainSoupape", "attenteSheriffLastTrainGare" }

---------------------------------------------------------------------------
-- GESTES (format d'ArenaJeu : { moment 0..1, x, y, z, tangage, lacet, roulis [, courbe] }) : la main DROITE seulement
---------------------------------------------------------------------------
M.GESTES = {
	-- SORTIE (0,85 s) : le trajet de la main des autres Sheriffs premium. Les roues sont lancées (un tour et demi) ; CHOC de fonte en main (0,40), une
	-- bouffée (0,42) ; elles freinent et s'arrêtent (0,66) ; le levier s'arme (0,588)
	sortieSheriffLastTrain = {
		duree = 0.85, bloque = 0.40, cale = 0.47, chien = 0.588,
		droite = {
			{ 0.00, 0.20, -1.42, 0.34, 0.92, 0.16, 0.34, "vif" },
			{ 0.20, 0.10, -0.52, 0.18, 0.78, 0.14, 0.26 },
			{ 0.33, 0.01, 0.055, 0.03, 0.36, 0.05, 0.10, "lent" },
			{ 0.47, 0.00, -0.036, 0.022, -0.050, 0.00, -0.02, "vif" }, -- calée en main (0,40 s) : lourde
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
	-- INSPECTION (V, 4,80 s), « LE DÉPART », main droite SEULE : flanc gauche vers soi ; deux rails de lumière sous les roues (0,50) ; cinq « tchouf » qui
	-- se serrent (0,70 1,00 1,24 1,42 1,57), elle avance sur ses rails puis la caméra la suit ; plein régime ; le frein mord (2,20), tout son poids part
	-- en avant ; arrêtée (2,60) ; un tour autour de l'index (2,80 -> 3,40), dans la paume ; flanc droit, le pouce tire le levier (3,65), la purge du
	-- cylindre crache à droite (3,70) ; calée (4,35)
	inspectionSheriffLastTrain = {
		duree = 4.8,
		barillet = { debut = 0, fin = 1, tours = 0 },
		tour = { debut = 0.5833, fin = 0.7083, tours = 1, souple = true },
		droite = {
			{ 0, 0, 0, 0, 0, 0, 0 }, { 0.0069, -0.0215, 0.0065, -0.0258, 0.0032, 0.1075, 0.0151 }, { 0.0139, -0.0499, 0.015, -0.0598, 0.0075, 0.2493, 0.0349 },
			{ 0.0208, -0.08, 0.024, -0.096, 0.012, 0.3999, 0.056 }, { 0.0278, -0.1085, 0.0326, -0.1302, 0.0163, 0.5426, 0.076 }, { 0.0347, -0.1335, 0.0401, -0.1602, 0.02, 0.6677, 0.0935 },
			{ 0.0417, -0.1541, 0.0462, -0.1849, 0.0231, 0.7705, 0.1079 }, { 0.0486, -0.1701, 0.051, -0.2041, 0.0255, 0.8504, 0.1191 }, { 0.0556, -0.1818, 0.0545, -0.2182, 0.0273, 0.9091, 0.1273 },
			{ 0.0625, -0.1899, 0.057, -0.2279, 0.0285, 0.9497, 0.133 }, { 0.0694, -0.1952, 0.0586, -0.2343, 0.0293, 0.9761, 0.1366 }, { 0.0764, -0.1983, 0.0595, -0.238, 0.0297, 0.9916, 0.1388 },
			{ 0.0833, -0.1998, 0.0599, -0.2397, 0.03, 0.9989, 0.1398 }, { 0.0903, -0.2, 0.06, -0.24, 0.03, 1.0001, 0.14 }, { 0.0972, -0.2002, 0.06, -0.2402, 0.03, 1.0008, 0.1401 },
			{ 0.1042, -0.2005, 0.0601, -0.2405, 0.0301, 1.0023, 0.1403 }, { 0.1111, -0.2009, 0.0603, -0.2411, 0.0301, 1.0045, 0.1406 }, { 0.1181, -0.2015, 0.0604, -0.2417, 0.0302, 1.0074, 0.141 },
			{ 0.125, -0.2022, 0.0606, -0.2426, 0.0303, 1.0109, 0.1415 }, { 0.1319, -0.203, 0.0608, -0.2435, 0.0304, 1.015, 0.1421 }, { 0.1389, -0.2039, 0.0611, -0.2445, 0.0305, 1.0196, 0.1427 },
			{ 0.1458, -0.205, 0.0613, -0.2456, 0.0305, 1.0246, 0.1434 }, { 0.1528, -0.2419, 0.072, -0.2697, 0.05, 1.03, 0.1442 }, { 0.1597, -0.2769, 0.0727, -0.2926, 0.0499, 1.0356, 0.145 },
			{ 0.1667, -0.3075, 0.0716, -0.3125, 0.046, 1.0415, 0.1458 }, { 0.1736, -0.3336, 0.0694, -0.3296, 0.0404, 1.0475, 0.1467 }, { 0.1806, -0.3552, 0.0672, -0.3437, 0.0348, 1.0536, 0.1475 },
			{ 0.1875, -0.3723, 0.0658, -0.3548, 0.031, 1.0597, 0.1484 }, { 0.1944, -0.385, 0.0658, -0.363, 0.0303, 1.0658, 0.1492 }, { 0.2014, -0.3931, 0.066, -0.3682, 0.0301, 1.0717, 0.1501 },
			{ 0.2083, -0.3967, 0.066, -0.3704, 0.0298, 1.0774, 0.1509 }, { 0.2153, -0.4422, 0.0766, -0.3993, 0.0491, 1.0829, 0.1517 }, { 0.2222, -0.4445, 0.0763, -0.4005, 0.0484, 1.0881, 0.1524 },
			{ 0.2292, -0.4395, 0.0741, -0.3968, 0.044, 1.093, 0.1531 }, { 0.2361, -0.4304, 0.0709, -0.3905, 0.038, 1.0974, 0.1537 }, { 0.2431, -0.4198, 0.0676, -0.3831, 0.032, 1.1015, 0.1543 },
			{ 0.25, -0.4104, 0.0654, -0.3764, 0.0279, 1.105, 0.1548 }, { 0.2569, -0.4047, 0.0647, -0.3719, 0.0269, 1.1081, 0.1552 }, { 0.2639, -0.4408, 0.0742, -0.3943, 0.0448, 1.1106, 0.1556 },
			{ 0.2708, -0.4458, 0.0745, -0.3966, 0.0454, 1.1126, 0.1559 }, { 0.2778, -0.4417, 0.0723, -0.3931, 0.0415, 1.114, 0.1561 }, { 0.2847, -0.4335, 0.069, -0.3869, 0.0355, 1.1149, 0.1562 },
			{ 0.2917, -0.4235, 0.0655, -0.3795, 0.0293, 1.1152, 0.1563 }, { 0.2986, -0.4348, 0.0694, -0.3858, 0.037, 1.1149, 0.1562 }, { 0.3056, -0.4435, 0.0725, -0.3905, 0.0432, 1.1141, 0.1561 },
			{ 0.3125, -0.4396, 0.071, -0.3871, 0.0407, 1.1127, 0.1559 }, { 0.3194, -0.433, 0.068, -0.382, 0.0355, 1.1108, 0.1557 }, { 0.3264, -0.424, 0.0646, -0.3755, 0.0293, 1.1084, 0.1553 },
			{ 0.3333, -0.4444, 0.0717, -0.3879, 0.0432, 1.1055, 0.1549 }, { 0.3403, -0.4416, 0.0704, -0.3856, 0.041, 1.1021, 0.1572 }, { 0.3472, -0.4384, 0.0658, -0.3831, 0.0351, 1.0983, 0.1612 },
			{ 0.3542, -0.4366, 0.0603, -0.3816, 0.0274, 1.0941, 0.165 }, { 0.3611, -0.4343, 0.0597, -0.3799, 0.0238, 1.0895, 0.1646 }, { 0.3681, -0.4325, 0.0632, -0.3786, 0.0247, 1.0846, 0.1591 },
			{ 0.375, -0.4326, 0.0659, -0.3787, 0.0267, 1.0795, 0.1519 }, { 0.3819, -0.4353, 0.0636, -0.3805, 0.0249, 1.0742, 0.1442 }, { 0.3889, -0.4374, 0.0578, -0.3821, 0.0203, 1.0686, 0.1381 },
			{ 0.3958, -0.4373, 0.0543, -0.3825, 0.0177, 1.063, 0.135 }, { 0.4028, -0.4352, 0.0568, -0.3816, 0.0201, 1.0573, 0.1356 }, { 0.4097, -0.4316, 0.0632, -0.3799, 0.0257, 1.0516, 0.1399 },
			{ 0.4167, -0.4266, 0.0668, -0.3773, 0.0291, 1.0459, 0.1463 }, { 0.4236, -0.4203, 0.0636, -0.374, 0.0268, 1.0404, 0.1532 }, { 0.4306, -0.4129, 0.0572, -0.37, 0.022, 1.0349, 0.1577 },
			{ 0.4375, -0.4045, 0.0557, -0.3655, 0.0211, 1.0297, 0.1581 }, { 0.4444, -0.3953, 0.0609, -0.3604, 0.026, 1.0248, 0.1539 }, { 0.4514, -0.3854, 0.0656, -0.3548, 0.0303, 1.0201, 0.1455 },
			{ 0.4583, -0.3749, 0.0638, -0.3489, 0.0293, 1.0159, 0.1405 }, { 0.4653, -0.4579, 0.0453, -0.4029, -0.0143, 1.012, 0.1414 }, { 0.4722, -0.4842, 0.0426, -0.4205, -0.0213, 1.0086, 0.1412 },
			{ 0.4792, -0.4781, 0.0432, -0.4173, -0.0199, 1.0057, 0.1408 }, { 0.4861, -0.4608, 0.0445, -0.4066, -0.0164, 1.0034, 0.1405 }, { 0.4931, -0.4362, 0.0463, -0.3912, -0.0114, 1.0016, 0.1402 },
			{ 0.5, -0.4061, 0.0485, -0.3722, -0.0052, 1.0005, 0.1401 }, { 0.5069, -0.3726, 0.0508, -0.3508, 0.0015, 1, 0.14 }, { 0.5139, -0.336, 0.0538, -0.3289, 0.0095, 0.9931, 0.139 },
			{ 0.5208, -0.2942, 0.0591, -0.3091, 0.0211, 0.9629, 0.1347 }, { 0.5278, -0.247, 0.0674, -0.2937, 0.0375, 0.9013, 0.1258 }, { 0.5347, -0.1953, 0.079, -0.2844, 0.0589, 0.8044, 0.1117 },
			{ 0.5417, -0.1429, 0.093, -0.2818, 0.0836, 0.6778, 0.0934 }, { 0.5486, -0.0951, 0.1174, -0.2749, 0.124, 0.537, 0.0731 }, { 0.5556, -0.0572, 0.1297, -0.2821, 0.1442, 0.4024, 0.0538 },
			{ 0.5625, -0.0288, 0.1371, -0.2896, 0.1563, 0.2921, 0.0382 }, { 0.5694, -0.0108, 0.1402, -0.2952, 0.1609, 0.2157, 0.0275 }, { 0.5764, -0.0024, 0.1404, -0.2988, 0.1608, 0.1734, 0.0218 },
			{ 0.5833, 0, 0.14, -0.3, 0.16, 0.16, 0.02 }, { 0.5903, 0.0008, 0.1402, -0.3, 0.1603, 0.1552, 0.0194 }, { 0.5972, 0.0032, 0.1408, -0.2998, 0.161, 0.1423, 0.0176 },
			{ 0.6042, 0.0067, 0.1415, -0.299, 0.1616, 0.1244, 0.0148 }, { 0.6111, 0.0112, 0.1418, -0.2972, 0.1614, 0.1047, 0.0114 }, { 0.6181, 0.0162, 0.1416, -0.2941, 0.16, 0.0861, 0.0077 },
			{ 0.625, 0.0211, 0.1406, -0.2895, 0.1571, 0.0704, 0.0038 }, { 0.6319, 0.0254, 0.1387, -0.2835, 0.1525, 0.0584, 0.0002 }, { 0.6389, 0.0283, 0.1361, -0.2764, 0.1466, 0.0497, -0.0029 },
			{ 0.6458, 0.0294, 0.1329, -0.2689, 0.1395, 0.0428, -0.0053 }, { 0.6528, 0.0282, 0.1295, -0.2614, 0.132, 0.036, -0.0068 }, { 0.6597, 0.0245, 0.126, -0.2546, 0.1245, 0.0275, -0.0074 },
			{ 0.6667, 0.0185, 0.1228, -0.249, 0.1175, 0.016, -0.0071 }, { 0.6736, 0.0106, 0.1201, -0.2448, 0.1116, 0.0014, -0.0061 }, { 0.6806, 0.0017, 0.118, -0.2421, 0.107, -0.0156, -0.0045 },
			{ 0.6875, -0.007, 0.1165, -0.2407, 0.1036, -0.033, -0.0028 }, { 0.6944, -0.0144, 0.1156, -0.2401, 0.1014, -0.0481, -0.0012 }, { 0.7014, -0.019, 0.1151, -0.24, 0.1002, -0.0578, -0.0002 },
			{ 0.7083, -0.0215, 0.0742, -0.2319, 0.0509, -0.0632, 0.0085 }, { 0.7153, -0.0518, 0.0637, -0.2319, 0.0356, -0.1228, 0.0176 }, { 0.7222, -0.1336, 0.0685, -0.2431, 0.0362, -0.2692, 0.038 },
			{ 0.7292, -0.2553, 0.0782, -0.2638, 0.0421, -0.4757, 0.0696 }, { 0.7361, -0.3684, 0.0894, -0.2847, 0.0508, -0.6635, 0.0993 }, { 0.7431, -0.4327, 0.098, -0.2969, 0.0584, -0.7706, 0.1156 },
			{ 0.75, -0.45, 0.1, -0.3, 0.06, -0.8, 0.12 }, { 0.7569, -0.4538, 0.0883, -0.2669, 0.1174, -0.8065, 0.1211 }, { 0.7639, -0.4636, 0.088, -0.268, 0.118, -0.8234, 0.1238 },
			{ 0.7708, -0.4765, 0.0898, -0.2755, 0.1108, -0.8459, 0.1274 }, { 0.7778, -0.5492, 0.1053, -0.2723, 0.1118, -0.8187, 0.1757 }, { 0.7847, -0.5582, 0.1097, -0.2862, 0.0996, -0.8374, 0.1776 },
			{ 0.7917, -0.5584, 0.1136, -0.3003, 0.0876, -0.8507, 0.1752 }, { 0.7986, -0.5499, 0.1158, -0.3112, 0.078, -0.8557, 0.1692 }, { 0.8056, -0.5338, 0.1154, -0.3158, 0.0728, -0.8517, 0.1604 },
			{ 0.8125, -0.5125, 0.1126, -0.3142, 0.0705, -0.8401, 0.1498 }, { 0.8194, -0.4893, 0.1085, -0.3097, 0.0672, -0.8244, 0.1389 }, { 0.8264, -0.4685, 0.1041, -0.3042, 0.0636, -0.8094, 0.1293 },
			{ 0.8333, -0.4544, 0.101, -0.3003, 0.0609, -0.8002, 0.1226 }, { 0.8403, -0.449, 0.0997, -0.2992, 0.0598, -0.798, 0.1198 }, { 0.8472, -0.4358, 0.0963, -0.29, 0.0571, -0.7747, 0.1162 },
			{ 0.8542, -0.4031, 0.0877, -0.2672, 0.0503, -0.7167, 0.1075 }, { 0.8611, -0.3468, 0.0729, -0.2276, 0.0384, -0.6166, 0.0925 }, { 0.8681, -0.2703, 0.0527, -0.1739, 0.0222, -0.4806, 0.0721 },
			{ 0.875, -0.1855, 0.0304, -0.1145, 0.0046, -0.3298, 0.0495 }, { 0.8819, -0.108, 0.0104, -0.0603, -0.011, -0.192, 0.0288 }, { 0.8889, -0.05, -0.0042, -0.0201, -0.022, -0.0889, 0.0133 },
			{ 0.8958, -0.0158, -0.0125, 0.0033, -0.0278, -0.0281, 0.0042 }, { 0.9028, -0.0015, -0.0157, 0.013, -0.0298, -0.0027, 0.0004 }, { 0.9097, 0.0262, -0.0203, 0.0306, -0.0308, 0.0465, -0.007 },
			{ 0.9167, 0.0309, -0.0152, 0.0296, -0.0204, 0.055, -0.0082 }, { 0.9236, 0.0169, -0.0061, 0.016, -0.0078, 0.0301, -0.0045 }, { 0.9306, 0.0055, 0.0003, 0.0056, 0.0007, 0.0098, -0.0015 },
			{ 0.9375, 0.0008, 0.0032, 0.0011, 0.0047, 0.0014, -0.0002 }, { 0.9444, 0, 0.0039, 0.0001, 0.0059, 0, 0 }, { 0.9514, 0, 0.0044, -0.0004, 0.0068, 0, 0 },
			{ 0.9583, 0, 0.0047, -0.0009, 0.0074, 0, 0 }, { 0.9653, 0, 0.0043, -0.001, 0.0069, 0, 0 }, { 0.9722, 0, 0.0035, -0.0009, 0.0056, 0, 0 },
			{ 0.9792, 0, 0.0025, -0.0007, 0.004, 0, 0 }, { 0.9861, 0, 0.0014, -0.0004, 0.0023, 0, 0 }, { 0.9931, 0, 0.0005, -0.0001, 0.0008, 0, 0 },
			{ 1, 0, 0, 0, 0, 0, 0 },
		},
	},
	-- ATTENTE « LA SOUPAPE » (1,80 s) : la pression monte, le foyer s'avive, la fonte tremble (0,4 degré) ; PSCHIT (0,90) ; tout retombe (1,15)
	attenteSheriffLastTrainSoupape = {
		duree = 1.8,
		bloque = 0, annulable = true,
		droite = {
			{ 0, 0, 0, 0, 0, 0, 0 }, { 0.0111, -0.0001, 0.0002, -0.0002, 0.0001, 0.0009, -0.0003 }, { 0.0222, -0.0006, 0.0008, -0.0008, 0.0004, 0.0036, -0.0014 },
			{ 0.0333, -0.0013, 0.0019, -0.002, 0.0009, 0.0086, -0.0034 }, { 0.0444, -0.0026, 0.0036, -0.0039, 0.0017, 0.0164, -0.0064 }, { 0.0556, -0.0043, 0.0059, -0.0064, 0.0027, 0.0272, -0.0107 },
			{ 0.0667, -0.0064, 0.0088, -0.0095, 0.004, 0.0406, -0.0159 }, { 0.0778, -0.0088, 0.0121, -0.0131, 0.0055, 0.0558, -0.0219 }, { 0.0889, -0.0112, 0.0156, -0.0169, 0.0071, 0.0717, -0.0281 },
			{ 0.1, -0.0136, 0.0191, -0.0205, 0.0088, 0.0872, -0.0341 }, { 0.1111, -0.0157, 0.0223, -0.0236, 0.0105, 0.1009, -0.0393 }, { 0.1222, -0.0174, 0.0251, -0.0261, 0.0119, 0.1121, -0.0436 },
			{ 0.1333, -0.0187, 0.0272, -0.028, 0.0132, 0.1204, -0.0466 }, { 0.1444, -0.0194, 0.0288, -0.0292, 0.0142, 0.126, -0.0486 }, { 0.1556, -0.0199, 0.0297, -0.0298, 0.0148, 0.129, -0.0497 },
			{ 0.1667, -0.02, 0.03, -0.03, 0.015, 0.13, -0.05 }, { 0.1778, -0.02, 0.0301, -0.0301, 0.0151, 0.1303, -0.0501 }, { 0.1889, -0.0201, 0.0303, -0.0302, 0.0151, 0.1309, -0.0504 },
			{ 0.2, -0.0203, 0.0307, -0.0304, 0.0155, 0.1321, -0.0507 }, { 0.2111, -0.0205, 0.0313, -0.0307, 0.0162, 0.1336, -0.0509 }, { 0.2222, -0.0207, 0.032, -0.0311, 0.0168, 0.1356, -0.0518 },
			{ 0.2333, -0.021, 0.0329, -0.0315, 0.0169, 0.1379, -0.0529 }, { 0.2444, -0.0212, 0.0339, -0.0319, 0.0176, 0.1401, -0.0529 }, { 0.2556, -0.0215, 0.0351, -0.0324, 0.0195, 0.1422, -0.0529 },
			{ 0.2667, -0.0217, 0.0364, -0.0328, 0.0214, 0.1443, -0.0547 }, { 0.2778, -0.022, 0.0379, -0.0332, 0.0217, 0.1466, -0.056 }, { 0.2889, -0.0222, 0.0394, -0.0336, 0.0218, 0.1493, -0.0547 },
			{ 0.3, -0.0223, 0.0409, -0.0339, 0.0241, 0.1521, -0.0544 }, { 0.3111, -0.0224, 0.0424, -0.0341, 0.0278, 0.1545, -0.0571 }, { 0.3222, -0.0225, 0.0439, -0.0343, 0.0292, 0.1558, -0.0578 },
			{ 0.3333, -0.0225, 0.0453, -0.0344, 0.0279, 0.1563, -0.0547 }, { 0.3444, -0.0225, 0.0466, -0.0344, 0.0284, 0.1564, -0.0544 }, { 0.3556, -0.0224, 0.0477, -0.0343, 0.0326, 0.157, -0.0581 },
			{ 0.3667, -0.0222, 0.0486, -0.0341, 0.0361, 0.1583, -0.0574 }, { 0.3778, -0.0221, 0.0493, -0.0338, 0.0343, 0.1596, -0.0523 }, { 0.3889, -0.0218, 0.0497, -0.0335, 0.031, 0.1599, -0.0528 },
			{ 0.4, -0.0216, 0.05, -0.0331, 0.033, 0.1584, -0.0576 }, { 0.4111, -0.0214, 0.05, -0.0326, 0.0384, 0.1557, -0.055 }, { 0.4222, -0.0211, 0.0498, -0.0321, 0.0387, 0.1532, -0.0484 },
			{ 0.4333, -0.0208, 0.0496, -0.0316, 0.0327, 0.1523, -0.0508 }, { 0.4444, -0.0206, 0.0492, -0.0312, 0.0299, 0.1531, -0.0566 }, { 0.4556, -0.0204, 0.0488, -0.0307, 0.0353, 0.1542, -0.0517 },
			{ 0.4667, -0.0202, 0.0485, -0.0304, 0.0402, 0.1539, -0.0446 }, { 0.4778, -0.0201, 0.0482, -0.0301, 0.0357, 0.1516, -0.0501 }, { 0.4889, -0.02, 0.048, -0.03, 0.028, 0.1484, -0.0566 },
			{ 0.5, -0.02, 0.0479, -0.0299, 0.0298, 0.1463, -0.0491 }, { 0.5111, -0.061, 0.0193, -0.0181, 0.0163, 0.1653, 0.004 }, { 0.5222, -0.0637, 0.0146, -0.0155, 0.0112, 0.1628, 0.008 },
			{ 0.5333, -0.0607, 0.0111, -0.013, 0.0081, 0.1535, 0.0097 }, { 0.5444, -0.0554, 0.0065, -0.0097, 0.0037, 0.1394, 0.0107 }, { 0.5556, -0.0483, 0.0008, -0.0056, -0.0018, 0.1212, 0.0115 },
			{ 0.5667, -0.04, -0.0055, -0.0012, -0.008, 0.1004, 0.0119 }, { 0.5778, -0.0311, -0.0113, 0.003, -0.0139, 0.0791, 0.0117 }, { 0.5889, -0.0225, -0.0159, 0.0064, -0.0186, 0.0596, 0.0105 },
			{ 0.6, -0.0147, -0.0186, 0.0087, -0.0215, 0.0435, 0.0084 }, { 0.6111, -0.0082, -0.0195, 0.0099, -0.0227, 0.0317, 0.0056 }, { 0.6222, -0.0034, -0.0191, 0.0102, -0.0227, 0.0242, 0.0028 },
			{ 0.6333, -0.0006, -0.0183, 0.0101, -0.0222, 0.0205, 0.0006 }, { 0.6444, 0.0007, -0.0192, 0.0109, -0.0226, 0.0143, 0.0018 }, { 0.6556, 0.0014, -0.0186, 0.0109, -0.021, 0.0074, 0.0034 },
			{ 0.6667, 0.0015, -0.0157, 0.0096, -0.0173, 0.0038, 0.0037 }, { 0.6778, 0.0013, -0.0119, 0.0077, -0.0128, 0.002, 0.0032 }, { 0.6889, 0.001, -0.0081, 0.0058, -0.0084, 0.0013, 0.0025 },
			{ 0.7, 0.0007, -0.0047, 0.004, -0.0046, 0.0011, 0.0017 }, { 0.7111, 0.0004, -0.0019, 0.0026, -0.0016, 0.001, 0.001 }, { 0.7222, 0.0002, 0.0001, 0.0016, 0.0007, 0.0009, 0.0005 },
			{ 0.7333, 0.0001, 0.0014, 0.0008, 0.0022, 0.0007, 0.0002 }, { 0.7444, 0, 0.0023, 0.0004, 0.0032, 0.0005, 0.0001 }, { 0.7556, 0, 0.0027, 0.0001, 0.0037, 0.0002, 0 },
			{ 0.7667, 0, 0.0029, 0, 0.0039, 0.0001, 0 }, { 0.7778, 0, 0.003, 0, 0.004, 0, 0 }, { 0.7889, 0, 0.0034, -0.0002, 0.0045, -0.0005, 0 },
			{ 0.8, 0, 0.0037, -0.0004, 0.0048, -0.0008, 0 }, { 0.8111, 0, 0.0038, -0.0005, 0.005, -0.0011, 0 }, { 0.8222, 0, 0.0039, -0.0006, 0.0051, -0.0013, 0 },
			{ 0.8333, 0, 0.0039, -0.0007, 0.005, -0.0014, 0 }, { 0.8444, 0, 0.0038, -0.0007, 0.0049, -0.0015, 0 }, { 0.8556, 0, 0.0036, -0.0007, 0.0047, -0.0015, 0 },
			{ 0.8667, 0, 0.0034, -0.0007, 0.0044, -0.0014, 0 }, { 0.8778, 0, 0.0031, -0.0007, 0.004, -0.0014, 0 }, { 0.8889, 0, 0.0028, -0.0006, 0.0036, -0.0012, 0 },
			{ 0.9, 0, 0.0025, -0.0006, 0.0032, -0.0011, 0 }, { 0.9111, 0, 0.0021, -0.0005, 0.0028, -0.001, 0 }, { 0.9222, 0, 0.0018, -0.0004, 0.0023, -0.0008, 0 },
			{ 0.9333, 0, 0.0014, -0.0003, 0.0019, -0.0006, 0 }, { 0.9444, 0, 0.0011, -0.0002, 0.0014, -0.0005, 0 }, { 0.9556, 0, 0.0008, -0.0002, 0.001, -0.0003, 0 },
			{ 0.9667, 0, 0.0005, -0.0001, 0.0007, -0.0002, 0 }, { 0.9778, 0, 0.0003, 0, 0.0004, -0.0001, 0 }, { 0.9889, 0, 0.0001, 0, 0.0001, 0, 0 },
			{ 1, 0, 0, 0, 0, 0, 0 },
		},
	},
	-- ATTENTE « LA GARE » (2,40 s) : la cheminée lâche un rond de vapeur parfait (0,40) qui s'élève, une cloche au loin (0,45) ; les roues font un
	-- demi-tour en arrière (1,20), puis en avant (1,55) ; calée (2,05)
	attenteSheriffLastTrainGare = {
		duree = 2.4,
		bloque = 0, annulable = true,
		droite = {
			{ 0, 0, 0, 0, 0, 0, 0 }, { 0.0139, 0.0006, 0.001, -0.0015, 0.0049, -0.0044, -0.0012 }, { 0.0278, 0.0027, 0.0042, -0.0064, 0.0211, -0.0191, -0.0053 },
			{ 0.0417, 0.0066, 0.0103, -0.0159, 0.0522, -0.0475, -0.0132 }, { 0.0556, 0.0127, 0.0197, -0.0304, 0.0995, -0.0909, -0.0253 }, { 0.0694, 0.0204, 0.0316, -0.0489, 0.16, -0.1463, -0.0408 },
			{ 0.0833, 0.0288, 0.0447, -0.0691, 0.2261, -0.2065, -0.0576 }, { 0.0972, 0.0366, 0.0571, -0.0879, 0.2885, -0.2629, -0.0732 }, { 0.1111, 0.0429, 0.0673, -0.1029, 0.3392, -0.308, -0.0857 },
			{ 0.125, 0.047, 0.0745, -0.1129, 0.374, -0.3383, -0.0941 }, { 0.1389, 0.0493, 0.0785, -0.1182, 0.3933, -0.3545, -0.0985 }, { 0.1528, 0.05, 0.08, -0.12, 0.3999, -0.36, -0.1 },
			{ 0.1667, 0.0502, 0.0803, -0.1204, 0.4014, -0.3611, -0.1003 }, { 0.1806, 0.0506, 0.0622, -0.1101, 0.427, -0.3647, -0.1013 }, { 0.1944, 0.0514, 0.0631, -0.1114, 0.4347, -0.3701, -0.1027 },
			{ 0.2083, 0.0522, 0.067, -0.1145, 0.4413, -0.3763, -0.1044 }, { 0.2222, 0.053, 0.0726, -0.1183, 0.4472, -0.3826, -0.106 }, { 0.2361, 0.0537, 0.079, -0.1223, 0.4523, -0.3882, -0.1074 },
			{ 0.25, 0.0542, 0.0854, -0.1258, 0.4567, -0.3925, -0.1085 }, { 0.2639, 0.0545, 0.0912, -0.1283, 0.4606, -0.3952, -0.109 }, { 0.2778, 0.0545, 0.0955, -0.1296, 0.4642, -0.3961, -0.1091 },
			{ 0.2917, 0.0543, 0.0977, -0.1292, 0.4681, -0.3954, -0.1087 }, { 0.3056, 0.0539, 0.099, -0.1281, 0.4708, -0.3933, -0.1078 }, { 0.3194, 0.0534, 0.1, -0.1267, 0.4718, -0.3902, -0.1067 },
			{ 0.3333, 0.0527, 0.1005, -0.1253, 0.4715, -0.3865, -0.1055 }, { 0.3472, 0.0521, 0.1008, -0.1238, 0.4701, -0.3826, -0.1042 }, { 0.3611, 0.0515, 0.1008, -0.1226, 0.468, -0.3788, -0.1029 },
			{ 0.375, 0.0509, 0.1007, -0.1216, 0.4655, -0.3756, -0.1019 }, { 0.3889, 0.0505, 0.1004, -0.1208, 0.4632, -0.373, -0.101 }, { 0.4028, 0.0502, 0.1002, -0.1203, 0.4613, -0.3712, -0.1004 },
			{ 0.4167, 0.05, 0.1, -0.12, 0.4602, -0.3702, -0.1001 }, { 0.4306, 0.05, 0.1, -0.12, 0.4599, -0.3699, -0.1 }, { 0.4444, 0.0498, 0.0998, -0.1198, 0.4589, -0.3691, -0.0997 },
			{ 0.4583, 0.0495, 0.0995, -0.1194, 0.4566, -0.3673, -0.0991 }, { 0.4722, 0.0491, 0.0989, -0.1188, 0.4527, -0.3644, -0.0981 }, { 0.4861, 0.0484, 0.0979, -0.0969, 0.4554, -0.3605, -0.0968 },
			{ 0.5, 0.0476, 0.0965, -0.0871, 0.4509, -0.3554, -0.0951 }, { 0.5139, 0.0465, 0.0947, -0.0894, 0.4392, -0.349, -0.093 }, { 0.5278, 0.0452, 0.0924, -0.0961, 0.4234, -0.3414, -0.0905 },
			{ 0.5417, 0.0438, 0.0896, -0.1038, 0.4049, -0.3325, -0.0876 }, { 0.5556, 0.0422, 0.0864, -0.1093, 0.3855, -0.3227, -0.0844 }, { 0.5694, 0.0405, 0.083, -0.1095, 0.3669, -0.312, -0.081 },
			{ 0.5833, 0.0388, 0.0793, -0.1071, 0.3488, -0.3009, -0.0776 }, { 0.5972, 0.0371, 0.0756, -0.1045, 0.3308, -0.2895, -0.0741 }, { 0.6111, 0.0354, 0.072, -0.1017, 0.3138, -0.2784, -0.0708 },
			{ 0.625, 0.0339, 0.0686, -0.0988, 0.2983, -0.2679, -0.0678 }, { 0.6389, 0.0325, 0.0657, -0.1287, 0.2713, -0.2584, -0.0651 }, { 0.6528, 0.0314, 0.0632, -0.1267, 0.2603, -0.2505, -0.0629 },
			{ 0.6667, 0.0306, 0.0614, -0.1191, 0.2546, -0.2445, -0.0612 }, { 0.6806, 0.0301, 0.0603, -0.1092, 0.2534, -0.2409, -0.0603 }, { 0.6944, 0.03, 0.06, -0.0996, 0.2558, -0.2398, -0.06 },
			{ 0.7083, 0.0292, 0.0583, -0.0905, 0.2517, -0.2344, -0.0585 }, { 0.7222, 0.0275, 0.0542, -0.0831, 0.236, -0.221, -0.055 }, { 0.7361, 0.0247, 0.0476, -0.0747, 0.2097, -0.1994, -0.0494 },
			{ 0.75, 0.021, 0.0386, -0.0629, 0.1749, -0.1702, -0.042 }, { 0.7639, 0.0167, 0.028, -0.0486, 0.1346, -0.1355, -0.0334 }, { 0.7778, 0.0122, 0.0169, -0.0333, 0.0929, -0.0992, -0.0244 },
			{ 0.7917, 0.008, 0.0067, -0.019, 0.0547, -0.0654, -0.0161 }, { 0.8056, 0.0046, -0.0015, -0.0073, 0.0236, -0.0377, -0.0093 }, { 0.8194, 0.0022, -0.0072, 0.0009, 0.0016, -0.0179, -0.0044 },
			{ 0.8333, 0.0007, -0.0104, 0.0057, -0.0115, -0.006, -0.0015 }, { 0.8472, 0.0001, -0.0118, 0.0078, -0.0173, -0.0006, -0.0002 }, { 0.8611, -0.0011, -0.014, 0.0113, -0.0276, 0.0092, 0.0023 },
			{ 0.875, -0.0021, -0.0145, 0.0133, -0.034, 0.0172, 0.0043 }, { 0.8889, -0.0021, -0.0123, 0.0117, -0.0305, 0.017, 0.0042 }, { 0.9028, -0.0016, -0.0091, 0.0088, -0.023, 0.0132, 0.0033 },
			{ 0.9167, -0.0011, -0.006, 0.0058, -0.0152, 0.0086, 0.0022 }, { 0.9306, -0.0006, -0.0036, 0.0034, -0.0087, 0.0048, 0.0012 }, { 0.9444, -0.0003, -0.0019, 0.0017, -0.0043, 0.0022, 0.0005 },
			{ 0.9583, -0.0001, -0.0008, 0.0007, -0.0018, 0.0007, 0.0002 }, { 0.9722, 0, -0.0003, 0.0002, -0.0005, 0.0002, 0 }, { 0.9861, 0, -0.0001, 0, -0.0001, 0, 0 },
			{ 1, 0, 0, 0, 0, 0, 0 },
		},
	},
	--</GESTES>
}

---------------------------------------------------------------------------
-- LE TRAIN DE ROUES : a = l'angle du train (radians ; + = marche avant). Les formules de la fiche, une seule variable
---------------------------------------------------------------------------
local function maneton(a) return Vector3.new(0, MANETON * math.sin(a), MANETON * math.cos(a)) end
local function inclinaison(a) return math.asin(MANETON * math.sin(a) / BIELLE) end
local function glissiere(a) return MANETON * math.cos(a) - math.sqrt(BIELLE * BIELLE - (MANETON * math.sin(a)) ^ 2) end
M.formules = { maneton = maneton, inclinaison = inclinaison, glissiere = glissiere } -- (pour le banc)
-- les pièces sont posées par leur place de repos (piece.o), pas par la table des décalages : quand on relance l'inspection, le jeu fond les
-- décalages en ligne droite pendant 0,08 s, et une roue fondue ainsi sort de son axe
local function poserTrain(w, a)
	if w.aPose == a then return end
	w.aPose = a
	local S = w.S
	for c, a0 in pairs(REPOS) do
		local T = w.train[c]
		local dm = (maneton(a0 + a) - maneton(a0)) * S
		for i, r in ipairs(ROUES) do
			local x = T["Roue_" .. i]
			if x then x.piece.o = autour(x.centre, CFrame.Angles(-(a * r.k) % (2 * math.pi), 0, 0)) * x.o0 end
		end
		if T.Bielle then T.Bielle.piece.o = CFrame.new(dm) * T.Bielle.o0 end
		if T.BielleAv then
			T.BielleAv.piece.o = CFrame.new(dm) * autour(T.BielleAv.centre, CFrame.Angles(inclinaison(a0) - inclinaison(a0 + a), 0, 0)) * T.BielleAv.o0
		end
		if T.Coulisse then T.Coulisse.piece.o = CFrame.new(0, 0, (glissiere(a0 + a) - glissiere(a0)) * S) * T.Coulisse.o0 end
	end
end
-- il reçoit un élan : tant de quarts de tour de plus, puis il s'arrête en `frein` s
local function elan(w, quarts, frein, vitesse)
	w.but += quarts * 90
	w.frein, w.vmax = frein, vitesse
end
local COURBE = { lin = function(u) return u end, vif = function(u) return 1 - (1 - u) * (1 - u) end, lent = function(u) return u * u end,
	mi = function(u) return u + 0.5 * u * (1 - u) end }
-- (outBack dépasse sa cible à la moitié de sa course : c'est LÀ que le cran s'entend, d'où les -0,038 / +0,042 du levier)
local function valeur(cles, t)
	if t <= cles[1][1] then return cles[1][2] end
	for i = 1, #cles - 1 do
		local a, b = cles[i], cles[i + 1]
		if t <= b[1] then return a[2] + (b[2] - a[2]) * COURBE[a[3] or "lin"]((t - a[1]) / (b[1] - a[1])) end
	end
	return cles[#cles][2]
end
-- une image : `cles` = la piste du geste en cours (ou nil), `t` son temps, `ref` ce qui l'identifie
local function rouler(w, dt, cles, t, ref)
	if ref ~= w.piste then
		-- un geste commence, finit ou est coupé : le train roule jusqu'au prochain quart de tour et s'y arrête
		if math.abs(w.but / 90 - math.floor(w.but / 90 + 0.5)) > 1e-3 then
			local v = w.but + w.vPiste * 0.05
			w.but = (w.vPiste < 0 and math.floor(v / 90) or math.ceil(v / 90)) * 90
			w.frein, w.vmax = 0.035, 1900
		else
			w.but = math.floor(w.but / 90 + 0.5) * 90
		end
		w.piste, w.lu, w.vPiste = ref, cles and cles[1][2] or 0, 0
	end
	local avant = w.a
	local reste = w.but - w.a
	if reste ~= 0 then
		local pas = math.min(w.vmax, math.abs(reste) / w.frein + 90) * dt
		w.a = pas >= math.abs(reste) and w.but or w.a + (reste > 0 and pas or -pas)
	end
	if cles then
		local lu = valeur(cles, t)
		local d = (lu - w.lu) * 90
		if dt > 0 then w.vPiste = d / dt end
		w.lu = lu
		w.a += d
		w.but += d
	end
	w.vitesse = dt > 0 and (w.a - avant) / dt or 0
	poserTrain(w, math.rad(w.a))
end

---------------------------------------------------------------------------
-- LA VAPEUR : des émetteurs fabriqués une fois, tenus dans le repère de la caméra (une bouffée se détache de l'arme en 0,2 s et reste en l'air)
---------------------------------------------------------------------------
local function hote(w, nom, props)
	local p = O.hote(CFrame.new(0, -500, 0), Vector3.new(0.05, 0.05, 0.05), w.modele)
	p.Name = nom
	local commun = { Color = ColorSequence.new(VAPEUR), LightInfluence = 0.7, LightEmission = 0, LockedToPart = true, EmissionDirection = Enum.NormalId.Top }
	for k, v in pairs(props) do commun[k] = v end
	return { p = p, v = O.emetteur(p, commun), fin = 0 }
end
local precharge = false
local function fabriquerVapeur(w)
	local e = w.ech
	w.tailles, w.voiles, w.hotes, w.tour = {}, {}, {}, 0
	w.vitesses = { nombre(0.75 * e, 1.20 * e), nombre(1.70 * e, 2.30 * e) } -- (la seconde : couchée par la vitesse)
	for i, x in ipairs(TAILLES) do
		w.tailles[i] = suite(0, x[1] * e, 1, x[2] * e)
		w.voiles[i] = suite(0, 0.4 + 0.6 * x[4], 0.08, x[4], 0.35, x[4] + 0.08, 1, 1)
	end
	for i = 1, N_HOTES do
		w.hotes[i] = hote(w, "SheriffLastTrainVapeur", { Texture = IMG.bouffee, SpreadAngle = Vector2.new(16, 16), Lifetime = nombre(0.45, 0.60),
			Speed = w.vitesses[1], Drag = 5, Rotation = nombre(0, 360), RotSpeed = nombre(-40, 40), Size = w.tailles[2], Transparency = w.voiles[2] })
	end
	-- le jet (soupape, purge, sifflet) : droit, serré, rapide
	w.jet = hote(w, "SheriffLastTrainJet", { Texture = IMG.bouffee, SpreadAngle = Vector2.new(7, 7), Lifetime = nombre(0.26, 0.40), Speed = nombre(e, e), Drag = 7,
		Rotation = nombre(0, 360), RotSpeed = nombre(-60, 60), Size = suite(0, 0.08 * e, 1, 0.34 * e), Transparency = suite(0, 0.10, 0.35, 0.35, 1, 1) })
	w.jets = {}
	for nom, x in pairs(JETS) do
		w.jets[nom] = { vitesse = nombre(0.8 * x[1] * e, 1.2 * x[1] * e), taille = suite(0, x[2] * e, 0.4, (x[2] + 0.55 * (x[3] - x[2])) * e, 1, x[3] * e), x = x }
	end
	-- le rond de la gare : un seul, parfait, perpendiculaire à sa montée
	w.anneau = hote(w, "SheriffLastTrainAnneau", { Texture = IMG.anneau, SpreadAngle = Vector2.new(0, 0), Lifetime = nombre(1, 1), Speed = nombre(0.75 * e, 0.75 * e), Drag = 1.2,
		Rotation = nombre(0, 0), RotSpeed = nombre(20, 20), Orientation = Enum.ParticleOrientation.VelocityPerpendicular,
		Size = suite(0, 0.12 * e, 0.25, 0.36 * e, 1, 0.62 * e), Transparency = suite(0, 0.4, 0.1, 0, 0.6, 0.15, 1, 1) })
	if not precharge then
		precharge = true
		local liste = {}
		for _, id in pairs(IMG) do table.insert(liste, id) end
		task.spawn(function() pcall(function() O.precharger(w.hotes[1].v, liste) end) end)
	end
end
local function focale(camera) return 540 / math.tan(math.rad(camera.FieldOfView / 2)) end
-- ce qui part de c (repère caméra, avant l'échelle de la vue) vers `vers` reste-t-il assez loin du réticule, du début à la fin ?
local function libre(c, vers, d0, d1, portee, k)
	if c.Z > -0.6 then return false end
	for i = 0, 2 do
		local d = portee * i / 2
		local x, y, z = c.X + vers.X * d, c.Y + vers.Y * d, c.Z + vers.Z * d
		if (math.sqrt(x * x + y * y) - (d0 + (d1 - d0) * i / 2) / 2) * k / -z < RETICULE then return false end
	end
	return true
end
local function orienter(vers) -- un cadre dont le haut est `vers`
	local cote = math.abs(vers.Z) < 0.9 and vers:Cross(Vector3.zAxis).Unit or Vector3.xAxis
	return CFrame.fromMatrix(Vector3.zero, cote, vers, cote:Cross(vers))
end
local function lacher(w, h, t, point, c, vers, d0, d1, vie, portee)
	h.portee = portee or PORTEE
	h.src, h.pos, h.vers, h.sens, h.d0, h.d1, h.ne, h.fin = point, c, vers, orienter(vers), d0, d1, t, t + vie
	h.p.CFrame = workspace.CurrentCamera.CFrame * (h.sens + c * w.ech)
end
-- une bouffée (taille 1 à 3) à la cheminée, sinon à la soupape ; vrai si elle est partie. force : même si une autre vient de partir ;
-- couchee (0 à 1) : la vitesse la couche vers l'arrière du train (inspection, flanc gauche vers soi : vers la droite de l'écran)
local function bouffee(w, taille, t, force, couchee)
	w.souffle = math.max(w.souffle, 1) -- le tirage attise le feu, même si on ne voit pas la vapeur
	local place, camera = w.place, workspace.CurrentCamera
	if not (w.hotes and place and camera) or w.ads > 0.1 or (not force and t - w.derniere < 0.12) then return false end
	local k, x = focale(camera), TAILLES[taille]
	local couche = couchee and Vector3.new(1.1 * couchee, 1, 0).Unit or nil
	local loin = PORTEE * (1 + (couchee or 0))
	for _, point in ipairs({ w.cheminee, w.soupape }) do
		local c = place * point
		for _, vers in ipairs(VERS[couche and "C" or c.X >= 0 and "D" or "G"]) do
			vers = vers == true and couche or vers
			if libre(c, vers, x[1], x[2], loin, k) then
				w.tour = w.tour % N_HOTES + 1
				local h = w.hotes[w.tour]
				if t < h.fin then h.v:Clear() end
				lacher(w, h, t, point, c, vers, x[1], x[2], 0.62, loin)
				h.v.Speed = couchee and couchee > 0.5 and w.vitesses[2] or w.vitesses[1]
				h.v.Size, h.v.Transparency = w.tailles[taille], w.voiles[taille]
				h.v:Emit(t - w.derniere < 0.3 and not couche and math.max(1, x[3] - 1) or x[3]) -- (la précédente est encore là : un voile de moins)
				w.derniere = t
				return true
			end
		end
	end
	return false
end
-- les escarbilles : n éclats sautent des vitres du foyer, sauf si le geste les a amenées trop près du réticule
local function escarbilles(w, n)
	local camera = workspace.CurrentCamera
	if not (w.eBraise and w.place and camera) or w.ads > 0.1 then return end
	local c = w.place * w.dos
	local cote, k = Vector3.new(c.X >= 0 and -0.5 or 0.5, 0.866, 0), focale(camera) -- (la plus mauvaise direction de leur gerbe)
	for i = n > 6 and 2 or 1, 1, -1 do -- (la grande gerbe si elle a la place, sinon la petite)
		if libre(c, cote, 0.05, 0.05, i == 2 and 0.80 or 0.60, k) then
			w.eBraise.Speed = w.elans[i]
			emettre(w.eBraise, n)
			return
		end
	end
end
-- un jet court (moins de 0,2 s : quelques salves) ; vers : repère caméra ; quoi : un nom de JETS
local function jet(w, t, point, vers, n, quoi)
	w.souffle = math.max(w.souffle, 1)
	local camera = workspace.CurrentCamera
	if not (w.jet and w.place and camera) or w.ads > 0.1 then return false end
	local c = w.place * point
	local j = w.jets[quoi or "soupape"]
	if not libre(c, vers, j.x[2], j.x[3], j.x[4], focale(camera)) then return false end
	lacher(w, w.jet, t, point, c, vers, j.x[2], j.x[3], 0.55)
	w.jet.v.Speed, w.jet.v.Size = j.vitesse, j.taille
	w.salves = { t = t, n = n or 2, faites = 0, nb = j.x[5] or 3, pas = j.x[6] or 0.05 }
	return true
end
local function suivreVapeur(w, t)
	local place = w.place
	if not (w.hotes and place) then return end
	local s = w.salves
	if s then
		while s.faites < s.nb and t >= s.t + s.pas * s.faites do
			s.faites += 1
			w.jet.v:Emit(s.n)
		end
		if s.faites >= s.nb then w.salves = nil end
	end
	local camera
	for i = 1, N_HOTES + 2 do
		local h = w.hotes[i] or (i == N_HOTES + 1 and w.jet) or w.anneau
		if t < h.fin then
			camera = camera or workspace.CurrentCamera
			-- d'abord portée par l'arme, puis laissée sur place
			local part = 1 - (t - h.ne) / PORTEE_T
			if part > 0 and w.placePrec then
				local p = h.pos + (place * h.src - w.placePrec * h.src) * part
				if libre(p, h.vers, h.d0, h.d1, h.portee, focale(camera)) then h.pos = p end -- (sinon elle reste où elle est)
			end
			h.p.CFrame = camera.CFrame * (h.sens + h.pos * w.ech)
		end
	end
end
local function effacer(w)
	for i = 1, w.hotes and N_HOTES + 2 or 0 do
		local h = w.hotes[i] or (i == N_HOTES + 1 and w.jet) or w.anneau
		if h.fin > 0 then
			h.v:Clear()
			h.fin = 0
		end
	end
	w.salves = nil
	if w.eBraise then
		w.eBraise:Clear()
		w.eDouille:Clear()
	end
end

---------------------------------------------------------------------------
-- LES RAILS DE LUMIÈRE de l'inspection : deux rails, dix traverses qui défilent dessous. Faits à la première inspection, gardés
---------------------------------------------------------------------------
local VOIE = { z0 = -0.050, z1 = -0.350, y = 0.0164, pas = 0.030, n = 10 } -- (de sous la cabine à 11 cm devant la bouche : on voit où elle va)
local function fabriquerRails(w, vue)
	local r, e = { vu = 0, lu = -1, traverses = {} }, w.S * w.ech
	local function barre(nom, t, couleur)
		local p = O.piece(t * e, CFrame.new(0, -500, 0), couleur, Enum.Material.Neon, nil)
		p.Transparency = 1
		O.ajouterPiece(vue, p, nom)
		return { p = p, nom = nom, tr = 1 }
	end
	for c, x in pairs(COTE) do r[c] = barre("SheriffLastTrainRail_" .. c, Vector3.new(0.0032, 0.0022, VOIE.z0 - VOIE.z1), FEU[4]) r[c].x = x * 0.0178 end
	for i = 1, VOIE.n do r.traverses[i] = barre("SheriffLastTrainTraverse_" .. i, Vector3.new(0.050, 0.0016, 0.0070), FEU[2]) end
	return r
end
local function voile(b, v) -- (jamais sous 0,06 : à peine transparente, une pièce échappe au contour noir de l'arme ; à 0 il reviendrait d'un coup)
	v = math.clamp(1 - 0.94 * v, 0.06, 1)
	if math.abs(v - b.tr) > 0.02 or (v == 1 and b.tr ~= 1) then
		b.tr = v
		b.p.Transparency = v
	end
end
local function poserRails(w, ex, vu, chemin) -- vu 0..1 ; chemin : mètres parcourus par les roues
	local r = w.rails
	if not r or (vu <= 0 and r.vu <= 0) then return end
	r.vu = vu
	local milieu, demi = (VOIE.z0 + VOIE.z1) / 2, (VOIE.z0 - VOIE.z1) / 2
	for c in pairs(COTE) do
		voile(r[c], vu)
		ex[r[c].nom] = CFrame.new(w.pt(Vector3.new(r[c].x, VOIE.y, milieu)))
	end
	local long = VOIE.pas * VOIE.n
	for i, b in ipairs(r.traverses) do
		local z = (i * VOIE.pas + chemin) % long - long / 2 -- (elles filent vers l'arrière)
		voile(b, 0.80 * vu * math.clamp((demi - 0.004 - math.abs(z)) / 0.022, 0, 1))
		ex[b.nom] = CFrame.new(w.pt(Vector3.new(0, VOIE.y - 0.0019, milieu + z)))
	end
end

---------------------------------------------------------------------------
-- PRÉPARATION D'UNE VUE
---------------------------------------------------------------------------
local function preparer(info, vue, etat, t)
	local n = math.clamp(math.floor(tonumber(etat.serie) or 0), 0, 5)
	local w = {
		pistes = {}, faits = {}, barillet = {}, detente = {}, train = { G = {}, D = {} }, file = {},
		angle = 0, a = 0, but = 0, frein = 0.05, vmax = FOUET_V, vitesse = 0, vPiste = 0, lu = 0, levier = 0,
		feu = n, souffle = 0, phase = 0, killT = -99, killRang = 0, derniere = -9, piston = t + 2, ads = 0, modele = vue.modele, vitres = {},
	}
	local attr = vue.attributs or {}
	local function v3(x) return (typeof(x) == "Vector3") and x or nil end
	local vG, vD = v3(attr.AxeRoue_G_1), v3(attr.AxeRoue_D_1)
	w.S = vG and vD and (vD - vG).Magnitude / 0.035 or 8.389
	w.o = (vG or Vector3.new(-0.147, 0.407, -0.982)) - REF * w.S
	w.pt = function(p) return w.o + p * w.S end -- un point du modèle (mètres) dans le repère de l'outil
	w.long = CARTOUCHE * w.S
	local g = vue.axeGrue and etat.centre and etat.centre - vue.axeGrue or Vector3.yAxis
	w.dehors = Vector3.new(g.X, g.Y, 0).Unit -- barillet ouvert : du côté opposé à l'arme
	w.cheminee, w.soupape, w.cylindre, w.dos = w.pt(CHEMINEE), w.pt(SOUPAPE), w.pt(CYLINDRE), w.pt(DOS)
	for nom, piece in pairs(info.pieces) do
		local p = piece.p
		if p then
			local quoi, c, i = string.match(nom, "^(%a+)_([GD])_?(%d?)$")
			if quoi == "Roue" and i ~= "" then
				local r = ROUES[tonumber(i)]
				piece.o0 = piece.o0 or piece.o
				w.train[c]["Roue_" .. i] = { piece = piece, o0 = piece.o0, centre = v3(attr["AxeRoue_" .. c .. "_" .. i]) or w.pt(Vector3.new(COTE[c] * 0.0175, r.y, r.z)) }
			elseif quoi == "Bielle" or quoi == "BielleAv" or quoi == "Coulisse" then
				piece.o0 = piece.o0 or piece.o
				local r, m = ROUES[2], maneton(REPOS[c])
				w.train[c][quoi] = { piece = piece, o0 = piece.o0, centre = w.pt(Vector3.new(COTE[c] * 0.0246, r.y + m.Y, r.z + m.Z)) }
			elseif string.sub(nom, 1, 12) == "Lueur_Foyer_" then
				p.Material = Enum.Material.Neon
				table.insert(w.vitres, p)
			elseif string.sub(nom, 1, 8) == "Barillet" then
				table.insert(w.barillet, nom)
			elseif string.sub(nom, 1, 7) == "Detente" then
				table.insert(w.detente, nom)
			end
		end
	end
	local centre = etat.centre
	w.cartouches = centre and O.chambres(info, centre, "Barillet_Cartouche_") or nil
	if w.cartouches then vue.cartouchesModele = true end -- (ArenaJeu : pas de douilles « génériques » en plus)
	pcall(function()
		local a = info.pieces.Corps_Carcasse.p:FindFirstChildOfClass("SurfaceAppearance")
		a.EmissiveStrength = REFLET[n] -- (en erreur : pas de carte, ou propriété refusée ; la cabine reste comme elle est)
		w.carte, w.reflet = a, REFLET[n]
	end)
	w.poignee = info.pieces.Handle
	local aD, ech = O.repere(info, "SheriffLastTrainDos", w.pt(DOS))
	if aD and vue.modele then
		local e = ech
		w.ech = ech
		fabriquerVapeur(w)
		if LUMIERE[5] > 0 then
			w.lumiere = O.lumiere(aD, FEU[4], 1.4)
			w.lueur = 0
		end
		-- les escarbilles : elles sautent des vitres du foyer (kill, pelletées)
		w.elans = { nombre(1.0 * e, 2.4 * e), nombre(1.4 * e, 3.2 * e) }
		w.eBraise = O.emetteur(aD, {
			Texture = IMG.braise, Color = ColorSequence.new(CREME, FEU[4]), LightEmission = 0.7, Lifetime = nombre(0.30, 0.60), Speed = w.elans[1],
			SpreadAngle = Vector2.new(38, 38), EmissionDirection = Enum.NormalId.Top, Acceleration = Vector3.new(0.8 * e, -2.2 * e, 0), Drag = 2, Rotation = nombre(0, 360),
			RotSpeed = nombre(-200, 200), Size = suite(0, 0.10 * e, 0.6, 0.08 * e, 1, 0), Transparency = suite(0, 0, 0.7, 0.15, 1, 1),
		})
		-- les étincelles du freinage, sous les deux grandes roues gauches
		w.eFrein = {}
		for i, p in ipairs(FREIN) do
			w.eFrein[i] = O.emetteur(O.repere(info, "SheriffLastTrainFrein" .. i, w.pt(p)), {
				Texture = IMG.braise, Color = ColorSequence.new(CREME, FEU[4]), LightEmission = 0.8, Lifetime = nombre(0.14, 0.30), Speed = nombre(1.6 * e, 3.4 * e),
				SpreadAngle = Vector2.new(24, 24), EmissionDirection = Enum.NormalId.Back, Acceleration = Vector3.new(0, 2.0 * e, 0), Drag = 3, Rotation = nombre(0, 360),
				Size = suite(0, 0.19 * e, 1, 0.03 * e), Transparency = suite(0, 0, 0.7, 0.15, 1, 1),
			})
		end
		-- la fumée des douilles chaudes
		w.aDouille = O.repere(info, "SheriffLastTrainDouille", centre or w.pt(Vector3.new(0, 0.0465, -0.0185)))
		w.eDouille = O.emetteur(w.aDouille, {
			Texture = IMG.vapeur, Color = ColorSequence.new(FUMEE), LightEmission = 0, LightInfluence = 0.7, Lifetime = nombre(0.35, 0.55), Speed = nombre(0.2 * e, 0.6 * e),
			SpreadAngle = Vector2.new(30, 30), EmissionDirection = Enum.NormalId.Top, Drag = 2, Rotation = nombre(0, 360), RotSpeed = nombre(-60, 60),
			Size = suite(0, 0.08 * e, 1, 0.26 * e), Transparency = suite(0, 0.55, 0.4, 0.7, 1, 1),
		})
		M.chauffer(0.25)
	end
	if (etat.tir or 0) < (etat.sortie or 0) then w.faits.tir, w.faits.ecTir = etat.tir, etat.tir end -- (coup parti avant cette sortie : déjà entendu)
	info.premium = w
	return w
end

-- rangée, morte, autre arme : plus un son d'animation, plus une bouffée (les pièces partent avec la vue)
function M.nettoyer(info)
	local w = info and info.premium
	if not w then return end
	for _, cle in ipairs({ "recharge", "inspect", "sortie", "attenteSoupape", "attenteGare" }) do B.arreter(w, cle) end
	effacer(w)
	w.file = {}
end

-- KILL : coup de fouet des roues, le foyer prend un cran, les bouffées aux temps du son
function M.kill(info, rang)
	local w = info and info.premium
	if not w then return end
	w.killT = os.clock()
	w.killRang = math.max(1, math.floor(tonumber(rang) or 1))
end

---------------------------------------------------------------------------
-- LE FOYER : v = nombre de crans (0..5), k = son battement (jamais au-dessus de sa couleur : il blanchirait)
---------------------------------------------------------------------------
local function rejoint(v, cible, tau, pas, dt) -- rejoint la cible en douceur et y arrive pour de bon
	local d = (cible - v) * (1 - math.exp(-dt / tau))
	if math.abs(d) < pas * dt then d = math.sign(cible - v) * math.min(pas * dt, math.abs(cible - v)) end
	return v + d
end
local function eclairer(w, v, k)
	v = math.clamp(v, 0, 5)
	local i = math.min(4, math.floor(v))
	local c = FEU[i]:Lerp(FEU[i + 1], v - i)
	local r, g, b = math.floor(c.R * k * 255 + 0.5), math.floor(c.G * k * 255 + 0.5), math.floor(c.B * k * 255 + 0.5)
	if r == w.r and g == w.g and b == w.b then return end
	w.r, w.g, w.b = r, g, b
	c = Color3.new(r / 255, g / 255, b / 255) -- (new, pas fromRGB : la teinte est déjà celle de la couleur du skin)
	for _, p in ipairs(w.vitres) do p.Color = c end
	if w.carte then -- (par pas de 0,05 : on n'y touche presque jamais)
		local x = math.floor((REFLET[i] + (REFLET[i + 1] - REFLET[i]) * (v - i)) * 20 + 0.5) / 20
		if x ~= w.reflet then
			w.reflet = x
			w.carte.EmissiveStrength = x
		end
	end
	if w.lumiere then
		local x = math.floor((LUMIERE[i] + (LUMIERE[i + 1] - LUMIERE[i]) * (v - i)) * k * (1 + 0.5 * math.min(w.souffle, 2) * (1 - w.ads)) * 25 + 0.5) / 25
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
	w.tPrec = t
	local ads = etat.ads or 0
	M.enVisee = ads > 0.5
	local ex = {}
	local rang = math.max(0, math.floor(tonumber(etat.serie) or 0))
	local serie = math.min(rang, 5)
	local s = etat.sortie and (t - etat.sortie) or 99
	local dtTir = t - (etat.tir or -99)
	if M.videT and math.abs((etat.tir or -99) - M.videT) < 0.1 then dtTir = 99 end -- (clic à vide : pas un tir)
	-- où est l'arme (repère caméra, avant l'échelle de la vue) : sa place à l'image d'avant
	w.placePrec = w.place
	w.place = w.poignee and w.poignee.dernier and w.poignee.dernier * w.poignee.o:Inverse() or nil
	if ads > 0.1 and w.ads <= 0.1 then effacer(w) end -- on vise : l'air est net
	w.ads = ads

	-- ce qui joue : la piste des roues, le foyer voulu (crans), à quelle vitesse il y va, le levier (nil = celui du jeu)
	local piste, pisteT, pisteRef
	local feu, tau, levier = serie, serie > w.feu and 0.08 or 0.35, nil

	-- SORTIE ------------------------------------------------------------------
	if s >= 0 and s < 0.7 and unique(w, "sortie", etat.sortie) then B.anim(w, "sortie", vol, 1, 1.8) end
	if s >= 0 and s < 0.85 and not etat.recharge and not etat.inspect then
		piste, pisteT, pisteRef = SORTIE.roues, s, etat.sortie
		if s >= SORTIE.choc and unique(w, "choc", etat.sortie) then w.souffle = 1.6 end
		if s >= SORTIE.bouffee and unique(w, "bouffeeSortie", etat.sortie) then bouffee(w, 2, t) end
		if (etat.tir or -99) < etat.sortie then levier = LEVIER.arme * outBack(seg(s, SORTIE.levier - 0.038, SORTIE.levier + 0.042), 1.1) end
	end

	-- TIR : la détonation d'abord, nette ; la fonte et la mécanique dessous. Un quart de tour (plus d'élan à 4 et 5 kills), le foyer flambe
	if dtTir >= 0 and dtTir < 0.3 and unique(w, "tir", etat.tir) then
		if not Tirs.jouer("LastTrain", vol) then -- son tir à lui ; sinon (pas encore chargé) l'ancien
			if B.pret(M.SONS.tir) then B.jouer(M.SONS.tir, VOL.tir * vol, 0.98 + math.random() * 0.04, 2) end
			if B.pret(M.SONS.tirCouche) then B.jouer(M.SONS.tirCouche, VOL.tirCouche * vol, 0.97 + math.random() * 0.06, 1.5) end
		end
		if B.pret(M.SONS.tirMeca) then B.jouer(M.SONS.tirMeca, VOL.tirMeca * vol, 1, 1) end
		elan(w, PAR_BALLE[serie], w.but - w.a > 100 and math.max(w.frein, 0.10) or 0.035 + 0.02 * (PAR_BALLE[serie] - 1), 1900)
		w.souffle = 1.1
		bouffee(w, 1, t)
	end

	-- KILL --------------------------------------------------------------------
	if w.killT > 0 and unique(w, "kill", w.killT) then
		local n = math.min(w.killRang, 5)
		elan(w, FOUET[n][1], FOUET[n][2], FOUET_V)
		w.souffle = 1 + 0.25 * n
		w.file = {}
		for i, b in ipairs(BOUFFEES[n]) do w.file[i] = { t = w.killT + b[1], fin = w.killT + b[1] + 1.2, taille = b[2], sifflet = b[3] } end
		w.braises = BRAISES[n]
		w.piston = t + 3
	end
	-- (tué en visée : la vapeur est retenue, elle part quand on baisse l'arme, si c'est dans la seconde)
	while w.file[1] and (t >= w.file[1].fin or (t >= w.file[1].t and ads <= 0.1)) do
		local b = table.remove(w.file, 1)
		if t < b.fin then
			if not (b.sifflet and w.soupape and jet(w, t, w.soupape, Vector3.new(0.17, 0.985, 0).Unit, 2, "sifflet")) then bouffee(w, b.taille, t, true) end
			if w.braises and w.braises > 0 then
				escarbilles(w, w.braises)
				w.braises = 0
			end
		end
	end

	-- RECHARGE ----------------------------------------------------------------
	local pR, tR
	if etat.recharge then
		local duree = etat.rechargeDuree or 2
		pR = math.clamp((t - etat.recharge) / duree, 0, 1)
		tR = pR * 2
		if pR < 1 and unique(w, "recharge", etat.recharge) then B.anim(w, "recharge", vol, 2 / duree, duree + 0.8) end
		piste, pisteT, pisteRef = RTEMPS.roues, tR, etat.recharge
		-- le foyer : il baisse, six pelletées le ravivent (un cran chacune), la porte CLAQUE et coupe le feu net, puis les deux « tchouf »
		if tR < RTEMPS.loquet then
			tau = 0.3
		elseif tR < RTEMPS.pelletee then
			feu, tau = 0, 0.12
		elseif tR < RTEMPS.clac then
			local k = math.floor((tR - RTEMPS.pelletee) / RTEMPS.pas + 1e-6) + 1
			feu, tau = math.min(k, 6) * 5 / 6, 0.03
			if unique(w, "pelletee", etat.recharge + k) then
				w.souffle = 0.9
				escarbilles(w, 1)
			end
		else
			tau = 0.05
			for i, m in ipairs(RTEMPS.tchouf) do
				if tR >= m and tR < m + 0.3 and unique(w, "tchouf" .. i, etat.recharge) then bouffee(w, 2, t, true) end
			end
		end
		levier = LEVIER.arme * (1 - doux(seg(tR, 0.06, 0.22)) + outBack(seg(tR, RTEMPS.levier - 0.038, RTEMPS.levier + 0.042), 1.1))
	elseif w.faits.recharge then
		w.faits.recharge = nil
		B.arreter(w, "recharge")
	end

	-- INSPECTION --------------------------------------------------------------
	local ti = etat.inspect and (t - etat.inspect) * (INSP.duree / (etat.inspectDuree or INSP.duree)) or nil
	local railsVus = 0
	if ti then
		local duree = etat.inspectDuree or INSP.duree
		if ti >= 0 and unique(w, "inspect", etat.inspect) then B.anim(w, "inspect", vol, INSP.duree / duree, duree + 0.8) end
		piste, pisteT, pisteRef = INSP.roues, ti, etat.inspect
		if ti >= INSP.rails - 0.01 and ti < INSP.arret + 0.1 then
			w.rails = w.rails or (w.ech and fabriquerRails(w, vue)) or nil
			railsVus = seg(ti, INSP.rails - 0.01, INSP.rails + 0.09) * (1 - doux(seg(ti, INSP.frein + 0.12, INSP.arret + 0.05)))
			railsVus *= 1 + 0.5 * pic(ti - INSP.rails, 0.03, 0.2) -- (ils s'allument d'un coup)
		end
		for i, m in ipairs(INSP.tchouf) do
			if ti >= m and ti < m + 0.2 and unique(w, "tchouf" .. i, etat.inspect) then bouffee(w, 3, t, true, (i - 1) * 0.16) end
		end
		for i, m in ipairs(INSP.regime) do
			if ti >= m and ti < m + 0.1 and unique(w, "regime" .. i, etat.inspect) then bouffee(w, 2, t, true, 0.75 + 0.05 * i) end
		end
		if ti >= INSP.rails and ti < INSP.arret then
			local allure = seg(ti, INSP.tchouf[1], INSP.tchouf[5])
			feu = math.max(serie, 1.5 + 3.5 * allure * (1 - seg(ti, INSP.frein, INSP.arret)))
			tau = 0.10
		end
		for i = 1, 5 do
			local m = INSP.frein + 0.065 * (i - 1)
			if ti >= m and ti < m + 0.1 and unique(w, "frein" .. i, etat.inspect) and w.eFrein then
				emettre(w.eFrein[1], i < 4 and 4 or 2)
				emettre(w.eFrein[2], i < 4 and 4 or 2)
			end
		end
		-- le levier : le pouce le laisse descendre, puis le tire à fond ; la purge du cylindre droit crache
		if ti > 3.2 then
			levier = LEVIER.arme * (1 - doux(seg(ti, INSP.paume + 0.03, INSP.levier - 0.08))) + LEVIER.fond * in2(seg(ti, INSP.levier - 0.07, INSP.levier))
				- (LEVIER.fond - LEVIER.arme) * doux(seg(ti, INSP.levier + 0.25, INSP.levier + 0.45))
		end
		if ti >= INSP.jet and ti < INSP.jet + 0.2 and w.place and unique(w, "jet", etat.inspect) then
			local d = w.place:VectorToWorldSpace(Vector3.new(0.92, -0.38, 0))
			d = Vector3.new(d.X, d.Y, 0)
			jet(w, t, w.cylindre, d.Magnitude > 0.1 and d.Unit or Vector3.xAxis, 4, "purge")
		end
	elseif w.faits.inspect then
		w.faits.inspect = nil
		B.arreter(w, "inspect")
	end
	if not ti and w.rails then railsVus = math.max(0, math.min(1, w.rails.vu) - dt / 0.10) end -- (coupée : ils s'éteignent en 0,1 s)

	-- ATTENTES ----------------------------------------------------------------
	local geste = etat.gesteDebut and etat.geste or nil
	local cle = (geste == M.ATTENTES[1] and "attenteSoupape") or (geste == M.ATTENTES[2] and "attenteGare") or nil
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
	local gA = cle and (t - etat.gesteDebut) or nil
	if cle == "attenteSoupape" then
		-- la pression monte, PSCHIT, tout retombe
		if gA < SOUP.pschit then
			feu, tau = serie + 2.2 * doux(seg(gA, SOUP.monte, SOUP.pschit)), 0.08
		elseif gA < SOUP.retombe then
			feu, tau = math.max(serie - 1, 0), 0.10
			if unique(w, "pschit", etat.gesteDebut) and w.soupape then
				jet(w, t, w.soupape, Vector3.new(0.78, 0.626, 0), 3)
				w.souffle = 0
			end
		end
	elseif cle == "attenteGare" then
		piste, pisteT, pisteRef = GARE.roues, gA, etat.gesteDebut
		if gA >= GARE.anneau and gA < GARE.anneau + 0.2 and w.anneau and w.place and unique(w, "anneau", etat.gesteDebut) then
			w.souffle = 1
			local camera = workspace.CurrentCamera
			local c, vers = w.place * w.cheminee, w.place:VectorToWorldSpace(Vector3.yAxis)
			if camera and ads <= 0.1 and libre(c, vers, 0.12, 0.62, 0.52, focale(camera)) then
				lacher(w, w.anneau, t, w.cheminee, c, vers, 0.12, 0.62, 1.02)
				w.anneau.v:Emit(1)
			end
		end
	end

	-- AU REPOS, sous pression : un coup de piston de temps en temps (jamais en visée) --------------
	local coup = PISTON[serie]
	if not coup or ads > 0.1 or piste or cle or t - w.killT < 2.5 or dtTir < 1 then
		w.piston = math.max(w.piston, t + (coup and coup[1] * 0.6 or 1))
	elseif t >= w.piston then
		w.piston = t + coup[1]
		elan(w, coup[2], 0.10 + 0.05 * coup[2], FOUET_V)
		w.souffle = math.max(w.souffle, 0.7)
		if coup[3] then bouffee(w, coup[3], t) end
	end
	if CONTINU and not piste and ads < 0.5 then w.but += CADENCE[serie] * 360 * dt end

	-- LES ROUES, LA VAPEUR, LES RAILS -----------------------------------------
	rouler(w, dt, piste, pisteT, pisteRef)
	suivreVapeur(w, t)
	poserRails(w, ex, railsVus, math.rad(w.a) * R_ROUE)

	-- LE FOYER ----------------------------------------------------------------
	if feu < w.feu and feu == serie and not pR then
		w.feu = math.max(feu, w.feu - CHUTE * dt) -- il retombe à pas égaux (à la mort : de 5 à 0 en 1,2 s)
	else
		w.feu = rejoint(w.feu, feu, tau, 0.6, dt)
	end
	w.souffle = w.souffle * math.exp(-dt / 0.12)
	w.phase += math.max(CADENCE[5] * 360, math.abs(w.vitesse)) * dt
	local bat = 1 - math.clamp(w.feu - 4, 0, 1) * (1 - math.min(0.6 * w.souffle, 1)) * 0.10 * (1 - math.cos(math.rad(w.phase))) * (1 - ads)
	-- (en visée les deux vitres du dos sont juste sous la mire : deux crans de moins, rien n'y bat)
	eclairer(w, (w.feu + 0.9 * w.souffle * (1 - 0.7 * ads)) * (1 - 0.45 * ads), bat)

	-- LE LEVIER (le chien) : le jeu l'abat et le réarme ; ici, ses moments à lui (sortie, recharge, inspection)
	if vue.axeChien then
		local d = 0
		if levier then
			d = levier - (vue.chien or 0)
		elseif dtTir > 0.1 then
			d = math.sign(w.levier) * math.max(0, math.abs(w.levier) - 6 * dt) -- (geste coupé : il rejoint sa place en moins de 0,1 s)
		end
		w.levier = d
		if math.abs(d) > 1e-4 then ex.Chien = autour(vue.axeChien, CFrame.Angles(d, 0, 0)) end
	end

	-- LE BARILLET ET SES CARTOUCHES --------------------------------------------
	local C = etat.centre
	if C then
		local cfBar = autour(C, CFrame.Angles(0, 0, O.barillet(w, etat, t)))
		for _, nom in ipairs(w.barillet) do ex[nom] = cfBar end
		if w.cartouches then
			local bas -- la verticale, vue du barillet ouvert : les douilles tombent pour de vrai
			for k = 0, 5 do
				local tiree, r = O.tiree(w, etat, k)
				local ch = w.cartouches[k]
				local tr, decal, tourne = tiree and 1 or 0, nil, nil
				if pR and pR >= RECH.ejection then
					local cale = RTEMPS.pelletee + RTEMPS.pas * r
					local part = DOUILLES[r + 1]
					if tR < part then
						tr = 0
					elseif tR < part + 0.30 then
						-- une douille glisse TOUTE ENTIÈRE hors de sa chambre (0,12 s), puis bascule vers l'extérieur et tombe, fumante
						local u, libreDepuis = math.min((tR - part) / 0.12, 1), math.max(0, tR - part - 0.12)
						if not bas then
							local R = (w.place or CFrame.identity) * (vue.bascule or CFrame.identity) * cfBar
							bas = R:VectorToObjectSpace(Vector3.new(0, -1, 0))
						end
						decal = Vector3.new(0, 0, w.long * (1.04 * (0.55 * u + 0.45 * u * u) + 3.5 * libreDepuis)) + bas * (12 * libreDepuis ^ 2) + ch.radial * (0.5 * libreDepuis)
						tourne = CFrame.fromAxisAngle(Vector3.zAxis:Cross(ch.radial).Unit, 5 * libreDepuis)
						tr = seg(tR - part, 0.24, 0.30)
						if unique(w, "douille" .. r, etat.recharge) and w.eDouille then
							w.aDouille.Position = ((vue.bascule or CFrame.identity) * cfBar * (ch.c0 + Vector3.new(0, 0, ch.r * 1.6))) * w.ech
							emettre(w.eDouille, 1)
						end
					elseif tR < cale - 0.11 then
						tr = 1
					elseif tR < cale then
						-- une cartouche = une pelletée : elle arrive de l'arrière, un peu par-dessus, s'aligne, et s'enfonce d'un coup
						local u = (tR - (cale - 0.11)) / 0.11
						local recul = 1.35 * (1 - in2(u)) -- (en longueurs de cartouche : au-dessus de 1, elle est encore dehors)
						local biais = math.max(0, recul - 1.02) / 0.33
						decal = Vector3.new(0, 0, w.long * recul) + w.dehors * (0.10 * biais)
						tourne = CFrame.fromAxisAngle(Vector3.zAxis:Cross(w.dehors).Unit, 0.35 * biais)
						tr = 1 - seg(u, 0, 0.25)
					else
						tr = 0
					end
				end
				if math.abs(ch.piece.p.Transparency - tr) > 0.01 then ch.piece.p.Transparency = tr end
				if decal then ex[ch.piece.nom] = cfBar * CFrame.new(ch.c0 + decal) * tourne * CFrame.new(-ch.c0) end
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
-- RECHARGE (2 s) : « on charge la chaudière ». Le geste de toute l'arme est celui des autres Sheriffs premium (rien à y changer) :
--   0,10 le barillet bascule, le foyer baisse ; 0,36 -> 0,60 les douilles tombent, fumantes ; 0,80 -> 1,30 six cartouches, six pelletées ;
--   1,36 CLAC, la porte coupe le feu ; 1,42 et 1,60 deux « tchouf », un tour de roues ; 1,80 le levier s'arme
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
-- TIR : une gerbe de foyer, orange et crème, trois escarbilles ; tout a disparu en 0,3 s. Rien n'est créé pendant un tir : une réserve de
-- bouches à feu, faite avec la vue, sert à tour de rôle (une autre, pour les armes des autres joueurs, au premier de leurs tirs)
---------------------------------------------------------------------------
local RESERVE = {}
local DOSSIER = "SheriffLastTrainTirs"
local function bouche(k)
	local p = O.hote(CFrame.new(0, -500, 0), Vector3.one * 0.05, nil)
	p.Name = "SheriffLastTrainTir"
	local b = { p = p }
	b.eclair = O.emetteur(p, {
		Texture = IMG.eclair, Color = ColorSequence.new(CREME, FEU[5]), LightEmission = 0.55, Lifetime = nombre(0.07, 0.09), Speed = nombre(0.5 * k, 0.5 * k),
		EmissionDirection = Enum.NormalId.Front, Rotation = nombre(0, 360), RotSpeed = nombre(-90, 90), Transparency = suite(0, 0.05, 0.4, 0.3, 1, 1),
	})
	b.flamme = O.emetteur(p, {
		Texture = IMG.flamme, Color = ColorSequence.new(FEU[5], FEU[3]), LightEmission = 0.6, Lifetime = nombre(0.09, 0.13), Speed = nombre(1.5 * k, 3 * k),
		EmissionDirection = Enum.NormalId.Front, SpreadAngle = Vector2.new(20, 20), Rotation = nombre(-40, 40), Transparency = suite(0, 0.2, 0.5, 0.35, 1, 1),
	})
	b.lueur = O.emetteur(p, {
		Texture = IMG.lueur, Color = ColorSequence.new(CREME, FEU[4]), LightEmission = 0.6, Lifetime = nombre(0.06, 0.06), Speed = nombre(0, 0), Transparency = suite(0, 0.35, 1, 1),
	})
	b.braise = O.emetteur(p, {
		Texture = IMG.braise, Color = ColorSequence.new(CREME, FEU[4]), LightEmission = 0.6, Lifetime = nombre(0.18, 0.32), Speed = nombre(7 * k, 14 * k),
		EmissionDirection = Enum.NormalId.Front, SpreadAngle = Vector2.new(30, 30), Acceleration = Vector3.new(0, -9 * k, 0), Drag = 5, Rotation = nombre(0, 360),
		Size = suite(0, 0.17 * k, 1, 0), Transparency = suite(0, 0, 0.7, 0.2, 1, 1),
	})
	b.souffle = O.emetteur(p, { -- un souffle de vapeur, très léger : il ne cache jamais la cible
		Texture = IMG.vapeur, Color = ColorSequence.new(VAPEUR), LightEmission = 0, LightInfluence = 0.7, Lifetime = nombre(0.22, 0.32), Speed = nombre(1.5 * k, 3 * k),
		EmissionDirection = Enum.NormalId.Top, SpreadAngle = Vector2.new(40, 40), Drag = 3, Rotation = nombre(0, 360),
		Size = suite(0, 0.3 * k, 1, 0.9 * k), Transparency = suite(0, 0.78, 0.4, 0.84, 1, 1),
	})
	b.tailles = {}
	for i, g in ipairs({ 1, 0.55 }) do -- en visée la bouche est juste sous la cible : tout est plus petit
		b.tailles[i] = { eclair = suite(0, 0.8 * k * g, 0.4, 1.45 * k * g, 1, 1.6 * k * g), flamme = suite(0, 0.35 * k * g, 0.5, 0.62 * k * g, 1, 0.2 * k * g),
			lueur = suite(0, 0.6 * k * g, 1, 0.95 * k * g) }
	end
	b.lumiere = O.lumiere(p, FEU[5], 9 * math.max(k, 0.4))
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
	b.flamme:Emit(2)
	b.lueur:Emit(1)
	if not vise then
		b.braise:Emit(3)
		b.souffle:Emit(1)
	end
	b.lumiere.Brightness = 2.6
	b.eteint:Play()
end
-- tir d'un AUTRE joueur : la couche de fonte en 3D au bout de son canon
function M.tirDistant(position, volume)
	return B.distant("tirCouche", position, 0.55 * (volume or 0.8))
end

return M
