--[[
	SIX SHOTS — « DAWNLOTUS » (revolver LEGENDARY, 2026-12-22) : tout ce qui bouge et tout ce qui sonne sur ce Sheriff.
	ModuleScript « AnimsDawnlotus » dans ReplicatedStorage, branché par SkinsPremium (interface décrite là-bas).
	Modèle : blender/dawnlotus/sheriff ; direction artistique : docs/dawnlotus/DIRECTION_ARTISTIQUE.md ; sons :
	docs/dawnlotus/CONTRAT_SONS.md (les moments ci-dessous sont les siens : changer les deux ensemble).

	Ses mécaniques à lui (rien du Hollyquill, règle du user) :
	  - LE GRAND LOTUS (un sur chaque flanc, 6 + 5 pétales) : presque clos à 0 kill, il s'ouvre d'un cran par kill de la
	    vie ; à 5 et plus il est grand ouvert, son cœur d'or rayonne, pétales et lucioles s'en échappent ;
	  - 4 BOURGEONS le long du canon : une fleur éclot à chaque kill ;
	  - LA BOUCHE du canon est un bouton : il s'ouvre d'un coup au tir et se referme doucement ;
	  - LA GOUTTE DE ROSÉE roule dans sa feuille selon les mouvements de l'arme ;
	  - LA LIBELLULE vient se poser sur le canon dans une attente.
	Purement cosmétique : mêmes durées et mêmes délais que les autres Sheriffs.
]]
local M = {}
local Color3 = require(game:GetService("ReplicatedStorage"):WaitForChild("CouleursSkins")).pour(script) -- (2026-12-23) couleurs à 10 Robux : voir CouleursSkins

local ReplicatedStorage = game:GetService("ReplicatedStorage")
local TweenService = game:GetService("TweenService")
local Debris = game:GetService("Debris")
local O = require(ReplicatedStorage:WaitForChild("OutilsPremium"))
local Tirs = require(game:GetService("ReplicatedStorage"):WaitForChild("TirsSkins")) -- (2027-01-02) le tir de chaque skin
local seg, out3, doux, outBack, cloche, pic, autour = O.seg, O.out3, O.doux, O.outBack, O.cloche, O.pic, O.autour
local nombre, suite, unique, emettre, regler = O.nombre, O.suite, O.unique, O.emettre, O.regler

---------------------------------------------------------------------------
-- SONS (faits maison : audio/dawnlotus) et IMAGES des particules (blender/dawnlotus/textures)
---------------------------------------------------------------------------
M.SONS = {
	tir = "rbxassetid://128598607431847", -- détonation sous licence du Creator Store (AS_gun_shot-02), un peu plus haute
	tirCouche = "rbxassetid://77711075206304",  -- DL_Tir_Couche
	tirMeca = "rbxassetid://130297987299203",   -- DL_Tir_Meca
	vide = "rbxassetid://121054073239862",      -- DL_Vide
	sortie = "rbxassetid://118922126453481",    -- DL_Sortie (0,85 s)
	recharge = "rbxassetid://75379513055119",   -- DL_Recharge (2,00 s)
	inspect = "rbxassetid://94615960188930",    -- DL_Inspect (4,20 s)
	attenteLibellule = "rbxassetid://76785722624203", -- DL_Attente_Libellule (2,60 s)
	attenteRosee = "rbxassetid://96836927061825", -- DL_Attente_Rosee (1,80 s)
	kills = { "rbxassetid://126754626810529", "rbxassetid://87655798816335", "rbxassetid://88976909258464", "rbxassetid://105224796177306",
		"rbxassetid://104757155310782" }, -- DL_Kill_1..5
}
local VOL = { tir = 3.0, tirCouche = 3.0, tirMeca = 1.0, vide = 0.6, sortie = 0.9, recharge = 1.0, inspect = 0.85,
	attenteLibellule = 0.8, attenteRosee = 0.8, kill = 1.25 }
local P = O.PSE
local B = O.banque("Dawnlotus", M.SONS, VOL, {
	vide = { { 0, P.CLIC, 0.6, 1.25, 0.2 } },
	sortie = { { 0.05, P.WHOOSH, 0.3, 0.9, 0.3 }, { 0.40, P.CLAC, 0.5, 1.0, 0.3 }, { 0.50, P.CLIC, 0.35, 1.2, 0.15 } },
	recharge = { { 0.10, P.CLAC, 0.45, 1.3, 0.3 }, { 0.80, P.CLIC, 0.35, 1.1, 0.12 }, { 0.90, P.CLIC, 0.35, 1.15, 0.12 },
		{ 1.00, P.CLIC, 0.35, 1.2, 0.12 }, { 1.10, P.CLIC, 0.35, 1.25, 0.12 }, { 1.20, P.CLIC, 0.35, 1.3, 0.12 },
		{ 1.30, P.CLIC, 0.35, 1.35, 0.12 }, { 1.36, P.CLUNK, 0.5, 1.1, 0.3 }, { 1.80, P.CLIC, 0.35, 1.2, 0.15 } },
	inspect = { { 0.0, P.WHOOSH, 0.2, 0.8, 0.4 }, { 2.15, P.WHOOSH, 0.2, 0.9, 0.4 }, { 3.85, P.CLAC, 0.4, 1.1, 0.3 } },
})
M.son, M.sonKill = B.son, B.kill

M.IMAGES = { petale = "rbxassetid://73004993262560", onde = "rbxassetid://80535389390886",
	lueur = "rbxassetid://113374688455200", eclair = "rbxassetid://120952976527292" }
local IMG, TEINTE = require(game:GetService("ReplicatedStorage").CouleursSkins).images(script, M.IMAGES)

local ROSE = Color3.fromRGB(255, 104, 164)
local ROSE_CLAIR = Color3.fromRGB(255, 176, 204)
local OR = Color3.fromRGB(255, 200, 84)
local EAU = Color3.fromRGB(150, 220, 236)
local BLANC = Color3.new(1, 1, 1)
M.TRAINEE = ROSE

