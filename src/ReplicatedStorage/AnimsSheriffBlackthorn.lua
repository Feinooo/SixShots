--[[
	SIX SHOTS — « BLACKTHORN », le SHERIFF (revolver EPIC, id Blackthorn, 2027-01-02) : tout ce qui bouge et tout ce qui sonne.
	ModuleScript « AnimsSheriffBlackthorn » dans ReplicatedStorage, branché par SkinsPremium (interface décrite là-bas). Jumeau du couteau Bowie
	(AnimsBlackthorn) : mêmes étincelles de meule, même biseau qui rougit. Direction artistique : docs/skins_v3/DIRECTION_ARTISTIQUE.md §2 ; modèle et
	pivots : blender/skins_v3/blackthorn/sheriff/fiche.json ; moments : docs/skins_v3/gestes/blackthorn/sheriff/contacts.json (changer les deux ensemble).

	Son idée : le couteau de survie devenu revolver. Le canon est la grande lame ; dessous, couchée dans sa fente, la même en petit : LA BAÏONNETTE.
	  - ELLE CLAQUE (Baionnette) : 0 degré = couchée sous le canon, la pointe vers la garde ; 185,6 = ouverte à fond, droit devant, sous la bouche. Un
	    coup de poignet la lance, elle part lentement, explose au milieu et s'arrête NET sur sa butée, avec un petit rebond. Jamais une rotation
	    régulière, jamais sous 0 ni au-delà de 185,6. Un geste coupé : elle se couche en 0,10 s ;
	  - EN VISÉE elle est TOUJOURS couchée : son angle est multiplié par 0 bien avant que l'arme soit en ligne ;
	  - LA MEULE (kills) : un point chaud court sur le fil du canon, de la garde à la bouche, et jette des étincelles ; plus long et plus fourni à
	    chaque kill de la série ; la baïonnette tombe de plus en plus bas et se recouche d'un CLAC. À 5 et plus, les deux biseaux rougissent une seconde.
	Règles du user : main droite SEULE, l'arme ne quitte jamais la main, rien ne joue au ralenti. Purement cosmétique : on tire dès 0,40 s comme avec les
	autres Sheriffs (`bloque`), même trajet de la main jusque-là, même recharge, même recul. EPIC : pas de finisher spécial à 5 kills.
	Les tables marquées « écrit par gestes.py » viennent de docs/skins_v3/gestes/blackthorn/sheriff/banc/gestes.py : changer là-bas, pas ici.
]]
local M = {}
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local Color3 = require(ReplicatedStorage:WaitForChild("CouleursSkins")).pour(script) -- couleurs à 10 Robux : voir CouleursSkins
local TweenService = game:GetService("TweenService")
local O = require(ReplicatedStorage:WaitForChild("OutilsPremium"))
local Tirs = require(ReplicatedStorage:WaitForChild("TirsSkins")) -- le tir de chaque skin (ST_Tir)
local seg, in2, doux, outBack, cloche, autour = O.seg, O.in2, O.doux, O.outBack, O.cloche, O.autour
local nombre, suite, unique, emettre = O.nombre, O.suite, O.unique, O.emettre

