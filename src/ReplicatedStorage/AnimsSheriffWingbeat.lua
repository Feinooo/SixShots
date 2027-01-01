--[[
	SIX SHOTS — « WINGBEAT », le Sheriff PAPILLON (LEGENDARY, 2027-01-01) : tout ce qui bouge et tout ce qui sonne.
	ModuleScript « AnimsSheriffWingbeat » dans ReplicatedStorage, branché par SkinsPremium (interface décrite là-bas).
	Modèle : blender/bundles/wingbeat/sheriff (pivots : fiche.json) ; direction artistique : docs/bundles/DIRECTION_ARTISTIQUE.md ;
	sons : audio/bundles/wingbeat/contacts.json (les moments ci-dessous sont les siens : changer les deux ensemble).
	C'est la paire du couteau WINGBEAT (dans le code : Monarch) : mêmes teintes, mêmes écailles, même petit monarque.

	Son idée : un monarque posé sur un canon. Il ne tourne pas, il VIT : chaque geste est un battement, puis des restes qui s'amortissent.
	  - QUATRE AILES (voilures) : 0° plaquées, 90° à plat, 165° relevées ; l'aile arrière traîne un peu derrière l'aile avant ;
	  - un tir = un battement ; un kill = l'envol (autant de coups d'aile que de notes), et elles restent un peu plus ouvertes ;
	  - LES ALVÉOLES d'ambre (carte émissive) : un peu plus de lumière par kill de la vie ;
	  - 6 POINTS D'OR sur le barillet de jade, un par balle.
	En visée : ailes à 40° au plus (52° au tir), aucune écaille, lueur baissée. Règles du user : inspection à la main droite SEULE,
	l'arme ne quitte jamais la main ; rien ne pend. Purement cosmétique : mêmes durées et mêmes délais que les autres Sheriffs.
]]
local M = {}
local Color3 = require(game:GetService("ReplicatedStorage"):WaitForChild("CouleursSkins")).pour(script) -- couleurs à 10 Robux : voir CouleursSkins

local ReplicatedStorage = game:GetService("ReplicatedStorage")
local TweenService = game:GetService("TweenService")
local ContentProvider = game:GetService("ContentProvider")
local O = require(ReplicatedStorage:WaitForChild("OutilsPremium"))
local seg, out3, in2, doux, outBack, cloche, pic, autour = O.seg, O.out3, O.in2, O.doux, O.outBack, O.cloche, O.pic, O.autour
local nombre, suite, unique, emettre, hasard = O.nombre, O.suite, O.unique, O.emettre, O.hasard
local PI = math.pi

---------------------------------------------------------------------------
-- SONS (faits maison : audio/bundles/wingbeat) et IMAGES des particules
---------------------------------------------------------------------------
M.SONS = {
	tir = "rbxassetid://128598607431847", -- détonation sous licence du Creator Store (AS_gun_shot-02), comme les autres premium
	tirCouche = "rbxassetid://133793795184159",      -- SW_Tir_Couche
	tirMeca = "rbxassetid://140587511970660",        -- SW_Tir_Meca
	vide = "rbxassetid://83330177162213",            -- SW_Vide
	sortie = "rbxassetid://140315944787681",         -- SW_Sortie (0,85 s)
	recharge = "rbxassetid://124792736320910",       -- SW_Recharge (2,00 s)
	inspect = "rbxassetid://139782197456315",        -- SW_Inspect (4,60 s)
	attenteVisite = "rbxassetid://140721492243346",  -- SW_Attente_Visite (2,40 s)
	attenteSoleil = "rbxassetid://99501874504024",   -- SW_Attente_Soleil (2,20 s)
	kills = { "rbxassetid://85959541659426", "rbxassetid://104704899189710", "rbxassetid://117932321565101", "rbxassetid://138770668347124",
		"rbxassetid://96692045899249" },             -- SW_Kill_1..5
}
local VOL = { tir = 3.0, tirCouche = 3.0, tirMeca = 1.0, vide = 0.6, sortie = 0.9, recharge = 1.0, inspect = 0.85,
	attenteVisite = 0.8, attenteSoleil = 0.8, kill = 1.25 }
local P = O.PSE
local B = O.banque("SheriffWingbeat", M.SONS, VOL, {
	vide = { { 0, P.CLIC, 0.6, 1.05, 0.2 } },
	sortie = { { 0.05, P.WHOOSH, 0.3, 0.95, 0.3 }, { 0.40, P.CLAC, 0.5, 0.95, 0.3 }, { 0.588, P.CLIC, 0.35, 1.0, 0.15 } },
	recharge = { { 0.10, P.CLAC, 0.45, 1.1, 0.3 }, { 0.80, P.CLIC, 0.35, 0.9, 0.12 }, { 0.90, P.CLIC, 0.35, 0.95, 0.12 },
		{ 1.00, P.CLIC, 0.35, 1.0, 0.12 }, { 1.10, P.CLIC, 0.35, 1.05, 0.12 }, { 1.20, P.CLIC, 0.35, 1.1, 0.12 },
		{ 1.30, P.CLIC, 0.35, 1.15, 0.12 }, { 1.36, P.CLUNK, 0.5, 1.0, 0.3 }, { 1.80, P.CLIC, 0.35, 1.0, 0.15 } },
	inspect = { { 0.55, P.WHOOSH, 0.2, 0.8, 0.5 }, { 1.60, P.CLAC, 0.4, 1.1, 0.3 }, { 4.00, P.CLAC, 0.3, 0.9, 0.3 } },
})

local AUCUNE = "rbxassetid://0"
M.IMAGES = {
	ecaille = "rbxassetid://71157572792722", -- MN_Ecaille, planche 4 x 4 : une écaille d'aile qui tourne (celle du couteau, déjà en ligne)
	lueur = "rbxassetid://113374688455200",  -- (celle du couteau, du Dawnlotus et du Reckoning, déjà en ligne)
	ailes = "rbxassetid://76534819619510",                -- SW_Ailes.png, planche 2 x 2 : deux ailes de lumière qui s'ouvrent (0 : pas encore en ligne, rien à la place)
}
-- une particule dont l'image n'est pas encore arrivée se voit comme un carré de couleur : aucune ne part avant la sienne
local PRETES = {}
for nom, id in pairs(M.IMAGES) do
	if id ~= AUCUNE then
		task.spawn(function()
			local d = Instance.new("Decal")
			d.Texture = id
			for _ = 1, 3 do
				pcall(function()
					ContentProvider:PreloadAsync({ d }, function(_, etat) if etat == Enum.AssetFetchStatus.Success then PRETES[nom] = true end end)
				end)
				if PRETES[nom] then break end
				task.wait(6)
			end
			d:Destroy()
		end)
	end
end
local function jeter(nom, e, n) if PRETES[nom] then emettre(e, n) end end

-- neuf teintes, celles du couteau et de son finisher. Chaque couleur à 10 Robux a les siennes (CouleursSkins)
local ORANGE = Color3.fromRGB(235, 118, 20)  -- les vitraux du petit monarque
local ECAILLE = Color3.fromRGB(235, 104, 14) -- écailles : de cette teinte...
local BRUNE = Color3.fromRGB(150, 52, 8)     -- ... à celle-ci
local AIR = Color3.fromRGB(235, 132, 40)     -- l'éclat du tir, la traînée
local AMBRE = Color3.fromRGB(235, 166, 84)   -- la lumière des ailes
local SOIE = Color3.fromRGB(235, 232, 222)   -- le coeur de l'éclat
local OR_NUIT = Color3.fromRGB(58, 42, 18)   -- un point d'or éteint (balle tirée)
local OR = Color3.fromRGB(216, 166, 72)      -- un point d'or
local BRAISE = Color3.fromRGB(150, 96, 24)   -- l'éclat (néon) d'un point qui se rallume : sourd exprès, le néon du jeu pousse l'or vers le jaune citron
local BLANC = Color3.new(1, 1, 1)
local ECLAT = 0.12                           -- ... et sa durée (s)
M.TRAINEE = AIR