---------------------------------------------------------------------------
-- PÉTALES MOBILES : charnière c et axe a (repère de l'outil, studs), angles « clos » f et « grand ouvert » o en degrés
-- (0 = pose du modèle, à demi ouverte). Généré depuis blender/dawnlotus/sheriff/fiche.json (outils/petales.py).
---------------------------------------------------------------------------
local PETALES = {
	Lotus_G_Ext_1 = { c = Vector3.new(-0.2069, 0.5742, -0.0083), a = Vector3.new(-0.6253, -0.4635, -0.6279), f = -48.0, o = 40.0 },
	Lotus_G_Ext_2 = { c = Vector3.new(-0.2357, 0.5405, -0.0278), a = Vector3.new(-0.3159, -0.9270, 0.2025), f = -54.0, o = 39.0 },
	Lotus_G_Ext_3 = { c = Vector3.new(-0.2300, 0.5067, 0.0065), a = Vector3.new(0.3094, -0.4635, 0.8303), f = -48.0, o = 40.0 },
	Lotus_G_Ext_4 = { c = Vector3.new(-0.2073, 0.4979, 0.0485), a = Vector3.new(0.6253, 0.4635, 0.6279), f = -54.0, o = 39.0 },
	Lotus_G_Ext_5 = { c = Vector3.new(-0.1844, 0.5405, 0.0523), a = Vector3.new(0.3159, 0.9270, -0.2025), f = -48.0, o = 40.0 },
	Lotus_G_Ext_6 = { c = Vector3.new(-0.1783, 0.5830, 0.0299), a = Vector3.new(-0.3094, 0.4635, -0.8303), f = -54.0, o = 30.0 },
	Lotus_G_Int_1 = { c = Vector3.new(-0.2217, 0.5544, 0.0037), a = Vector3.new(-0.5434, -0.8028, -0.2456), f = -34.0, o = 27.0 },
	Lotus_G_Int_2 = { c = Vector3.new(-0.2325, 0.5265, 0.0079), a = Vector3.new(0.1264, -0.6889, 0.7138), f = -34.0, o = 27.0 },
	Lotus_G_Int_3 = { c = Vector3.new(-0.2165, 0.5257, 0.0334), a = Vector3.new(0.6215, 0.3770, 0.6867), f = -34.0, o = 27.0 },
	Lotus_G_Int_4 = { c = Vector3.new(-0.1987, 0.5470, 0.0452), a = Vector3.new(0.2577, 0.9219, -0.2894), f = -34.0, o = 27.0 },
	Lotus_G_Int_5 = { c = Vector3.new(-0.2004, 0.5755, 0.0211), a = Vector3.new(-0.4622, 0.1927, -0.8656), f = -34.0, o = 27.0 },
	Lotus_D_Ext_1 = { c = Vector3.new(0.2069, 0.5742, -0.0083), a = Vector3.new(-0.6253, 0.4635, 0.6279), f = -48.0, o = 40.0 },
	Lotus_D_Ext_2 = { c = Vector3.new(0.2357, 0.5405, -0.0278), a = Vector3.new(-0.3159, 0.9270, -0.2025), f = -54.0, o = 39.0 },
	Lotus_D_Ext_3 = { c = Vector3.new(0.2300, 0.5067, 0.0065), a = Vector3.new(0.3094, 0.4635, -0.8303), f = -48.0, o = 40.0 },
	Lotus_D_Ext_4 = { c = Vector3.new(0.2073, 0.4979, 0.0485), a = Vector3.new(0.6253, -0.4635, -0.6279), f = -54.0, o = 39.0 },
	Lotus_D_Ext_5 = { c = Vector3.new(0.1844, 0.5405, 0.0523), a = Vector3.new(0.3159, -0.9270, 0.2025), f = -48.0, o = 40.0 },
	Lotus_D_Ext_6 = { c = Vector3.new(0.1783, 0.5830, 0.0299), a = Vector3.new(-0.3094, -0.4635, 0.8303), f = -54.0, o = 30.0 },
	Lotus_D_Int_1 = { c = Vector3.new(0.2217, 0.5544, 0.0037), a = Vector3.new(-0.5434, 0.8028, 0.2456), f = -34.0, o = 27.0 },
	Lotus_D_Int_2 = { c = Vector3.new(0.2325, 0.5265, 0.0079), a = Vector3.new(0.1264, 0.6889, -0.7138), f = -34.0, o = 27.0 },
	Lotus_D_Int_3 = { c = Vector3.new(0.2165, 0.5257, 0.0334), a = Vector3.new(0.6215, -0.3770, -0.6867), f = -34.0, o = 27.0 },
	Lotus_D_Int_4 = { c = Vector3.new(0.1987, 0.5470, 0.0452), a = Vector3.new(0.2577, -0.9219, 0.2894), f = -34.0, o = 27.0 },
	Lotus_D_Int_5 = { c = Vector3.new(0.2004, 0.5755, 0.0211), a = Vector3.new(-0.4622, -0.1927, 0.8656), f = -34.0, o = 27.0 },
	Bouche_1 = { c = Vector3.new(0, 0.6785, -2.0288), a = Vector3.new(1, 0, 0), f = -7.0, o = 56.0 },
	Bouche_2 = { c = Vector3.new(0.0480, 0.6386, -2.0288), a = Vector3.new(0.3090, -0.9511, 0), f = -7.0, o = 56.0 },
	Bouche_3 = { c = Vector3.new(0.0327, 0.5780, -2.0288), a = Vector3.new(-0.8090, -0.5878, 0), f = -7.0, o = 56.0 },
	Bouche_4 = { c = Vector3.new(-0.0297, 0.5821, -2.0288), a = Vector3.new(-0.8090, 0.5878, 0), f = -7.0, o = 56.0 },
	Bouche_5 = { c = Vector3.new(-0.0528, 0.6401, -2.0288), a = Vector3.new(0.3090, 0.9511, 0), f = -7.0, o = 56.0 },
}
-- la coupe : r = débattement permis au centre de la goutte, n = normale, d / a = ses deux axes (droite, avant)
local GOUTTE = { r = 0.036, n = Vector3.new(-0.1550, 0.9687, 0.1937), d = Vector3.new(0.9879, 0.1520, 0.0304), a = Vector3.new(0, -0.1961, 0.9806) }

---------------------------------------------------------------------------
-- MOMENTS (s depuis le début du geste ; recharge : fractions des 2 s) = docs/dawnlotus/CONTRAT_SONS.md
---------------------------------------------------------------------------
local SORTIE = { eau = 0.34, lotus = 0.44, pas = 0.08 }
local RECH = { ejection = 0.18, cache = 0.36, chargement = 0.40, pas = 0.05, glisse = 0.035, ferme = 0.68, clos = { 0.75, 0.80 }, rouvre = { 0.81, 0.875 }, pret = 0.94 }
local INSP = { duree = 4.2, ouvre = 0.50, pas = 0.12, gouttes = { 1.20, 1.75 }, bouche = 2.60, souffle = { 2.75, 3.20 }, replie = { 3.45, 3.70 } }
local LIB = { arrive = 0.70, fremit = { 1.20, 1.45 }, part = { 1.90, 2.50 } }
local ROSEE = { roule = { 0.35, 0.85 }, tombe = 1.20, fremit = { 1.30, 1.60 } }
-- ouverture du lotus selon les kills de la vie (0 = clos, 0,5 = pose du modèle, 1 = grand ouvert)
local OUVERTURE = { [0] = 0.14, 0.32, 0.48, 0.64, 0.80, 1 }

M.SORTIE, M.INSPECT = "sortieDawnlotus", "inspectionDawnlotus"
M.ATTENTES = { "attenteDawnLibellule", "attenteDawnRosee" }

---------------------------------------------------------------------------
-- GESTES DES MAINS (format de ClientJeu : { moment 0..1, x, y, z, tangage, lacet, roulis [, courbe] })
---------------------------------------------------------------------------
M.GESTES = {
	-- SORTIE (0,85 s) : l'arme SORT DE L'EAU, couchée sur le flanc, le lotus tourné vers le ciel ; elle se redresse en
	-- douceur, calée en main à 0,40 s ; le lotus s'ouvre (0,46 / 0,54 / 0,62), le pouce arme le chien (0,50 s).
	sortieDawnlotus = {
		duree = 0.85, bloque = 0.40, cale = 0.47, chien = 0.588,
		droite = {
			{ 0.00, 0.12, -1.42, 0.22, -0.20, -0.20, -1.05, "vif" },   -- sous l'eau, couchée sur le flanc droit
			{ 0.22, 0.05, -0.46, 0.10, 0.02, -0.16, -0.92 },           -- elle affleure
			{ 0.35, 0.01, -0.06, 0.03, 0.20, -0.08, -0.52, "tenu" },   -- le canon se lève, l'eau ruisselle
			{ 0.47, 0.00, -0.022, 0.018, -0.035, 0.00, 0.05, "vif" },  -- calée en main (0,40 s)
			{ 0.60, 0.00, 0.010, 0.00, 0.018, 0.00, -0.015, "tenu" },
			{ 0.80, 0, -0.003, 0, -0.005, 0, 0 },
			{ 1.00, 0, 0, 0, 0, 0, 0 },
		},
		camera = {
			{ 0.00, 0, 0, 0, 0, 0, 0 },
			{ 0.30, 0, 0, 0, 0.004, 0, -0.005 },
			{ 0.48, 0, 0, 0, -0.006, 0, 0.002, "vif" },
			{ 0.70, 0, 0, 0, 0, 0, 0, "tenu" },
			{ 1.00, 0, 0, 0, 0, 0, 0 },
		},
	},
	-- INSPECTION (T, 4,20 s) : le lotus face à soi s'ouvre pétale par pétale (0,50 -> 1,10), deux gouttes y tombent (1,20 et
	-- 1,75 : l'arme s'enfonce un peu à chacune) ; on tourne l'arme (2,15 -> 2,45), la bouche et les fleurs du canon
	-- s'ouvrent (2,60), un souffle emporte des pétales (2,75 -> 3,20) ; le lotus se replie (3,45), calée en main (3,85).
	inspectionDawnlotus = {
		duree = 4.2,
		barillet = { debut = 0, fin = 1, tours = 0 },
		droite = {
			{ 0.000, 0, 0, 0, 0, 0, 0, "vif" },
			{ 0.107, 0.10, 0.20, -0.44, 0.06, 1.10, -0.22 },
			{ 0.280, 0.11, 0.225, -0.46, 0.09, 1.14, -0.26, "vif" },
			{ 0.298, 0.11, 0.200, -0.455, 0.05, 1.13, -0.25, "tenu" },   -- 1re goutte (1,20 s)
			{ 0.350, 0.11, 0.226, -0.46, 0.09, 1.14, -0.26, "tenu" },
			{ 0.412, 0.11, 0.226, -0.46, 0.09, 1.13, -0.26, "vif" },
			{ 0.430, 0.11, 0.212, -0.457, 0.07, 1.13, -0.25, "tenu" },   -- 2e goutte (1,75 s)
			{ 0.505, 0.09, 0.23, -0.46, 0.11, 1.05, -0.22 },
			{ 0.583, -0.24, 0.20, -0.34, 0.14, -0.64, 0.16 },             -- on tourne : le flanc droit, les fleurs du canon
			{ 0.655, -0.25, 0.21, -0.34, 0.20, -0.68, 0.18, "tenu" },
			{ 0.762, -0.22, 0.25, -0.36, 0.30, -0.60, 0.12, "tenu" },     -- le souffle emporte les pétales
			{ 0.835, -0.12, 0.15, -0.24, 0.14, -0.26, 0.05 },
			{ 0.917, 0, -0.014, 0.012, -0.022, 0, 0, "vif" },            -- calée en main (3,85 s)
			{ 0.955, 0, 0.003, 0, 0.005, 0, 0 },
			{ 1.000, 0, 0, 0, 0, 0, 0 },
		},
	},
	-- ATTENTE « LA LIBELLULE » (2,60 s) : on tient l'arme sans bouger, elle se pose (0,70 s : l'arme plie à peine), frémit
	-- deux fois, repart (1,90 s)
	attenteDawnLibellule = {
		duree = 2.6, bloque = 0, annulable = true,
		droite = {
			{ 0.00, 0, 0, 0, 0, 0, 0, "tenu" },
			{ 0.20, -0.02, 0.040, 0.01, 0.050, 0.14, -0.05 },
			{ 0.268, -0.02, 0.040, 0.01, 0.050, 0.14, -0.05, "vif" },
			{ 0.300, -0.02, 0.026, 0.01, 0.022, 0.14, -0.05, "tenu" },
			{ 0.380, -0.02, 0.036, 0.01, 0.042, 0.14, -0.05, "tenu" },
			{ 0.720, -0.02, 0.034, 0.01, 0.038, 0.15, -0.05, "vif" },
			{ 0.770, -0.02, 0.050, 0.01, 0.070, 0.13, -0.04, "tenu" },
			{ 1.00, 0, 0, 0, 0, 0, 0 },
		},
	},
	-- ATTENTE « LA ROSÉE » (1,80 s) : on penche l'arme d'un côté puis de l'autre, la goutte roule (0,35 et 0,85 s) puis tombe
	-- au cœur du lotus (1,20 s)
	attenteDawnRosee = {
		duree = 1.8, bloque = 0, annulable = true,
		droite = {
			{ 0.00, 0, 0, 0, 0, 0, 0, "tenu" },
			{ 0.21, -0.03, 0.05, 0.02, 0.07, 0.12, -0.16 },
			{ 0.47, -0.05, 0.06, 0.01, 0.02, 0.16, 0.18, "tenu" },
			{ 0.60, -0.05, 0.06, 0.01, -0.06, 0.18, 0.22, "tenu" },
			{ 0.667, -0.04, 0.06, 0.01, 0.00, 0.16, 0.08, "vif" },
			{ 0.70, -0.04, 0.045, 0.01, -0.02, 0.15, 0.05, "tenu" },
			{ 1.00, 0, 0, 0, 0, 0, 0 },
		},
	},
}

