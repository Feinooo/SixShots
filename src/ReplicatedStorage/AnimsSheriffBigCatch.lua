--[[
	SIX SHOTS — « BIG CATCH », le Sheriff (revolver EPIC du bundle BIG CATCH, 2027-01-01) : tout ce qui bouge et tout ce qui sonne.
	ModuleScript « AnimsSheriffBigCatch » dans ReplicatedStorage, branché par SkinsPremium (interface décrite là-bas). Le couteau du
	même bundle a son module à lui, « AnimsBigCatch » : rien de commun, pas même un nom.
	Modèle : blender/bundles/bigcatch/sheriff ; direction artistique : docs/bundles/DIRECTION_ARTISTIQUE.md §2 ; sons :
	audio/bundles/bigcatch (contacts.json : les moments ci-dessous sont les siens, changer les deux ensemble).

	Son idée : un leurre de pêche en bois peint qui se croit vivant. Le comique vient du RYTHME : un temps où rien ne bouge, puis un sursaut.
	  - LA MÂCHOIRE claque à chaque tir, mord dans le vide à l'inspection, avale les cartouches une par une à la recharge ;
	  - LES NAGEOIRES, orange, sont ce que le joueur voit le mieux (il le regarde de dos) : elles respirent, se plaquent au tir, battent
	    une fois par cran du son au kill ; à partir de 3 kills elles restent plus ouvertes, à partir de 5 il ne tient plus en place ;
	  - LES YEUX suivent la souris de quelques degrés ;
	  - TOUTE L'ARME frétille : elle bouge DANS la main (table `corps`), la main garde son trajet de toujours.
	Règles du user : inspection à la main droite SEULE, l'arme ne quitte jamais la main ; rien ne pend, pas de dents, pas de sang. Pas de
	lumière de série (un EPIC), pas de finisher spécial à 5 kills. Purement cosmétique : mêmes durées et mêmes délais que les autres Sheriffs.
]]
local M = {}
local Color3 = require(game:GetService("ReplicatedStorage"):WaitForChild("CouleursSkins")).pour(script) -- couleurs à 10 Robux : voir CouleursSkins

local ReplicatedStorage = game:GetService("ReplicatedStorage")
local TweenService = game:GetService("TweenService")
local O = require(ReplicatedStorage:WaitForChild("OutilsPremium"))
local seg, out3, in2, doux, outBack, cloche, pic, autour = O.seg, O.out3, O.in2, O.doux, O.outBack, O.cloche, O.pic, O.autour
local nombre, suite, unique, emettre, hasard = O.nombre, O.suite, O.unique, O.emettre, O.hasard

---------------------------------------------------------------------------
-- SONS (faits maison : audio/bundles/bigcatch) et IMAGES des particules
---------------------------------------------------------------------------
M.SONS = {
	tir = "rbxassetid://128598607431847", -- détonation sous licence du Creator Store (AS_gun_shot-02), comme les autres premium
	tirCouche = "rbxassetid://106601033803329", -- SB_Tir_Couche (le « pop » de leurre, puis la mâchoire à 0,09 s)
	tirMeca = "rbxassetid://74932791686021",    -- SB_Tir_Meca
	vide = "rbxassetid://101223276912892",      -- SB_Vide
	sortie = "rbxassetid://106372057240927",    -- SB_Sortie (0,85 s)
	recharge = "rbxassetid://103726323944178",  -- SB_Recharge (2,00 s)
	inspect = "rbxassetid://119005405227034",   -- SB_Inspect (4,40 s)
	attenteBulle = "rbxassetid://96374007422733",    -- SB_Attente_Bulle (2,00 s)
	attenteSursaut = "rbxassetid://138475539082315", -- SB_Attente_Sursaut (1,60 s)
	kills = { "rbxassetid://92430334195751", "rbxassetid://104573469303460", "rbxassetid://112219983002730", "rbxassetid://140692561131370",
		"rbxassetid://99619810176463" }, -- SB_Kill_1..5
}
local VOL = { tir = 3.0, tirCouche = 3.0, tirMeca = 1.0, vide = 0.6, sortie = 0.9, recharge = 1.0, inspect = 0.85,
	attenteBulle = 0.8, attenteSursaut = 0.8, kill = 1.25 }
local P = O.PSE
local B = O.banque("SheriffBigCatch", M.SONS, VOL, {
	vide = { { 0, P.CLIC, 0.6, 1.0, 0.2 } },
	sortie = { { 0.05, P.WHOOSH, 0.3, 0.9, 0.3 }, { 0.40, P.CLAC, 0.5, 1.05, 0.3 }, { 0.588, P.CLIC, 0.35, 0.95, 0.15 } },
	recharge = { { 0.10, P.CLAC, 0.45, 1.0, 0.3 }, { 0.80, P.CLIC, 0.35, 0.9, 0.12 }, { 0.90, P.CLIC, 0.35, 0.95, 0.12 },
		{ 1.00, P.CLIC, 0.35, 1.0, 0.12 }, { 1.10, P.CLIC, 0.35, 1.05, 0.12 }, { 1.20, P.CLIC, 0.35, 1.1, 0.12 },
		{ 1.30, P.CLIC, 0.35, 1.15, 0.12 }, { 1.36, P.CLUNK, 0.5, 1.0, 0.3 }, { 1.80, P.CLIC, 0.35, 1.0, 0.15 } },
	inspect = { { 0.0, P.WHOOSH, 0.2, 0.8, 0.4 }, { 2.05, P.CLAC, 0.35, 1.2, 0.2 }, { 2.25, P.CLAC, 0.4, 1.25, 0.2 }, { 4.05, P.CLAC, 0.4, 0.95, 0.3 } },
})
-- clic à vide : la gueule fait « pop » pour rien (voir offsets)
function M.son(cle, volume, vitesse)
	if cle == "vide" then M.videT = os.clock() end
	return B.son(cle, volume, vitesse)
end
-- (la montée de la série est dans les fichiers : même Volume pour les cinq ; la banque commune ajoute 15 % à partir du 5e)
function M.sonKill(rang, volume)
	local n = math.max(1, math.floor(tonumber(rang) or 1))
	return B.kill(n, n >= 5 and (volume or 0.8) / 1.15 or volume)
end

local AUCUNE = "rbxassetid://0"
M.IMAGES = {
	gerbe = "rbxassetid://115352835621412",  -- SB_Gerbe.png (ici, docs/bundles/gestes/bigcatch)
	goutte = "rbxassetid://84591862972620", -- SB_Goutte.png (celle du finisher GULP)
	bulle = "rbxassetid://121587349668770",  -- SB_Bulle.png (GULP)
	cercle = "rbxassetid://139401680775006", -- SB_Cercle.png (GULP)
}
local SECOURS = { -- déjà en ligne : tant que les quatre images ci-dessus ne sont pas envoyées
	gerbe = "rbxassetid://113374688455200", goutte = "rbxasset://textures/particles/sparkles_main.dds",
	bulle = "rbxassetid://80535389390886", cercle = "rbxassetid://80535389390886", lueur = "rbxassetid://113374688455200",
}
local function image(nom) local id = M.IMAGES[nom] return id and id ~= AUCUNE and id or SECOURS[nom] end
task.spawn(function() pcall(O.precharger, nil, { image("gerbe"), image("goutte"), image("bulle"), image("cercle"), SECOURS.lueur }) end)

-- les teintes repères (celles du couteau et du finisher GULP)
local LIGNE = Color3.fromRGB(150, 220, 150)      -- traînée du tir, lueur du coup : vert d'eau pâle
local EAU = Color3.fromRGB(120, 205, 165)        -- le bord des gouttes
local EAU_CLAIRE = Color3.fromRGB(200, 235, 215) -- la gerbe, les gouttes, la bulle
local CREME = Color3.fromRGB(232, 218, 184)      -- le coeur de la gerbe, l'éclat des écailles
M.TRAINEE = LIGNE