---------------------------------------------------------------------------
-- RÉGLAGES DES AILES (degrés d'ouverture)
---------------------------------------------------------------------------
local OUVERT = { [0] = 26, 32, 38, 46, 54, 66 }            -- au repos, selon les kills de la vie
local LUEUR = { [0] = 0, 0.15, 0.30, 0.50, 0.70, 1.00 }    -- lumière des alvéoles (EmissiveStrength)
local VISEE = { repos = 40, tir = 52, lueur = 0.5 }        -- plafonds en visée
local TIR = 78                                             -- sommet du battement d'un tir
local FERME = 165
local TRAINE, AVANCE = 11.3, 0.4                           -- l'aile arrière passe SOUS l'aile avant : au plus 12° derrière, 1° devant
local SOUFFLE = { duree = 3.2, angle = 2.5 }
-- l'envol d'un kill : un coup d'aile par note (SW_Kill_1..5), le dernier est le grand
local NOTES = { { 0 }, { 0, 0.098 }, { 0, 0.086, 0.172 }, { 0, 0.084, 0.163, 0.247 }, { 0, 0.074, 0.142, 0.212, 0.287, 0.387 } }
local SOMMET = { 100, 106, 112, 118, 138 }                 -- où monte le grand coup d'aile

---------------------------------------------------------------------------
-- CHARNIÈRES (fiche.json) : points en mètres du modèle, axes de Roblox ; positif = s'ouvre, sur les deux flancs
---------------------------------------------------------------------------
local REF = Vector3.new(-0.0105, 0.073, -0.131) -- Marqueur_AxeVoilure_G, pour retrouver l'échelle et l'origine de l'outil
local AILES = {
	G = { p = REF, a = Vector3.new(0, 0, -1), c = -1 },
	D = { p = Vector3.new(0.0105, 0.073, -0.131), a = Vector3.new(0, 0, 1), c = 1 },
}
local GUIDON = Vector3.new(0, 0.0905, -0.226)

---------------------------------------------------------------------------
-- MOMENTS (s depuis le début du geste ; recharge : fractions des 2 s)
---------------------------------------------------------------------------
local RECH = { ejection = 0.18, chargement = 0.40, pas = 0.05, ferme = 0.68, pret = 0.94 }
local DOUILLES = { 0.362, 0.402, 0.450, 0.497, 0.551, 0.602 }
local INSP = { duree = 4.6, fremit = { 1.204, 1.385 }, eclot = 1.602, crans = { 3.451, 3.498, 3.553, 3.619, 3.700, 3.800 }, claque = 4.003, calee = 4.300 }
local VISI = { vient = 0.18, approche = { 0.365, 0.605, 0.805 }, pose = 0.952, repond = 1.202, bat = 1.454, part = 1.68,
	depart = { 1.724, 1.835, 1.954 }, fin = 2.16 }
local SOLE = { ouvre = { 0.20, 0.90 }, lumiere = { 0.92, 1.45 }, ferme = { 1.50, 1.88 }, tic = 1.903 }

M.SORTIE, M.INSPECT = "sortieSheriffWingbeat", "inspectionSheriffWingbeat"
M.ATTENTES = { "attenteSheriffWingbeatVisite", "attenteSheriffWingbeatSoleil" }

-- PISTES DES AILES : { moment, angle [, courbe du segment qui part de là] } ; false = l'ouverture du moment (repos, kills)
local PISTES = {
	sortie = { { 0, 0 }, { 0.125, 0, "vif" }, { 0.172, 20 }, { 0.215, 7 }, { 0.247, 8, "vif" }, { 0.292, 33 }, { 0.335, 17 }, { 0.362, 15, "lent" },
		{ 0.400, 95, "vif" }, { 0.440, 99 }, { 0.472, 92 }, { 0.620, false } },
	recharge = { { 0, false }, { 0.10, false }, { 0.30, 74 }, { 0.37, 67 }, { 0.62, 70 }, { 0.80, 64 }, { 1.30, 58 }, { 1.318, 58, "lent" }, { 1.360, 12, "vif" },
		{ 1.42, 20 }, { 1.575, 64 }, { 1.79, false } },
	inspect = { { 0, false }, { 0.38, false }, { 0.55, 16, "lent" }, { 1.00, 156, "lent" }, { 1.052, FERME }, { 1.540, FERME, "lent" }, { 1.602, 84, "vif" },
		{ 1.66, 99 }, { 1.72, 92 }, { 1.84, 121 }, { 2.06, 72 }, { 2.235, 117 }, { 2.46, 68 }, { 2.66, 5 }, { 3.15, 4, "vif" },
		{ 3.245, 48 }, { 3.35, 34 }, { 3.56, 56 }, { 3.80, 64 }, { 3.925, 76, "lent" }, { INSP.claque, 0 }, { 4.06, 0 }, { 4.28, 20 }, { 4.44, false } },
	visite = { { 0, false }, { 0.20, 20 }, { 1.05, 19, "lent" }, { 1.198, 46, "vif" }, { 1.275, 62 }, { 1.50, 18 }, { 1.72, 24 }, { 1.95, 32 }, { 2.15, false } },
	soleil = { { 0, false }, { 0.16, 20 }, { 0.90, 84 }, { 1.20, 88 }, { 1.48, 83 }, { 1.86, 17 }, { 1.93, 20 }, { 2.10, false } },
}

---------------------------------------------------------------------------
-- GESTES (format de ClientJeu : { moment 0..1, x, y, z, tangage, lacet, roulis [, courbe] }) : la main DROITE seulement
---------------------------------------------------------------------------
M.GESTES = {
	-- SORTIE (0,85 s) : le trajet de la main est celui des autres Sheriffs. Ailes plaquées, deux petits battements (0,16 ; 0,28), et
	-- elles s'ouvrent d'un coup quand l'arme se cale : CLAC (0,40)
	sortieSheriffWingbeat = {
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
	-- INSPECTION (V, 4,60 s), main droite SEULE : flanc gauche vers soi ; les ailes montent et se ferment au-dessus du canon (1,05) ;
	-- silence, deux frémissements (1,20 ; 1,38) ; elles s'ouvrent d'un coup (1,60) ; l'arme se couche pour montrer le monarque entier,
	-- deux battements lents (1,95 ; 2,35) ; un tour autour de l'index (2,60 -> 3,20) ; le flanc droit, le barillet tourne cran par
	-- cran (3,45 -> 3,80) ; les ailes se plaquent (4,00) ; calée (4,30)
	inspectionSheriffWingbeat = {
		duree = 4.6,
		barillet = { debut = 0, fin = 1, tours = 0 },
		tour = { debut = 0.5652, fin = 0.6957, tours = 1, souple = true },
		droite = {
			{ 0.000, 0, 0, 0, 0, 0, 0, "vif" },
			{ 0.087, 0.07, 0.165, -0.40, 0.05, 1.00, -0.12 },             -- le flanc gauche (0,40 s)
			{ 0.228, 0.07, 0.130, -0.43, 0.04, 1.06, -0.06, "tenu" },     -- fermées (1,05 s)
			{ 0.335, 0.07, 0.142, -0.45, 0.06, 1.07, -0.04, "lent" },     -- on attend, on retient son souffle
			{ 0.354, 0.07, 0.095, -0.44, 0.04, 1.00, 0.16, "vif" },       -- l'éclosion pousse l'arme vers le bas (1,60 s)
			{ 0.424, 0.05, 0.165, -0.48, 0.34, 0.82, 0.62, "tenu" },      -- couchée vers soi : le monarque entier (1,95 s)
			{ 0.452, 0.05, 0.140, -0.48, 0.33, 0.80, 0.66, "tenu" },      -- (chaque battement la porte un peu)
			{ 0.510, 0.04, 0.172, -0.49, 0.36, 0.74, 0.70, "tenu" },
			{ 0.560, 0.00, 0.140, -0.30, 0.16, 0.16, 0.02, "tenu" },
			{ 0.696, -0.02, 0.115, -0.24, 0.10, -0.06, 0.00, "vif" },     -- (le tour autour de l'index), la paume (3,20 s)
			{ 0.716, -0.07, 0.092, -0.27, 0.08, -0.22, 0.00 },
			{ 0.766, -0.34, 0.200, -0.48, 0.10, -1.12, 0.10 },            -- le flanc droit (3,52 s)
			{ 0.846, -0.37, 0.212, -0.50, 0.12, -1.22, 0.16, "tenu" },
			{ 0.871, -0.36, 0.170, -0.48, 0.07, -1.16, 0.08, "vif" },    -- les ailes se plaquent (4,00 s)
			{ 0.935, 0, -0.016, 0.014, -0.030, 0, 0, "vif" },             -- calée en main (4,30 s)
			{ 0.966, 0, 0.004, 0, 0.006, 0, 0 },
			{ 1.000, 0, 0, 0, 0, 0, 0 },
		},
	},
	-- ATTENTE « LA VISITE » (2,40 s) : un petit monarque (celui du couteau) tourne autour de la bouche, se pose sur le guidon (0,95),
	-- les ailes de l'arme lui répondent (1,20), il bat une fois (1,45) et s'en va (1,70)
	attenteSheriffWingbeatVisite = {
		duree = 2.4, bloque = 0, annulable = true,
		droite = {
			{ 0.00, 0, 0, 0, 0, 0, 0, "tenu" },
			{ 0.20, 0.34, -0.240, -0.10, -0.03, 0.02, 0.05 },             -- (elle s'efface vers la droite : le visiteur ne cache jamais la cible)
			{ 0.39, 0.36, -0.246, -0.11, -0.02, 0.03, 0.06, "vif" },
			{ 0.425, 0.36, -0.262, -0.11, -0.044, 0.03, 0.06 },           -- il se pose : l'arme plie à peine
			{ 0.50, 0.36, -0.252, -0.11, -0.026, 0.03, 0.06, "tenu" },
			{ 0.535, 0.36, -0.234, -0.11, -0.010, 0.03, 0.07, "tenu" },   -- elle lui répond
			{ 0.64, 0.36, -0.248, -0.11, -0.026, 0.03, 0.06, "tenu" },
			{ 0.72, 0.34, -0.230, -0.10, 0.000, 0.02, 0.05, "tenu" },     -- il s'en va : elle se redresse
			{ 0.90, 0, -0.006, 0.005, -0.008, 0, 0, "tenu" },
			{ 1.00, 0, 0, 0, 0, 0, 0 },
		},
	},
	-- ATTENTE « AU SOLEIL » (2,20 s) : les ailes s'ouvrent lentement, prennent la lumière, l'arme roule de 14° et revient (tic, 1,90)
	attenteSheriffWingbeatSoleil = {
		duree = 2.2, bloque = 0, annulable = true,
		droite = {
			{ 0.00, 0, 0, 0, 0, 0, 0, "tenu" },
			{ 0.41, 0.30, -0.160, -0.10, 0.06, 0.05, 0.20, "tenu" },
			{ 0.60, 0.32, -0.166, -0.11, 0.08, 0.07, 0.245, "tenu" },
			{ 0.68, 0.32, -0.164, -0.11, 0.07, 0.07, 0.22, "tenu" },
			{ 0.865, 0, -0.010, 0.008, -0.014, 0, 0, "vif" },             -- calée (1,90 s)
			{ 1.00, 0, 0, 0, 0, 0, 0 },
		},
	},
}

---------------------------------------------------------------------------
-- LE BATTEMENT
---------------------------------------------------------------------------
-- une aile lancée d'un coup : monte en m s, revient en r s, dépasse un peu et s'amortit (0 -> 1 -> -0,19 -> 0,04 -> 0)
local function battement(x, m, r)
	if x <= 0 then return 0 end
	if x < m then return out3(x / m) end
	local y = (x - m) / r
	if y > 4.5 then return 0 end
	return math.exp(-1.7 * y) * (math.cos(3.4 * y) + 0.5 * math.sin(3.4 * y))
end
-- une piste d'angles (voir PISTES) ; repos = la valeur de « false »
local COURBES = { vif = out3, lent = in2 }
local function piste(cles, x, repos)
	local n = #cles
	if x <= cles[1][1] then return cles[1][2] or repos end
	for i = 1, n - 1 do
		local a, b = cles[i], cles[i + 1]
		if x < b[1] then
			local u = (COURBES[a[3]] or doux)((x - a[1]) / (b[1] - a[1]))
			local va, vb = a[2] or repos, b[2] or repos
			return va + (vb - va) * u
		end
	end
	return cles[n][2] or repos
end
-- l'envol d'un kill : petits coups d'aile de plus en plus hauts, un par note, puis le grand et ses restes. Renvoie des degrés au-dessus
-- du repos ; haut = jusqu'où monte le grand
local function envol(x, rang, haut)
	local notes = NOTES[rang]
	local n = #notes
	local grand = notes[n] + (rang == 5 and 0.028 or n == 1 and 0.050 or 0.022)
	if x >= grand then return haut * battement(x - grand + 1e-4, 1e-4, rang == 5 and 0.44 or 0.28 + 0.02 * rang) end
	local avant, creux = 0, 0
	for i = 1, n do
		local s = i == n and grand or notes[i] + (i == 1 and 0.040 or 0.016)
		local h = i == n and haut or haut * (0.40 + 0.07 * i)
		local depart = i == 1 and 0 or (notes[i] - (rang == 5 and i == n and 0.028 or 0.018))
		if x < depart then
			-- elles redescendent vers le creux
			local fin = i == n and rang == 5 and -12 or haut * (0.10 + 0.04 * i) -- (avant le grand coup, elles prennent leur élan)
			return avant + (fin - avant) * doux(seg(x, creux, depart))
		end
		if x < s then
			local bas = i == 1 and 0 or (i == n and rang == 5 and -12 or haut * (0.10 + 0.04 * i))
			return bas + (h - bas) * (i == n and rang == 5 and doux or out3)(seg(x, depart, s))
		end
		avant, creux = h, s
	end
	return avant
end

---------------------------------------------------------------------------
-- LE PETIT MONARQUE (ReplicatedStorage.MonarchEffets : celui du finisher du couteau)
---------------------------------------------------------------------------
local gab
function M.gabarits()
	if not gab then gab = O.gabarits(ReplicatedStorage:FindFirstChild("MonarchEffets")) end
	return gab
end
local ENVERGURE = 0.056 -- (mètres du modèle) bien plus petit que l'arme, assez grand pour se voir en main
local function creerMonarque(w, vue)
	local G = M.gabarits()
	if not (G and G.Monarque_Corps and w.ech) then return nil end
	local long = ENVERGURE * w.S / 1.1 -- (le modèle fait 1,1 d'envergure)
	local mo = { pieces = {}, long = long }
	for nom, sens in pairs({ Monarque_Corps = 0, Monarque_Cadre_D = 1, Monarque_Vitrail_D = 1, Monarque_Cadre_G = -1, Monarque_Vitrail_G = -1 }) do
		local g = G[nom]
		if g then
			local c = g.src:Clone()
			local vitrail = string.find(nom, "Vitrail", 1, true) ~= nil
			c.Size = g.taille * long * w.ech
			c.Material = vitrail and Enum.Material.Neon or Enum.Material.SmoothPlastic
			c.Color = vitrail and ORANGE or BLANC
			c.Transparency = 1
			local cle = "SW_" .. nom
			O.ajouterPiece(vue, c, cle)
			table.insert(mo.pieces, { p = c, cle = cle, sens = sens, rel = CFrame.new(g.rel.Position * long) * g.rel.Rotation, vu = 1 })
		end
	end
	return mo
end
-- cf = sa place dans le repère de l'outil (avant = -Z) ; nil = caché ; a = ailes relevées (rad). (0,05 et jamais 0 : à peine transparent, il
-- échappe au contour noir de l'arme en main, qui le noierait)
local function placerMonarque(mo, cf, a, ex, fondu)
	if not mo then return end
	local v = cf and math.max(fondu or 0, 0.05) or 1
	for _, x in ipairs(mo.pieces) do
		if math.abs(x.vu - v) > 0.01 then
			x.vu = v
			x.p.Transparency = v
		end
		if cf then ex[x.cle] = (x.sens == 0 and cf or cf * CFrame.Angles(0, 0, x.sens * a)) * x.rel end
	end
end
-- son vol, en mètres du modèle : il descend de la droite, fait une boucle au-dessus de la bouche, se pose ; il repart en montant.
-- (toujours du côté droit du canon : jamais devant le réticule)
local function volMonarque(w, g)
	local pos, a, nez
	local pose = CFrame.new(w.pt(GUIDON)) * CFrame.Angles(0.42, 0.10, 0)
	if g < VISI.pose then
		local u = seg(g, VISI.vient, VISI.pose)
		local function chemin(v)
			local boucle = PI * 2 * doux(v) * 1.0 - 0.5
			local r = 0.052 * (1 - v) ^ 0.7
			local c = GUIDON:Lerp(Vector3.new(0.150, 0.225, -0.150), (1 - v) ^ 1.5)
			return c + Vector3.new(r * math.cos(boucle), 0.35 * r * math.sin(boucle), r * 1.1 * math.sin(boucle))
		end
		pos = chemin(u)
		nez = chemin(math.min(u + 0.03, 1)) - chemin(math.max(u - 0.03, 0))
		-- il se laisse planer entre deux coups d'aile (un par son)
		a = 0.30 + 0.16 * math.sin(g * 21)
		for _, m in ipairs(VISI.approche) do
			a += 0.95 * battement(g - m + 0.035, 0.035, 0.11)
			pos += Vector3.new(0, 0.007 * battement(g - m, 0.06, 0.16), 0)
		end
		local fin = doux(seg(g, VISI.pose - 0.15, VISI.pose))
		a += (1.15 - a) * fin
	elseif g < VISI.part then
		pos = GUIDON
		-- posé : ailes relevées, qui respirent ; il bat une fois
		a = 1.15 + 0.10 * math.sin((g - VISI.pose) * 5) - 0.30 * pic(g - VISI.pose, 0.02, 0.16) - 1.15 * pic(g - VISI.bat + 0.05, 0.06, 0.16)
	else
		local u = seg(g, VISI.part, VISI.fin)
		pos = GUIDON + Vector3.new(0.085 * u ^ 1.3 + 0.012 * math.sin(u * 7), 0.150 * out3(u) * 0.55 + 0.055 * u, 0.02 * u)
		nez = Vector3.new(0.6, 0.5, -0.5)
		a = 0.55
		for _, m in ipairs(VISI.depart) do a += 0.85 * battement(g - m + 0.03, 0.035, 0.07) end
		a = 1.15 + (a - 1.15) * seg(g, VISI.part, VISI.part + 0.03)
	end
	local cf = CFrame.new(w.pt(pos))
	local cap = nez and nez.Magnitude > 1e-5 and math.atan2(-nez.X, -nez.Z) or 0
	local monte = nez and nez.Magnitude > 1e-5 and math.clamp(math.asin(math.clamp(nez.Unit.Y, -1, 1)), -0.5, 0.7) or 0
	local vol = cf * CFrame.Angles(0, cap, 0) * CFrame.Angles(0.35 + 0.5 * monte, 0, 0)
	if g < VISI.pose then
		vol = vol:Lerp(pose, doux(seg(g, VISI.pose - 0.22, VISI.pose)))
	elseif g < VISI.part then
		vol = pose * CFrame.Angles(0, 0.10 * math.sin((g - VISI.pose) * 2.2), 0)
	else
		vol = pose.Rotation:Lerp(vol.Rotation, doux(seg(g, VISI.part, VISI.part + 0.2))) + cf.Position
	end
	return vol, a, math.max(1 - seg(g, VISI.vient, VISI.vient + 0.14), seg(g, VISI.fin - 0.16, VISI.fin))
end

---------------------------------------------------------------------------
-- PRÉPARATION D'UNE VUE
---------------------------------------------------------------------------
local function preparer(info, vue, etat)
	local w = {
		pistes = {}, faits = {}, ailes = {}, emissifs = {}, points = nil, barillet = {}, detente = {}, lum = {}, coups = {},
		angle = 0, killT = -99, killRang = 1, a1 = nil, suivi = nil, ecart = 0, ecartT = -99, ecartD = 0.1, mode = 0,
		prochain = os.clock() + hasard(3, 6), airs = 0,
	}
	local attr = vue.attributs or {}
	local function v3(x) return (typeof(x) == "Vector3") and x or nil end
	local vG, vD = v3(attr.AxeVoilure_G), v3(attr.AxeVoilure_D)
	w.S = vG and vD and (vD - vG).Magnitude / 0.021 or 8.71
	w.o = (vG or Vector3.new(-0.0105, 0.087, -0.159) * w.S) - REF * w.S
	w.pt = function(p) return w.o + p * w.S end -- un point du modèle (mètres) dans le repère de l'outil
	for nom, piece in pairs(info.pieces) do
		local p = piece.p
		if p then
			local cote, i = string.match(nom, "^Voilure_(%a)_(%d)$")
			if cote and AILES[cote] then
				table.insert(w.ailes, { nom = nom, f = AILES[cote], i = tonumber(i) })
			elseif string.sub(nom, 1, 15) == "Barillet_Point_" then
				p.Material = Enum.Material.SmoothPlastic
			end
			if string.sub(nom, 1, 8) == "Barillet" then
				table.insert(w.barillet, nom)
			elseif string.sub(nom, 1, 7) == "Detente" then
				table.insert(w.detente, nom)
			end
			-- la lumière des alvéoles : carte émissive des ailes et du dos (en erreur : pas de carte, la pièce reste comme elle est)
			if cote or nom == "Corps_Carcasse" then
				pcall(function()
					local s = p:FindFirstChildOfClass("SurfaceAppearance")
					s.EmissiveStrength = 0
					table.insert(w.emissifs, { s = s, k = cote and 1 or 0.7, v = 0 })
				end)
			end
		end
	end
	local centre = etat.centre
	w.cartouches = centre and O.chambres(info, centre, "Barillet_Cartouche_") or nil
	w.points = centre and O.chambres(info, centre, "Barillet_Point_") or nil
	if w.cartouches then vue.cartouchesModele = true end -- (ClientJeu : pas de douilles « génériques » en plus)

	local aC, e = O.repere(info, "SW_Barillet", centre or w.pt(Vector3.new(0, 0.0465, -0.0185)))
	if aC then
		w.ech = e
		w.aG, w.aD = O.repere(info, "SW_AileG", w.pt(REF)), O.repere(info, "SW_AileD", w.pt(AILES.D.p))
		local function ecailles(a, vit, cone, dir)
			local em = O.emetteur(a, {
				Texture = M.IMAGES.ecaille, Color = ColorSequence.new(ECAILLE, BRUNE), LightEmission = 0.35, Lifetime = nombre(0.38, 0.62),
				Speed = nombre(vit[1] * e, vit[2] * e), SpreadAngle = Vector2.new(cone, cone), EmissionDirection = dir, Drag = 2.6,
				Acceleration = Vector3.new(0, -1.1 * e, 0), Rotation = nombre(0, 360), RotSpeed = nombre(-170, 170),
				Size = suite(0, 0.12 * e, 0.2, 0.17 * e, 0.7, 0.15 * e, 1, 0.06 * e), Transparency = suite(0, 0, 0.65, 0.1, 1, 1),
			})
			em.FlipbookLayout, em.FlipbookMode = Enum.ParticleFlipbookLayout.Grid4x4, Enum.ParticleFlipbookMode.Loop
			em.FlipbookFramerate, em.FlipbookStartRandom = nombre(16, 28), true
			return em
		end
		-- à droite elles s'envolent, à gauche elles tombent : aucune ne passe devant le réticule, qui est juste au-dessus de l'aile avant gauche
		w.eG, w.eD = ecailles(w.aG, { 1.3, 3.2 }, 40, Enum.NormalId.Bottom), ecailles(w.aD, { 1.1, 2.9 }, 36, Enum.NormalId.Top)
		w.tG, w.tD = ecailles(w.aG, { 0.1, 0.5 }, 60, Enum.NormalId.Bottom), ecailles(w.aD, { 0.1, 0.5 }, 60, Enum.NormalId.Bottom) -- (elles tombent des ailes)
		w.eBar = ecailles(aC, { 0.5, 1.3 }, 45, Enum.NormalId.Top)
		local function lueur(a, taille, vie, opacite)
			return O.emetteur(a, {
				Texture = M.IMAGES.lueur, Color = ColorSequence.new(AMBRE, AIR), LightEmission = 0.6, Lifetime = nombre(vie, vie), Speed = nombre(0, 0),
				Size = suite(0, taille * 0.5 * e, 0.3, taille * e, 1, taille * 1.25 * e), Transparency = suite(0, 1, 0.2, opacite, 1, 1),
			})
		end
		w.lG, w.lD = lueur(w.aG, 1.1, 0.30, 0.55), lueur(w.aD, 1.1, 0.30, 0.55) -- le souffle de lumière d'un kill
		w.rG, w.rD = lueur(w.aG, 0.42, 0.42, 0.30), lueur(w.aD, 0.42, 0.42, 0.30) -- le reflet du soleil sur une aile
	end
	if w.ech then w.jets = { w.eG, w.eD, w.tG, w.tD, w.eBar, w.lG, w.lD, w.rG, w.rD } end
	if (etat.tir or 0) < (etat.sortie or 0) then w.faits.tir, w.faits.ecTir = etat.tir, etat.tir end -- (coup parti avant cette sortie : déjà entendu)
	info.premium = w
	M.vue = w -- (le tir à vide fait sursauter les ailes de l'arme en main)
	return w
end

local PISTES_SONS = { "recharge", "inspect", "sortie", "attenteVisite", "attenteSoleil" }
function M.nettoyer(info)
	local w = info and info.premium
	if not w then return end
	for _, cle in ipairs(PISTES_SONS) do B.arreter(w, cle) end
	if M.vue == w then M.vue = nil end
end

-- TIR À VIDE : un clic, et les ailes sursautent pour rien (0,06 puis 0,11 s)
function M.son(cle, volume, vitesse)
	if cle == "vide" and M.vue then M.vue.videT = os.clock() end
	return B.son(cle, volume, vitesse)
end

function M.kill(info, rang)
	local w = info and info.premium
	if not w then return end
	w.killT = os.clock()
	w.killRang = math.max(1, math.floor(tonumber(rang) or 1))
end

-- SON DE LA SÉRIE : un seul volume (la montée est dans les fichiers) ; aux rangs 4 et plus il s'éteint de 0,60 à 0,68 s, pour laisser le
-- silence du finisher ; jamais deux sons de kill l'un sur l'autre
local pisteKill
function M.sonKill(rang, volume)
	local n = math.max(1, math.floor(tonumber(rang) or 1))
	if pisteKill then B.couper(pisteKill, 0.05) end
	local id = M.SONS.kills[math.min(n, 5)]
	if B.pret(id) then
		local s = B.jouer(id, VOL.kill * (volume or 0.8), (n <= 5 or n % 5 == 0) and 1 or (1 + 0.03 * (n % 5)), 3)
		pisteKill = s
		if n >= 4 then task.delay(0.60, B.couper, s, 0.08) end
	else
		pisteKill = B.jouer(P.CLUNK, 0.7 * (volume or 0.8), 0.75 + 0.08 * math.min(n, 6), 1.6)
	end
	return true
end

---------------------------------------------------------------------------
-- LUMIÈRES (rien n'est réécrit tant que ça ne change pas à l'œil)
---------------------------------------------------------------------------
-- un point d'or, mat : v = 0 éteint, 1 chargé ; vif = l'instant où il se rallume (néon)
local function eclairer(w, p, v, vif)
	local q = vif and -1 or math.floor(math.clamp(v, 0, 1) * 30 + 0.5)
	local avant = w.lum[p]
	if avant ~= q then
		w.lum[p] = q
		if vif or avant == -1 then p.Material = vif and Enum.Material.Neon or Enum.Material.SmoothPlastic end
		p.Color = vif and BRAISE or OR_NUIT:Lerp(OR, q / 30)
	end
end
-- les alvéoles des ailes et du dos, par pas de 0,05
local function alveoles(w, v)
	for _, e in ipairs(w.emissifs) do
		local x = math.floor(math.clamp(v, 0, 1.6) * e.k * 20 + 0.5) / 20
		if x ~= e.v then
			e.v = x
			e.s.EmissiveStrength = x
		end
	end
end
-- le milieu de l'aile arrière ouverte de `a` degrés (repère de l'outil) : c'est de là que partent les écailles (l'aile avant est trop près
-- du réticule)
local function surAile(w, f, a)
	return w.pt(f.p + CFrame.fromAxisAngle(f.a, math.rad(a)):VectorToWorldSpace(Vector3.new(f.c * 0.012, -0.034, 0.046)))
end

---------------------------------------------------------------------------
-- CHAQUE IMAGE : décalage de chaque pièce (repère de l'outil)
---------------------------------------------------------------------------
function M.offsets(info, vue, etat, t)
	local w = info.premium or preparer(info, vue, etat)
	M.vue = w
	local vol = etat.volume or 0.8
	local dt = math.clamp(t - (w.tPrec or t), 0, 0.1)
	w.tPrec = t
	local ads = etat.ads or 0
	M.enVisee = ads > 0.5
	local libre = ads < 0.05
	if w.libre and not libre and w.jets then -- on vise : les écailles encore en vol disparaissent, rien ne passe devant la cible
		for _, e in ipairs(w.jets) do e:Clear() end
	end
	w.libre = libre
	local ex = {}
	local serie = math.max(0, math.floor(tonumber(etat.serie) or 0))
	local rang = math.min(serie, 5)
	local s = etat.sortie and (t - etat.sortie) or 99
	local dtTir = t - (etat.tir or -99)
	if w.videT and math.abs((etat.tir or -99) - w.videT) < 0.1 then dtTir = 99 end -- (clic à vide : pas un tir)
	local dtKill = t - w.killT

	-- sortie
	if s >= 0 and s < 0.7 and unique(w, "sortie", etat.sortie) then B.anim(w, "sortie", vol, 1, 1.8) end

	-- tir : la détonation d'abord, nette ; le battement de soie (jamais deux fois la même hauteur) et la mécanique dessous
	if dtTir >= 0 and dtTir < 0.3 and unique(w, "tir", etat.tir) then
		if B.pret(M.SONS.tir) then B.jouer(M.SONS.tir, VOL.tir * vol, 0.98 + math.random() * 0.04, 2) end
		if B.pret(M.SONS.tirCouche) then B.jouer(M.SONS.tirCouche, VOL.tirCouche * vol, 0.97 + math.random() * 0.06, 1.5) end
		if B.pret(M.SONS.tirMeca) then B.jouer(M.SONS.tirMeca, VOL.tirMeca * vol, 1, 1) end
		table.insert(w.coups, { t = etat.tir, r = hasard(0.22, 0.26), k = hasard(0.94, 1.04), tir = true })
		if #w.coups > 3 then table.remove(w.coups, 1) end
	end

	-- recharge
	local pR, tR
	if etat.recharge then
		local duree = etat.rechargeDuree or 2
		pR = math.clamp((t - etat.recharge) / duree, 0, 1)
		tR = pR * 2
		if pR < 1 and unique(w, "recharge", etat.recharge) then B.anim(w, "recharge", vol, 2 / duree, duree + 0.8) end
	elseif w.faits.recharge then
		w.faits.recharge = nil
		B.arreter(w, "recharge")
	end

	-- inspection
	local ti = etat.inspect and (t - etat.inspect) * (INSP.duree / (etat.inspectDuree or INSP.duree)) or nil
	if ti then
		local duree = etat.inspectDuree or INSP.duree
		if ti >= 0 and unique(w, "inspect", etat.inspect) then B.anim(w, "inspect", vol, INSP.duree / duree, duree + 0.8) end
	elseif w.faits.inspect then
		w.faits.inspect = nil
		B.arreter(w, "inspect")
	end

	-- attentes
	local geste = etat.gesteDebut and etat.geste or nil
	local cle = (geste == M.ATTENTES[1] and "attenteVisite") or (geste == M.ATTENTES[2] and "attenteSoleil") or nil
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
	local visite = cle == "attenteVisite" and gA or nil
	local coupee = etat.gesteRef and etat.gesteRef.annuleA -- (on tire, on vise, on bouge : la main revient en 0,15 s ; les ailes n'attendent pas)
	if coupee then gA = nil end
	local gV = cle == "attenteVisite" and gA or nil
	local gS = cle == "attenteSoleil" and gA or nil

	-- LES AILES ------------------------------------------------------------------
	-- l'ouverture du moment : un peu plus à chaque kill ; en l'air elles s'écartent, en glissade le vent les couche
	w.ouv = (w.ouv or OUVERT[rang]) + (OUVERT[rang] - (w.ouv or OUVERT[rang])) * (1 - math.exp(-dt * 7))
	w.airs += ((etat.enAir or 0) * 11 - (etat.glisse or 0) * 9 - (etat.atterrissage or 0) * 10 - w.airs) * (1 - math.exp(-dt * 12))
	local repos = w.ouv + w.airs
	repos += (math.min(repos, VISEE.repos) - repos) * ads
	-- le souffle : à peine visible ; l'aller et le retour n'ont pas la même durée
	local phase = t * PI * 2 / SOUFFLE.duree
	local souffle = math.sin(phase + 0.35 * math.sin(phase)) * (1 - 0.6 * ads)
	local cles, x, mode, duree = nil, nil, 0, 0.10
	if ti then
		cles, x, mode = PISTES.inspect, ti, etat.inspect
	elseif pR and pR < 1 then
		cles, x, mode = PISTES.recharge, tR, etat.recharge
	elseif gV then
		cles, x, mode = PISTES.visite, gV, etat.gesteDebut
	elseif gS then
		cles, x, mode = PISTES.soleil, gS, etat.gesteDebut
	elseif s >= 0 and s < 0.85 then
		cles, x, mode = PISTES.sortie, s, etat.sortie
	end
	local a1 = repos + SOUFFLE.angle * souffle
	if cles then a1 = piste(cles, x, a1) end
	local enVol = dtKill >= 0 and dtKill < 2.2
	if enVol then mode, duree = mode + w.killT * 1e-3, 0.05 end
	local coup = 0 -- ce qui s'ajoute : tirs, kill, sursauts
	for i = #w.coups, 1, -1 do
		local c = w.coups[i]
		local d = t - c.t
		if d > 1.3 then
			table.remove(w.coups, i)
		elseif not (c.tir and enVol and math.abs(c.t - w.killT) < 0.2) then -- (le tir qui tue : son battement devient l'envol)
			local haut = c.tir and math.max(TIR + 0.35 * (repos - OUVERT[0]) - repos, 24) or c.h
			haut += (math.min(haut, VISEE.tir - repos) - haut) * ads
			coup += haut * c.k * battement(d, c.m or 0.05, c.r)
		end
	end
	if enVol then
		local r = math.min(w.killRang, 5)
		local haut = SOMMET[r] - OUVERT[rang]
		haut += (VISEE.tir - repos - haut) * ads
		coup += envol(dtKill, r, haut)
	end
	if w.videT and t - w.videT < 0.6 then
		local d = t - w.videT
		coup += (13 - 7 * ads) * (pic(d - 0.036, 0.028, 0.030) + 0.6 * pic(d - 0.090, 0.023, 0.10))
	end
	if tR then
		for j = 0, 5 do coup -= 5 * pic(tR - (RECH.chargement + j * RECH.pas) * 2 - 0.002, 0.018, 0.07) end -- chaque cartouche les secoue
		coup += 5 * pic(tR - 1.800, 0.02, 0.12)
	end
	if s < 1 then coup -= 5 * pic(s - 0.588, 0.018, 0.10) end
	if ti then
		coup -= 6 * pic(ti - 1.052, 0.02, 0.09) -- fermées : elles rebondissent à peine
		for _, m in ipairs(INSP.fremit) do coup -= 10 * (pic(ti - m + 0.03, 0.03, 0.035) + 0.5 * pic(ti - m - 0.035, 0.025, 0.05)) end
		for _, m in ipairs(INSP.crans) do coup -= 4 * pic(ti - m, 0.014, 0.05) end
		coup += 9 * pic(ti - INSP.claque, 0.03, 0.09) -- plaquées : elles rebondissent sur le flanc
		coup -= 5 * pic(ti - INSP.calee, 0.02, 0.10)
	end
	if gV then coup -= 7 * pic(gV - VISI.pose, 0.02, 0.14) end -- le petit monarque se pose : elles plient
	if gS then coup -= 4 * pic(gS - SOLE.tic, 0.02, 0.08) end
	a1 += coup

	-- un geste coupé, relancé, un kill : l'aile part d'où elle est, et rejoint la suite en 0,1 s
	if w.a1 and mode ~= w.mode then
		w.ecart, w.ecartT, w.ecartD = w.brut - a1, t, duree
	end
	w.mode = mode
	if t - w.ecartT < w.ecartD then a1 += w.ecart * (1 - doux(seg(t, w.ecartT, w.ecartT + w.ecartD))) end
	w.brut = a1
	a1 = math.clamp(a1, 0, FERME + (VISEE.tir - FERME) * doux(ads))
	w.a1 = a1

	-- l'aile arrière : à la montée elle traîne, à la descente elle part la première ; au repos elle respire 0,12 s plus tard
	w.suivi = (w.suivi or a1) + (a1 - (w.suivi or a1)) * (1 - math.exp(-dt / 0.030))
	local d = a1 - w.suivi
	local traine = d >= 0 and TRAINE * (1 - math.exp(-d / TRAINE)) or math.min(-0.45 * d, 7)
	local pli = seg(a1, 0, 12) * (1 - seg(a1, 145, FERME)) -- (plaquées ou relevées, les deux ailes se touchent)
	traine += (2.4 + 1.3 * math.sin(phase - 0.24)) * pli
	local a2 = math.clamp(a1 - traine, math.max(a1 - TRAINE, 0), a1 + AVANCE)
	local biais = 0.9 * math.sin(t * 1.31 + 1) * pli * (1 - ads) -- (les deux flancs ne sont jamais tout à fait d'accord)
	for _, v in ipairs(w.ailes) do
		local a = (v.i == 1 and a1 or a2) + biais * v.f.c
		ex[v.nom] = autour(w.pt(v.f.p), CFrame.fromAxisAngle(v.f.a, math.rad(a)))
	end
	w.angles = { a1, a2 } -- (lu par le banc d'essai)

	-- au repos, de temps en temps, un frisson ; à 5 kills et plus, un vrai coup d'aile lent, et une écaille tombe
	if t > w.prochain then
		w.prochain = t + (serie >= 5 and hasard(2.2, 3.8) or hasard(4, 8))
		if mode == 0 and ads < 0.05 and dtTir > 1 and dtKill > 2.4 then
			if serie >= 5 then
				table.insert(w.coups, { t = t, h = hasard(13, 19), k = 1, m = 0.16, r = 0.42 })
				jeter("ecaille", math.random() < 0.5 and w.tG or w.tD, 1)
			else
				table.insert(w.coups, { t = t, h = hasard(4, 7) + rang, k = 1, m = 0.06, r = 0.13 })
			end
		end
	end

	-- LES ÉCAILLES ET LA LUMIÈRE -------------------------------------------------
	if w.ech then
		local function poserReperes()
			w.aG.Position, w.aD.Position = surAile(w, AILES.G, a1) * w.ech, surAile(w, AILES.D, a1) * w.ech
		end
		if libre and dtTir >= 0.03 and dtTir < 0.2 and unique(w, "ecTir", etat.tir) and not enVol then
			poserReperes()
			jeter("ecaille", w.eG, 1)
			jeter("ecaille", w.eD, 1)
		end
		if w.killT > 0 and libre then
			-- l'envol : quelques écailles à chaque coup d'aile, le gros au dernier (6 au 1er kill, 16 au 5e)
			local r = math.min(w.killRang, 5)
			local notes = NOTES[r]
			for i, m in ipairs(notes) do
				if dtKill >= m + 0.02 and dtKill < m + 0.20 and unique(w, "ecKill" .. i, w.killT) then
					poserReperes()
					local n = i == #notes and (r == 5 and 6 or 3) or 1
					jeter("ecaille", w.eG, n)
					jeter("ecaille", w.eD, n)
					if i == #notes and r >= 4 then
						jeter("lueur", w.lG, 1)
						jeter("lueur", w.lD, 1)
					end
				end
			end
		end
		if s >= 0.40 and s < 0.55 and libre and unique(w, "ecSortie", etat.sortie) then
			poserReperes()
			jeter("ecaille", w.eG, 2)
			jeter("ecaille", w.eD, 1)
		end
		if ti and ti >= INSP.eclot and ti < INSP.eclot + 0.2 and unique(w, "ecInsp", etat.inspect) then
			poserReperes()
			jeter("ecaille", w.eG, 5)
			jeter("ecaille", w.eD, 5)
		end
		if gS then
			for i, m in ipairs({ SOLE.lumiere[1], SOLE.lumiere[1] + 0.20 }) do -- la lumière passe d'une aile à l'autre
				if gS >= m and gS < m + 0.2 and unique(w, "ecSole" .. i, etat.gesteDebut) then
					poserReperes()
					jeter("lueur", i == 1 and w.rG or w.rD, 1)
				end
			end
		end
	end
	local lum = LUEUR[rang]
	w.lueur = (w.lueur or lum) + (lum - (w.lueur or lum)) * (1 - math.exp(-dt * 5))
	lum = w.lueur * (1 + 0.10 * souffle)
	if dtTir >= 0 and dtTir < 0.5 then lum += 0.30 * pic(dtTir, 0.03, 0.30) end
	if enVol then
		local m = NOTES[math.min(w.killRang, 5)]
		lum += (0.45 + 0.09 * math.min(w.killRang, 5)) * pic(dtKill - m[#m], 0.05, 0.75)
		for i = 1, #m - 1 do lum += 0.30 * pic(dtKill - m[i], 0.02, 0.06) end
	end
	if s < 1.2 then lum = lum * seg(s, 0.38, 0.42) + 0.55 * pic(s - 0.385, 0.03, 0.45) end
	if ti then
		lum *= 1 - seg(ti, 0.5, 1.0) * (1 - seg(ti, 1.58, 1.60)) -- fermées : rien que le jade et l'or
		lum += 0.9 * pic(ti - 1.575, 0.04, 0.9) + 0.35 * seg(ti, 1.60, 1.66) * (1 - seg(ti, 3.90, 4.00))
	end
	if gV then lum += 0.35 * pic(gV - VISI.repond + 0.06, 0.08, 0.35) end
	if gS then lum += 0.75 * doux(seg(gS, SOLE.ouvre[2] - 0.2, 1.12)) * (1 - doux(seg(gS, 1.35, 1.80))) end
	alveoles(w, lum * (1 - (1 - VISEE.lueur) * ads))

	-- LE PETIT MONARQUE ------------------------------------------------------------
	if visite and visite < VISI.fin then
		if w.monarque == nil then w.monarque = creerMonarque(w, vue) or false end
		if w.monarque and visite >= VISI.vient then
			local cf, a, fondu = volMonarque(w, visite)
			placerMonarque(w.monarque, cf, a, ex, math.max(fondu, coupee and seg(t, coupee, coupee + 0.12) or 0))
		end
	elseif w.monarque then
		placerMonarque(w.monarque, nil, 0, ex)
	end

	-- LE BARILLET, SES CARTOUCHES ET SES POINTS D'OR -------------------------------
	local C = etat.centre
	if C then
		local ang = O.barillet(w, etat, t)
		if ti and ti >= INSP.crans[1] - 0.06 and ti < INSP.crans[6] + 0.1 then
			for _, c in ipairs(INSP.crans) do ang += math.rad(60) * outBack(seg(ti, c - 0.045, c + 0.012), 1.2) end
		end
		local cfBar = autour(C, CFrame.Angles(0, 0, ang))
		for _, nom in ipairs(w.barillet) do ex[nom] = cfBar end
		for k = 0, 5 do
			local tiree, r = O.tiree(w, etat, k)
			local ch = w.cartouches and w.cartouches[k]
			local plein, tr, decal, vif = tiree and 0 or 1, tiree and 1 or 0, nil, false
			if pR then
				local cale = RECH.chargement + r * RECH.pas
				local u = tR - DOUILLES[r + 1]
				if u < 0.18 then
					-- les six douilles (les vides aussi) sortent une par une, légères, et tombent
					if pR >= RECH.ejection then
						local v = seg(u, 0, 0.18)
						tr, plein = seg(v, 0.55, 1), plein * (1 - seg(u, 0, 0.06))
						if ch and v > 0 then -- elle recule hors de sa chambre, puis bascule et tombe
							local chute = seg(v, 0.3, 1)
							-- (l'arme est couchée de 45° sur la gauche : le bas est en bas à gauche de l'outil, loin de la carcasse et de la main)
							local bas = 6.5 * ch.r * chute * chute
							decal = CFrame.new(-bas, -bas, ch.r * 3.0 * out3(v)) * autour(ch.piece.o.Position, CFrame.Angles((1.0 + 0.25 * (r % 3)) * chute, 0.3 * (r % 2 - 0.5) * chute, 0))
						end
					end
				else
					local u = seg(pR, cale - 0.028, cale + 0.001)
					tr = 1 - seg(u, 0, 0.4)
					decal = ch and u < 1 and CFrame.new(0, 0, ch.r * 3.2 * (1 - out3(u))) or nil
					plein = pR >= cale and 1 or 0
					vif = pR >= cale and (pR - cale) * 2 < ECLAT
					if u >= 1 and pR < cale + 0.05 and libre and unique(w, "ecBar" .. r, etat.recharge) then jeter("ecaille", w.eBar, 1) end
				end
			elseif tiree and r == 5 and dtTir < 0.30 then
				plein = 1 - out3(seg(dtTir, 0, 0.26)) -- le point qu'on vient de dépenser s'éteint
			end
			if ti then
				local c = INSP.crans[r + 1]
				vif = not tiree and ti >= c and ti - c < ECLAT
			end
			if ch then
				if math.abs(ch.piece.p.Transparency - tr) > 0.01 then ch.piece.p.Transparency = tr end
				if decal then ex[ch.piece.nom] = cfBar * decal end
			end
			local h = w.points and w.points[k]
			if h then eclairer(w, h.piece.p, plein, vif) end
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
-- RECHARGE (2 s) : le trajet de la main est celui du Cursed Treasure, au millième près : même poids, mêmes délais.
--   0,00-0,08  le barillet de jade bascule (0,10 s) ; les ailes se lèvent
--   0,12-0,32  canon levé, les six douilles tombent une par une (0,36 -> 0,60 s)
--   0,34-0,66  canon baissé : six cartouches, chacune rallume son point d'or (0,80 ... 1,30 s)
--   0,68       le barillet se referme : CLAC (1,36 s), les ailes se plaquent, puis un battement lent (1,50 s)
--   0,90 chien armé (1,80 s) ; 0,94 prêt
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
-- TIR : deux ailes de lumière s'ouvrent devant la bouche (0,09 s), crème au coeur, orange au bord, trois écailles ; en visée, une seule
-- petite aile double, sous la cible. Les pièces sont fabriquées une fois et resservent à chaque tir.
---------------------------------------------------------------------------
local reserve, tourMonde = {}, 0
local function fabriquer(cle, k, vise, parent)
	local g = vise and 0.24 or 1
	local p = O.hote(CFrame.new(0, -500, 0), Vector3.one * 0.05, parent)
	p.Name = "SheriffWingbeatTir"
	local h = { p = p, parent = parent, jets = {} }
	local function jet(nom, n, props) table.insert(h.jets, { nom = nom, e = O.emetteur(p, props), n = n }) end
	local function ailes(teinte1, teinte2, taille, vie, opacite, z)
		local props = {
			Texture = M.IMAGES.ailes, Color = ColorSequence.new(teinte1, teinte2), LightEmission = 0.55, Lifetime = nombre(vie, vie), Speed = nombre(0.5 * k, 0.5 * k),
			EmissionDirection = Enum.NormalId.Front, Rotation = nombre(-9, 9), ZOffset = z * k,
			Size = suite(0, 0.75 * taille * k * g, 0.45, taille * k * g, 1, 1.08 * taille * k * g), Transparency = suite(0, opacite, 0.5, opacite + 0.1, 1, 1),
		}
		props.FlipbookLayout, props.FlipbookMode = Enum.ParticleFlipbookLayout.Grid2x2, Enum.ParticleFlipbookMode.OneShot
		jet("ailes", 1, props)
	end
	ailes(AIR, ECAILLE, 1.8, 0.09, 0.05, 0)
	if not vise then
		ailes(SOIE, AMBRE, 1.1, 0.07, 0.05, 0.05)
		jet("lueur", 1, {
			Texture = M.IMAGES.lueur, Color = ColorSequence.new(SOIE, AMBRE), LightEmission = 0.6, Lifetime = nombre(0.05, 0.05), Speed = nombre(0, 0),
			Size = suite(0, 0.5 * k, 1, 0.8 * k), Transparency = suite(0, 0.3, 1, 1),
		})
		jet("ecaille", 3, {
			Texture = M.IMAGES.ecaille, Color = ColorSequence.new(ECAILLE, BRUNE), LightEmission = 0.4, Lifetime = nombre(0.16, 0.28), Speed = nombre(4 * k, 9 * k),
			EmissionDirection = Enum.NormalId.Right, SpreadAngle = Vector2.new(34, 50), Drag = 5, Rotation = nombre(0, 360), RotSpeed = nombre(-200, 200),
			Size = suite(0, 0.19 * k, 0.6, 0.16 * k, 1, 0.05 * k), Transparency = suite(0, 0, 0.7, 0.15, 1, 1),
			FlipbookLayout = Enum.ParticleFlipbookLayout.Grid4x4, FlipbookMode = Enum.ParticleFlipbookMode.Loop, FlipbookFramerate = nombre(18, 30),
			FlipbookStartRandom = true,
		})
	end
	h.l = O.lumiere(p, AIR, 9 * math.max(k, 0.4))
	h.eteint = TweenService:Create(h.l, TweenInfo.new(0.12), { Brightness = 0 })
	return h
end
function M.tir(position, direction, echelle, parent)
	local k = echelle or 1
	local vise = k < 1 and M.enVisee or false
	parent = parent or workspace
	local cle = k < 1 and (vise and "visee" or "hanche") or nil
	if not cle then -- les autres joueurs : quatre pièces à tour de rôle
		tourMonde = tourMonde % 4 + 1
		cle = "monde" .. tourMonde
	end
	local h = reserve[cle]
	if not (h and h.p.Parent and h.parent == parent) then
		h = fabriquer(cle, k, vise, parent)
		reserve[cle] = h
	end
	local dir = (typeof(direction) == "Vector3" and direction.Magnitude > 1e-3) and direction.Unit or Vector3.zAxis
	h.p.CFrame = CFrame.lookAt(position, position + dir)
	for _, j in ipairs(h.jets) do jeter(j.nom, j.e, j.n) end
	h.l.Brightness = vise and 1.6 or 2.6
	h.eteint:Play()
end
-- tir d'un AUTRE joueur : le battement de soie en 3D au bout de son canon
function M.tirDistant(position, volume)
	return B.distant("tirCouche", position, 0.55 * (volume or 0.8))
end

-- le petit monarque chargé d'avance (sinon il arrive en retard à sa première visite)
task.spawn(function()
	local m = ReplicatedStorage:WaitForChild("MonarchEffets", 20)
	if m then pcall(O.precharger, m) end
end)

return M