---------------------------------------------------------------------------
-- PRÉPARATION D'UNE VUE
---------------------------------------------------------------------------
local function preparer(info, vue, etat)
	local w = {
		pistes = {}, faits = {}, petales = {}, bouche = {}, coeurs = {}, fleurs = {}, barillet = {}, detente = {},
		angle = 0, killT = -99, killRang = 0, ouv = nil, g = { x = 0, z = 0, vx = 0, vz = 0 },
	}
	local attr = vue.attributs or {}
	for nom, piece in pairs(info.pieces) do
		if piece.p then
			local d = PETALES[nom]
			if string.sub(nom, 1, 6) == "Lotus_" then
				local rang, i = string.match(nom, "_(%a+)_(%d)$")
				if d then table.insert(w.petales, { nom = nom, d = d, i = tonumber(i) or 1, int = rang == "Int" }) end
			elseif string.sub(nom, 1, 7) == "Bouche_" then
				if d then table.insert(w.bouche, { nom = nom, d = d }) end
			elseif string.sub(nom, 1, 6) == "Coeur_" then
				piece.p.Material = Enum.Material.Neon
				table.insert(w.coeurs, piece.p)
			elseif string.sub(nom, 1, 6) == "Fleur_" then
				w.fleurs[tonumber(string.sub(nom, 7)) or 1] = { p = piece.p, taille = piece.p.Size, k = 0, t = -99 }
			elseif nom == "Goutte" then
				w.goutte = piece
				piece.p.Material = Enum.Material.Glass
				piece.p.Color = EAU
				piece.p.Transparency = 0.25
			elseif string.sub(nom, 1, 8) == "Barillet" then
				table.insert(w.barillet, nom)
			elseif string.sub(nom, 1, 7) == "Detente" then
				table.insert(w.detente, nom)
			end
		end
	end
	local centre = etat.centre
	w.cartouches = centre and O.chambres(info, centre, "Barillet_Cartouche_") or nil
	if w.cartouches then vue.cartouchesModele = true end -- (ClientJeu : pas de douilles « génériques » en plus)
	local function v3(x, secours) return (typeof(x) == "Vector3") and x or secours end
	w.lotusG = v3(attr.AxeLotus_G, Vector3.new(-0.2, 0.5, 0.2))
	w.lotusD = v3(attr.AxeLotus_D, Vector3.new(0.2, 0.5, 0.2))
	w.boucheC = v3(attr.AxeBouche, Vector3.new(0, 0.6, -2.2))
	w.gC = v3(attr.AxeGoutte, w.lotusG)

	-- particules accrochées à l'arme (échelle de la vue FPS comprise)
	local aL, ech = O.repere(info, "LotusCoeur", w.lotusG + Vector3.new(-0.12, 0.04, 0))
	if aL then
		local aB = O.repere(info, "LotusBouche", w.boucheC + Vector3.new(0, 0, -0.1))
		local aR = O.repere(info, "LotusBarillet", centre or Vector3.new(0, 0.5, -0.4))
		local e = ech
		local function petales(a, vie, vit, angle, grav)
			return O.emetteur(a, {
				Texture = IMG.petale, Color = TEINTE.petale, LightEmission = 0.05,
				Lifetime = nombre(vie[1], vie[2]), Speed = nombre(vit[1] * e, vit[2] * e), SpreadAngle = Vector2.new(angle, angle),
				Acceleration = Vector3.new(0, grav * e, 0), Drag = 2.2, Rotation = nombre(0, 360), RotSpeed = nombre(-160, 160),
				Size = suite(0, 0.05 * e, 0.15, 0.19 * e, 0.8, 0.16 * e, 1, 0.06 * e),
				Transparency = suite(0, 0.1, 0.7, 0.15, 1, 1),
			})
		end
		w.ePetales = petales(aL, { 0.7, 1.3 }, { 0.9, 2.2 }, 60, 0.5)
		w.eBouche = petales(aB, { 0.6, 1.2 }, { 1.4, 3.4 }, 28, 0.6)
		w.eBouche.EmissionDirection = Enum.NormalId.Front
		w.eGraines = petales(aR, { 0.45, 0.85 }, { 1.6, 3.6 }, 60, 2.4)
		w.eGraines.EmissionDirection = Enum.NormalId.Top
		w.eLucioles = O.emetteur(aL, {
			Texture = IMG.lueur, Color = ColorSequence.new(OR, Color3.fromRGB(255, 168, 60)), LightEmission = 0.55,
			Lifetime = nombre(0.8, 1.5), Speed = nombre(0.3 * e, 0.9 * e), SpreadAngle = Vector2.new(180, 180),
			Acceleration = Vector3.new(0, 0.7 * e, 0), Drag = 1.5,
			Size = suite(0, 0, 0.2, 0.11 * e, 0.6, 0.06 * e, 0.8, 0.10 * e, 1, 0),
			Transparency = suite(0, 0.2, 0.8, 0.3, 1, 1),
		})
		w.eOnde = O.emetteur(aL, {
			Texture = IMG.onde, Color = O.couleurs(0, Color3.fromRGB(255, 236, 214), 1, ROSE_CLAIR), LightEmission = 0.4,
			Lifetime = nombre(0.55, 0.55), Speed = nombre(0, 0), LockedToPart = true, ZOffset = 0.06,
			Size = suite(0, 0.08 * e, 0.4, 0.75 * e, 1, 1.05 * e),
			Transparency = suite(0, 0.1, 0.5, 0.35, 1, 1),
		})
		w.eEau = O.emetteur(aL, {
			Texture = IMG.lueur, Color = ColorSequence.new(EAU), LightEmission = 0.3,
			Lifetime = nombre(0.3, 0.55), Speed = nombre(0.5 * e, 2.2 * e), SpreadAngle = Vector2.new(70, 70),
			Acceleration = Vector3.new(0, -9 * e, 0),
			Size = suite(0, 0.07 * e, 1, 0.03 * e), Transparency = suite(0, 0.15, 0.8, 0.3, 1, 1),
		})
		w.ech = ech
	end
	info.premium = w
	return w