---------------------------------------------------------------------------
-- CHARNIÈRES (blender/bundles/bigcatch/sheriff/fiche.json) : points en mètres du modèle, axes de Roblox ; positif = s'ouvre
---------------------------------------------------------------------------
local PIVOT = {
	Machoire = { p = Vector3.new(0, 0.050, -0.172), a = Vector3.new(-1, 0, 0) },
	Nageoire_G = { p = Vector3.new(-0.01113, 0.057078, -0.087017), a = Vector3.new(-0.079964, -0.929582, 0.359838) },
	Nageoire_D = { p = Vector3.new(0.01113, 0.057078, -0.087017), a = Vector3.new(-0.079964, 0.929582, -0.359838) },
	-- a = gauche/droite, b = haut/bas
	Oeil_G = { p = Vector3.new(-0.010147, 0.066573, -0.178262), a = Vector3.new(0.157999, 0.987439, 0), b = Vector3.new(-0.085937, 0.013751, 0.996206) },
	Oeil_D = { p = Vector3.new(0.010147, 0.066573, -0.178262), a = Vector3.new(-0.157999, 0.987439, 0), b = Vector3.new(0.085937, 0.013751, 0.996206) },
}
for _, v in pairs(PIVOT) do v.a = v.a.Unit if v.b then v.b = v.b.Unit end end
local ECART = (PIVOT.Nageoire_D.p - PIVOT.Nageoire_G.p).Magnitude -- pour retrouver l'échelle de l'outil
local BOUCHE = Vector3.new(0, 0.060, -0.2355)
local LEVRES = Vector3.new(0, 0.054, -0.196)     -- autour de la gueule : le « ploc » du 5e kill
local GUEULE = Vector3.new(0, 0.057, -0.214)     -- entre les lèvres : la bulle
local CANON = Vector3.new(0, 0.060, 0)           -- l'axe du canon : il frétille autour
local PRISE = Vector3.new(0, -0.014, 0.028)      -- la paume
local ANNEAU = Vector3.new(0, -0.0075, -0.0175)  -- le trou de l'anneau-pontet : l'index
local BOUTS = { G = Vector3.new(-0.036, 0.066, -0.066), D = Vector3.new(0.036, 0.066, -0.066) } -- le bout des nageoires ouvertes
local ECAILLES = { -- flanc gauche, de la tête vers la queue
	Vector3.new(-0.0165, 0.062, -0.160), Vector3.new(-0.0172, 0.055, -0.141), Vector3.new(-0.0170, 0.063, -0.121),
	Vector3.new(-0.0155, 0.057, -0.103), Vector3.new(-0.0140, 0.064, -0.072),
}
local OUVERTE, NAG_MAX, OEIL_MAX = 18, 55, 8     -- degrés
local REPOS, REPOS_SERIE, REPOS_VISEE = 20, 34, 20 -- nageoires au repos ; à partir de 3 kills ; en visée, jamais plus que ça
local ARME = 0.42                                -- chien armé (rad) : la valeur de ClientJeu

---------------------------------------------------------------------------
-- MOMENTS (s) = audio/bundles/bigcatch/contacts.json
---------------------------------------------------------------------------
local RACCORD = 0.10 -- un geste coupé se remet en ce temps-là
local TIR = { ouvre = 0.03, tient = 0.045, ferme = 0.09 }
local RECH = { ejection = 0.36, pasDouille = 0.048, chute = 0.36, cale = { 0.80, 0.90, 1.00, 1.10, 1.20, 1.30 }, ferme = 1.36, file = { 1.45, 1.70 } }
local INSP = { duree = 4.4, nage = { 0.623, 1.031, 1.440 } }
local BULLE = { sort = 0.30, ploc = 0.95 }
local MONTEE = 0.20 -- (m du modèle : ce que monte la bulle)
local CRANS = { { 0.09 }, { 0.085, 0.16 }, { 0.08, 0.15, 0.22 }, { 0.08, 0.145, 0.21, 0.275 }, { 0.08, 0.14, 0.20, 0.26, 0.32 } }
local PLOC = 0.42

M.SORTIE, M.INSPECT = "sortieSheriffBigCatch", "inspectionSheriffBigCatch"
M.ATTENTES = { "attenteSheriffBigCatchBulle", "attenteSheriffBigCatchSursaut" }