---------------------------------------------------------------------------
-- SONS (faits maison, identifiants à poser par le pilote ; à 0 : des bruits du jeu aux mêmes moments) et IMAGES (déjà en ligne)
---------------------------------------------------------------------------
M.SONS = {
	tir = "rbxassetid://128598607431847", -- détonation commune des premium : seulement si TirsSkins ne joue pas ST_Tir
	tirMeca = "rbxassetid://120996108557711",  -- ST_Tir_Meca (0,20 s)
	vide = "rbxassetid://138577099559824",     -- ST_Vide (0,32 s)
	sortie = "rbxassetid://134234440362835",   -- ST_Sortie (0,60 s)
	recharge = "rbxassetid://111887278107156", -- ST_Recharge (2,00 s)
	inspect = "rbxassetid://134954172530447",  -- ST_Inspect (2,80 s)
	attenteA = "rbxassetid://101910692257606", -- ST_Attente_A (1,20 s)
	attenteB = "rbxassetid://131604638507335", -- ST_Attente_B (1,20 s)
	kills = {
		"rbxassetid://138972032484579", -- ST_Kill_1
		"rbxassetid://91050898443329", -- ST_Kill_2
		"rbxassetid://113570956756247", -- ST_Kill_3
		"rbxassetid://111840374539147", -- ST_Kill_4
		"rbxassetid://102637827184471", -- ST_Kill_5
	},
}
local VOL = { tir = 3.0, tirMeca = 1.0, vide = 0.6, sortie = 0.95, recharge = 1.0, inspect = 0.95, attenteA = 0.75, attenteB = 1.0, kill = 1.25 }
local P = O.PSE
local B = O.banque("SheriffBlackthorn", M.SONS, VOL, {
	vide = { { 0, P.CLIC, 0.6, 0.95, 0.2 } },
	sortie = { { 0.08, P.WHOOSH, 0.25, 1.1, 0.2 }, { 0.20, P.CLAC, 0.4, 1.15, 0.2 }, { 0.40, P.CLUNK, 0.5, 1.0, 0.25 }, { 0.50, P.CLAC, 0.45, 1.0, 0.2 },
		{ 0.54, P.CLIC, 0.35, 1, 0.15 } },
	recharge = { { 0.10, P.CLAC, 0.45, 1.05, 0.3 }, { 0.80, P.CLIC, 0.35, 0.85, 0.12 }, { 0.90, P.CLIC, 0.35, 0.9, 0.12 }, { 1.00, P.CLIC, 0.35, 0.95, 0.12 },
		{ 1.10, P.CLIC, 0.35, 1.0, 0.12 }, { 1.20, P.CLIC, 0.35, 1.05, 0.12 }, { 1.30, P.CLIC, 0.35, 1.1, 0.12 }, { 1.36, P.CLUNK, 0.55, 0.95, 0.3 },
		{ 1.50, P.CLAC, 0.4, 1.15, 0.2 }, { 1.70, P.CLAC, 0.45, 1.0, 0.2 }, { 1.80, P.CLIC, 0.35, 1, 0.15 } },
	inspect = { { 0.44, P.CLAC, 0.4, 1.1, 0.2 }, { 1.52, P.CLIC, 0.3, 1, 0.12 }, { 2.26, P.CLAC, 0.45, 1.0, 0.25 }, { 2.50, P.CLUNK, 0.35, 1, 0.25 } },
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
	eclat = "rbxasset://textures/particles/sparkles_main.dds",
	fumee = "rbxassetid://75562094751698",   -- PI_Fumee : les douilles chaudes, le souffle du tir
	eclair = "rbxassetid://131552552266718", flamme = "rbxassetid://77684785687958", lueur = "rbxassetid://116346130098554",
}
local IMG = M.IMAGES

-- les teintes repères (leur rôle : NOTES.md) ; les trois premières sont celles de la meule du couteau
local BLANC_CHAUD = Color3.fromRGB(255, 236, 190) -- le point chaud, le coeur du tir
local ORANGE = Color3.fromRGB(255, 158, 62)       -- l'étincelle, la flamme du tir, la traînée de la balle
local BRAISE = Color3.fromRGB(226, 84, 30)        -- l'étincelle qui meurt
local ACIER = Color3.fromRGB(236, 240, 244)       -- la lumière qui file sur un biseau
local FUMEE = Color3.fromRGB(206, 200, 188)       -- les douilles chaudes, le souffle du tir
M.TRAINEE = ORANGE

---------------------------------------------------------------------------
-- GÉOMÉTRIE (fiche.json, en mètres ; axes de Roblox : X droite, Y haut, -Z la bouche = (-x, z, y) de Blender)
---------------------------------------------------------------------------
local PIVOT = Vector3.new(0, 0.0295, -0.184)  -- Marqueur_AxeBaionnette
local CENTRE = Vector3.new(0, 0.0465, -0.0185) -- Marqueur_Centre
local OUVERTE = 185.6                          -- (degrés) ouverte à fond
local CARTOUCHE = 0.0447                       -- sa longueur
local INDEX = Vector3.new(0, 0.24, -0.33)      -- (repère de l'outil) le doigt dans le pontet : celui d'ArenaJeu
local BUTEE = Vector3.new(0, 0.0390, -0.0840)  -- là où la pointe couchée claque, près de la garde
-- le fil du canon, de la garde vers la bouche : le chemin de la meule
local FIL = { Vector3.new(0, 0.0424, -0.0720), Vector3.new(0, 0.0409, -0.1000), Vector3.new(0, 0.0381, -0.1300), Vector3.new(0, 0.0341, -0.1600),
	Vector3.new(0, 0.0324, -0.1840), Vector3.new(0, 0.0368, -0.2050), Vector3.new(0, 0.0449, -0.2200), Vector3.new(0, 0.0510, -0.2270) }
-- la lumière d'un biseau : 4 points de contrôle (le grand biseau du canon ; le fil de la baïonnette COUCHÉE, du pivot à la pointe)
local LUMIERE_CANON = { Vector3.new(-0.0062, 0.0470, -0.0740), Vector3.new(-0.0062, 0.0440, -0.1250), Vector3.new(-0.0062, 0.0340, -0.1950), Vector3.new(-0.0040, 0.0620, -0.2290) }
local LUMIERE_LAME = { Vector3.new(0, 0.0420, -0.1640), Vector3.new(0, 0.0450, -0.1400), Vector3.new(0, 0.0470, -0.1050), Vector3.new(0, 0.0409, -0.0796) }

---------------------------------------------------------------------------
-- MOMENTS (s depuis le début du geste ; recharge : s sur 2,00) = contacts.json
---------------------------------------------------------------------------
-- la baïonnette : { départ, sommet de la vitesse, « clac », angle d'arrivée }
local SORTIE = { duree = 0.60, chien = 0.540, lames = { { 0.170, 0.245, 0.300, OUVERTE }, { 0.395, 0.460, 0.500, 0 } }, clacs = { { 0.300, 3 }, { 0.500, 3 } } }
local RECH = { ejection = 0.18, cache = 0.30, chargement = 0.40, pas = 0.05, ferme = 0.68, pret = 0.94 } -- (fractions, comme les autres)
local DOUILLES = { 0.360, 0.402, 0.449, 0.496, 0.551, 0.600 }
local RTEMPS = { cartouche = 0.800, pas = 0.100, ferme = 1.360, chien = 1.800,
	lames = { { 1.370, 1.450, 1.500, OUVERTE }, { 1.585, 1.655, 1.700, 0 } }, clacs = { { 1.500, 2 }, { 1.700, 3 } } } -- le barillet se ferme, le choc la lance, le poignet la recouche
--<INSP écrit par gestes.py>
-- lumiere : elle file sur le grand biseau du canon ; lumiereLame : sur le fil de la baïonnette ; barillet : ses six crans
local INSP = { duree = 2.8, lumiere = { 0.480, 0.720 }, lumiereLame = { 1.020, 1.260 }, barillet = { 1.580, 1.625, 1.680, 1.750, 1.840, 1.960 },
	lames = { { 0.270, 0.375, 0.440, OUVERTE }, { 2.030, 2.180, 2.260, 0 } }, clacs = { { 0.440, 4 }, { 2.260, 5 } } }
-- le tour autour de l'index, arrêté net dans la paume ; son plan est penché : le canon passe à côté du poignet, jamais dedans
local ATT_A = { tour = { part = 0.200, sommet = 0.400, fin = 0.600, penche = -45 }, lames = { { 0.300, 0.400, 0.470, OUVERTE }, { 0.620, 0.710, 0.770, 0 } }, clacs = { { 0.470, 3 }, { 0.770, 3 } } }
local ATT_B = { crans = { 0.240, 0.330, 0.420, 0.510 }, lumiereLame = { 0.540, 0.760 }, lames = { { 0.780, 0.880, 0.940, 0 } }, clacs = { { 0.940, 4 } } }
--</INSP>
-- les crans de la baïonnette (attente B) : un cliquet, quatre dents
local CRAN = 0.040 -- (s) le temps d'un cran

---------------------------------------------------------------------------
-- LA SÉRIE (kills 1, 2, 3, 4, 5 et plus) : la meule du couteau, en plus court (un revolver retire plus vite)
---------------------------------------------------------------------------
local MEULE = { 0.18, 0.22, 0.27, 0.33, 0.40 }         -- (s) le passage du point chaud, de la garde à la bouche
local DEBIT = { 60, 66, 72, 78, 84 }                   -- étincelles par seconde
local TOMBE = { 42, 62, 80, 96, 112 }                  -- (degrés) la baïonnette s'ouvre, de plus en plus bas ; jamais près du réticule
local REFERME = { 0.200, 0.240, 0.290, 0.350, 0.420 }  -- CLAC : recouchée (contacts.json)
local GERBE = { 3, 4, 5, 6, 7 }                        -- étincelles de ce clac
local FORGE = { monte = 0.12, tient = 0.50, descend = 0.38, force = 8, sombre = 0.4 } -- à 5 kills : les biseaux rougissent (1,0 s en tout)
local TARD = 0.35 -- (s) tué en visée : la meule part si on baisse l'arme assez tôt

-- les étincelles (longueurs en studs de l'outil, réduites par l'échelle de la vue au moment de poser)
local ETINCELLES = 19            -- (+ le point chaud : vingt petites pièces, faites avec la vue et toujours réutilisées)
local VIE = { 0.13, 0.25 }       -- (s) au moins, au plus
local VITESSE = { 2.8, 5.4 }     -- studs par seconde
local CHUTE = 11                 -- studs par seconde au carré
local RETICULE = 168             -- px à 1080p : aucune étincelle plus près
local RETICULE_POINT = 88        -- ... et le point chaud (petit, posé sur l'arme elle-même) s'éteint là
local RETICULE_LUMIERE = { 78, 160 }

-- la lumière des biseaux : 10 niveaux de transparence, chacun fait la première fois qu'il sert, puis gardé
local PALIERS, VOILES = 10, {}
local function voile(k)
	local v = VOILES[k]
	if not v then
		v = suite(0, 1, 0.55, 1 - 0.95 * k / PALIERS, 1, 1)
		VOILES[k] = v
	end
	return v
end

M.SORTIE, M.INSPECT = "sortieSheriffBlackthorn", "inspectionSheriffBlackthorn"
M.ATTENTES = { "attenteSheriffBlackthornA", "attenteSheriffBlackthornB" }

---------------------------------------------------------------------------
-- GESTES (format d'ArenaJeu : { moment 0..1, x, y, z, tangage, lacet, roulis [, courbe] }) : la main DROITE seulement
---------------------------------------------------------------------------
M.GESTES = {
	-- SORTIE (0,60 s) : le trajet de la main des autres Sheriffs premium jusqu'à 0,40 s (calée en main). L'élan ouvre la baïonnette (CLAC, 0,20), le
	-- poids de l'arme qui se cale la recouche (CLAC, 0,50), le chien s'arme (0,54)
	sortieSheriffBlackthorn = {
		duree = 0.60, bloque = 0.40, cale = 0.6658, chien = 0.90,
		droite = {
			{ 0.0000, 0.20, -1.42, 0.34, 0.92, 0.16, 0.34, "vif" },
			{ 0.2833, 0.10, -0.52, 0.18, 0.78, 0.14, 0.26 },
			{ 0.4675, 0.01, 0.055, 0.03, 0.36, 0.05, 0.10, "lent" },
			{ 0.6658, 0.00, -0.036, 0.022, -0.050, 0.00, -0.02, "vif" }, -- calée en main (0,40 s)
			{ 0.8000, 0.00, 0.012, 0.00, 0.020, 0.00, 0.008, "tenu" },
			{ 0.9200, 0, -0.003, 0, -0.004, 0, 0 },
			{ 1.0000, 0, 0, 0, 0, 0, 0 },
		},
		camera = {
			{ 0.00, 0, 0, 0, 0, 0, 0 },
			{ 0.4675, 0, 0, 0, 0.005, 0, 0.003 },
			{ 0.68, 0, 0, 0, -0.008, 0, -0.002, "vif" },
			{ 0.86, 0, 0, 0, 0, 0, 0, "tenu" },
			{ 1.00, 0, 0, 0, 0, 0, 0 },
		},
	},
	--<GESTES écrit par gestes.py>
	-- INSPECTION (V, 2,80 s), main droite SEULE, les moments du Bowie : couchée de profil, pointe à gauche, la baïonnette s'ouvre d'un coup (0,44), la
	-- lumière file sur le grand biseau ; debout comme un couteau, la lumière file sur la petite lame (1,02) ; tout près, l'autre flanc, le pouce lance le
	-- barillet : six crans (1,58 -> 1,96) ; fouettée, la baïonnette se recouche (2,26) ; dans la paume (2,50)
	inspectionSheriffBlackthorn = {
		duree = 2.8,
		barillet = { debut = 0, fin = 1, tours = 0 }, -- (les six crans : INSP.barillet)
		droite = {
			{ 0, 0, 0, 0, 0, 0, 0 }, { 0.006, -0.0068, 0.0055, -0.0068, 0.0023, 0.0347, 0.0034 }, { 0.0119, -0.0189, 0.0152, -0.0189, 0.0061, 0.0965, 0.0093 },
			{ 0.0179, -0.0337, 0.027, -0.0337, 0.0103, 0.1718, 0.0163 }, { 0.0238, -0.05, 0.04, -0.05, 0.0144, 0.2549, 0.0237 }, { 0.0298, -0.0671, 0.0537, -0.0671, 0.0181, 0.342, 0.0312 },
			{ 0.0357, -0.0844, 0.0675, -0.0844, 0.0212, 0.4304, 0.0388 }, { 0.0417, -0.1016, 0.0812, -0.1016, 0.0237, 0.5177, 0.0464 }, { 0.0476, -0.1181, 0.0945, -0.1181, 0.0254, 0.6021, 0.0538 },
			{ 0.0536, -0.1338, 0.107, -0.1338, 0.0265, 0.6821, 0.0612 }, { 0.0595, -0.1483, 0.1186, -0.1483, 0.0268, 0.7562, 0.0683 }, { 0.0655, -0.1614, 0.1291, -0.1614, 0.0264, 0.8232, 0.0752 },
			{ 0.0714, -0.1729, 0.1384, -0.1729, 0.0255, 0.882, 0.0818 }, { 0.0774, -0.1827, 0.1461, -0.1827, 0.0241, 0.9316, 0.0878 }, { 0.0833, -0.1904, 0.1523, -0.1904, 0.0226, 0.971, 0.093 },
			{ 0.0893, -0.1959, 0.1568, -0.1959, 0.0212, 0.9993, 0.0969 }, { 0.0952, -0.1992, 0.1593, -0.1992, 0.0203, 1.0158, 0.0994 }, { 0.1012, -0.2, 0.178, -0.1936, 0.1123, 1.0187, 0.0445 },
			{ 0.1071, -0.2, 0.1898, -0.1895, 0.1724, 1.0172, 0.0084 }, { 0.1131, -0.2, 0.1936, -0.1881, 0.1922, 1.0165, -0.0035 }, { 0.119, -0.2, 0.1939, -0.188, 0.1936, 1.0165, -0.0043 },
			{ 0.125, -0.2, 0.191, -0.189, 0.1789, 1.017, 0.0045 }, { 0.131, -0.2, 0.1852, -0.1911, 0.1491, 1.0178, 0.0224 }, { 0.1369, -0.2, 0.1778, -0.1937, 0.1111, 1.0188, 0.0452 },
			{ 0.1429, -0.2, 0.1702, -0.1964, 0.0724, 1.0194, 0.0684 }, { 0.1488, -0.2, 0.1639, -0.1986, 0.0402, 1.0198, 0.0878 }, { 0.1548, -0.2, 0.1604, -0.1999, 0.0218, 1.02, 0.0989 },
			{ 0.1607, -0.2, 0.1283, -0.1901, -0.0568, 1.0201, 0.1323 }, { 0.1667, -0.2, 0.1151, -0.186, -0.0889, 1.02, 0.1458 }, { 0.1726, -0.2, 0.116, -0.1863, -0.0866, 1.02, 0.1448 },
			{ 0.1786, -0.2, 0.1197, -0.1875, -0.0777, 1.0201, 0.1411 }, { 0.1845, -0.2, 0.1254, -0.1892, -0.064, 1.0201, 0.1353 }, { 0.1905, -0.2, 0.1323, -0.1914, -0.0472, 1.0201, 0.1282 },
			{ 0.1964, -0.2, 0.1397, -0.1937, -0.0291, 1.0201, 0.1206 }, { 0.2024, -0.2, 0.147, -0.1959, -0.0116, 1.0201, 0.1133 }, { 0.2083, -0.2, 0.1532, -0.1979, 0.0036, 1.0201, 0.1069 },
			{ 0.2143, -0.2, 0.1578, -0.1993, 0.0147, 1.02, 0.1022 }, { 0.2202, -0.2, 0.1599, -0.2, 0.0198, 1.02, 0.1001 }, { 0.2262, -0.2, 0.16, -0.2, 0.02, 1.02, 0.1 },
			{ 0.2321, -0.2, 0.16, -0.2, 0.02, 1.02, 0.1 }, { 0.2381, -0.2, 0.16, -0.2, 0.02, 1.02, 0.1 }, { 0.244, -0.2, 0.16, -0.2, 0.02, 1.02, 0.1 },
			{ 0.25, -0.2, 0.16, -0.2, 0.02, 1.02, 0.1 }, { 0.256, -0.2034, 0.1552, -0.1877, 0.0839, 1.0221, 0.0222 }, { 0.2619, -0.2095, 0.1467, -0.1659, 0.1978, 1.0194, -0.1162 },
			{ 0.2679, -0.2169, 0.1364, -0.1393, 0.3323, 1.0053, -0.2808 }, { 0.2738, -0.225, 0.125, -0.1099, 0.4689, 0.9767, -0.4508 }, { 0.2798, -0.2336, 0.113, -0.0792, 0.5945, 0.9343, -0.6117 },
			{ 0.2857, -0.2422, 0.1009, -0.048, 0.7017, 0.8807, -0.7554 }, { 0.2917, -0.2508, 0.0889, -0.0172, 0.789, 0.8195, -0.8795 }, { 0.2976, -0.259, 0.0773, 0.0126, 0.8578, 0.7543, -0.9847 },
			{ 0.3036, -0.2669, 0.0664, 0.0408, 0.9109, 0.6885, -1.0732 }, { 0.3095, -0.2741, 0.0562, 0.0669, 0.9511, 0.6246, -1.1473 }, { 0.3155, -0.2807, 0.047, 0.0906, 0.981, 0.5651, -1.2089 },
			{ 0.3214, -0.2865, 0.0389, 0.1113, 1.0029, 0.5117, -1.2595 }, { 0.3274, -0.2913, 0.0321, 0.1288, 1.0185, 0.466, -1.3 }, { 0.3333, -0.2952, 0.0267, 0.1427, 1.0293, 0.4294, -1.331 },
			{ 0.3393, -0.298, 0.0228, 0.1527, 1.0361, 0.4028, -1.3527 }, { 0.3452, -0.2996, 0.0206, 0.1585, 1.0397, 0.3873, -1.3651 }, { 0.3512, -0.3, 0.0201, 0.1601, 1.0405, 0.3826, -1.3674 },
			{ 0.3571, -0.3007, 0.0215, 0.1615, 1.0392, 0.3718, -1.3557 }, { 0.3631, -0.3018, 0.0236, 0.1636, 1.0373, 0.355, -1.3376 }, { 0.369, -0.3031, 0.0261, 0.1661, 1.0355, 0.3349, -1.316 },
			{ 0.375, -0.3045, 0.0289, 0.1689, 1.0341, 0.3127, -1.2925 }, { 0.381, -0.3059, 0.0319, 0.1719, 1.0332, 0.2893, -1.268 }, { 0.3869, -0.3074, 0.0349, 0.1749, 1.0329, 0.2653, -1.243 },
			{ 0.3929, -0.309, 0.0379, 0.1779, 1.0332, 0.2412, -1.2182 }, { 0.3988, -0.3104, 0.0409, 0.1809, 1.0341, 0.2176, -1.1939 }, { 0.4048, -0.3119, 0.0438, 0.1838, 1.0356, 0.1947, -1.1705 },
			{ 0.4107, -0.3133, 0.0465, 0.1865, 1.0374, 0.173, -1.1482 }, { 0.4167, -0.3145, 0.0491, 0.1891, 1.0396, 0.1526, -1.1274 }, { 0.4226, -0.3157, 0.0515, 0.1915, 1.042, 0.134, -1.1083 },
			{ 0.4286, -0.3168, 0.0536, 0.1936, 1.0444, 0.1172, -1.0911 }, { 0.4345, -0.3177, 0.0555, 0.1955, 1.0468, 0.1026, -1.0759 }, { 0.4405, -0.3185, 0.057, 0.197, 1.049, 0.0902, -1.0632 },
			{ 0.4464, -0.3192, 0.0583, 0.1983, 1.0509, 0.0804, -1.0529 }, { 0.4524, -0.3196, 0.0592, 0.1992, 1.0523, 0.0731, -1.0454 }, { 0.4583, -0.3199, 0.0598, 0.1998, 1.0532, 0.0687, -1.0407 },
			{ 0.4643, -0.32, 0.06, 0.2, 1.0535, 0.0671, -1.0392 }, { 0.4702, -0.3265, 0.0816, 0.205, 0.999, 0.0473, -0.9897 }, { 0.4762, -0.338, 0.1199, 0.214, 0.9051, 0.0056, -0.905 },
			{ 0.4821, -0.3519, 0.1664, 0.2248, 0.796, -0.0553, -0.8077 }, { 0.4881, -0.3673, 0.2176, 0.2368, 0.6828, -0.1335, -0.7085 }, { 0.494, -0.3833, 0.271, 0.2492, 0.572, -0.2263, -0.6137 },
			{ 0.5, -0.3994, 0.3248, 0.2618, 0.4668, -0.3294, -0.5269 }, { 0.506, -0.4153, 0.3777, 0.2741, 0.3689, -0.4385, -0.45 }, { 0.5119, -0.4306, 0.4285, 0.286, 0.2787, -0.5492, -0.3837 },
			{ 0.5179, -0.4449, 0.4762, 0.2971, 0.1959, -0.6576, -0.3282 }, { 0.5238, -0.458, 0.52, 0.3073, 0.1203, -0.7599, -0.2836 }, { 0.5298, -0.4697, 0.559, 0.3164, 0.0515, -0.8531, -0.2496 },
			{ 0.5357, -0.4798, 0.5925, 0.3243, -0.0101, -0.9343, -0.2257 }, { 0.5417, -0.488, 0.6199, 0.3307, -0.0635, -1.0014, -0.2109 }, { 0.5476, -0.4942, 0.6407, 0.3355, -0.1067, -1.0523, -0.2033 },
			{ 0.5536, -0.4982, 0.6541, 0.3386, -0.1365, -1.0855, -0.2006 }, { 0.5595, -0.5, 0.6598, 0.34, -0.1496, -1.0996, -0.2 }, { 0.5655, -0.5, 0.6551, 0.3442, -0.1311, -1.1019, -0.1695 },
			{ 0.5714, -0.5, 0.6558, 0.3436, -0.1337, -1.1017, -0.1736 }, { 0.5774, -0.5, 0.6549, 0.3444, -0.1301, -1.102, -0.1679 }, { 0.5833, -0.5, 0.6539, 0.3453, -0.1263, -1.1023, -0.1616 },
			{ 0.5893, -0.5, 0.6557, 0.3437, -0.1335, -1.1017, -0.1733 }, { 0.5952, -0.5, 0.658, 0.3417, -0.1422, -1.1008, -0.1874 }, { 0.6012, -0.5, 0.6535, 0.3456, -0.1247, -1.1025, -0.1591 },
			{ 0.6071, -0.5, 0.6546, 0.3447, -0.129, -1.1021, -0.166 }, { 0.6131, -0.5, 0.657, 0.3426, -0.1383, -1.1012, -0.181 }, { 0.619, -0.5, 0.6593, 0.3406, -0.1472, -1.1003, -0.1955 },
			{ 0.625, -0.5, 0.6533, 0.3458, -0.1239, -1.1025, -0.1578 }, { 0.631, -0.5, 0.6536, 0.3455, -0.1252, -1.1024, -0.1598 }, { 0.6369, -0.5, 0.656, 0.3434, -0.1347, -1.1016, -0.1752 },
			{ 0.6429, -0.5, 0.6588, 0.3411, -0.1453, -1.1005, -0.1923 }, { 0.6488, -0.5, 0.66, 0.34, -0.15, -1.1, -0.2 }, { 0.6548, -0.5, 0.655, 0.3443, -0.1306, -1.1019, -0.1686 },
			{ 0.6607, -0.5, 0.6524, 0.3465, -0.1206, -1.1028, -0.1524 }, { 0.6667, -0.5, 0.6544, 0.3448, -0.1284, -1.1021, -0.165 }, { 0.6726, -0.5, 0.6575, 0.3421, -0.1405, -1.101, -0.1846 },
			{ 0.6786, -0.5, 0.6598, 0.3402, -0.1492, -1.1001, -0.1987 }, { 0.6845, -0.5, 0.66, 0.34, -0.15, -1.1, -0.2 }, { 0.6905, -0.5, 0.66, 0.34, -0.15, -1.1, -0.2 },
			{ 0.6964, -0.5, 0.6575, 0.3421, -0.1404, -1.101, -0.1844 }, { 0.7024, -0.5, 0.6516, 0.3472, -0.1175, -1.103, -0.1474 }, { 0.7083, -0.5, 0.6533, 0.3457, -0.1241, -1.1025, -0.158 },
			{ 0.7143, -0.4961, 0.6435, 0.3283, -0.1186, -1.0571, -0.1616 }, { 0.7202, -0.4834, 0.6033, 0.2781, -0.0802, -0.9112, -0.1344 }, { 0.7262, -0.467, 0.5488, 0.2164, -0.0417, -0.7241, -0.1032 },
			{ 0.7321, -0.4491, 0.4881, 0.149, -0.0121, -0.5175, -0.0808 }, { 0.7381, -0.4306, 0.4534, 0.0895, 0.0654, -0.3051, -0.1131 }, { 0.744, -0.4125, 0.405, 0.0261, 0.1233, -0.098, -0.123 },
			{ 0.75, -0.3954, 0.3511, -0.0366, 0.1616, 0.0972, -0.124 }, { 0.756, -0.3799, 0.2984, -0.0949, 0.1878, 0.275, -0.1241 }, { 0.7619, -0.3664, 0.2481, -0.1473, 0.1977, 0.4303, -0.1207 },
			{ 0.7679, -0.3553, 0.2026, -0.1917, 0.1906, 0.5587, -0.1122 }, { 0.7738, -0.347, 0.1647, -0.2263, 0.1703, 0.6558, -0.0993 }, { 0.7798, -0.3418, 0.1375, -0.2492, 0.1424, 0.7174, -0.0834 },
			{ 0.7857, -0.34, 0.1239, -0.2586, 0.1153, 0.7394, -0.0684 }, { 0.7917, -0.34, 0.1201, -0.26, 0.1005, 0.74, -0.0603 }, { 0.7976, -0.34, 0.12, -0.26, 0.1, 0.74, -0.06 },
			{ 0.8036, -0.34, 0.12, -0.26, 0.1, 0.74, -0.06 }, { 0.8095, -0.34, 0.089, -0.2504, 0.0368, 0.7415, -0.0377 }, { 0.8155, -0.3289, 0.0577, -0.233, -0.0232, 0.7184, -0.0147 },
			{ 0.8214, -0.3033, 0.0476, -0.2124, -0.0337, 0.6626, -0.0072 }, { 0.8274, -0.2716, 0.039, -0.1882, -0.0378, 0.5933, -0.002 }, { 0.8333, -0.2368, 0.0321, -0.1623, -0.0369, 0.5174, 0.0011 },
			{ 0.8393, -0.2011, 0.0265, -0.1362, -0.0328, 0.4391, 0.0022 }, { 0.8452, -0.1656, 0.022, -0.1107, -0.027, 0.3616, 0.002 }, { 0.8512, -0.1317, 0.0179, -0.0863, -0.021, 0.2874, 0.0009 },
			{ 0.8571, -0.1001, 0.0138, -0.0635, -0.0164, 0.2184, -0.0004 }, { 0.8631, -0.0717, 0.0089, -0.0426, -0.0144, 0.1565, -0.0016 }, { 0.869, -0.0473, 0.0026, -0.024, -0.0163, 0.1031, -0.0018 },
			{ 0.875, -0.0273, -0.0051, -0.008, -0.0218, 0.0596, -0.001 }, { 0.881, -0.0124, -0.011, 0.004, -0.0263, 0.0272, -0.0004 }, { 0.8869, -0.0032, -0.0147, 0.0114, -0.029, 0.007, -0.0001 },
			{ 0.8929, 0, -0.0371, 0.021, -0.0617, -0.0002, 0.007 }, { 0.8988, 0, -0.0404, 0.0201, -0.0648, -0.0002, 0.01 }, { 0.9048, 0, -0.035, 0.0166, -0.0554, -0.0001, 0.0097 },
			{ 0.9107, 0, -0.0286, 0.0131, -0.0447, 0, 0.0088 }, { 0.9167, 0, -0.0216, 0.0098, -0.0334, 0, 0.0074 }, { 0.9226, 0, -0.0146, 0.0067, -0.0224, 0, 0.0057 },
			{ 0.9286, 0, -0.0082, 0.0042, -0.0124, 0, 0.0039 }, { 0.9345, 0, -0.0029, 0.0023, -0.0043, 0, 0.0023 }, { 0.9405, 0, 0.0011, 0.001, 0.0016, 0, 0.001 },
			{ 0.9464, 0, 0.0033, 0.0001, 0.0049, 0, 0.0001 }, { 0.9524, 0, 0.0033, 0, 0.005, 0, 0 }, { 0.9583, 0, 0.0029, 0, 0.0043, 0, 0 },
			{ 0.9643, 0, 0.0023, 0, 0.0035, 0, 0 }, { 0.9702, 0, 0.0018, 0, 0.0027, 0, 0 }, { 0.9762, 0, 0.0012, 0, 0.0019, 0, 0 },
			{ 0.9821, 0, 0.0008, 0, 0.0011, 0, 0 }, { 0.9881, 0, 0.0004, 0, 0.0005, 0, 0 }, { 0.994, 0, 0.0001, 0, 0.0001, 0, 0 },
			{ 1, 0, 0, 0, 0, 0, 0 },
		},
	},
	-- ATTENTE A (1,20 s) : un tour autour de l'index (0,20 -> 0,60, ATT_A.tour) ; l'élan ouvre la baïonnette (0,47), elle se recouche dans la paume (0,77)
	attenteSheriffBlackthornA = {
		duree = 1.2,
		bloque = 0, annulable = true,
		droite = {
			{ 0, 0, 0, 0, 0, 0, 0 }, { 0.0139, 0.0056, -0.0056, -0.0011, 0.0022, 0.0012, -0.0034 }, { 0.0278, 0.0153, -0.0153, -0.0031, 0.006, 0.0032, -0.0091 },
			{ 0.0417, 0.0267, -0.0267, -0.0053, 0.0106, 0.0056, -0.0159 }, { 0.0556, 0.0388, -0.0388, -0.0078, 0.0154, 0.008, -0.0232 }, { 0.0694, 0.0508, -0.0508, -0.0102, 0.0202, 0.0105, -0.0304 },
			{ 0.0833, 0.0622, -0.0622, -0.0124, 0.0248, 0.0127, -0.0373 }, { 0.0972, 0.0727, -0.0727, -0.0145, 0.029, 0.0148, -0.0436 }, { 0.1111, 0.0819, -0.0819, -0.0164, 0.0327, 0.0166, -0.0491 },
			{ 0.125, 0.0895, -0.0895, -0.0179, 0.0357, 0.018, -0.0537 }, { 0.1389, 0.0952, -0.0952, -0.019, 0.0381, 0.0191, -0.0571 }, { 0.1528, 0.0988, -0.0826, -0.014, 0.0805, 0.0187, -0.0854 },
			{ 0.1667, 0.1, -0.0732, -0.0106, 0.1078, 0.0182, -0.1033 }, { 0.1806, 0.1, -0.0697, -0.0093, 0.1166, 0.018, -0.1089 }, { 0.1944, 0.1, -0.0695, -0.0092, 0.1173, 0.018, -0.1094 },
			{ 0.2083, 0.1, -0.0717, -0.01, 0.1117, 0.0181, -0.1058 }, { 0.2222, 0.1, -0.0762, -0.0116, 0.1002, 0.0184, -0.0984 }, { 0.2361, 0.1, -0.0822, -0.0137, 0.0852, 0.0188, -0.0888 },
			{ 0.25, 0.1, -0.0885, -0.0159, 0.0691, 0.0193, -0.0786 }, { 0.2639, 0.1, -0.0942, -0.018, 0.0546, 0.0196, -0.0693 }, { 0.2778, 0.1, -0.0984, -0.0194, 0.0441, 0.0199, -0.0626 },
			{ 0.2917, 0.1, -0.1, -0.02, 0.04, 0.02, -0.06 }, { 0.3056, 0.1, -0.1, -0.02, 0.04, 0.02, -0.06 }, { 0.3194, 0.1, -0.1, -0.02, 0.04, 0.02, -0.06 },
			{ 0.3333, 0.1, -0.1, -0.02, 0.04, 0.02, -0.06 }, { 0.3472, 0.1, -0.1, -0.02, 0.04, 0.02, -0.06 }, { 0.3611, 0.1, -0.1, -0.02, 0.04, 0.02, -0.06 },
			{ 0.375, 0.1, -0.1, -0.02, 0.04, 0.02, -0.06 }, { 0.3889, 0.1, -0.1, -0.02, 0.04, 0.02, -0.06 }, { 0.4028, 0.1, -0.1, -0.02, 0.04, 0.02, -0.06 },
			{ 0.4167, 0.1, -0.1, -0.02, 0.04, 0.02, -0.06 }, { 0.4306, 0.1, -0.1, -0.02, 0.04, 0.02, -0.06 }, { 0.4444, 0.1, -0.1, -0.02, 0.04, 0.02, -0.06 },
			{ 0.4583, 0.1, -0.1, -0.02, 0.04, 0.02, -0.06 }, { 0.4722, 0.1, -0.1, -0.02, 0.04, 0.02, -0.06 }, { 0.4861, 0.1, -0.1, -0.02, 0.04, 0.02, -0.06 },
			{ 0.5, 0.1, -0.1242, -0.0125, 0.0022, 0.0205, -0.0471 }, { 0.5139, 0.1, -0.1494, -0.0046, -0.0374, 0.021, -0.0337 }, { 0.5278, 0.1, -0.1482, -0.005, -0.0356, 0.021, -0.0343 },
			{ 0.5417, 0.1, -0.1437, -0.0064, -0.0284, 0.0209, -0.0367 }, { 0.5556, 0.0992, -0.1359, -0.0084, -0.0178, 0.0206, -0.04 }, { 0.5694, 0.0949, -0.1235, -0.01, -0.0067, 0.0196, -0.0419 },
			{ 0.5833, 0.0888, -0.109, -0.0113, 0.0041, 0.0183, -0.0429 }, { 0.5972, 0.0818, -0.0941, -0.0121, 0.0135, 0.0168, -0.043 }, { 0.6111, 0.0741, -0.0803, -0.0123, 0.0201, 0.0152, -0.0418 },
			{ 0.625, 0.0661, -0.0688, -0.0116, 0.0225, 0.0136, -0.0392 }, { 0.6389, 0.058, -0.0605, -0.0099, 0.0197, 0.012, -0.0347 }, { 0.6528, 0.05, -0.0854, 0.0021, -0.0346, 0.0106, -0.0126 },
			{ 0.6667, 0.0422, -0.0816, 0.005, -0.0438, 0.009, -0.0061 }, { 0.6806, 0.0348, -0.0721, 0.006, -0.0434, 0.0074, -0.003 }, { 0.6944, 0.0279, -0.0607, 0.0062, -0.0391, 0.006, -0.0015 },
			{ 0.7083, 0.0216, -0.0484, 0.0057, -0.0322, 0.0046, -0.0011 }, { 0.7222, 0.0159, -0.0362, 0.0049, -0.0242, 0.0034, -0.0013 }, { 0.7361, 0.0109, -0.025, 0.0041, -0.0164, 0.0023, -0.0019 },
			{ 0.75, 0.0068, -0.0159, 0.0034, -0.0102, 0.0015, -0.0022 }, { 0.7639, 0.0036, -0.0098, 0.0033, -0.0069, 0.0008, -0.0019 }, { 0.7778, 0.0014, -0.0073, 0.0037, -0.0073, 0.0003, -0.0008 },
			{ 0.7917, 0.0002, -0.0062, 0.004, -0.0079, 0, -0.0001 }, { 0.8056, 0, -0.006, 0.004, -0.008, 0, 0 }, { 0.8194, 0, -0.0058, 0.0039, -0.0078, 0, 0 },
			{ 0.8333, 0, -0.0056, 0.0037, -0.0074, 0, 0 }, { 0.8472, 0, -0.0052, 0.0034, -0.0069, 0, 0 }, { 0.8611, 0, -0.0047, 0.0031, -0.0062, 0, 0 },
			{ 0.875, 0, -0.0041, 0.0027, -0.0055, 0, 0 }, { 0.8889, 0, -0.0035, 0.0023, -0.0047, 0, 0 }, { 0.9028, 0, -0.0029, 0.0019, -0.0038, 0, 0 },
			{ 0.9167, 0, -0.0023, 0.0015, -0.003, 0, 0 }, { 0.9306, 0, -0.0017, 0.0011, -0.0022, 0, 0 }, { 0.9444, 0, -0.0011, 0.0008, -0.0015, 0, 0 },
			{ 0.9583, 0, -0.0007, 0.0004, -0.0009, 0, 0 }, { 0.9722, 0, -0.0003, 0.0002, -0.0004, 0, 0 }, { 0.9861, 0, -0.0001, 0.0001, -0.0001, 0, 0 },
			{ 1, 0, 0, 0, 0, 0, 0 },
		},
	},
	-- ATTENTE B (1,20 s) : la baïonnette s'ouvre cran par cran (0,24, 0,33, 0,42, 0,51), comme un pouce sur des dents de scie, et claque fermée (0,94)
	attenteSheriffBlackthornB = {
		duree = 1.2,
		bloque = 0, annulable = true,
		droite = {
			{ 0, 0, 0, 0, 0, 0, 0 }, { 0.0139, 0.0225, -0.0127, -0.002, 0.004, 0.0224, 0.0018 }, { 0.0278, 0.0616, -0.0348, -0.0054, 0.011, 0.0614, 0.0048 },
			{ 0.0417, 0.1081, -0.0611, -0.0094, 0.0191, 0.1079, 0.0079 }, { 0.0556, 0.158, -0.0893, -0.0137, 0.0278, 0.1578, 0.0109 }, { 0.0694, 0.2086, -0.1179, -0.0181, 0.0365, 0.2084, 0.0135 },
			{ 0.0833, 0.258, -0.1458, -0.0224, 0.0449, 0.2578, 0.0156 }, { 0.0972, 0.3045, -0.1721, -0.0265, 0.0528, 0.3043, 0.0173 }, { 0.1111, 0.3468, -0.196, -0.0302, 0.0601, 0.3467, 0.0184 },
			{ 0.125, 0.3838, -0.2169, -0.0334, 0.0665, 0.3837, 0.0192 }, { 0.1389, 0.4145, -0.2343, -0.036, 0.0719, 0.4144, 0.0197 }, { 0.1528, 0.4379, -0.2475, -0.0381, 0.0761, 0.4379, 0.0199 },
			{ 0.1667, 0.4533, -0.2562, -0.0394, 0.0788, 0.4532, 0.02 }, { 0.1806, 0.4598, -0.2599, -0.04, 0.08, 0.4598, 0.02 }, { 0.1944, 0.46, -0.26, -0.04, 0.08, 0.46, 0.02 },
			{ 0.2083, 0.46, -0.2705, -0.0365, 0.0512, 0.4614, 0.0414 }, { 0.2222, 0.46, -0.2718, -0.0361, 0.0478, 0.4616, 0.044 }, { 0.2361, 0.46, -0.2695, -0.0368, 0.0539, 0.4613, 0.0395 },
			{ 0.25, 0.46, -0.266, -0.038, 0.0636, 0.4608, 0.0322 }, { 0.2639, 0.46, -0.2625, -0.0392, 0.0732, 0.4604, 0.025 }, { 0.2778, 0.46, -0.2653, -0.0382, 0.0747, 0.4593, 0.0102 },
			{ 0.2917, 0.46, -0.272, -0.036, 0.0688, 0.4581, -0.0045 }, { 0.3056, 0.46, -0.2707, -0.0364, 0.0701, 0.4583, -0.0017 }, { 0.3194, 0.46, -0.2675, -0.0375, 0.073, 0.4589, 0.0047 },
			{ 0.3333, 0.46, -0.2638, -0.0387, 0.0765, 0.4594, 0.0123 }, { 0.3472, 0.46, -0.2609, -0.0397, 0.0792, 0.4599, 0.0182 }, { 0.3611, 0.46, -0.2716, -0.0361, 0.0483, 0.4616, 0.0436 },
			{ 0.375, 0.46, -0.2715, -0.0362, 0.0485, 0.4616, 0.0434 }, { 0.3889, 0.46, -0.2689, -0.037, 0.0556, 0.4612, 0.0381 }, { 0.4028, 0.46, -0.2653, -0.0382, 0.0656, 0.4607, 0.0307 },
			{ 0.4167, 0.46, -0.2619, -0.0394, 0.0749, 0.4603, 0.0238 }, { 0.4306, 0.46, -0.2685, -0.0372, 0.072, 0.4587, 0.0029 }, { 0.4444, 0.46, -0.2719, -0.036, 0.0689, 0.4581, -0.0043 },
			{ 0.4583, 0.46, -0.2701, -0.0366, 0.0706, 0.4584, -0.0006 }, { 0.4722, 0.46, -0.2667, -0.0378, 0.0737, 0.459, 0.0062 }, { 0.4861, 0.46, -0.2631, -0.039, 0.0771, 0.4595, 0.0137 },
			{ 0.5, 0.46, -0.2605, -0.0398, 0.0795, 0.4599, 0.0189 }, { 0.5139, 0.46, -0.26, -0.04, 0.08, 0.46, 0.02 }, { 0.5278, 0.46, -0.26, -0.04, 0.08, 0.46, 0.02 },
			{ 0.5417, 0.46, -0.26, -0.04, 0.08, 0.46, 0.02 }, { 0.5556, 0.46, -0.26, -0.04, 0.08, 0.46, 0.02 }, { 0.5694, 0.46, -0.26, -0.04, 0.08, 0.46, 0.02 },
			{ 0.5833, 0.46, -0.26, -0.04, 0.08, 0.46, 0.02 }, { 0.5972, 0.46, -0.26, -0.04, 0.08, 0.46, 0.02 }, { 0.6111, 0.46, -0.26, -0.04, 0.08, 0.46, 0.02 },
			{ 0.625, 0.46, -0.26, -0.04, 0.08, 0.46, 0.02 }, { 0.6389, 0.4563, -0.2566, -0.0388, 0.089, 0.4553, 0.0143 }, { 0.6528, 0.4364, -0.25, -0.0362, 0.0991, 0.4311, 0.0046 },
			{ 0.6667, 0.4099, -0.2456, -0.0343, 0.0975, 0.3995, -0.0005 }, { 0.6806, 0.3807, -0.2426, -0.0328, 0.0901, 0.3651, -0.0031 }, { 0.6944, 0.3512, -0.2403, -0.0316, 0.0802, 0.3304, -0.0048 },
			{ 0.7083, 0.3231, -0.2392, -0.0308, 0.0677, 0.2974, -0.0048 }, { 0.7222, 0.2976, -0.239, -0.0304, 0.0542, 0.2675, -0.0038 }, { 0.7361, 0.2757, -0.2393, -0.0302, 0.0413, 0.2419, -0.0023 },
			{ 0.75, 0.2584, -0.2398, -0.0302, 0.0304, 0.2217, -0.0008 }, { 0.7639, 0.2465, -0.2402, -0.0301, 0.023, 0.2076, 0.0001 }, { 0.7778, 0.2405, -0.24, -0.03, 0.0202, 0.2006, 0.0001 },
			{ 0.7917, 0.2358, -0.271, -0.0185, -0.039, 0.1968, 0.0192 }, { 0.8056, 0.2217, -0.2667, -0.0137, -0.056, 0.1851, 0.0245 }, { 0.8194, 0.2033, -0.2461, -0.0121, -0.0537, 0.1697, 0.0235 },
			{ 0.8333, 0.1824, -0.2204, -0.011, -0.047, 0.1523, 0.0209 }, { 0.8472, 0.1604, -0.1915, -0.0104, -0.0374, 0.1339, 0.0172 }, { 0.8611, 0.138, -0.1613, -0.01, -0.0262, 0.1152, 0.013 },
			{ 0.875, 0.116, -0.1313, -0.0097, -0.0151, 0.0967, 0.0087 }, { 0.8889, 0.0947, -0.103, -0.0093, -0.0054, 0.079, 0.0049 }, { 0.9028, 0.0748, -0.0777, -0.0084, 0.0016, 0.0623, 0.002 },
			{ 0.9167, 0.0565, -0.0567, -0.007, 0.0044, 0.0471, 0.0005 }, { 0.9306, 0.0403, -0.0403, -0.005, 0.0033, 0.0336, 0.0003 }, { 0.9444, 0.0264, -0.0264, -0.0033, 0.0022, 0.022, 0.0002 },
			{ 0.9583, 0.0152, -0.0152, -0.0019, 0.0013, 0.0127, 0.0001 }, { 0.9722, 0.0069, -0.0069, -0.0009, 0.0006, 0.0058, 0.0001 }, { 0.9861, 0.0018, -0.0018, -0.0002, 0.0001, 0.0015, 0 },
			{ 1, 0, 0, 0, 0, 0, 0 },
		},
	},
	--</GESTES>
}

---------------------------------------------------------------------------
-- LA BAÏONNETTE : un angle en degrés, lu dans la piste du geste en cours
---------------------------------------------------------------------------
local ARRET = 0.45 -- la part de sa plus grande vitesse qu'elle a encore quand elle claque : c'est ce qui fait l'arrêt net
-- la part du chemin faite à l'instant t (0..1) : lent, violent au milieu, arrêté d'un coup
local function flip(t, part, sommet, fin)
	if t <= part then return 0 elseif t >= fin then return 1 end
	local a, b = sommet - part, fin - sommet
	local v = 1 / (0.5 * a + (1 - (1 - ARRET) / 3) * b)
	if t < sommet then
		local x = (t - part) / a
		return v * a * (x * x * x - 0.5 * x * x * x * x)
	end
	local y = (t - sommet) / b
	return 1 - v * b * ((1 - y) - (1 - ARRET) * (1 - y * y * y) / 3)
end
-- après le choc (u : s) : un petit rebond, un tout petit, puis plus rien. 0,085 s en tout
local function rebond(u)
	if u <= 0 or u >= 0.085 then return 0 end
	if u < 0.05 then return 7 * math.sin(math.pi * u / 0.05) end
	return 2 * math.sin(math.pi * (u - 0.05) / 0.035)
end
-- elle se soulève et retombe dans sa fente à l'instant `fin` : une parabole (un vrai poids), puis un rebond
local function battement(t, part, fin, degres)
	if t <= part then return 0 end
	if t < fin then
		local u = (t - part) / (fin - part)
		return degres * 4 * u * (1 - u)
	end
	return rebond(t - fin) * math.min(1, degres / 17)
end
M.formules = { flip = flip, rebond = rebond, battement = battement } -- (pour le banc)

local function lirePiste(piste, t)
	local a = 0
	for _, f in ipairs(piste.lames or {}) do
		if t <= f[1] then break end
		local sens = f[4] > a and 1 or -1
		a = a + (f[4] - a) * flip(t, f[1], f[2], f[3]) - sens * rebond(t - f[3])
	end
	local crans = piste.crans
	if crans and t < piste.lames[1][1] then -- le cliquet : quatre dents, chacune saute d'un coup
		for _, m in ipairs(crans) do
			a = a + OUVERTE / #crans * (in2(seg(t, m - CRAN, m)) - 0.10 * cloche(t, m, m + 0.05))
		end
	elseif crans then
		local f = piste.lames[1]
		a = OUVERTE * (1 - flip(t, f[1], f[2], f[3])) + rebond(t - f[3])
	end
	return math.clamp(a, 0, OUVERTE)
end
-- RECHARGE : chaque cartouche la fait tressaillir dans sa fente
local function lameRecharge(t)
	local a = lirePiste(RTEMPS, t)
	for j = 0, 5 do
		local k = t - RTEMPS.cartouche - j * RTEMPS.pas
		if k > 0 and k < 0.09 then a = a + battement(k, 0, 0.05, 4) end
	end
	return a
end
-- KILL : elle tombe d'un coup, tient pendant que la meule court, se recouche : CLAC
local function lameKill(t, n)
	local fin, bas = REFERME[n], TOMBE[n]
	local ouvre, ferme = 0.075, 0.085
	if t < ouvre then return bas * outBack(t / ouvre, 1.0) end
	if t < fin - ferme then return bas end
	return bas * (1 - flip(t, fin - ferme, fin - 0.030, fin)) + rebond(t - fin)
end
-- elle est posée par sa place de repos (piece.o), pas par la table des décalages : quand on relance l'inspection, le jeu fond les décalages en
-- ligne droite pendant 0,08 s, et une lame fondue ainsi sort de son axe
local function poserLame(x, a)
	if x.pose == a then return end
	x.pose = a
	x.cf = a == 0 and CFrame.identity or autour(x.centre, CFrame.Angles(math.rad(a), 0, 0))
	x.piece.o = a == 0 and x.o0 or x.cf * x.o0
end

---------------------------------------------------------------------------
-- LA LUMIÈRE DES BISEAUX : deux faisceaux faits une fois avec la vue, accrochés à la poignée, éteints hors des gestes
---------------------------------------------------------------------------
local LARGEURS = { { 0.012, 0.075 }, { 0.010, 0.050 } } -- (studs avant l'échelle de la vue) canon, baïonnette
local function fabriquer(w)
	local poignee, e = w.poignee.p, w.ech
	w.faisceaux = {}
	for i = 1, 2 do
		local a, b, f = Instance.new("Attachment"), Instance.new("Attachment"), Instance.new("Beam")
		a.Name, b.Name, f.Name = "SheriffBlackthornA", "SheriffBlackthornB", "SheriffBlackthornLumiere"
		f.Enabled = false
		f.Attachment0, f.Attachment1 = a, b
		f.Color = ColorSequence.new(ACIER)
		f.LightEmission, f.LightInfluence = 0.6, 0.15
		f.FaceCamera = true
		f.Segments = 12
		f.Width0, f.Width1 = LARGEURS[i][1] * e, LARGEURS[i][2] * e
		f.Transparency = voile(0)
		a.Parent, b.Parent, f.Parent = poignee, poignee, poignee
		w.faisceaux[i] = { f = f, a = a, b = b, palier = 0 }
	end
end
local function focale(camera) return 540 / math.tan(math.rad(camera.FieldOfView / 2)) end
-- à combien de pixels du réticule est ce point de l'arme ? (w.place : la place de l'arme à l'image d'avant, repère caméra avant l'échelle de la vue)
local function ecart(w, point)
	local c = w.place and w.place * point
	if not c or c.Z > -0.3 then return 0 end
	return math.sqrt(c.X * c.X + c.Y * c.Y) * w.foc / -c.Z
end
local function eteindre(w, i)
	local x = w.faisceaux[i]
	if x.palier ~= 0 then
		x.palier, x.f.Enabled = 0, false
	end
end
local function repere(o, d) -- (l'axe X du point d'attache donne la tangente)
	local u = d.Unit
	local h = math.abs(u.X) > 0.9 and Vector3.yAxis or Vector3.xAxis
	local z = u:Cross(h).Unit
	return CFrame.fromMatrix(o, u, z:Cross(u).Unit)
end
-- elle file de la garde à la pointe (u : 0..1 ; nil : éteinte) ; i = 1 : le canon, 2 : la baïonnette, où qu'elle soit
local function lumiere(w, i, u)
	if not u or u <= 0 or u >= 1 or w.ads > 0.1 then
		eteindre(w, i)
		return
	end
	local b = w.lumieres[i]
	local cf = i == 2 and w.lame.cf or CFrame.identity
	local function en(x)
		local y = 1 - x
		return cf * (b[1] * (y * y * y) + b[2] * (3 * y * y * x) + b[3] * (3 * y * x * x) + b[4] * (x * x * x)),
			cf:VectorToWorldSpace((b[2] - b[1]) * (3 * y * y) + (b[3] - b[2]) * (6 * y * x) + (b[4] - b[3]) * (3 * x * x))
	end
	local u1 = math.min(1, 0.04 + 1.15 * u)
	local u0 = math.max(0, u1 - 0.36)
	local p0, d0 = en(u0)
	local p1, d1 = en(u1)
	local pres = math.min(ecart(w, p0), ecart(w, p1))
	local force = math.min(1, 6 * u) * (1 - doux(seg(u, 0.72, 1))) * doux(seg(pres, RETICULE_LUMIERE[1], RETICULE_LUMIERE[2]))
	local k = math.floor(force * PALIERS + 0.5)
	local x = w.faisceaux[i]
	if k <= 0 then
		eteindre(w, i)
		return
	end
	if x.palier ~= k then
		if x.palier == 0 then x.f.Enabled = true end
		x.palier, x.f.Transparency = k, voile(k)
	end
	local e, tiers = w.ech, (u1 - u0) / 3
	x.a.CFrame, x.b.CFrame = repere(p0 * e, d0), repere(p1 * e, d1)
	x.f.CurveSize0, x.f.CurveSize1 = d0.Magnitude * tiers * e, d1.Magnitude * tiers * e
	w.allume = true
end

---------------------------------------------------------------------------
-- LA MEULE ET LA FORGE (les mêmes étincelles que le couteau)
---------------------------------------------------------------------------
local LOIN = CFrame.new(0, -500, 0)
local hasard = Random.new()
local function grain(w, nom)
	local p = Instance.new("Part")
	p.Name = nom
	p.Material = Enum.Material.Neon
	p.Size = Vector3.new(0.05, 0.05, 0.05)
	p.Transparency = 1
	p.Anchored = true
	p.CanCollide = false
	p.CanQuery = false
	p.CanTouch = false
	p.CastShadow = false
	p.CFrame = LOIN
	p.Parent = w.modele -- (part avec la vue)
	return p
end
local function cacher(p)
	p.Transparency = 1
	p.CFrame = LOIN
end
local function permis(w, c, px) -- loin du réticule, et devant l'oeil (c : repère caméra, avant l'échelle de la vue)
	return c.Z < -1 and math.sqrt(c.X * c.X + c.Y * c.Y) * w.foc / -c.Z >= px
end
local function jeter(w, t, c, sens, avance) -- avance : (s) chemin déjà fait à la naissance
	local v = (sens + Vector3.new(hasard:NextNumber(-0.40, 0.40), hasard:NextNumber(-0.40, 0.40), hasard:NextNumber(-0.30, 0.30))).Unit
	-- (jamais vers le réticule : ce qui partirait vers lui repart de l'autre côté)
	local r = Vector3.new(c.X, c.Y, 0).Unit
	local k = v:Dot(r)
	if k < 0.15 then v = (v + r * (0.15 - k)).Unit end
	v *= hasard:NextNumber(VITESSE[1], VITESSE[2])
	if avance then c += v * avance end
	if not permis(w, c, RETICULE) then return end
	w.tourBrin = w.tourBrin % ETINCELLES + 1
	local s = w.brins[w.tourBrin]
	if not s.vit then w.vivantes += 1 end
	s.vit, s.ne, s.c, s.v = true, t, c, v
	s.vie = hasard:NextNumber(VIE[1], VIE[2])
	s.long = hasard:NextNumber(0.5, 1.3)
	s.p.Color = ORANGE
end
-- une petite gerbe à un point de l'arme (un CLAC) ; déjà dispersée : parties du même point, les étincelles dessinaient une flèche
local function gerbe(w, t, point, n)
	if not w.brins or not w.place or w.ads > 0.1 then return end
	local c = w.place * point
	for i = 1, n do
		local cote = Vector3.new(hasard:NextNumber(-0.05, 0.05), hasard:NextNumber(-0.05, 0.05), 0)
		jeter(w, t, c + cote, Vector3.new(0.5, 0.35, 0.2), 0.025 + 0.045 * (i - 1) / n)
	end
end
local function brins(w, t, camera)
	if w.vivantes <= 0 then return end
	for _, s in ipairs(w.brins) do
		if s.vit then
			local a = t - s.ne
			local u = a / s.vie
			local c = s.c + s.v * a - Vector3.new(0, CHUTE * a * a / 2, 0)
			if u >= 1 or w.ads > 0.1 or not permis(w, c, RETICULE) then
				s.vit = false
				w.vivantes -= 1
				cacher(s.p)
			else
				-- un trait dans le sens de la course, qui tombe et rougit
				local v = s.v - Vector3.new(0, CHUTE * a, 0)
				local fin = math.max(0.006, 0.022 * (1 - u * 0.7)) * w.ech
				s.p.Size = Vector3.new(fin, fin, math.max(0.03, v.Magnitude * 0.035 * s.long * (1 - u * 0.5)) * w.ech)
				s.p.Transparency = 0.7 * u * u
				if u > 0.55 then s.p.Color = BRAISE end
				s.p.CFrame = camera.CFrame * CFrame.lookAt(c * w.ech, (c + v) * w.ech)
			end
		end
	end
end
-- le point chaud court sur le fil du canon et jette ce qu'il arrache, vers le bas et l'arrière, comme une meule
local function meule(w, t, dt, camera)
	local m = w.meule
	if not m then return end
	local u = (t - m.t) / MEULE[m.n]
	if u >= 1 or w.ads > 0.1 or not w.place then
		w.meule = nil
		cacher(w.point)
		return
	end
	local x = u * (#w.fil - 1)
	local i = math.min(#w.fil - 1, math.floor(x) + 1)
	local c = w.place * w.fil[i]:Lerp(w.fil[i + 1], x - i + 1)
	local arriere = w.place:VectorToWorldSpace((w.fil[i] - w.fil[i + 1]).Unit)
	local vu = permis(w, c, RETICULE_POINT)
	local d = (0.038 + 0.012 * math.sin(t * 90)) * w.ech
	w.point.Size = Vector3.new(d, d, 0.24 * w.ech) -- (un trait de feu couché sur le fil)
	w.point.Transparency = vu and 0 or 1
	w.point.CFrame = vu and camera.CFrame * CFrame.lookAt(c * w.ech, (c + arriere) * w.ech) or LOIN
	w.reste += DEBIT[m.n] * dt
	while w.reste >= 1 do
		w.reste -= 1
		-- (le fil du canon passe trop près du réticule vers la bouche : là, c'est la baïonnette ouverte, dessous, qui jette)
		local source = c
		if not permis(w, c, RETICULE) then source = w.place * (w.lame.cf * w.lumieres[2][2]:Lerp(w.lumieres[2][4], hasard:NextNumber(0, 1))) end
		jeter(w, t, source, arriere + Vector3.new(0.2, -0.5, 0))
	end
end
local function lueur(w, f) -- la force des cartes émissives des deux biseaux ; l'acier s'assombrit autour, sinon le rouge tourne au rose
	f = math.floor(f * 20 + 0.5) / 20
	if f == w.lue then return end
	w.lue = f
	local k = 1 - FORGE.sombre * math.min(1, f / FORGE.force)
	for _, c in ipairs(w.cartes) do
		c.a.EmissiveStrength = f
		if c.teinte then c.a.Color = Color3.new(c.teinte.R * k, c.teinte.G * k, c.teinte.B * k) end
	end
end
local function forge(w, t)
	if not w.forge then return end
	local a, f = t - w.forge, 0
	if a >= FORGE.monte + FORGE.tient + FORGE.descend then
		w.forge = nil
	elseif a < FORGE.monte then
		f = a / FORGE.monte
	elseif a < FORGE.monte + FORGE.tient then
		f = 1
	else
		f = 1 - (a - FORGE.monte - FORGE.tient) / FORGE.descend
	end
	lueur(w, FORGE.force * f * f * (3 - 2 * f) * (1 - w.ads)) -- (en visée, rien ne brille sous la cible)
end

---------------------------------------------------------------------------
-- PRÉPARATION D'UNE VUE
---------------------------------------------------------------------------
local BISEAUX = { Corps_Canon = true, Baionnette = true }
local function preparer(info, vue, etat)
	local w = {
		pistes = {}, faits = {}, noms = {}, barillet = {}, detente = {}, cartes = {}, lue = 0, vivantes = 0, tourBrin = 0, reste = 0,
		levier = 0, ads = 0, foc = 643, killT = -99, killRang = 0, modele = vue.modele,
	}
	local attr = vue.attributs or {}
	local function v3(x) return (typeof(x) == "Vector3") and x or nil end
	local axe, centre = v3(attr.AxeBaionnette), etat.centre
	-- l'échelle du modèle : deux repères dont on connaît l'écart en mètres
	w.S = axe and centre and (centre - axe).Magnitude / (CENTRE - PIVOT).Magnitude or 8.389
	w.o = (axe or Vector3.new(0, 0.3649, -1.7785)) - PIVOT * w.S
	w.pt = function(p) return w.o + p * w.S end -- un point du modèle (mètres) dans le repère de l'outil
	w.long = CARTOUCHE * w.S
	local function liste(l)
		local r = {}
		for i, p in ipairs(l) do r[i] = w.pt(p) end
		return r
	end
	w.fil, w.lumieres = liste(FIL), { liste(LUMIERE_CANON), liste(LUMIERE_LAME) }
	local g = vue.axeGrue and centre and centre - vue.axeGrue or Vector3.yAxis
	w.dehors = Vector3.new(g.X, g.Y, 0).Unit -- barillet ouvert : du côté opposé à l'arme
	w.lame = { cf = CFrame.identity, a = 0, centre = axe or w.pt(PIVOT) }
	for nom, piece in pairs(info.pieces) do
		if piece.p then
			table.insert(w.noms, nom)
			if nom == "Baionnette" then
				piece.o0 = piece.o0 or piece.o
				w.lame.piece, w.lame.o0 = piece, piece.o0
			elseif string.sub(nom, 1, 8) == "Barillet" then
				table.insert(w.barillet, nom)
			elseif string.sub(nom, 1, 7) == "Detente" then
				table.insert(w.detente, nom)
			end
			if BISEAUX[nom] then
				pcall(function()
					local a = piece.p:FindFirstChildOfClass("SurfaceAppearance")
					a.EmissiveStrength = 0 -- (en erreur : pas de carte, ou propriété refusée ; la pièce reste comme elle est)
					local c = { a = a }
					table.insert(w.cartes, c)
					c.teinte = a.Color
				end)
			end
		end
	end
	w.cartouches = centre and O.chambres(info, centre, "Barillet_Cartouche_") or nil
	if w.cartouches then vue.cartouchesModele = true end -- (ArenaJeu : pas de douilles « génériques » en plus)
	w.poignee = info.pieces.Handle
	local aDouille, ech = O.repere(info, "SheriffBlackthornDouille", centre or w.pt(CENTRE))
	if aDouille and vue.modele and w.lame.piece then
		local e = ech
		w.ech, w.aDouille = ech, aDouille
		fabriquer(w)
		w.point = grain(w, "ST_Point")
		w.point.Color = BLANC_CHAUD
		w.brins = {}
		for i = 1, ETINCELLES do w.brins[i] = { p = grain(w, "ST_Etincelle"), vit = false } end
		-- la fumée des douilles chaudes
		w.eDouille = O.emetteur(aDouille, {
			Texture = IMG.fumee, Color = ColorSequence.new(FUMEE), LightEmission = 0, LightInfluence = 0.7, Lifetime = nombre(0.35, 0.55), Speed = nombre(0.2 * e, 0.6 * e),
			SpreadAngle = Vector2.new(30, 30), EmissionDirection = Enum.NormalId.Top, Drag = 2, Rotation = nombre(0, 360), RotSpeed = nombre(-60, 60),
			Size = suite(0, 0.08 * e, 1, 0.26 * e), Transparency = suite(0, 0.6, 0.4, 0.75, 1, 1),
		})
		if not M.charge then
			M.charge = true
			local images = {}
			for _, id in pairs(IMG) do table.insert(images, id) end
			task.spawn(function() pcall(function() O.precharger(w.eDouille, images) end) end)
		end
		M.chauffer(0.25)
	end
	if (etat.tir or 0) < (etat.sortie or 0) then w.faits.tir = etat.tir end -- (coup parti avant cette sortie : déjà entendu)
	info.premium = w
	return w
end

-- rangée, morte, autre arme : plus un son d'animation, plus une étincelle, l'acier froid (les pièces partent avec la vue)
function M.nettoyer(info)
	local w = info and info.premium
	if not w then return end
	for _, cle in ipairs({ "recharge", "inspect", "sortie", "attenteA", "attenteB" }) do B.arreter(w, cle) end
	if w.faisceaux then
		eteindre(w, 1)
		eteindre(w, 2)
		w.eDouille:Clear()
		cacher(w.point)
		for _, s in ipairs(w.brins) do
			s.vit = false
			cacher(s.p)
		end
	end
	w.vivantes, w.meule, w.forge, w.killAttend = 0, nil, nil, nil
	lueur(w, 0)
end

-- KILL : la meule, sur les traits du son
function M.kill(info, rang)
	local w = info and info.premium
	if not w then return end
	w.killT = os.clock()
	w.killRang = math.max(1, math.floor(tonumber(rang) or 1))
end

---------------------------------------------------------------------------
-- CHAQUE IMAGE : décalage de chaque pièce (repère de l'outil)
---------------------------------------------------------------------------
local REPOS, KILL = {}, {} -- (la piste de personne ; celle du kill : lameKill)
local REPRISE = 0.10 -- (s) un geste coupé : la baïonnette se recouche
function M.offsets(info, vue, etat, t)
	local w = info.premium or preparer(info, vue, etat)
	local vol = etat.volume or 0.8
	local dt = math.clamp(t - (w.tPrec or t), 0, 0.1)
	w.tPrec = t
	local ads = etat.ads or 0
	M.enVisee = ads > 0.5
	w.ads = ads
	local ex = {}
	local s = etat.sortie and (t - etat.sortie) or 99
	local dtTir = t - (etat.tir or -99)
	if M.videT and math.abs((etat.tir or -99) - M.videT) < 0.1 then dtTir = 99 end -- (clic à vide : pas un tir)
	w.place = w.poignee and w.poignee.dernier and w.poignee.dernier * w.poignee.o:Inverse() or nil

	-- ce qui joue : la piste de la baïonnette, son temps, le chien (nil = celui du jeu), la lumière des biseaux
	local piste, pisteT, pisteRef = REPOS, 0, 0
	local levier, brille, brilleLame = nil, nil, nil

	-- SORTIE ------------------------------------------------------------------
	if s >= 0 and s < 0.5 and unique(w, "sortie", etat.sortie) then B.anim(w, "sortie", vol, 1, 1.5) end
	if s >= 0 and s < SORTIE.duree and not etat.recharge and not etat.inspect then
		if ads < 0.25 then piste, pisteT, pisteRef = SORTIE, s, etat.sortie end
		if (etat.tir or -99) < etat.sortie then levier = 0.42 * outBack(seg(s, SORTIE.chien - 0.038, SORTIE.chien + 0.042), 1.1) end
	end

	-- TIR : le tir du skin, puis la mécanique ; la baïonnette saute et retombe dans sa fente (plus bas) --------------------------------
	if dtTir >= 0 and dtTir < 0.3 and unique(w, "tir", etat.tir) then
		if not Tirs.jouer("Blackthorn", vol) then -- son tir à lui ; sinon (pas encore chargé) la détonation commune
			if B.pret(M.SONS.tir) then B.jouer(M.SONS.tir, VOL.tir * vol, 0.98 + math.random() * 0.04, 2) end
		end
		if B.pret(M.SONS.tirMeca) then B.jouer(M.SONS.tirMeca, VOL.tirMeca * vol, 0.97 + math.random() * 0.06, 1) end
	end

	-- KILL (tué en visée : la meule attend qu'on baisse l'arme, un tiers de seconde au plus) ------------------------------------------
	if w.killT > 0 and unique(w, "kill", w.killT) then
		w.killAttend = w.killT + TARD
		if w.killRang >= 5 then w.forge = t end
	end
	if w.killAttend then
		if t > w.killAttend then
			w.killAttend = nil
		elseif ads <= 0.1 then
			w.killAttend = nil
			w.killDe, w.killN = t - w.killT < 0.05 and w.killT or t, math.min(w.killRang, 5)
			if w.brins then w.meule, w.reste = { t = w.killDe, n = w.killN }, 0 end
		end
	end
	local kill = w.killDe and t - w.killDe < REFERME[w.killN] + 0.09 and ads < 0.25 and w.killN or nil
	if kill then
		piste, pisteT, pisteRef = KILL, t - w.killDe, w.killDe
		if pisteT >= REFERME[kill] and unique(w, "clacKill", w.killDe) then gerbe(w, t, w.pt(BUTEE), GERBE[kill]) end
	end

	-- RECHARGE ----------------------------------------------------------------
	local pR, tR
	if etat.recharge then
		local duree = etat.rechargeDuree or 2
		pR = math.clamp((t - etat.recharge) / duree, 0, 1)
		tR = pR * 2
		if pR < 1 and unique(w, "recharge", etat.recharge) then B.anim(w, "recharge", vol, 2 / duree, duree + 0.8) end
		piste, pisteT, pisteRef, kill = RTEMPS, tR, etat.recharge, nil
		levier = 0.42 * (1 - doux(seg(tR, 0.06, 0.22)) + outBack(seg(tR, RTEMPS.chien - 0.038, RTEMPS.chien + 0.042), 1.1))
	elseif w.faits.recharge then
		w.faits.recharge = nil
		B.arreter(w, "recharge")
	end

	-- INSPECTION --------------------------------------------------------------
	local ti = etat.inspect and (t - etat.inspect) * (INSP.duree / (etat.inspectDuree or INSP.duree)) or nil
	local crans = 0
	if ti then
		local duree = etat.inspectDuree or INSP.duree
		if ti >= 0 and unique(w, "inspect", etat.inspect) then B.anim(w, "inspect", vol, INSP.duree / duree, duree + 0.8) end
		piste, pisteT, pisteRef, kill = INSP, ti, etat.inspect, nil
		brille, brilleLame = seg(ti, INSP.lumiere[1], INSP.lumiere[2]), seg(ti, INSP.lumiereLame[1], INSP.lumiereLame[2])
		-- le pouce lance le barillet : six crans, de plus en plus lents, un tour complet
		for i, m in ipairs(INSP.barillet) do
			local d = i == 1 and 0.05 or m - INSP.barillet[i - 1]
			crans += (in2(seg(ti, m - d, m)) - 0.06 * cloche(ti, m, m + 0.045)) * math.rad(60)
		end
	elseif w.faits.inspect then
		w.faits.inspect = nil
		B.arreter(w, "inspect")
	end

	-- ATTENTES ----------------------------------------------------------------
	local geste = etat.gesteDebut and etat.geste or nil
	local cle = (geste == M.ATTENTES[1] and "attenteA") or (geste == M.ATTENTES[2] and "attenteB") or nil
	if cle and unique(w, "attente", etat.gesteDebut) then
		if w.attente then B.arreter(w, w.attente) end
		w.attente = cle
		-- (le geste revient toutes les 8 à 12 s ; son petit son, au plus une fois toutes les 40 s ; dans l'aperçu, à chaque clic)
		if etat.vitrine or os.clock() - (M.sonAttenteA or -100) > 40 then
			if not etat.vitrine then M.sonAttenteA = os.clock() end
			B.anim(w, cle, vol, 1, 2.0)
		end
	elseif not cle and w.attente then
		B.arreter(w, w.attente, 0.12)
		w.attente = nil
	end
	local tour, tourT = nil, 0 -- (le tour autour de l'index)
	if cle and piste == REPOS and dtTir > 0.3 and ads < 0.1 then
		piste, pisteT, pisteRef = cle == "attenteA" and ATT_A or ATT_B, t - etat.gesteDebut, etat.gesteDebut
		if piste.lumiereLame then brilleLame = seg(pisteT, piste.lumiereLame[1], piste.lumiereLame[2]) end
		tour, tourT = piste.tour, pisteT
	end
	if ti and INSP.tour then tour, tourT = INSP.tour, ti end

	-- LES ÉTINCELLES DES « CLAC » (une lame qui tape sa butée) --------------------------------------------------------------------------
	if piste.clacs then
		for i, c in ipairs(piste.clacs) do
			if pisteT >= c[1] and pisteT < c[1] + 0.1 and unique(w, "clac" .. i, pisteRef) then
				gerbe(w, t, lirePiste(piste, c[1]) > 90 and w.lame.centre or w.pt(BUTEE), c[2])
			end
		end
	end

	-- LA BAÏONNETTE -----------------------------------------------------------
	local x = w.lame
	if x.piece and (piste ~= REPOS or w.remue or dtTir < 0.3 or M.videT) then
		local change = piste ~= w.piste or pisteRef ~= w.pisteRef
		w.piste, w.pisteRef = piste, pisteRef
		if change then w.repris = t end
		local remue = piste ~= REPOS or t - (w.repris or -9) < REPRISE
		local but
		if kill then
			but = lameKill(pisteT, kill)
		elseif piste == RTEMPS then
			but = lameRecharge(tR)
		else
			but = lirePiste(piste, pisteT)
		end
		-- un geste commence ou est coupé : l'écart est repris en 0,10 s (nul si elle était déjà à sa place)
		if change then x.ecart = x.a - but end
		but += (x.ecart or 0) * (1 - doux(seg(t, w.repris or -9, (w.repris or -9) + REPRISE)))
		-- le recul la soulève, elle retombe : clac (0,055)
		if dtTir < 0.25 and not kill and piste ~= RTEMPS then
			but += battement(dtTir, 0, 0.055, 12)
			remue = true
		end
		-- tir à vide : elle frémit pour rien
		local v = M.videT and t - M.videT or 9
		if v < 0.30 then
			if v > 0.05 then but += 5 * math.exp(-(v - 0.05) / 0.06) * math.abs(math.sin((v - 0.05) * 75)) end
			remue = true
		end
		-- EN VISÉE elle est couchée, quoi qu'il arrive : 0 bien avant que l'arme soit en ligne
		but = math.clamp(but, 0, OUVERTE) * (1 - doux(seg(ads, 0.04, 0.5)))
		if but < 1e-3 then but = 0 end
		x.a = but
		poserLame(x, but)
		w.remue = remue
		if M.videT and t - M.videT > 0.35 then M.videT = nil end
	end

	-- CE QUI BRILLE -----------------------------------------------------------
	if w.faisceaux and (brille or brilleLame or w.allume or w.meule or w.vivantes > 0 or w.forge) then
		local camera = workspace.CurrentCamera
		if camera then
			w.foc = focale(camera)
			w.allume = false
			lumiere(w, 1, brille)
			lumiere(w, 2, brilleLame)
			meule(w, t, dt, camera)
			brins(w, t, camera)
			forge(w, t)
		end
	end

	-- LE CHIEN : le jeu l'abat et le réarme ; ici, ses moments à lui (sortie, recharge)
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
		local cfBar = autour(C, CFrame.Angles(0, 0, O.barillet(w, etat, t) + crans))
		for _, nom in ipairs(w.barillet) do ex[nom] = cfBar end
		if w.cartouches then
			local bas -- la verticale, vue du barillet ouvert : les douilles tombent pour de vrai
			for k = 0, 5 do
				local tiree, r = O.tiree(w, etat, k)
				local ch = w.cartouches[k]
				local tr, decal, tourne = tiree and 1 or 0, nil, nil
				if pR and pR >= RECH.ejection then
					local cale = RTEMPS.cartouche + RTEMPS.pas * r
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
						-- une cartouche arrive de l'arrière, un peu par-dessus, s'aligne, et s'enfonce d'un coup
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

	-- LE TOUR AUTOUR DE L'INDEX : toute l'arme, posée avant ce que le jeu fait déjà au chien
	if tour and tourT > tour.part and tourT < tour.fin then
		local plan = CFrame.Angles(0, -math.rad(tour.penche), 0)
		local corps = autour(INDEX, plan * CFrame.Angles(2 * math.pi * flip(tourT, tour.part, tour.sommet, tour.fin), 0, 0) * plan:Inverse())
		local avant = vue.axeChien and autour(vue.axeChien, CFrame.Angles(vue.chien or 0, 0, 0)) or nil
		for _, nom in ipairs(w.noms) do
			local c = (avant and string.sub(nom, 1, 5) == "Chien") and avant:Inverse() * corps * avant or corps
			ex[nom] = ex[nom] and c * ex[nom] or c
		end
	end
	return ex
end

---------------------------------------------------------------------------
-- RECHARGE (2 s). Le geste de toute l'arme est celui des autres Sheriffs premium (rien à y changer) :
--   0,10 le loquet saute, le barillet bascule ; 0,36 -> 0,60 les douilles ; 0,80 -> 1,30 six cartouches ; 1,36 le barillet se ferme, le choc lance la
--   baïonnette : CLAC (1,50), le poignet la recouche : CLAC (1,70) ; 1,80 le chien s'arme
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
-- TIR : un éclair blanc chaud, une courte flamme orange, trois étincelles de meule ; tout a disparu en 0,3 s. Rien n'est créé pendant un tir : une
-- réserve de bouches à feu, faite avec la vue, sert à tour de rôle (une autre, pour les armes des autres joueurs, au premier de leurs tirs)
---------------------------------------------------------------------------
local RESERVE = {}
local DOSSIER = "SheriffBlackthornTirs"
local function bouche(k)
	local p = O.hote(CFrame.new(0, -500, 0), Vector3.one * 0.05, nil)
	p.Name = "SheriffBlackthornTir"
	local b = { p = p }
	b.eclair = O.emetteur(p, {
		Texture = IMG.eclair, Color = ColorSequence.new(BLANC_CHAUD, ORANGE), LightEmission = 0.65, Lifetime = nombre(0.06, 0.08), Speed = nombre(0.5 * k, 0.5 * k),
		EmissionDirection = Enum.NormalId.Front, Rotation = nombre(0, 360), RotSpeed = nombre(-90, 90), Transparency = suite(0, 0.05, 0.4, 0.3, 1, 1),
	})
	b.flamme = O.emetteur(p, {
		Texture = IMG.flamme, Color = ColorSequence.new(BLANC_CHAUD, ORANGE), LightEmission = 0.7, Lifetime = nombre(0.08, 0.11), Speed = nombre(1.5 * k, 3 * k),
		EmissionDirection = Enum.NormalId.Front, SpreadAngle = Vector2.new(16, 16), Rotation = nombre(-40, 40), Transparency = suite(0, 0.35, 0.5, 0.5, 1, 1),
	})
	b.lueur = O.emetteur(p, {
		Texture = IMG.lueur, Color = ColorSequence.new(BLANC_CHAUD, ORANGE), LightEmission = 0.7, Lifetime = nombre(0.06, 0.06), Speed = nombre(0, 0), Transparency = suite(0, 0.4, 1, 1),
	})
	b.braise = O.emetteur(p, { -- des étincelles d'acier, rapides et minces
		Texture = IMG.eclat, Color = ColorSequence.new(BLANC_CHAUD, ORANGE), LightEmission = 0.6, Lifetime = nombre(0.10, 0.18), Speed = nombre(9 * k, 17 * k),
		EmissionDirection = Enum.NormalId.Front, SpreadAngle = Vector2.new(20, 20), Acceleration = Vector3.new(0, -7 * k, 0), Drag = 5, Rotation = nombre(0, 90),
		Size = suite(0, 0.22 * k, 1, 0.04 * k), Transparency = suite(0, 0, 0.7, 0.2, 1, 1),
	})
	b.souffle = O.emetteur(p, { -- un souffle gris, très léger : il ne cache jamais la cible
		Texture = IMG.fumee, Color = ColorSequence.new(FUMEE), LightEmission = 0, LightInfluence = 0.7, Lifetime = nombre(0.20, 0.30), Speed = nombre(1.5 * k, 3 * k),
		EmissionDirection = Enum.NormalId.Top, SpreadAngle = Vector2.new(40, 40), Drag = 3, Rotation = nombre(0, 360),
		Size = suite(0, 0.25 * k, 1, 0.8 * k), Transparency = suite(0, 0.80, 0.4, 0.86, 1, 1),
	})
	b.tailles = {}
	for i, g in ipairs({ 1, 0.55 }) do -- en visée la bouche est juste sous la cible : tout est plus petit
		b.tailles[i] = { eclair = suite(0, 0.8 * k * g, 0.4, 1.45 * k * g, 1, 1.6 * k * g), flamme = suite(0, 0.32 * k * g, 0.5, 0.55 * k * g, 1, 0.2 * k * g),
			lueur = suite(0, 0.55 * k * g, 1, 0.9 * k * g) }
	end
	b.lumiere = O.lumiere(p, ORANGE, 8 * math.max(k, 0.4))
	b.eteint = TweenService:Create(b.lumiere, TweenInfo.new(0.10), { Brightness = 0 })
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
	b.flamme:Emit(1)
	b.lueur:Emit(1)
	if not vise then
		b.braise:Emit(3)
		b.souffle:Emit(1)
	end
	b.lumiere.Brightness = 2.2
	b.eteint:Play()
end
-- tir d'un AUTRE joueur : la mécanique d'acier en 3D au bout de son canon (sa détonation reste celle de tous)
function M.tirDistant(position, volume)
	return B.distant("tirMeca", position, 0.55 * (volume or 0.8))
end
return M