end

function M.nettoyer(info)
	local w = info and info.premium
	if not w then return end
	for _, cle in ipairs({ "recharge", "inspect", "sortie", "attenteLibellule", "attenteRosee" }) do B.arreter(w, cle) end
end

-- KILL : le lotus s'ouvre d'un cran avec un rebond, le cœur flambe, des pétales s'envolent
function M.kill(info, rang)
	local w = info and info.premium
	if not w then return end
	w.killT = os.clock()
	w.killRang = math.max(1, math.floor(tonumber(rang) or 1))
end

---------------------------------------------------------------------------
-- LA LIBELLULE (attente) : 5 petites pièces ajoutées à la vue la première fois
---------------------------------------------------------------------------
local gabarits, reperes
local LONGUEUR = 0.46 -- studs, dans le repère de l'outil
local AILES = { AvG = 1, AvD = -1, ArG = 1, ArD = -1 }
local function preparerLibellule(w, vue)
	if gabarits == nil then
		local m = require(ReplicatedStorage.CouleursSkins).objets(script, "DawnlotusEffets")
		gabarits, reperes = O.gabarits(m)
		gabarits = gabarits or false
	end
	if not gabarits or not gabarits.Libellule_Corps then return false end
	local lib = { ailes = {} }
	local function ajouter(nom)
		local g = gabarits[nom]
		if not g then return nil end
		local c = g.src:Clone()
		c.Size = g.taille * LONGUEUR * w.ech
		c.Transparency = 1
		O.ajouterPiece(vue, c, "DL_" .. nom)
		return { p = c, nom = "DL_" .. nom, rel = CFrame.new(g.rel.Position * LONGUEUR) * g.rel.Rotation }
	end
	lib.corps = ajouter("Libellule_Corps")
	for cle, sens in pairs(AILES) do
		local a = ajouter("Libellule_Voile_" .. cle)
		if a then
			a.sens = sens
			a.axe = (reperes["Libellule_" .. cle] or Vector3.zero) * LONGUEUR
			table.insert(lib.ailes, a)
		end
	end
	return lib