---------------------------------------------------------------------------
-- PISTES : ce qui vit sur l'arme, geste par geste. { seconde, valeur [, courbe vers la clé suivante] }
--   mach  mâchoire (0..18)            nagG, nagD  nageoires (0..55 ; R = leur repos du moment, avec sa respiration)
--   oeilA, oeilB  yeux (-8..8 : vers l'arrière / vers l'avant, bas / haut)          bar  barillet en plus de ses crans
--   lacet, tangage, roulis  toute l'arme DANS la main (+ = nez à gauche, nez en l'air, penchée à gauche)
--   tour  autour de l'index, par l'anneau ; penche  le plan de ce tour      chien  0 abattu, 1 armé (rien = celui du jeu)
---------------------------------------------------------------------------
local R = false
local PISTES = {
	sortie = {
		mach = { { 0, 5 }, { 0.30, 15 }, { 0.352, 16, "lent" }, { 0.40, 0, "vif" }, { 0.425, 3 }, { 0.465, 0 } },
		nagG = { { 0, 2 }, { 0.452, 2, "vif" }, { 0.535, 46 }, { 0.70, R } },
		nagD = { { 0, 2 }, { 0.460, 2, "vif" }, { 0.550, 42 }, { 0.72, R } },
		lacet = { { 0, -5 }, { 0.081, 9 }, { 0.192, -7 }, { 0.300, 4.5 }, { 0.372, -1.5 }, { 0.42, 0 } },
		roulis = { { 0, 0 }, { 0.030, -7 }, { 0.136, 7 }, { 0.246, -5 }, { 0.340, 2.5 }, { 0.41, 0 } },
		chien = { { 0, 0 }, { 0.50, 0, "lent" }, { 0.588, 1, "vif" }, { 0.85, 1 } },
	},
	recharge = {
		mach = { { 0, 0 }, { 0.03, 0, "vif" }, { 0.12, 16 }, { 0.70, 12 }, { 1.36, 0, "vif" }, { 1.385, 2.5 }, { 1.43, 0 } }, -- (+ six bouchées, plus bas)
		nagG = { { 0, R }, { 0.12, 36 }, { 0.70, 28 }, { 1.27, 32, "lent" }, { 1.36, 0, "vif" }, { 1.44, 3, "vif" }, { 1.56, 38 }, { 1.78, R } },
		nagD = { { 0, R }, { 0.12, 36 }, { 0.70, 28 }, { 1.27, 32, "lent" }, { 1.36, 0, "vif" }, { 1.46, 3, "vif" }, { 1.58, 36 }, { 1.80, R } },
		oeilB = { { 0.25, 0 }, { 0.38, -8 }, { 0.68, -8 }, { 0.78, 5 }, { 1.32, 5 }, { 1.40, 0 } },
		oeilA = { { 0.25, 0 }, { 0.38, 8 }, { 1.30, 8 }, { 1.42, 0 } },
		chien = { { 0, 1 }, { 0.14, 0 }, { 1.70, 0, "lent" }, { 1.80, 1, "vif" }, { 2, 1 } },
	},
	inspect = {
		mach = { { 0.44, 0 }, { 0.623, 9 }, { 0.83, 2 }, { 1.031, 9 }, { 1.24, 2 }, { 1.44, 9 }, { 1.62, 0 },
			{ 1.905, 0, "vif" }, { 1.985, 18 }, { 2.005, 18, "lent" }, { 2.05, 0, "vif" }, { 2.072, 2.5 }, { 2.10, 0 },
			{ 2.125, 0, "vif" }, { 2.190, 18 }, { 2.205, 18, "lent" }, { 2.25, 0, "vif" }, { 2.275, 3 }, { 2.32, 0 },
			{ 3.10, 0, "vif" }, { 3.13, 8 }, { 3.24, 0 }, { 4.05, 0, "vif" }, { 4.075, 5 }, { 4.15, 0 } },
		nagG = { { 0, R }, { 0.40, R }, { 0.623, 54 }, { 0.83, 16 }, { 1.031, 5 }, { 1.24, 16 }, { 1.44, 54 }, { 1.64, R }, { 1.90, R }, { 2.04, 6 }, { 2.13, 24 },
			{ 2.24, 6, "vif" }, { 2.34, 50 }, { 2.50, 14 }, { 2.66, 4 }, { 3.09, 4, "vif" }, { 3.16, 48 }, { 3.34, R }, { 3.98, R }, { 4.05, 8, "vif" }, { 4.13, 40 }, { 4.34, R } },
		nagD = { { 0, R }, { 0.40, R }, { 0.623, 5 }, { 0.83, 16 }, { 1.031, 54 }, { 1.24, 16 }, { 1.44, 5 }, { 1.64, R }, { 1.90, R }, { 2.04, 6 }, { 2.13, 24 },
			{ 2.24, 6, "vif" }, { 2.34, 50 }, { 2.50, 14 }, { 2.66, 4 }, { 3.09, 4, "vif" }, { 3.16, 48 }, { 3.34, R }, { 3.98, R }, { 4.05, 8, "vif" }, { 4.13, 40 }, { 4.34, R } },
		oeilA = { { 0.40, 0 }, { 0.623, -5 }, { 1.031, 5 }, { 1.44, -5 }, { 1.70, 0 }, { 1.76, -8 }, { 2.36, -8 }, { 2.42, 8 }, { 2.56, 8 }, { 2.70, 0 } },
		oeilB = { { 1.70, 0 }, { 1.76, 5 }, { 2.30, 5 }, { 2.45, 0 } },
		lacet = { { 1.46, 0 }, { 1.80, 58 }, { 2.29, 58 }, { 2.56, 0 } },
		roulis = { { 0.42, 0 }, { 0.52, -4 }, { 0.72, 5 }, { 0.93, -5 }, { 1.13, 5 }, { 1.34, -5 }, { 1.52, 2 }, { 1.66, 0 } },
		tour = { { 2.45, 0, "lent" }, { 2.62, 50, "droit" }, { 3.10, 360 } },
		penche = { { 2.45, 34 } }, -- (constant : à 0 et à 360 degrés il ne compte pas)
		bar = { { 2.62, 0 }, { 3.05, 60 }, { 3.25, 60, "vif" }, { 3.75, 360 } }, -- (le premier cran se fait caché, pendant le tour : 360 en tout, les chambres vides restent à leur place)
	},
	attenteBulle = {
		mach = { { 0, 0 }, { 0.24, 0, "vif" }, { 0.30, 15 }, { 0.90, 17 }, { 0.975, 17, "lent" }, { 1.03, 0 }, { 1.20, 0 } },
		nagG = { { 0, R }, { 0.94, R, "vif" }, { 0.98, 2 }, { 1.15, 6 }, { 1.222, 50 }, { 1.30, 10 }, { 1.381, 46 }, { 1.56, R } },
		nagD = { { 0, R }, { 0.94, R, "vif" }, { 0.98, 2 }, { 1.15, 6 }, { 1.222, 50 }, { 1.30, 10 }, { 1.381, 46 }, { 1.56, R } },
		oeilB = { { 0.30, 0 }, { 0.42, -3 }, { 0.90, 8 }, { 1.10, 8 }, { 1.20, 0 } },
		tangage = { { 0.20, 0, "vif" }, { 0.30, 3 }, { 0.44, 1 }, { 0.93, 6, "vif" }, { 0.985, -3.5 }, { 1.16, 0 } }, -- (hop, il la crache ; il la regarde monter ; ploc, il rentre la tête)
	},
	attenteSursaut = {
		mach = { { 0, 0 }, { 0.560, 0, "vif" }, { 0.60, 16 }, { 0.655, 4 }, { 0.70, 13 }, { 0.755, 3 }, { 0.80, 10 }, { 0.90, 2 }, { 1.02, 7 }, { 1.16, 2 }, { 1.28, 4 }, { 1.42, 0 } },
		nagG = { { 0, R }, { 0.25, 18 }, { 0.560, 18, "vif" }, { 0.60, 55 }, { 0.65, 14 }, { 0.70, 50 }, { 0.75, 14 }, { 0.80, 42 }, { 0.92, 18 }, { 1.05, 30 }, { 1.40, R } },
		nagD = { { 0, R }, { 0.25, 18 }, { 0.560, 18, "vif" }, { 0.60, 55 }, { 0.65, 14 }, { 0.70, 50 }, { 0.75, 14 }, { 0.80, 42 }, { 0.92, 18 }, { 1.05, 30 }, { 1.40, R } },
		oeilA = { { 0.55, 0, "vif" }, { 0.60, 8 }, { 0.84, 8 }, { 0.90, -8 }, { 1.06, -8 }, { 1.13, 8 }, { 1.28, 8 }, { 1.40, 0 } },
		lacet = { { 0.560, 0, "vif" }, { 0.60, -8 }, { 0.70, 5 }, { 0.80, -4.5 }, { 0.88, 1.2 }, { 0.96, 0 } }, -- (d'abord vers le dehors : le bout ne passe jamais sur la cible)
		roulis = { { 0.560, 0, "vif" }, { 0.60, -9 }, { 0.70, 8 }, { 0.80, -6 }, { 0.90, 2 }, { 0.98, 0 } },
		bar = { { 0.92, 0 }, { 1.095, -8, "lent" }, { 1.12, 0 } },
	},
}
for j, c in ipairs(RECH.cale) do -- il avale chaque cartouche
	local m = PISTES.recharge.mach
	local i = #m - 2
	table.insert(m, i, { c - 0.045, 13, "lent" })
	table.insert(m, i + 1, { c, 5, "vif" })
	table.insert(m, i + 2, j < 6 and { c + 0.05, 13 } or { c + 0.03, 10, "lent" })
end
local VOIES = { "mach", "nagG", "nagD", "oeilA", "oeilB", "bar", "chien" } -- (les nombres ; le reste fait `corps`)

local COURBE = {
	droit = function(u) return u end, lent = in2, vif = function(u) return 1 - (1 - u) * (1 - u) end, doux = doux,
}
local function lirePiste(cles, x, repos)
	if not cles then return nil end
	local n = #cles
	local function v(i) local k = cles[i][2] if k == false then return repos end return k end
	if x <= cles[1][1] then return v(1) end
	for i = 1, n - 1 do
		local a, b = cles[i], cles[i + 1]
		if x <= b[1] then return v(i) + (v(i + 1) - v(i)) * COURBE[a[3] or "doux"]((x - a[1]) / math.max(1e-4, b[1] - a[1])) end
	end
	return v(n)
end

---------------------------------------------------------------------------
-- GESTES (format de ClientJeu : { moment 0..1, x, y, z, tangage, lacet, roulis [, courbe] }) : la main DROITE seulement
---------------------------------------------------------------------------
M.GESTES = {
	-- SORTIE (0,85 s) : le trajet de la main est celui des autres Sheriffs ; il frétille DEDANS (trois fois, de moins en moins), la mâchoire
	-- claque quand la paume se referme (0,40 s), les nageoires s'ouvrent en éventail (0,46), chien armé (0,588)
	sortieSheriffBigCatch = {
		duree = 0.85, bloque = 0.40, cale = 0.47, chien = 0.588,
		droite = {
			{ 0.00, 0.20, -1.42, 0.34, 0.92, 0.16, 0.34, "vif" },
			{ 0.20, 0.10, -0.52, 0.18, 0.78, 0.14, 0.26 },
			{ 0.33, 0.01, 0.055, 0.03, 0.36, 0.05, 0.10, "lent" },
			{ 0.47, 0.00, -0.036, 0.022, -0.050, 0.00, -0.02, "vif" },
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
	-- INSPECTION (V, 4,40 s), main droite SEULE : flanc gauche vers soi ; il NAGE, trois ondulations du poignet, une nageoire puis l'autre
	-- (0,62 1,03 1,44), ses écailles s'allument tour à tour ; on le tourne vers soi pour le regarder dans les yeux (1,80)... rien... il mord
	-- dans le vide : clac (2,05), clac (2,25) ; un tour autour de l'index par l'anneau (2,45 -> 3,10), arrêt net ; le barillet file comme
	-- un moulinet et ralentit (3,25 -> 3,75) ; calée (4,05)
	inspectionSheriffBigCatch = {
		duree = 4.4,
		barillet = { debut = 0, fin = 1, tours = 0 },
		droite = {
			{ 0.0000, 0, 0, 0, 0, 0, 0, "vif" },
			{ 0.0932, 0.02, 0.240, -0.44, -0.02, 0.62, 0.50, "tenu" },   -- 0,41 : on lève, son dos penché vers soi : on voit ses deux nageoires
			{ 0.1416, -0.12, 0.290, -0.48, 0.02, 0.94, 0.42, "tenu" },   -- 0,623 : il nage, nez à gauche
			{ 0.2343, 0.13, 0.215, -0.46, 0.10, 0.30, 0.62, "tenu" },   -- 1,031 : nez à droite
			{ 0.3273, -0.12, 0.290, -0.48, 0.02, 0.94, 0.42, "tenu" },   -- 1,440
			{ 0.4091, 0.02, 0.060, -0.34, 0.10, 0.92, 0.02, "tenu" },    -- 1,80 : dans les yeux
			{ 0.4300, 0.02, 0.064, -0.34, 0.10, 0.92, 0.02, "lent" },    -- (rien...)
			{ 0.4659, 0.00, 0.050, -0.26, 0.15, 0.94, 0.00, "vif" },     -- 2,05 : clac, il donne un coup de tête
			{ 0.4830, 0.02, 0.064, -0.34, 0.10, 0.92, 0.02, "lent" },
			{ 0.5114, -0.01, 0.046, -0.23, 0.17, 0.95, -0.01, "vif" },   -- 2,25 : clac
			{ 0.5330, 0.02, 0.064, -0.34, 0.09, 0.90, 0.02, "tenu" },
			{ 0.5900, 0.00, 0.150, -0.30, 0.14, 0.24, 0.02, "tenu" },    -- (le tour autour de l'index : 2,45 -> 3,10)
			{ 0.7045, -0.02, 0.125, -0.26, 0.10, 0.10, 0.00, "vif" },    -- 3,10 : arrêt net...
			{ 0.7150, -0.02, 0.060, -0.24, -0.02, 0.10, 0.00, "tenu" },  -- ... la main encaisse
			{ 0.7420, -0.04, 0.150, -0.40, 0.16, 0.62, 0.18, "tenu" },   -- 3,26 : le moulinet
			{ 0.8580, -0.03, 0.165, -0.41, 0.14, 0.70, 0.12, "tenu" },
			{ 0.9205, 0, -0.016, 0.014, -0.030, 0, 0, "vif" },           -- calée en main (4,05 s)
			{ 0.9600, 0, 0.004, 0, 0.006, 0, 0 },
			{ 1.0000, 0, 0, 0, 0, 0, 0 },
		},
	},
	-- ATTENTE « LA BULLE » (2,00 s) : il ouvre la gueule (0,30), une bulle sort, monte, il la suit des yeux... ploc (0,95) ; il sursaute, et
	-- bat deux fois des nageoires comme on cligne des yeux (1,22 1,38)
	attenteSheriffBigCatchBulle = {
		duree = 2.0, bloque = 0, annulable = true,
		droite = {
			{ 0.00, 0, 0, 0, 0, 0, 0, "tenu" },
			{ 0.13, 0.36, 0.010, -0.06, 0.16, -0.16, -0.06, "tenu" },
			{ 0.46, 0.38, 0.020, -0.06, 0.20, -0.17, -0.06, "tenu" },
			{ 0.56, 0.37, 0.000, -0.04, 0.12, -0.15, -0.05, "tenu" },
			{ 0.72, 0.30, 0.004, -0.04, 0.10, -0.12, -0.04, "tenu" },
			{ 0.90, 0, -0.006, 0.004, -0.008, 0, 0 },
			{ 1.00, 0, 0, 0, 0, 0, 0 },
		},
	},
	-- ATTENTE « LE SURSAUT » (1,60 s) : rien ; puis trois secousses de poisson (0,60 0,70 0,80), l'arme saute dans la main ; il reprend son
	-- souffle, l'air de rien ; une dent du moulinet retombe après coup (1,12)
	attenteSheriffBigCatchSursaut = {
		duree = 1.6, bloque = 0, annulable = true,
		droite = {
			{ 0.000, 0, 0, 0, 0, 0, 0, "tenu" },
			{ 0.350, 0, 0, 0, 0, 0, 0, "vif" },
			{ 0.385, 0.16, 0.120, 0.06, 0.10, 0, 0.07 },
			{ 0.438, 0.21, 0.060, 0.04, 0.03, 0, -0.07 },
			{ 0.500, 0.12, 0.085, 0.04, 0.07, 0, 0.04, "tenu" },
			{ 0.620, 0, -0.030, 0.010, -0.035, 0, 0, "tenu" },
			{ 0.780, 0, 0.006, 0, 0.006, 0, 0, "tenu" },
			{ 1.000, 0, 0, 0, 0, 0, 0 },
		},
	},
}

---------------------------------------------------------------------------
-- PRÉPARATION D'UNE VUE
---------------------------------------------------------------------------
local creerTir, creerBulle
local function preparer(info, vue, etat)
	local w = {
		pistes = {}, faits = {}, angle = 0, killT = -99, killRang = 0, noms = {}, barillet = {}, detente = {},
		v = {}, corps = CFrame.identity, regardA = 0, regardB = 0, raccordT = -99, frisson = os.clock() + 2,
	}
	for _, k in ipairs(VOIES) do w.v[k] = 0 end
	local attr = vue.attributs or {}
	local function v3(x) return (typeof(x) == "Vector3") and x or nil end
	local vG, vD = v3(attr.AxeNageoire_G), v3(attr.AxeNageoire_D)
	w.S = vG and vD and (vD - vG).Magnitude / ECART or 8.745
	w.o = vG and vG - PIVOT.Nageoire_G.p * w.S or -PRISE * w.S
	w.pt = function(p) return w.o + p * w.S end -- un point du modèle (mètres) dans le repère de l'outil
	w.piv = {}
	for nom, v in pairs(PIVOT) do w.piv[nom] = w.pt(v.p) end
	w.canon, w.prise, w.anneau = w.pt(CANON), w.pt(PRISE), w.pt(ANNEAU)
	for nom in pairs(info.pieces) do
		local genre = string.sub(nom, 1, 5) == "Chien" and "chien" or string.sub(nom, 1, 8) == "Barillet" and "barillet" or string.sub(nom, 1, 4) == "Grue" and "grue" or "arme"
		table.insert(w.noms, { nom = nom, genre = genre })
		if genre == "barillet" then table.insert(w.barillet, nom) end
		if string.sub(nom, 1, 7) == "Detente" then table.insert(w.detente, nom) end
	end
	local centre = etat.centre
	w.cartouches = centre and O.chambres(info, centre, "Barillet_Cartouche_") or nil
	if w.cartouches then vue.cartouchesModele = true end -- (ClientJeu : pas de douilles « génériques » en plus)

	local aB, e = O.repere(info, "SheriffBigCatch_Bouche", w.pt(BOUCHE))
	if aB then
		w.ech = e
		local function gouttes(a, vit, cone, vie)
			return O.emetteur(a, {
				Texture = image("goutte"), Color = ColorSequence.new(EAU_CLAIRE, EAU), LightEmission = 0.25, Lifetime = nombre(vie[1], vie[2]),
				Speed = nombre(vit[1] * e, vit[2] * e), SpreadAngle = Vector2.new(cone, cone), EmissionDirection = Enum.NormalId.Top,
				Acceleration = Vector3.new(0, -26 * e, 0), Drag = 0.6, ZOffset = 0.1 * e,
				Size = suite(0, 0.12 * e, 0.15, 0.25 * e, 0.75, 0.21 * e, 1, 0.04 * e), Transparency = suite(0, 0.05, 0.75, 0.10, 1, 1),
			})
		end
		-- les nageoires jettent leurs gouttes vers le dehors et le haut
		w.eNag = {}
		for cote, p in pairs(BOUTS) do
			local a = O.repere(info, "SheriffBigCatch_Nageoire" .. cote, w.pt(p))
			a.CFrame = CFrame.new(a.Position) * CFrame.Angles(0.35, 0, cote == "G" and 0.85 or -0.85)
			w.eNag[cote] = gouttes(a, { 2.6, 5.2 }, 24, { 0.20, 0.34 })
		end
		-- le PLOC du 5e kill : une couronne autour de la gueule
		w.eCouronne = {}
		for i, ang in ipairs({ 1.75, 2.45, -2.45, -1.75, 3.14 }) do -- (jamais vers le haut : la cible est par là)
			local a = O.repere(info, "SheriffBigCatch_Couronne" .. i, w.pt(BOUCHE))
			a.CFrame = CFrame.new(a.Position) * CFrame.Angles(0, 0, ang)
			w.eCouronne[i] = gouttes(a, { 4.2, 7.0 }, 14, { 0.32, 0.50 })
		end
		local aL = O.repere(info, "SheriffBigCatch_Levres", w.pt(LEVRES))
		w.eGerbe = O.emetteur(aL, {
			Texture = image("gerbe"), Color = ColorSequence.new(EAU_CLAIRE, EAU), LightEmission = 0.3, Lifetime = nombre(0.20, 0.20), Speed = nombre(0, 0), Rotation = nombre(0, 360),
			LockedToPart = true, Size = suite(0, 0.35 * e, 0.3, 0.92 * e, 1, 1.10 * e), Transparency = suite(0, 0.05, 0.5, 0.25, 1, 1),
		})
		w.eCercle = O.emetteur(aL, {
			Texture = image("cercle"), Color = ColorSequence.new(EAU_CLAIRE, LIGNE), LightEmission = 0.3, Lifetime = nombre(0.20, 0.34), Speed = nombre(0, 0), LockedToPart = true,
			Size = suite(0, 0.25 * e, 0.5, 0.66 * e, 1, 0.84 * e), Transparency = suite(0, 0.15, 0.5, 0.35, 1, 1),
		})
		w.bu = creerBulle(e)
		-- les écailles qui prennent la lumière tour à tour
		w.eEcaille = {}
		for i, p in ipairs(ECAILLES) do
			w.eEcaille[i] = O.emetteur(O.repere(info, "SheriffBigCatch_Ecaille" .. i, w.pt(p)), {
				Texture = SECOURS.lueur, Color = ColorSequence.new(CREME, LIGNE), LightEmission = 0.8, Lifetime = nombre(0.22, 0.22), Speed = nombre(0, 0), LockedToPart = true,
				ZOffset = 0.06 * e, Size = suite(0, 0.05 * e, 0.35, 0.26 * e, 1, 0.05 * e), Transparency = suite(0, 0.6, 0.35, 0.25, 1, 1),
			})
		end
	end
	creerTir("main") -- (l'éclat du tir est fabriqué une fois, avant le premier coup)
	creerTir("visee")
	if (etat.tir or 0) < (etat.sortie or 0) then w.faits.tir, w.faits.ecTir = etat.tir, etat.tir end -- (coup parti avant cette sortie : déjà entendu)
	info.premium = w
	return w
end

function M.nettoyer(info)
	local w = info and info.premium
	if not w then return end
	for _, cle in ipairs({ "recharge", "inspect", "sortie", "attenteBulle", "attenteSursaut" }) do B.arreter(w, cle) end
	if w.bu then w.bu.bulle:Clear() end
end

-- KILL : il mâche deux fois, les nageoires battent une fois par cran du son ; l'eau gicle de plus en plus (voir offsets)
function M.kill(info, rang)
	local w = info and info.premium
	if not w then return end
	local n = math.max(1, math.floor(tonumber(rang) or 1))
	w.killT, w.killRang = os.clock(), n
	w.killV = (n <= 5 or n % 5 == 0) and 1 or 1 + 0.03 * (n % 5) -- (la vitesse du son : OutilsPremium)
end

---------------------------------------------------------------------------
-- CHAQUE IMAGE : décalage de chaque pièce (repère de l'outil)
---------------------------------------------------------------------------
local RAD = math.rad
local ZERO = CFrame.identity
function M.offsets(info, vue, etat, t)
	local w = info.premium or preparer(info, vue, etat)
	local vol = etat.volume or 0.8
	local dt = math.clamp(t - (w.tPrec or t), 0, 0.1)
	w.tPrec = t
	local ads = etat.ads or 0
	M.enVisee = ads > 0.5
	local calme = 1 - ads
	local ex = {}
	local serie = math.max(0, math.floor(tonumber(etat.serie) or 0))
	local s = etat.sortie and (t - etat.sortie) or 99
	local dtTir = t - (etat.tir or -99)
	if M.videT and math.abs((etat.tir or -99) - M.videT) < 0.1 then dtTir = 99 end -- (clic à vide : pas un tir)
	local dtKill = (t - w.killT) * (w.killV or 1)

	-- LES SONS ------------------------------------------------------------------
	if s >= 0 and s < 0.7 and unique(w, "sortie", etat.sortie) then B.anim(w, "sortie", vol, 1, 1.8) end
	if dtTir >= 0 and dtTir < 0.3 and unique(w, "tir", etat.tir) then
		if B.pret(M.SONS.tir) then B.jouer(M.SONS.tir, VOL.tir * vol, 0.98 + math.random() * 0.04, 2) end
		if B.pret(M.SONS.tirCouche) then B.jouer(M.SONS.tirCouche, VOL.tirCouche * vol, 0.97 + math.random() * 0.06, 1.5) end -- (le « pop » ne se répète jamais pareil)
		if B.pret(M.SONS.tirMeca) then B.jouer(M.SONS.tirMeca, VOL.tirMeca * vol, 1, 1) end
	end
	local tR -- la recharge, ramenée à 2 s
	if etat.recharge then
		local duree = etat.rechargeDuree or 2
		tR = math.clamp((t - etat.recharge) / duree, 0, 1) * 2
		if tR < 2 and unique(w, "recharge", etat.recharge) then B.anim(w, "recharge", vol, 2 / duree, duree + 0.8) end
	elseif w.faits.recharge then
		w.faits.recharge = nil
		B.arreter(w, "recharge")
	end
	local ti = etat.inspect and (t - etat.inspect) * (INSP.duree / (etat.inspectDuree or INSP.duree)) or nil
	if ti then
		local duree = etat.inspectDuree or INSP.duree
		if ti >= 0 and unique(w, "inspect", etat.inspect) then B.anim(w, "inspect", vol, INSP.duree / duree, duree + 0.8) end
	elseif w.faits.inspect then
		w.faits.inspect = nil
		B.arreter(w, "inspect")
	end
	local g0 = etat.gesteDebut
	local cle = g0 and ((etat.geste == M.ATTENTES[1] and "attenteBulle") or (etat.geste == M.ATTENTES[2] and "attenteSursaut")) or nil
	if cle and ((etat.gesteRef and etat.gesteRef.annuleA) or (etat.tir or -99) > g0 or ads > 0.1 or tR or ti) then cle = nil end -- (coupée)
	if cle and unique(w, "attente", g0) then
		if w.attente then B.arreter(w, w.attente) end
		w.attente = cle
		-- (le geste revient toutes les 8 à 12 s ; son petit son, au plus une fois toutes les 40 s ; dans l'aperçu, à chaque clic)
		if etat.vitrine or os.clock() - (M.sonAttenteA or -100) > 40 then
			if not etat.vitrine then M.sonAttenteA = os.clock() end
			B.anim(w, cle, vol, 1, 2.8)
		end
	elseif not cle and w.attente then
		B.arreter(w, w.attente, 0.12)
		w.attente = nil
	end
	local tA = cle and (t - g0) or nil

	-- LE REPOS DES NAGEOIRES : il respire (2,6 s), s'ouvre avec la série, en l'air, et se plaque en glissade
	local but = serie >= 3 and REPOS_SERIE or REPOS
	but = but + 14 * (etat.enAir or 0) - (but - 7) * math.min(etat.glisse or 0, 1)
	but = but + (math.min(but, REPOS_VISEE) - but) * ads
	w.repos = (w.repos or but) + (but - (w.repos or but)) * (1 - math.exp(-dt * 7))
	local repos = w.repos + 3 * (1 - 0.7 * ads) * math.sin(t * 2 * math.pi / 2.6)
	-- 5 kills et plus : il ne tient plus en place, un petit frisson de temps en temps
	if t > w.frisson then
		w.frisson = t + hasard(1.8, 3.2)
		w.frissonT = serie >= 5 and t or -99
	end
	local df = t - (w.frissonT or -99)
	if df < 0.5 then repos = repos + 15 * calme * (1 - df / 0.5) * math.abs(math.sin(df * math.pi / 0.11)) * seg(df, 0, 0.03) end

	-- LE GESTE EN COURS : ses pistes ------------------------------------------------
	local piste, x, debut
	if tR then
		piste, x, debut = PISTES.recharge, tR, etat.recharge
	elseif ti then
		piste, x, debut = PISTES.inspect, ti, etat.inspect
	elseif cle then
		piste, x, debut = PISTES[cle], tA, g0
	elseif s >= 0 and s < 0.85 and not ((etat.tir or -99) > etat.sortie) then
		piste, x, debut = PISTES.sortie, s, etat.sortie
	end
	if debut ~= w.debut then -- un geste commence, finit ou est coupé : on repart de ce qui est à l'écran
		w.debut = debut
		w.raccordT = w.vu and t or -99
		w.avant = table.clone(w.v)
		w.avant.corps = w.corps
		w.avant.bar = (w.v.bar + 30) % 60 - 30 -- (le barillet a six chambres : il finit son cran au lieu de rembobiner)
	end
	w.vu = true
	local a = doux(seg(t, w.raccordT, w.raccordT + RACCORD))
	local v = w.v
	for _, k in ipairs(VOIES) do
		local n = piste and lirePiste(piste[k], x, repos)
		if k == "chien" then
			n = n and vue.axeChien and ARME * n - (vue.chien or 0) or 0 -- (en plus de celui du jeu)
		elseif not n then
			n = (k == "nagG" or k == "nagD") and repos or 0
		end
		v[k] = a < 1 and w.avant[k] + (n - w.avant[k]) * a or n
	end
	local corps = ZERO
	if piste then
		local function p(k) return lirePiste(piste[k], x) or 0 end
		local lacet, tangage, roulis, tour = p("lacet"), p("tangage"), p("roulis"), p("tour") % 360
		if lacet ~= 0 or tangage ~= 0 or roulis ~= 0 then
			corps = autour(w.prise, CFrame.Angles(0, RAD(lacet), 0) * CFrame.Angles(RAD(tangage), 0, 0)) * autour(w.canon, CFrame.Angles(0, 0, RAD(roulis)))
		end
		if tour ~= 0 then
			local plan = CFrame.Angles(0, RAD(-p("penche")), 0) -- (il passe à gauche du poignet, jamais dedans)
			corps = corps * autour(w.anneau, plan * CFrame.Angles(RAD(tour), 0, 0) * plan:Inverse())
		end
	end
	if a < 1 then corps = w.avant.corps:Lerp(corps, a) end
	w.corps = corps

	local mach, nagG, nagD, oeilA, oeilB = v.mach, v.nagG, v.nagD, v.oeilA, v.oeilB

	-- LE TIR : la mâchoire claque (fermée à 0,09 s, avec le son), les nageoires se plaquent puis se rouvrent --------
	if dtTir >= 0 and dtTir < 0.40 then
		local m = OUVERTE * out3(seg(dtTir, 0, TIR.ouvre)) * (1 - in2(seg(dtTir, TIR.tient, TIR.ferme)))
		mach = math.max(mach * seg(dtTir, TIR.ferme, 0.2), m) + 2.5 * cloche(dtTir, TIR.ferme, TIR.ferme + 0.045)
		local plaque = out3(seg(dtTir, 0, 0.03)) * (1 - outBack(seg(dtTir, 0.10, 0.34), 1.4))
		nagG = nagG + (3 - nagG) * plaque
		nagD = nagD + (3 - nagD) * plaque
	end
	-- clic à vide : un « pop » raté, il rebâille pour rien
	local dv = t - (M.videT or -99)
	if dv >= 0 and dv < 0.3 and dtTir > 0.2 then mach = math.max(mach, 9 * out3(seg(dv, 0.05, 0.085)) * (1 - doux(seg(dv, 0.11, 0.24)))) end

	-- LE KILL -----------------------------------------------------------------------
	if dtKill >= 0 and dtKill < 1 and w.killT > 0 then
		local n = math.min(w.killRang, 5)
		local crans = CRANS[n]
		-- il mâche deux fois (après le claquement du tir) : de dos on ne voit pas sa mâchoire, alors la tête suit, lève, mord
		local hoche = 0
		for i, c in ipairs({ 0.215, 0.34 }) do
			hoche = hoche + (2.2 - 0.5 * i) * (doux(seg(dtKill, c - 0.10, c - 0.045)) * (1 - in2(seg(dtKill, c - 0.045, c))) - 0.8 * cloche(dtKill, c - 0.01, c + 0.09))
			mach = math.max(mach, (15 - 4 * i) * doux(seg(dtKill, c - 0.10, c - 0.045)) * (1 - in2(seg(dtKill, c - 0.045, c))))
		end
		-- les nageoires : grandes ouvertes à chaque cran du son, puis elles finissent toutes seules jusqu'à 0,35 s
		local haut = 40 + 3 * n - 12 * ads
		local function bat(c, avant, apres, force)
			local u = doux(seg(dtKill, c - avant, c)) * (1 - doux(seg(dtKill, c, c + apres))) * force
			nagG = nagG + (haut - nagG) * u
			nagD = nagD + (haut - nagD) * u
		end
		for i, c in ipairs(crans) do
			bat(c, i == 1 and 0.04 or math.min(0.03, (c - crans[i - 1]) / 2), 0.036, 1)
			if dtKill >= c - 0.008 and dtKill < c + 0.1 and unique(w, "cran" .. i, w.killT) and not M.enVisee and w.eNag then
				local q = n >= 4 and 2 or 1
				if n <= 2 or i % 2 == 1 or n >= 4 then emettre(w.eNag.G, q) end
				if n <= 2 or i % 2 == 0 or n >= 4 then emettre(w.eNag.D, q) end
			end
		end
		for c = crans[#crans] + 0.085, 0.36, 0.085 do bat(c, 0.03, 0.045, 0.7 * (1 - seg(c, 0.1, 0.5))) end
		if n >= 5 then
			bat(PLOC, 0.03, 0.30, 1)
			bat(PLOC + 0.07, 0.07, 0.24, 1) -- (grandes ouvertes, il se pavane)
			hoche = hoche + 3.2 * (doux(seg(dtKill, PLOC - 0.04, PLOC + 0.03)) - outBack(seg(dtKill, PLOC + 0.05, PLOC + 0.34), 1.6))
			mach = math.max(mach, OUVERTE * doux(seg(dtKill, PLOC - 0.05, PLOC)) * (1 - doux(seg(dtKill, PLOC + 0.08, PLOC + 0.22))))
			if dtKill >= PLOC - 0.008 and dtKill < PLOC + 0.1 and unique(w, "ploc", w.killT) and not M.enVisee and w.eCouronne then
				for _, e in ipairs(w.eCouronne) do emettre(e, 2) end
				emettre(w.eGerbe, 1)
				emettre(w.eCercle, 2)
			end
		end
		-- toute l'arme frétille autour de son canon (jamais en visée ; rien ne bouge au bout)
		local r = 0
		for i, c in ipairs(crans) do r = r + (i % 2 == 1 and 1 or -1) * doux(seg(dtKill, c - 0.03, c)) * (1 - doux(seg(dtKill, c + 0.01, c + 0.07))) end
		r = r * (2.2 + 0.5 * n) * calme * (tR and 0 or 1)
		hoche = hoche * calme * (tR and 0 or 1)
		if math.abs(r) + math.abs(hoche) > 0.01 then corps = autour(w.prise, CFrame.Angles(RAD(hoche), 0, 0)) * corps * autour(w.canon, CFrame.Angles(0, 0, RAD(r))) end
	end

	-- LES YEUX : ils suivent la souris, un peu en avance sur l'arme ------------------------
	local cam = workspace.CurrentCamera
	if cam then
		local c = cam.CFrame
		if w.cam and dt > 0 then
			local d = w.cam:VectorToObjectSpace(c.LookVector)
			local k = 1 - math.exp(-dt * 12)
			w.regardA = w.regardA + (math.clamp(-d.X / dt * 5, -OEIL_MAX, OEIL_MAX) - w.regardA) * k -- (+ = on tourne à gauche)
			w.regardB = w.regardB + (math.clamp(d.Y / dt * 5, -OEIL_MAX, OEIL_MAX) - w.regardB) * k
		end
		w.cam = c
	end

	-- LES PIÈCES ------------------------------------------------------------------------
	mach = math.clamp(mach, 0, OUVERTE)
	nagG, nagD = math.clamp(nagG, 0, NAG_MAX), math.clamp(nagD, 0, NAG_MAX)
	ex.Machoire = autour(w.piv.Machoire, CFrame.fromAxisAngle(PIVOT.Machoire.a, RAD(mach)))
	ex.Nageoire_G = autour(w.piv.Nageoire_G, CFrame.fromAxisAngle(PIVOT.Nageoire_G.a, RAD(nagG)))
	ex.Nageoire_D = autour(w.piv.Nageoire_D, CFrame.fromAxisAngle(PIVOT.Nageoire_D.a, RAD(nagD)))
	for cote, sens in pairs({ G = 1, D = -1 }) do
		-- oeilA : + = vers l'arrière sur les deux yeux ; la souris les tourne tous les deux du même côté
		local nom = "Oeil_" .. cote
		local z, h = math.clamp(oeilA * sens + w.regardA, -OEIL_MAX, OEIL_MAX), math.clamp(oeilB + w.regardB, -OEIL_MAX, OEIL_MAX)
		ex[nom] = autour(w.piv[nom], CFrame.fromAxisAngle(PIVOT[nom].a, RAD(z)) * CFrame.fromAxisAngle(PIVOT[nom].b, RAD(-h * sens)))
	end
	if v.chien ~= 0 and vue.axeChien then
		for _, q in ipairs(w.noms) do if q.genre == "chien" then ex[q.nom] = autour(vue.axeChien, CFrame.Angles(v.chien, 0, 0)) end end
	end
	local det = O.detente(t - (etat.tir or -99))
	if det > 0 and vue.axeDetente then
		local cf = autour(vue.axeDetente, CFrame.Angles(-RAD(det), 0, 0))
		for _, nom in ipairs(w.detente) do ex[nom] = cf end
	end

	-- LE BARILLET-MOULINET ET SES CARTOUCHES ---------------------------------------------
	local C = etat.centre
	if C then
		local ang = O.barillet(w, etat, t) + RAD(v.bar)
		if tR and tR >= RECH.file[1] then -- refermé, il file de deux crans et ralentit
			if tR >= RECH.file[2] then
				if unique(w, "file", etat.recharge) then
					w.angle = w.angle + RAD(120)
					ang = ang + RAD(120)
				end
			else
				ang = ang + RAD(120) * COURBE.vif(seg(tR, RECH.file[1], RECH.file[2]))
			end
		end
		local cfBar = autour(C, CFrame.Angles(0, 0, ang))
		for _, nom in ipairs(w.barillet) do ex[nom] = cfBar end
		if w.cartouches then
			local bas -- « vers le bas » du monde, dans le repère du barillet ouvert
			for k = 0, 5 do
				local tiree, rang = O.tiree(w, etat, k)
				local ch = w.cartouches[k]
				local tr, cf = tiree and 1 or 0, nil
				if tR then
					local sort, cale = RECH.ejection + rang * RECH.pasDouille, RECH.cale[rang + 1]
					if tR < sort then
						if tR > 0.06 then tr = 0 end -- (ouvert : les six sont là, comme sur les autres Sheriffs)
					elseif tR < sort + RECH.chute then
						-- elle glisse hors de sa chambre, puis tombe pour de vrai en culbutant
						local u = tR - sort
						if not bas then
							local h = info.pieces.Handle and info.pieces.Handle.p
							bas = h and h.CFrame:VectorToObjectSpace(Vector3.new(0, -1, 0)) or Vector3.new(0, -1, 0)
							bas = ((vue.bascule or ZERO) * cfBar):VectorToObjectSpace(bas)
						end
						local d = Vector3.new(0, 0, 1) * (ch.r * 3.2 * out3(seg(u, 0, 0.14))) + bas * (13 * math.max(0, u - 0.05) ^ 2)
						cf = CFrame.new(ch.c0 + d) * CFrame.Angles(-7 * math.max(0, u - 0.06) * (1 + 0.15 * rang), 2.2 * u, 0) * CFrame.new(-ch.c0)
						tr = seg(u, RECH.chute - 0.10, RECH.chute)
					else
						local u = seg(tR, cale - 0.085, cale)
						tr = 1 - seg(u, 0, 0.35)
						if u > 0 and u < 1 then cf = CFrame.new(0, 0, ch.r * 2.8 * (1 - in2(u))) end
					end
				end
				if math.abs(ch.piece.p.Transparency - tr) > 0.01 or (tr == 0 and ch.piece.p.Transparency ~= 0) then ch.piece.p.Transparency = tr end
				if cf then ex[ch.piece.nom] = cfBar * cf end
			end
		end
	end

	-- L'EAU ET LA LUMIÈRE DES GESTES --------------------------------------------------------
	if w.ech then
		if ti then
			-- à chaque ondulation la lumière court de la tête à la queue
			for i, m in ipairs(INSP.nage) do
				for k = 1, #w.eEcaille do
					local q = m - 0.10 + 0.055 * (k - 1)
					if ti >= q and ti < q + 0.1 and unique(w, "ecaille" .. i .. k, etat.inspect) then emettre(w.eEcaille[k], 1) end
				end
			end
		end
		if cle == "attenteBulle" and cam then
			-- elle hésite au bord des lèvres, puis monte toute seule (20 cm, à la verticale du monde, un peu vers le dehors) ; sa place ne dépend
			-- que de l'oeil : la main peut bouger, elle non
			local bu = w.bu
			if tA >= BULLE.sort and tA < BULLE.sort + 0.1 and unique(w, "bulle", g0) then
				bu.depart = cam.CFrame:PointToObjectSpace(info.pieces.Handle.p.CFrame:PointToWorldSpace((w.pt(GUEULE) + Vector3.new(0, 0, -0.030 * w.S)) * w.ech))
				bu.a.WorldCFrame = CFrame.new(cam.CFrame:PointToWorldSpace(bu.depart))
				emettre(bu.bulle, 1)
			end
			if w.faits.bulle == g0 and bu.depart and tA < BULLE.ploc + 0.02 then
				local u = seg(tA, BULLE.sort, BULLE.ploc)
				local ici = cam.CFrame:PointToWorldSpace(bu.depart + Vector3.new((0.45 * u + 0.07 * math.sin(u * 11) * u) * w.ech, 0, 0))
				bu.a.WorldCFrame = CFrame.new(ici)
				if tA >= BULLE.ploc - 0.004 and unique(w, "bullePloc", g0) then
					bu.haut.WorldCFrame = CFrame.new(ici + Vector3.new(0, MONTEE * w.S * w.ech, 0))
					emettre(bu.ploc, 6)
					emettre(bu.rond, 1)
				end
			end
		elseif w.faits.bulle and w.faits.bullePloc ~= w.faits.bulle then
			w.faits.bullePloc = w.faits.bulle -- (coupée avant la fin : la bulle part avec)
			w.bu.bulle:Clear()
		end
	end

	-- TOUTE L'ARME DANS LA MAIN : appliqué à chaque pièce, avant ce que le jeu lui fait déjà (chien, bascule) ------------
	if corps ~= ZERO then
		local avantChien = vue.axeChien and autour(vue.axeChien, CFrame.Angles(vue.chien or 0, 0, 0)) or ZERO
		for _, q in ipairs(w.noms) do
			local pre = q.genre == "chien" and avantChien or (q.genre ~= "arme" and vue.bascule) or nil
			local c = pre and pre:Inverse() * corps * pre or corps
			ex[q.nom] = ex[q.nom] and c * ex[q.nom] or c
		end
	end
	return ex
end

---------------------------------------------------------------------------
-- RECHARGE (2 s) : geste de toute l'arme (celui des autres Sheriffs), bascule du barillet (0..1 de 80°), tours du barillet.
-- Seule différence : le barillet se referme PILE à 1,36 s, avec le son (ailleurs il commence à se refermer à 1,36)
---------------------------------------------------------------------------
function M.recharge(p)
	local ouvre = outBack(seg(p, 0.00, 0.08), 1.0) * (1 - doux(seg(p, 0.67, 0.74)))
	local leve = outBack(seg(p, 0.11, 0.19), 1.5) * (1 - doux(seg(p, 0.27, 0.36)))
	local verse = doux(seg(p, 0.29, 0.39)) * (1 - doux(seg(p, 0.64, 0.70)))
	local poids, coup = 0, 0
	for j = 0, 5 do
		local c = 0.40 + j * 0.05
		coup = coup + cloche(p, c - 0.004, c + 0.038)
		poids = poids + doux(seg(p, c - 0.01, c + 0.03)) / 6
	end
	poids = poids * (1 - doux(seg(p, 0.64, 0.70)))
	local ferme = cloche(p, 0.655, 0.745)
	local redresse = cloche(p, 0.73, 0.90)
	local chien = cloche(p, 0.885, 0.915)
	local x = -0.17 * ouvre + 0.03 * leve - 0.03 * verse + 0.12 * ferme - 0.03 * redresse
	local y = 0.05 * ouvre + 0.15 * leve + 0.16 * verse - 0.014 * coup - 0.035 * poids + 0.035 * ferme + 0.045 * redresse
	local z = 0.07 * ouvre + 0.06 * leve + 0.09 * verse - 0.04 * redresse
	local rx = 0.16 * ouvre + 0.62 * leve - 0.54 * verse - 0.020 * coup + 0.06 * ferme + 0.16 * redresse - 0.06 * chien
	local ry = 0.17 * ouvre + 0.04 * leve + 0.24 * verse - 0.14 * ferme + 0.16 * redresse
	local rz = 0.78 * ouvre - 0.06 * leve - 0.08 * verse - 0.46 * ferme - 0.14 * redresse
	local bascule = outBack(seg(p, 0.03, 0.10), 1.4) * (1 - in2(seg(p, 0.653, RECH.ferme / 2)))
	return CFrame.new(x, y, z) * CFrame.Angles(rx, ry, rz), bascule, 0
end

---------------------------------------------------------------------------
-- LA BULLE de l'attente : deux repères dans le monde, fabriqués une fois. Elle monte par sa propre vitesse (un quart au départ, le reste en accélérant)
---------------------------------------------------------------------------
local bulles = {}
function creerBulle(e)
	local b = bulles[e]
	if b and b.a.Parent and b.haut.Parent then return b end
	b = {}
	for _, nom in ipairs({ "a", "haut" }) do
		b[nom] = Instance.new("Attachment")
		b[nom].Name = "SheriffBigCatchBulle"
		b[nom].Parent = workspace.Terrain
	end
	local vie, h = BULLE.ploc - BULLE.sort, MONTEE * 8.745 * e
	b.bulle = O.emetteur(b.a, {
		Texture = image("bulle"), Color = ColorSequence.new(EAU_CLAIRE), LightEmission = 0.2, Lifetime = nombre(vie, vie), Speed = nombre(0.25 * h / vie, 0.25 * h / vie),
		EmissionDirection = Enum.NormalId.Top, Acceleration = Vector3.new(0, 1.5 * h / (vie * vie), 0), LockedToPart = true,
		Size = suite(0, 0.06 * e, 0.22, 0.34 * e, 0.34, 0.29 * e, 0.48, 0.33 * e, 0.64, 0.31 * e, 0.90, 0.35 * e, 1, 0.41 * e),
		Transparency = suite(0, 0.2, 0.1, 0, 0.97, 0, 1, 0.4),
	})
	b.ploc = O.emetteur(b.haut, {
		Texture = image("goutte"), Color = ColorSequence.new(EAU_CLAIRE, EAU), LightEmission = 0.25, Lifetime = nombre(0.14, 0.24), Speed = nombre(1.6 * e, 3.0 * e),
		SpreadAngle = Vector2.new(180, 180), EmissionDirection = Enum.NormalId.Top, Acceleration = Vector3.new(0, -16 * e, 0), Drag = 2,
		Size = suite(0, 0.17 * e, 0.6, 0.14 * e, 1, 0.04 * e), Transparency = suite(0, 0, 0.7, 0.15, 1, 1),
	})
	b.rond = O.emetteur(b.haut, {
		Texture = image("cercle"), Color = ColorSequence.new(EAU_CLAIRE), LightEmission = 0.3, Lifetime = nombre(0.13, 0.13), Speed = nombre(0, 0),
		Size = suite(0, 0.34 * e, 1, 0.66 * e), Transparency = suite(0, 0.1, 1, 1),
	})
	bulles[e] = b
	return b
end

---------------------------------------------------------------------------
-- TIR : une gerbe claire et quatre ou cinq gouttes rondes ; tout a disparu en 0,2 s. Trois jeux d'émetteurs (en main, en visée, les autres
-- joueurs), fabriqués une fois et déplacés à chaque coup : aucune pièce créée pendant un tir
---------------------------------------------------------------------------
local tirs = {}
function creerTir(quoi)
	local f = tirs[quoi]
	if f and f.a.Parent then return f end
	local k, g = quoi == "loin" and 1 or 0.25, quoi == "visee" and 0.34 or 1
	local a = Instance.new("Attachment")
	a.Name = "SheriffBigCatchTir"
	a.Parent = workspace.Terrain
	f = { a = a }
	local aG = a
	if quoi == "main" then -- (en main, la cible est juste en haut à gauche de la bouche : les gouttes partent vers le bas)
		aG = Instance.new("Attachment")
		aG.Name = "SheriffBigCatchGouttes"
		aG.Parent = workspace.Terrain
		f.aG = aG
	end
	f.gerbe = O.emetteur(a, {
		Texture = image("gerbe"), Color = ColorSequence.new(EAU_CLAIRE, LIGNE), LightEmission = 0.45, Lifetime = nombre(0.10, 0.12), Speed = nombre(0.5 * k, 0.5 * k),
		EmissionDirection = Enum.NormalId.Front, Rotation = nombre(0, 360), RotSpeed = nombre(-40, 40),
		Size = suite(0, 0.45 * k * g, 0.3, 0.92 * k * g, 1, 1.08 * k * g), Transparency = suite(0, 0.05, 0.45, 0.2, 1, 1),
	})
	f.coeur = O.emetteur(a, {
		Texture = SECOURS.lueur, Color = ColorSequence.new(CREME, LIGNE), LightEmission = 0.75, Lifetime = nombre(0.06, 0.06), Speed = nombre(0, 0),
		Size = suite(0, 0.70 * k * g, 1, 0.95 * k * g), Transparency = suite(0, 0.1, 1, 1),
	})
	if quoi ~= "visee" then
		f.gouttes = O.emetteur(aG, {
			Texture = image("goutte"), Color = ColorSequence.new(EAU_CLAIRE, EAU), LightEmission = 0.25, Lifetime = nombre(0.13, 0.21), Speed = nombre(4.5 * k, 8 * k),
			EmissionDirection = Enum.NormalId.Front, SpreadAngle = Vector2.new(38, 38), Acceleration = Vector3.new(0, -24 * k, 0), Drag = 3, ZOffset = 0.1 * k,
			Size = suite(0, 0.18 * k, 0.2, 0.32 * k, 0.8, 0.27 * k, 1, 0.05 * k), Transparency = suite(0, 0.05, 0.75, 0.1, 1, 1),
		})
	end
	f.lumiere = O.lumiere(a, LIGNE, 9 * math.max(k, 0.4))
	f.fondu = TweenInfo.new(0.12)
	tirs[quoi] = f
	return f
end
function M.tir(position, direction, echelle, _)
	local k = echelle or 1
	local vise = k < 1 and M.enVisee
	local dir = (typeof(direction) == "Vector3" and direction.Magnitude > 1e-3) and direction.Unit or Vector3.zAxis
	local f = creerTir(vise and "visee" or k < 1 and "main" or "loin")
	local ici = CFrame.lookAt(position, position + dir)
	f.a.WorldCFrame = ici
	if f.aG then f.aG.WorldCFrame = ici * CFrame.Angles(-1.25, 0, 0) end
	emettre(f.gerbe, 1)
	emettre(f.coeur, 1)
	emettre(f.gouttes, math.random(4, 5))
	f.lumiere.Brightness = vise and 1.2 or 2.4
	TweenService:Create(f.lumiere, f.fondu, { Brightness = 0 }):Play()
end
-- tir d'un AUTRE joueur : le « pop » en 3D au bout de son canon
function M.tirDistant(position, volume)
	return B.distant("tirCouche", position, 0.55 * (volume or 0.8))
end

return M