end
local function libellule(w, vue, g, t, ex)
	if w.lib == nil then w.lib = preparerLibellule(w, vue) end
	local lib = w.lib
	if not lib then return end
	local actif = g ~= nil and g >= 0 and g < LIB.part[2]
	if lib.visible ~= actif then
		lib.visible = actif
		lib.corps.p.Transparency = actif and 0 or 1
		for _, a in ipairs(lib.ailes) do a.p.Transparency = actif and 0.35 or 1 end
	end
	if not actif then return end
	-- posée sur le dessus du canon, un peu en arrière de la bouche, tournée vers nous de trois quarts
	local pose = CFrame.new(w.boucheC + Vector3.new(0, 0.115, 0.62)) * CFrame.Angles(0, 2.5, 0)
	local cf, vol = pose, 0
	if g < LIB.arrive then
		local u = seg(g, 0, LIB.arrive)
		local r = (1 - doux(u))
		vol = 1
		cf = CFrame.new(-2.2 * r + 0.25 * math.sin(u * 9) * r, 1.0 * r + 0.10 * math.sin(u * 13) * r + 0.10 * cloche(u, 0.6, 1), -0.9 * r)
			* pose * CFrame.Angles(-0.35 * r, 1.4 * r, 0.3 * math.sin(u * 9) * r)
	elseif g > LIB.part[1] then
		local u = seg(g, LIB.part[1], LIB.part[2])
		local r = u * u
		vol = 1
		cf = CFrame.new(-1.6 * r, 0.25 * out3(u) + 1.7 * r, -1.4 * r) * pose * CFrame.Angles(-0.4 * u, 1.1 * r, 0.25 * math.sin(u * 8))
	end
	local battement = 0.10 + 0.04 * math.sin(t * 2.2)
	if vol > 0 then
		battement = 0.62 * math.sin(t * 150)
	else
		for _, m in ipairs(LIB.fremit) do
			if g >= m and g < m + 0.18 then battement = 0.45 * math.sin((g - m) * 170) * (1 - (g - m) / 0.18) end
		end
	end
	ex[lib.corps.nom] = cf * lib.corps.rel
	for _, a in ipairs(lib.ailes) do
		ex[a.nom] = cf * autour(a.axe, CFrame.Angles(0, 0, -a.sens * battement)) * a.rel
	end
end

---------------------------------------------------------------------------
-- LE LOTUS : ouverture (0..1) commune, puis petite avance de chaque pétale
---------------------------------------------------------------------------
local function ouvertures(w, etat, t, dt)
	local serie = math.clamp(math.floor(tonumber(etat.serie) or 0), 0, 5)
	local cible = OUVERTURE[serie]
	w.ouv = w.ouv and (w.ouv + (cible - w.ouv) * (1 - math.exp(-dt * 7))) or cible
	local base = w.ouv + 0.20 * pic(t - w.killT, 0.07, 0.6) + 0.12 * pic(t - (etat.tir or -99), 0.02, 0.24)
	local s = etat.sortie and (t - etat.sortie) or 99
	local ferme = 0
	if etat.recharge then
		local p = (t - etat.recharge) / (etat.rechargeDuree or 2)
		ferme = doux(seg(p, RECH.clos[1], RECH.clos[2])) * (1 - outBack(seg(p, RECH.rouvre[1], RECH.rouvre[2]), 1.4))
	end
	local ti = etat.inspect and (t - etat.inspect) * (INSP.duree / (etat.inspectDuree or INSP.duree)) or nil
	local frisson = 0
	if etat.geste == "attenteDawnRosee" and etat.gesteDebut then
		frisson = 0.10 * cloche(t - etat.gesteDebut, ROSEE.fremit[1], ROSEE.fremit[2])
	end
	return function(i, int)
		local x = base + 0.018 * math.sin(t * 1.5 + i * 0.9)
		if s < 1.2 then x = x * outBack(seg(s, SORTIE.lotus + SORTIE.pas * ((i - 1) % 3), SORTIE.lotus + 0.24 + SORTIE.pas * ((i - 1) % 3)), 1.5) end
		if ferme ~= 0 then x = x * (1 - ferme) end
		if ti and ti > 0 then
			local d = INSP.ouvre + INSP.pas * (i - 1) + (int and 0.10 or 0)
			local o = outBack(seg(ti, d, d + 0.30), 1.3) * (1 - doux(seg(ti, INSP.replie[1], INSP.replie[2])))
			x = x + (math.max(x, 0.98) - x) * o
			for _, g in ipairs(INSP.gouttes) do x -= 0.10 * pic(ti - g, 0.04, 0.35) end
		end
		if frisson > 0 then x += frisson * math.sin(t * 40 + i * 1.7) end
		return math.clamp(x, 0, 1.06)
	end
end
local function angle(d, x)
	if x < 0.5 then return d.f * (1 - x * 2) end
	return d.o * (x * 2 - 1)
end

---------------------------------------------------------------------------
-- LA GOUTTE DE ROSÉE : une bille dans une coupe, poussée par les mouvements de la caméra
---------------------------------------------------------------------------
local function goutte(w, etat, t, dt, ex)
	local piece = w.goutte
	if not (piece and GOUTTE) then return end
	local g, R = w.g, GOUTTE.r
	local cam = workspace.CurrentCamera.CFrame
	local prec = w.camPrec or cam
	w.camPrec = cam
	local d = prec:ToObjectSpace(cam).LookVector
	local ax = math.clamp(d.X / math.max(dt, 1 / 240), -6, 6)
	local ay = math.clamp(d.Y / math.max(dt, 1 / 240), -6, 6)
	if unique(w, "goutteTir", (etat.tir or 0) > 0 and etat.tir or nil) then g.vz += R * 9 end
	local cx, cz = 0, 0
	local tr, saut = 0.25, nil
	if etat.geste == "attenteDawnRosee" and etat.gesteDebut then
		local a = t - etat.gesteDebut
		if a < ROSEE.tombe then
			cx = R * 0.85 * (cloche(a, 0.15, 0.62) - doux(seg(a, 0.62, 0.95)))
			local u = seg(a, ROSEE.tombe - 0.16, ROSEE.tombe) -- elle passe le bord et tombe au cœur du lotus
			if u > 0 then
				local de, vers = w.gC + GOUTTE.d * (-R), w.lotusG + Vector3.new(-0.06, 0, 0)
				saut = de:Lerp(vers, u) + Vector3.new(0, 0.10 * math.sin(math.pi * u) , 0)
			end
		elseif a < 1.55 then
			tr = 1
		else
			tr = 0.25 + 0.75 * (1 - seg(a, 1.55, 1.75)) -- une nouvelle goutte perle
		end
	end
	g.vx += (-(g.x - cx) * 120 - g.vx * 7 - ax * R * 26) * dt
	g.vz += (-(g.z - cz) * 120 - g.vz * 7 + ay * R * 26) * dt
	g.x += g.vx * dt
	g.z += g.vz * dt
	local r = math.sqrt(g.x * g.x + g.z * g.z)
	if r > R then g.x, g.z, g.vx, g.vz = g.x / r * R, g.z / r * R, g.vx * 0.4, g.vz * 0.4 end
	if piece.p.Transparency ~= tr then piece.p.Transparency = tr end
	local place = saut or (w.gC + GOUTTE.d * g.x + GOUTTE.a * g.z + GOUTTE.n * (r * r / (4.5 * R)))
	ex.Goutte = CFrame.new(place - w.gC)
end

---------------------------------------------------------------------------
-- CHAQUE IMAGE : décalage de chaque pièce (repère de l'outil)
---------------------------------------------------------------------------
-- les graines tirées s'envolent : elles montent en tournant, puis se défont en pétales
local function sortieGraine(ch, k, tau)
	tau -= ((k * 5) % 6) * 0.012
	if tau <= 0 then return nil, nil, 0 end
	local recul = ch.r * (1.6 * out3(math.min(tau / 0.10, 1)))
	local libre = math.max(tau - 0.07, 0)
	local decal = Vector3.new(0, 0, recul + 2.2 * libre) + ch.radial * (1.1 * libre) + Vector3.new(0, 1.2 * libre, 0)
	return decal, CFrame.Angles(libre * 9, 0, libre * 7), libre > 0.16 and 1 or 0
end

function M.offsets(info, vue, etat, t)
	local w = info.premium or preparer(info, vue, etat)
	local vol = etat.volume or 0.8
	local dt = math.clamp(t - (w.tPrec or t), 0, 0.1)
	w.tPrec = t
	M.enVisee = (etat.ads or 0) > 0.5
	local ex = {}
	local serie = tonumber(etat.serie) or 0
	local s = etat.sortie and (t - etat.sortie) or 99
	local dtTir = t - (etat.tir or -99)

	-- sortie : l'eau ruisselle, le lotus s'ouvre
	if s >= 0 and s < 0.7 and unique(w, "sortie", etat.sortie) then B.anim(w, "sortie", vol, 1, 1.8) end
	if s >= 0.10 and s < 0.40 and unique(w, "eau", etat.sortie) then emettre(w.eEau, 12) end
	if s >= SORTIE.lotus + 0.10 and s < 0.9 and unique(w, "eclot", etat.sortie) then emettre(w.ePetales, 3) end

	-- tir : détonation + couche d'eau et de corde + mécanique
	if dtTir >= 0 and dtTir < 0.3 and unique(w, "tir", etat.tir) then
		if not Tirs.jouer("Dawnlotus", vol) then -- son tir à lui ; sinon (pas encore chargé) l'ancien
			if B.pret(M.SONS.tir) then B.jouer(M.SONS.tir, VOL.tir * vol, 1.07 + math.random() * 0.04, 2) end
			if B.pret(M.SONS.tirCouche) then B.jouer(M.SONS.tirCouche, VOL.tirCouche * vol, 1, 1.5) end
		end
		if B.pret(M.SONS.tirMeca) then B.jouer(M.SONS.tirMeca, VOL.tirMeca * vol, 1, 1) end
		if not M.enVisee then emettre(w.ePetales, serie >= 5 and 4 or 2) end
	end

	-- recharge : son calé sur sa durée ; les graines s'envolent en pétales ; « prêt »
	if etat.recharge then
		local duree = etat.rechargeDuree or 2
		local p = (t - etat.recharge) / duree
		if p >= 0 and p < 1 and unique(w, "recharge", etat.recharge) then B.anim(w, "recharge", vol, 2 / duree, duree + 0.8) end
		if p >= RECH.ejection + 0.05 and p < RECH.cache and unique(w, "graines", etat.recharge) then emettre(w.eGraines, 11) end
		if p >= RECH.pret and p < 1 and unique(w, "pret", etat.recharge) then emettre(w.eOnde, 1) end
	elseif w.faits.recharge then
		w.faits.recharge = nil
		B.arreter(w, "recharge")
	end

	-- inspection
	local ti = etat.inspect and (t - etat.inspect) * (INSP.duree / (etat.inspectDuree or INSP.duree)) or nil
	if ti then
		local duree = etat.inspectDuree or INSP.duree
		if ti >= 0 and unique(w, "inspect", etat.inspect) then B.anim(w, "inspect", vol, INSP.duree / duree, duree + 0.8) end
		for i, g in ipairs(INSP.gouttes) do
			if ti >= g and ti < g + 0.2 and unique(w, "goutte" .. i, etat.inspect) then
				emettre(w.eOnde, 1)
				emettre(w.eEau, i == 1 and 7 or 4)
			end
		end
	elseif w.faits.inspect then
		w.faits.inspect = nil
		B.arreter(w, "inspect")
	end

	-- attentes
	local geste = etat.gesteDebut and etat.geste or nil
	local cle = (geste == "attenteDawnLibellule" and "attenteLibellule") or (geste == "attenteDawnRosee" and "attenteRosee") or nil
	if cle and unique(w, "attente", etat.gesteDebut) then
		if w.attente then B.arreter(w, w.attente) end
		w.attente = cle
		B.anim(w, cle, vol, 1, 3.4)
	elseif not cle and w.attente then
		B.arreter(w, w.attente, 0.12)
		w.attente = nil
	end
	local gA = cle and (t - etat.gesteDebut) or nil
	if cle == "attenteRosee" and gA >= ROSEE.tombe and gA < ROSEE.tombe + 0.2 and unique(w, "ploc", etat.gesteDebut) then
		emettre(w.eOnde, 1)
		emettre(w.eEau, 6)
	end
	if w.ech and (cle == "attenteLibellule" or w.lib) then libellule(w, vue, cle == "attenteLibellule" and gA or nil, t, ex) end

	-- kill
	if w.killT > 0 and unique(w, "kill", w.killT) then
		emettre(w.ePetales, 4 + 2 * math.min(w.killRang, 5))
		emettre(w.eOnde, 1)
		if w.killRang >= 5 then
			emettre(w.eLucioles, 12)
			emettre(w.eBouche, 8)
		end
	end
	-- 5 kills et plus : le jardin s'échappe de l'arme (presque rien en visée)
	local jardin = serie >= 5 and not M.enVisee
	regler(w.ePetales, jardin and 3 or 0)
	regler(w.eLucioles, (jardin and 5) or (serie >= 3 and not M.enVisee and 2) or 0)
	regler(w.eBouche, ti and ti >= INSP.souffle[1] and ti < INSP.souffle[2] and 26 or 0)

	-- cœurs d'or : leur force suit la série
	local force = math.clamp(0.10 + 0.17 * math.min(serie, 5) + 0.05 * math.sin(t * 2.4), 0, 1)
	force += 0.8 * pic(t - w.killT, 0.05, 0.6) + 0.35 * pic(dtTir, 0.02, 0.2)
	if ti then
		force += 0.5 * seg(ti, INSP.ouvre, 1.1) * (1 - seg(ti, INSP.replie[1], INSP.replie[2]))
		for _, g in ipairs(INSP.gouttes) do force += 0.5 * pic(ti - g, 0.05, 0.4) end
	end
	local c = Color3.fromRGB(148, 88, 26):Lerp(OR, math.clamp(force, 0, 1))
	for _, p in ipairs(w.coeurs) do p.Color = c end

	-- pétales du grand lotus (les deux flancs)
	local x = ouvertures(w, etat, t, dt)
	for _, pe in ipairs(w.petales) do
		ex[pe.nom] = autour(pe.d.c, CFrame.fromAxisAngle(pe.d.a, math.rad(angle(pe.d, x(pe.i, pe.int)))))
	end
	-- bouche du canon : s'ouvre d'un coup au tir, refermée à 0,12 s
	if #w.bouche > 0 then
		local f = serie >= 5 and 0.22 + 0.05 * math.sin(t * 1.8) or 0
		if dtTir >= 0 and dtTir < 0.14 then f = math.max(f, out3(seg(dtTir, 0, 0.02)) * (1 - doux(seg(dtTir, 0.045, 0.13)))) end
		if ti then f = math.max(f, outBack(seg(ti, INSP.bouche, INSP.bouche + 0.25), 1.5) * (1 - doux(seg(ti, INSP.replie[1], INSP.replie[2])))) end
		if f > 1e-3 then
			for _, pe in ipairs(w.bouche) do ex[pe.nom] = autour(pe.d.c, CFrame.fromAxisAngle(pe.d.a, math.rad(pe.d.o * f))) end
		end
	end
	-- fleurs du canon : une par kill (et toutes, un instant, à l'inspection)
	for i, fl in pairs(w.fleurs) do
		local ouverte = serie >= i
		if fl.ouverte ~= ouverte then
			if fl.ouverte == nil then fl.t = (etat.sortie or t) + 0.42 + 0.06 * i else fl.t = t + 0.05 end
			fl.ouverte = ouverte
		end
		local u = outBack(seg(t, fl.t, fl.t + 0.4), 2)
		local k = ouverte and u or 0
		if ti then k = math.max(k, outBack(seg(ti, INSP.bouche + 0.07 * (i - 1), INSP.bouche + 0.3 + 0.07 * (i - 1)), 1.6) * (1 - doux(seg(ti, INSP.replie[1], INSP.replie[2])))) end
		if math.abs(k - fl.k) > 0.004 or fl.k == 0 then
			fl.k = k
			local tr = k < 0.03 and 1 or 0
			if fl.p.Transparency ~= tr then fl.p.Transparency = tr end
			if tr == 0 then fl.p.Size = fl.taille * k end
		end
	end
	goutte(w, etat, t, dt, ex)

	-- barillet, graines, détente
	local C = etat.centre
	if C then
		local cfBar = autour(C, CFrame.Angles(0, 0, O.barillet(w, etat, t)))
		for _, nom in ipairs(w.barillet) do ex[nom] = cfBar end
		if w.cartouches then O.cartouches(w, etat, t, cfBar, ex, RECH, sortieGraine) end
	end
	local det = O.detente(dtTir)
	if det > 0 and vue.axeDetente then
		local cf = autour(vue.axeDetente, CFrame.Angles(-math.rad(det), 0, 0))
		for _, nom in ipairs(w.detente) do ex[nom] = cf end
	end
	return ex
end

---------------------------------------------------------------------------
-- RECHARGE (2 s) : geste de toute l'arme, bascule du barillet (0..1 de 80°), tours du barillet. Moments = RECH :
--   0,00-0,08  le barillet s'ouvre (loquet 0,10 s)
--   0,09-0,38  l'arme se lève et se balance comme une fleur au vent : les graines tirées s'envolent en pétales (0,36 s)
--   0,34-0,67  alvéoles face à soi : les 6 graines tombent une par une (0,80 ... 1,30 s), l'arme plie sous chacune
--   0,68       le barillet se referme (1,36 s)
--   0,75-0,87  on ramène le lotus vers soi : il se clôt puis se rouvre
--   0,90       chien armé ; 0,94 une onde : prêt
---------------------------------------------------------------------------
function M.recharge(p)
	local ouvre = outBack(seg(p, 0.00, 0.08), 1.1) * (1 - doux(seg(p, 0.67, 0.74)))
	local envol = doux(seg(p, 0.09, 0.17)) * (1 - doux(seg(p, 0.30, 0.39)))
	local balance = math.sin(seg(p, 0.15, 0.37) * math.pi * 2) * envol
	local charge = doux(seg(p, 0.33, 0.41)) * (1 - doux(seg(p, 0.63, 0.69)))
	local poids = 0
	for j = 0, 5 do
		local c = RECH.chargement + j * RECH.pas
		poids += cloche(p, c - 0.006, c + 0.036)
	end
	local ferme = cloche(p, 0.665, 0.735)
	local fleur = doux(seg(p, 0.72, 0.78)) * (1 - doux(seg(p, 0.85, 0.93)))
	local chien = cloche(p, 0.885, 0.915)
	local x = -0.20 * ouvre + 0.06 * balance + 0.04 * charge + 0.10 * ferme - 0.08 * fleur
	local y = 0.06 * ouvre + 0.15 * envol - 0.05 * charge - 0.014 * poids + 0.03 * ferme + 0.08 * fleur
	local z = 0.08 * ouvre + 0.05 * envol + 0.16 * charge - 0.08 * fleur
	local rx = 0.18 * ouvre + 0.60 * envol - 0.30 * charge - 0.030 * poids + 0.05 * ferme + 0.12 * fleur - 0.05 * chien
	local ry = 0.18 * ouvre + 0.18 * balance + 0.14 * charge - 0.10 * ferme + 0.40 * fleur
	local rz = 0.80 * ouvre + 0.24 * balance + 0.08 * charge - 0.42 * ferme - 0.26 * fleur
	local bascule = outBack(seg(p, 0.03, 0.10), 1.4) * (1 - seg(p, RECH.ferme, RECH.ferme + 0.04))
	return CFrame.new(x, y, z) * CFrame.Angles(rx, ry, rz), bascule, 0
end

---------------------------------------------------------------------------
-- TIR : une fleur de lumière rose au cœur d'or, un anneau d'onde, quelques pétales ; tout a disparu en 0,25 s
---------------------------------------------------------------------------
function M.tir(position, direction, echelle, parent)
	local k = echelle or 1
	local vise = k < 1 and M.enVisee
	local dir = (typeof(direction) == "Vector3" and direction.Magnitude > 1e-3) and direction.Unit or Vector3.zAxis
	local p = O.hote(CFrame.lookAt(position, position + dir), Vector3.one * 0.05, parent or workspace)
	p.Name = "DawnlotusTir"
	local g = vise and 0.55 or 1 -- en visée la bouche est juste sous la cible : tout est plus petit
	O.emetteur(p, {
		Texture = IMG.eclair, Color = TEINTE.eclair, LightEmission = 0.35, Lifetime = nombre(0.07, 0.09), Speed = nombre(0.5 * k, 0.5 * k),
		EmissionDirection = Enum.NormalId.Front, Rotation = nombre(0, 360), RotSpeed = nombre(-60, 60),
		Size = suite(0, 0.6 * k * g, 0.4, 1.05 * k * g, 1, 1.15 * k * g), Transparency = suite(0, 0.05, 0.4, 0.35, 1, 1), -- (la cible reste visible)
	}):Emit(1)
	O.emetteur(p, {
		Texture = IMG.onde, Color = ColorSequence.new(Color3.fromRGB(255, 214, 190), ROSE), LightEmission = 0.3,
		Lifetime = nombre(0.18, 0.18), Speed = nombre(2 * k, 2 * k), EmissionDirection = Enum.NormalId.Front,
		Size = suite(0, 0.3 * k * g, 0.5, 1.3 * k * g, 1, 1.8 * k * g), Transparency = suite(0, 0.15, 0.5, 0.45, 1, 1),
	}):Emit(1)
	O.emetteur(p, {
		Texture = IMG.petale, Color = TEINTE.petale, LightEmission = 0.05, Lifetime = nombre(0.16, 0.25), Speed = nombre(9 * k, 22 * k),
		EmissionDirection = Enum.NormalId.Front, SpreadAngle = Vector2.new(24, 24), Drag = 5, Rotation = nombre(0, 360),
		RotSpeed = nombre(-400, 400), Size = suite(0, 0.24 * k, 0.4, 0.42 * k, 1, 0.24 * k), Transparency = suite(0, 0, 0.6, 0.15, 1, 1),
	}):Emit(vise and 3 or 6)
	local l = O.lumiere(p, ROSE, 9 * math.max(k, 0.4))
	l.Brightness = 2.6
	TweenService:Create(l, TweenInfo.new(0.12), { Brightness = 0 }):Play()
	Debris:AddItem(p, 0.5)
end
-- tir d'un AUTRE joueur : la couche d'eau en 3D au bout de son canon
function M.tirDistant(position, volume)
	return B.distant("tirCouche", position, 0.55 * (volume or 0.8))
end

return M
