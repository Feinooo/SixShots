--[[
	SIX SHOTS — « MOSQUITO » (revolver LEGENDARY, 2026-12-23) : tout ce qui bouge et tout ce qui sonne sur ce Sheriff.
	ModuleScript « AnimsMosquito » dans ReplicatedStorage, branché par SkinsPremium (interface décrite là-bas).
	Modèle : blender/moustique/sheriff ; direction artistique : docs/moustique/DIRECTION_ARTISTIQUE.md ; sons :
	docs/moustique/CONTRAT_SONS.md (les moments ci-dessous sont les siens : changer les deux ensemble).

	Son idée : une aiguille laquée de nuit qui BOIT à chaque kill. Sa lumière remonte, de la pointe vers la carcasse.
	  - 6 AMPOULES de sérum sur le barillet, une par balle : tirée, elle s'éteint ; à la recharge elles se remplissent ;
	  - LA GORGÉE : à chaque kill une perle de lumière remonte l'aiguille jusqu'au thorax ;
	  - LE THORAX, face au joueur : une bande de lumière de plus par kill de la vie ; à 5 il bat comme un cœur ;
	  - LES AILES : couchées, elles s'ouvrent d'un cran par kill (40° au plus en jeu, recouchées en visée), frissonnent, et à 5
	    kills vibrent par petites salves, bord violet ; grandes ouvertes seulement à l'inspection ;
	  - PALPES, AIGUILLE ET PATTES réagissent au tir.
	Règles du user : inspection à la main droite SEULE, l'arme ne quitte jamais la main ; rien ne pend, jamais ; aucun
	bourdonnement continu. Purement cosmétique : mêmes durées et mêmes délais que les autres Sheriffs.
]]
local M = {}
local Color3 = require(game:GetService("ReplicatedStorage"):WaitForChild("CouleursSkins")).pour(script) -- (2026-12-23) couleurs à 10 Robux : voir CouleursSkins

local ReplicatedStorage = game:GetService("ReplicatedStorage")
local TweenService = game:GetService("TweenService")
local Debris = game:GetService("Debris")
local O = require(ReplicatedStorage:WaitForChild("OutilsPremium"))
local Tirs = require(game:GetService("ReplicatedStorage"):WaitForChild("TirsSkins")) -- (2027-01-02) le tir de chaque skin
local seg, out3, in2, doux, outBack, cloche, pic, autour = O.seg, O.out3, O.in2, O.doux, O.outBack, O.cloche, O.pic, O.autour
local nombre, suite, unique, emettre, regler, hasard = O.nombre, O.suite, O.unique, O.emettre, O.regler, O.hasard

---------------------------------------------------------------------------
-- SONS (faits maison : audio/moustique) et IMAGES des particules (blender/moustique/textures)
---------------------------------------------------------------------------
M.SONS = {
	tir = "rbxassetid://128598607431847", -- détonation sous licence du Creator Store (AS_gun_shot-02), comme les autres premium
	tirCouche = "rbxassetid://114224275414186", -- MQ_Tir_Couche
	tirMeca = "rbxassetid://71619286847367",    -- MQ_Tir_Meca
	vide = "rbxassetid://97143615328428",       -- MQ_Vide
	sortie = "rbxassetid://78959423036542",     -- MQ_Sortie (0,85 s)
	recharge = "rbxassetid://91860708625515",   -- MQ_Recharge (2,00 s)
	inspect = "rbxassetid://123318424929160",   -- MQ_Inspect (4,40 s)
	attenteToilette = "rbxassetid://91547251574789",   -- MQ_Attente_Toilette (2,30 s)
	attenteVisiteuse = "rbxassetid://100871858900116", -- MQ_Attente_Visiteuse (2,60 s)
	kills = { "rbxassetid://101740651613053", "rbxassetid://117654176608165", "rbxassetid://98648398178146", "rbxassetid://86551587904305",
		"rbxassetid://106533323318765" }, -- MQ_Kill_1..5
}
local VOL = { tir = 3.0, tirCouche = 3.0, tirMeca = 1.0, vide = 0.6, sortie = 0.9, recharge = 1.0, inspect = 0.85,
	attenteToilette = 0.8, attenteVisiteuse = 0.8, kill = 1.25 }
local P = O.PSE
local B = O.banque("Mosquito", M.SONS, VOL, {
	vide = { { 0, P.CLIC, 0.6, 1.25, 0.2 } },
	sortie = { { 0.05, P.WHOOSH, 0.3, 0.9, 0.3 }, { 0.40, P.CLAC, 0.5, 1.0, 0.3 }, { 0.50, P.CLIC, 0.35, 1.2, 0.15 } },
	recharge = { { 0.10, P.CLAC, 0.45, 1.3, 0.3 }, { 0.80, P.CLIC, 0.35, 1.1, 0.12 }, { 0.90, P.CLIC, 0.35, 1.15, 0.12 },
		{ 1.00, P.CLIC, 0.35, 1.2, 0.12 }, { 1.10, P.CLIC, 0.35, 1.25, 0.12 }, { 1.20, P.CLIC, 0.35, 1.3, 0.12 },
		{ 1.30, P.CLIC, 0.35, 1.35, 0.12 }, { 1.36, P.CLUNK, 0.5, 1.1, 0.3 }, { 1.80, P.CLIC, 0.35, 1.2, 0.15 } },
	inspect = { { 0.0, P.WHOOSH, 0.2, 0.8, 0.4 }, { 1.20, P.WHOOSH, 0.2, 0.9, 0.4 }, { 4.05, P.CLAC, 0.4, 1.1, 0.3 } },
})
M.son, M.sonKill = B.son, B.kill

M.IMAGES = {
	silhouette = "rbxassetid://95526488504907", -- planche 2 x 2 : quatre moustiques différents
	lueur = "rbxassetid://106696163962714", onde = "rbxassetid://87328033957419", eclair = "rbxassetid://124867941038350",
	brume = "rbxassetid://119963070162268", frisson = "rbxassetid://81576081301973", perle = "rbxassetid://110905938153625",
}
local IMG = M.IMAGES

-- le sérum : éteint, allumé, plein feu ; puis les teintes des effets (chaque couleur à 10 Robux a les siennes)
local ETEINT = Color3.fromRGB(70, 8, 20)
local ALLUME = Color3.fromRGB(255, 34, 58)
local PLEIN = Color3.fromRGB(255, 96, 92)
local VIOLET = Color3.fromRGB(92, 44, 255)
local ROUGE = Color3.fromRGB(255, 48, 72)
local CLAIR = Color3.fromRGB(255, 214, 206)
local SOMBRE = Color3.fromRGB(58, 12, 30)
local BLANC = Color3.new(1, 1, 1)
M.TRAINEE = ROUGE
local VARIANTE = script:GetAttribute("Variante")

---------------------------------------------------------------------------
-- CHARNIÈRES (blender/moustique/sheriff/fiche.json) : p = point (mètres du modèle, axes de Roblox), a = axe
---------------------------------------------------------------------------
local REF = Vector3.new(-0.0088, 0.0758, -0.062) -- Marqueur_AxeVoilure_G, pour retrouver l'échelle et l'origine de l'outil
local AILE_G = { p = REF, a = Vector3.new(0.144414, 0.912652, 0.382376) }
local AILE_D = { p = Vector3.new(0.0088, 0.0758, -0.062), a = Vector3.new(0.144414, -0.912652, -0.382376) }
local PALPE_G = { p = Vector3.new(-0.009315, 0.062322, -0.2065), a = Vector3.new(0.241922, 0.970296, 0) }
local PALPE_D = { p = Vector3.new(0.009315, 0.062322, -0.2065), a = Vector3.new(0.241922, -0.970296, 0) }
local PATTES = {
	Patte_G_1 = { p = Vector3.new(-0.015617, 0.059318, -0.074), a = Vector3.new(0.997593, 0.043556, 0.053952), s = 1 },
	Patte_D_1 = { p = Vector3.new(0.015617, 0.059318, -0.074), a = Vector3.new(0.997593, -0.043556, -0.053952), s = -1 },
	Patte_G_2 = { p = Vector3.new(-0.009578, 0.047381, -0.067), a = Vector3.new(0.60296, 0.79437, 0.073595), s = 1 },
	Patte_D_2 = { p = Vector3.new(0.009578, 0.047381, -0.067), a = Vector3.new(0.60296, -0.79437, -0.073595), s = -1 },
}
local AVANCE = 0.006 -- course de l'aiguille au tir (mètres du modèle)
local BOUT_Z, COL_Z, DESSUS = -0.236, -0.074, 0.0650 -- la perle : de la bouche au col, au-dessus de l'aiguille

---------------------------------------------------------------------------
-- MOMENTS (s depuis le début du geste ; recharge : fractions des 2 s) = docs/moustique/CONTRAT_SONS.md
---------------------------------------------------------------------------
local SORTIE = { ailes = { 0.42, 0.54, 0.66 } }
local RECH = { ejection = 0.18, cache = 0.30, chargement = 0.40, pas = 0.05, ferme = 0.68, frisson = { 0.75, 0.86 }, pret = 0.94 }
local INSP = { duree = 4.4, crans = { 0.45, 0.52, 0.61, 0.725, 0.87, 1.05 }, deploie = { 1.20, 1.50 }, replie = { 2.05, 2.35 },
	gorgee = { 2.20, 2.80 }, frisson = { 3.75, 3.95 }, insectes = { 1.30, 3.40 }, pose = { 2.05, 2.95 } }
local TOIL = { frotte = { 0.35, 0.90 }, frissons = { { 1.10, 1.30 }, { 1.55, 1.80 } } }
local VISI = { arrive = 0.90, bat = { 1.20, 1.40 }, repond = { 1.45, 1.70 }, dissout = 2.00, fin = 2.35 }
-- ouverture des ailes (degrés) selon les kills de la vie
-- (2026-12-23, regard critique) un peu plus ouvertes au repos : de dos, c'est elles qui disent « moustique » ; et un vrai cran
-- au 5e kill (grandes ouvertes, abdomen à deux lumières : voir LE THORAX). En visée elles se recouchent toujours
local OUVERTURE = { [0] = 11, 18, 25, 31, 37, 60 }

M.SORTIE, M.INSPECT = "sortieMosquito", "inspectionMosquito"
M.ATTENTES = { "attenteMosqToilette", "attenteMosqVisiteuse" }

---------------------------------------------------------------------------
-- GESTES (format de ClientJeu : { moment 0..1, x, y, z, tangage, lacet, roulis [, courbe] }) : la main DROITE seulement
---------------------------------------------------------------------------
M.GESTES = {
	-- SORTIE (0,85 s) : elle monte en une courbe en S très douce, comme un insecte qui se pose ; calée à 0,40 s, les ailes
	-- s'ouvrent et se referment d'un souffle (0,42 -> 0,66), chien armé à 0,50 s
	sortieMosquito = {
		duree = 0.85, bloque = 0.40, cale = 0.47, chien = 0.588,
		droite = {
			{ 0.00, 0.30, -1.38, 0.22, -0.30, -0.30, -0.62, "vif" },
			{ 0.17, 0.13, -0.74, 0.12, 0.06, -0.06, 0.06 },
			{ 0.30, -0.05, -0.20, 0.04, 0.24, 0.12, 0.30 },
			{ 0.40, -0.03, 0.045, -0.01, 0.12, 0.06, 0.05, "tenu" },   -- un rien trop haut, puis elle se pose
			{ 0.47, 0.00, -0.018, 0.014, -0.030, 0.00, -0.03, "vif" }, -- calée en main (0,40 s)
			{ 0.60, 0.00, 0.009, 0.00, 0.015, 0.00, 0.012, "tenu" },
			{ 0.80, 0, -0.003, 0, -0.004, 0, 0 },
			{ 1.00, 0, 0, 0, 0, 0, 0 },
		},
		camera = {
			{ 0.00, 0, 0, 0, 0, 0, 0 },
			{ 0.30, 0, 0, 0, 0.004, 0, 0.004 },
			{ 0.48, 0, 0, 0, -0.006, 0, -0.002, "vif" },
			{ 0.70, 0, 0, 0, 0, 0, 0, "tenu" },
			{ 1.00, 0, 0, 0, 0, 0, 0 },
		},
	},
	-- INSPECTION (T, 4,40 s), main droite SEULE : flanc gauche vers soi, le barillet fait un tour et ses 6 ampoules
	-- s'allument (0,45 -> 1,05) ; les ailes se déploient (1,20 -> 1,50), on incline le poignet, la lumière passe au travers ;
	-- on roule le poignet, le canon défile, la gorgée le remonte (2,20 -> 2,80), flanc droit ; un tour autour de l'index
	-- (3,05 -> 3,55) ; dernier frisson (3,75), calée (4,05).
	inspectionMosquito = {
		duree = 4.4,
		barillet = { debut = 0, fin = 1, tours = 0 },
		tour = { debut = 0.693, fin = 0.807, tours = 1, souple = true },
		droite = {
			{ 0.000, 0, 0, 0, 0, 0, 0, "vif" },
			{ 0.095, 0.08, 0.19, -0.40, 0.08, 1.02, -0.16 },             -- le flanc gauche, le barillet devant soi
			{ 0.239, 0.09, 0.205, -0.43, 0.10, 1.10, -0.20, "tenu" },    -- (6e ampoule, 1,05 s)
			{ 0.300, 0.05, 0.20, -0.46, 0.34, 0.72, 0.10 },              -- canon relevé : les ailes s'ouvrent vers la lumière
			{ 0.365, 0.03, 0.205, -0.47, 0.42, 0.50, 0.26, "tenu" },
			{ 0.445, -0.03, 0.215, -0.46, 0.36, 0.24, -0.16, "tenu" },   -- le poignet s'incline, elles changent de reflet
			{ 0.520, -0.20, 0.20, -0.38, 0.14, -0.46, 0.06 },            -- on roule le poignet : le canon défile
			{ 0.640, -0.25, 0.21, -0.35, 0.15, -0.72, 0.16, "tenu" },    -- le flanc droit
			{ 0.700, -0.12, 0.15, -0.30, 0.14, -0.26, 0.04 },
			{ 0.805, -0.03, 0.10, -0.22, 0.10, -0.04, 0.00, "tenu" },    -- (le tour autour de l'index)
			{ 0.862, -0.02, 0.075, -0.13, 0.11, 0.05, -0.05 },
			{ 0.920, 0, -0.014, 0.012, -0.024, 0, 0, "vif" },           -- calée en main (4,05 s)
			{ 0.958, 0, 0.003, 0, 0.005, 0, 0 },
			{ 1.000, 0, 0, 0, 0, 0, 0 },
		},
	},
	-- ATTENTE « LA TOILETTE » (2,30 s) : les pattes avant se frottent, les ailes frissonnent deux fois
	attenteMosqToilette = {
		duree = 2.3, bloque = 0, annulable = true,
		droite = {
			{ 0.00, 0, 0, 0, 0, 0, 0, "tenu" },
			{ 0.14, -0.03, 0.055, 0.02, 0.10, 0.20, -0.12 },
			{ 0.40, -0.03, 0.060, 0.02, 0.12, 0.24, -0.16, "tenu" },
			{ 0.48, -0.02, 0.045, 0.02, 0.06, 0.16, -0.04 },
			{ 0.66, -0.02, 0.050, 0.02, 0.08, 0.14, 0.02, "tenu" },
			{ 0.78, -0.01, 0.040, 0.01, 0.05, 0.10, 0.02, "tenu" },
			{ 0.87, 0, -0.008, 0.006, -0.012, 0, 0, "vif" },           -- calée (2,00 s)
			{ 1.00, 0, 0, 0, 0, 0, 0 },
		},
	},
	-- ATTENTE « LA VISITEUSE » (2,60 s) : un moustique de lumière se pose sur le canon (0,90 s : l'arme plie à peine), les ailes
	-- lui répondent (1,45 s), il se défait en étincelle (2,00 s)
	attenteMosqVisiteuse = {
		duree = 2.6, bloque = 0, annulable = true,
		droite = {
			{ 0.00, 0, 0, 0, 0, 0, 0, "tenu" },
			{ 0.22, -0.02, 0.040, 0.01, 0.050, 0.14, -0.05 },
			{ 0.345, -0.02, 0.040, 0.01, 0.050, 0.14, -0.05, "vif" },
			{ 0.375, -0.02, 0.028, 0.01, 0.026, 0.14, -0.05, "tenu" },
			{ 0.460, -0.02, 0.037, 0.01, 0.044, 0.14, -0.05, "tenu" },
			{ 0.760, -0.02, 0.036, 0.01, 0.042, 0.15, -0.05, "vif" },
			{ 0.810, -0.02, 0.044, 0.01, 0.058, 0.13, -0.04, "tenu" },
			{ 1.00, 0, 0, 0, 0, 0, 0 },
		},
	},
}

---------------------------------------------------------------------------
-- OBJETS D'EFFETS (blender/moustique/effets) : moustiques de lumière, perle. Pour une couleur à 10 Robux, les pièces rouges
-- viennent de MosquitoEffetsNeutres (mêmes formes, en gris) et prennent la teinte de la couleur.
---------------------------------------------------------------------------
local gab
function M.gabarits()
	if gab == nil then
		gab = O.gabarits(ReplicatedStorage:FindFirstChild("MosquitoEffets")) or false
		local neutres = gab and VARIANTE and O.gabarits(ReplicatedStorage:FindFirstChild("MosquitoEffetsNeutres"))
		for nom, g in pairs(neutres or {}) do gab[nom] = g end
	end
	return gab or nil
end
-- teintes des pièces d'un moustique : corps, ailes
M.TEINTE_CORPS = VARIANTE and ALLUME or BLANC
M.TEINTE_AILES = VARIANTE and CLAIR or BLANC

-- un moustique de la vue FPS : { corps, ailes, pose } ; long = sa taille (studs de l'outil)
local n3D = 0
local function creerMoustique(w, vue, long)
	local G = M.gabarits()
	if not (G and G.Moustique) then return nil end
	n3D += 1
	local mo = { long = long, pieces = {} }
	-- (0,05 et jamais 0 : une pièce à peine transparente échappe au contour noir de l'arme en main, qui noierait ces pattes si fines)
	for nom, tr in pairs({ Moustique = 0.05, Moustique_Aile_G = 0.35, Moustique_Aile_D = 0.35, Moustique_Pose = 0.05 }) do
		local g = G[nom]
		if g then
			local c = g.src:Clone()
			c.Size = g.taille * long * w.ech
			c.Material = Enum.Material.Neon
			c.Color = string.find(nom, "Aile", 1, true) and M.TEINTE_AILES or M.TEINTE_CORPS
			c.Transparency = 1
			local cle = "MQ_" .. nom .. n3D
			O.ajouterPiece(vue, c, cle)
			mo.pieces[nom] = { p = c, cle = cle, rel = CFrame.new(g.rel.Position * long) * g.rel.Rotation, tr = tr, vu = 1 }
		end
	end
	return mo
end
-- cf = sa place dans le repère de l'outil (avant = -Z) ; nil = caché ; pose = posé (pattes au contact)
local function placerMoustique(mo, cf, pose, battement, ex, fondu)
	if not mo then return end
	for nom, x in pairs(mo.pieces) do
		local vu = cf ~= nil and (nom == "Moustique_Pose") == (pose == true)
		local tr = vu and 1 - (1 - x.tr) * (1 - (fondu or 0)) or 1
		if math.abs(x.vu - tr) > 0.01 then
			x.vu = tr
			x.p.Transparency = tr
		end
		if vu then
			local place = cf
			if nom == "Moustique_Aile_G" then place = cf * CFrame.Angles(0, 0, -battement) elseif nom == "Moustique_Aile_D" then place = cf * CFrame.Angles(0, 0, battement) end
			ex[x.cle] = place * x.rel
		end
	end
end

---------------------------------------------------------------------------
-- PRÉPARATION D'UNE VUE
---------------------------------------------------------------------------
local function preparer(info, vue, etat)
	local w = {
		pistes = {}, faits = {}, ailes = {}, nervures = {}, thorax = {}, trompe = {}, serum = {}, yeux = {}, barillet = {}, detente = {},
		angle = 0, killT = -99, killRang = 0, niveau = {}, a1 = 5, a2 = 5, lum = {}, prochain = os.clock() + 5, frissonT = -99,
	}
	local attr = vue.attributs or {}
	local function v3(x, secours) return (typeof(x) == "Vector3") and x or secours end
	local vG, vD = v3(attr.AxeVoilure_G, nil), v3(attr.AxeVoilure_D, nil)
	w.S = vG and vD and (vD - vG).Magnitude / 0.0176 or 9
	w.o = (vG or Vector3.new(-0.08, 0.85, -0.8)) - REF * w.S
	w.pt = function(p) return w.o + p * w.S end -- un point du modèle (mètres) dans le repère de l'outil
	for nom, piece in pairs(info.pieces) do
		local p = piece.p
		if p then
			local debut = string.match(nom, "^(%a+)_") or nom
			if debut == "Membrane" or debut == "Nervure" then
				local cote, lobe = string.match(nom, "_(%a)_(%d)$")
				local a = { nom = nom, p = p, d = cote == "G" and AILE_G or AILE_D, lobe = tonumber(lobe) or 1, c0 = p.Color, nerf = debut == "Nervure" }
				if not a.nerf then -- (membranes trop pâles sur les maps claires)
					p.Transparency = math.min(p.Transparency, 0.40)
					a.c0 = a.c0:Lerp(ALLUME, 0.22)
					p.Color = a.c0
				end
				table.insert(w.ailes, a)
			elseif debut == "Lueur" then
				local quoi, i = string.match(nom, "^Lueur_(%a+)_(%d)$")
				if quoi == "Thorax" then w.thorax[tonumber(i)] = p elseif quoi == "Trompe" then w.trompe[tonumber(i)] = p end
				p.Material = Enum.Material.Neon
			elseif debut == "Facette" then
				table.insert(w.yeux, p)
			elseif string.sub(nom, 1, 8) == "Barillet" then
				table.insert(w.barillet, nom)
				if string.sub(nom, 1, 15) == "Barillet_Serum_" then p.Material = Enum.Material.Neon end
			elseif debut == "Detente" then
				table.insert(w.detente, nom)
			end
		end
	end
	w.yeux0 = w.yeux[1] and w.yeux[1].Color or ALLUME
	local centre = etat.centre
	w.cartouches = centre and O.chambres(info, centre, "Barillet_Cartouche_") or nil
	w.serum = centre and O.chambres(info, centre, "Barillet_Serum_") or nil
	if w.cartouches then vue.cartouchesModele = true end -- (ClientJeu : pas de douilles « génériques » en plus)
	w.boucheC = w.pt(Vector3.new(0, 0.060, -0.2385))

	local aT, ech = O.repere(info, "MQ_Thorax", w.pt(Vector3.new(0, 0.05, 0.045)))
	if aT then
		local aB = O.repere(info, "MQ_Bouche", w.boucheC)
		local aC = O.repere(info, "MQ_Barillet", centre or w.pt(Vector3.new(0, 0.0465, -0.0185)))
		local aG = O.repere(info, "MQ_AileG", w.pt(Vector3.new(-0.034, 0.068, -0.10)))
		local aD = O.repere(info, "MQ_AileD", w.pt(Vector3.new(0.034, 0.068, -0.10)))
		local e = ech
		w.ech = ech
		local function silhouettes(a, vie, vit, taille)
			return O.emetteur(a, {
				Texture = IMG.silhouette, FlipbookLayout = Enum.ParticleFlipbookLayout.Grid2x2, FlipbookMode = Enum.ParticleFlipbookMode.OneShot,
				FlipbookFramerate = nombre(0), FlipbookStartRandom = true, Color = ColorSequence.new(ROUGE, ALLUME), LightEmission = 0.35,
				Lifetime = nombre(vie[1], vie[2]), Speed = nombre(vit[1] * e, vit[2] * e), SpreadAngle = Vector2.new(65, 65),
				EmissionDirection = Enum.NormalId.Top, Acceleration = Vector3.new(0, 0.9 * e, 0), Drag = 1.6, Rotation = nombre(-25, 25), RotSpeed = nombre(-40, 40),
				Size = suite(0, 0.05 * e, 0.2, taille * e, 0.75, taille * 0.9 * e, 1, taille * 0.5 * e), Transparency = suite(0, 0.3, 0.15, 0, 0.7, 0.2, 1, 1),
			})
		end
		w.eG, w.eD = silhouettes(aG, { 0.6, 1.1 }, { 0.8, 2.0 }, 0.20), silhouettes(aD, { 0.6, 1.1 }, { 0.8, 2.0 }, 0.20)
		w.eEtincelle = O.emetteur(aB, {
			Texture = IMG.lueur, Color = ColorSequence.new(CLAIR, ROUGE), LightEmission = 0.6, Lifetime = nombre(0.25, 0.5),
			Speed = nombre(0.4 * e, 1.6 * e), SpreadAngle = Vector2.new(180, 180), Drag = 3, Size = suite(0, 0.11 * e, 1, 0),
			Transparency = suite(0, 0, 0.7, 0.3, 1, 1),
		})
		w.eBrume = O.emetteur(aC, {
			Texture = IMG.brume, Color = ColorSequence.new(SOMBRE), LightEmission = 0, Lifetime = nombre(0.45, 0.75), Speed = nombre(0.3 * e, 0.9 * e),
			SpreadAngle = Vector2.new(50, 50), EmissionDirection = Enum.NormalId.Back, Acceleration = Vector3.new(0, 1.4 * e, 0), Drag = 1.5,
			Rotation = nombre(0, 360), RotSpeed = nombre(-60, 60), Size = suite(0, 0.12 * e, 1, 0.50 * e), Transparency = suite(0, 0.45, 0.4, 0.6, 1, 1),
		})
		w.eOnde = O.emetteur(aT, {
			Texture = IMG.onde, Color = ColorSequence.new(CLAIR, ROUGE), LightEmission = 0.5, Lifetime = nombre(0.45, 0.45), Speed = nombre(0, 0),
			LockedToPart = true, ZOffset = 0.05, Rotation = nombre(0, 360), Size = suite(0, 0.06 * e, 0.4, 0.55 * e, 1, 0.80 * e),
			Transparency = suite(0, 0.1, 0.5, 0.4, 1, 1),
		})
	end
	info.premium = w
	return w
end

function M.nettoyer(info)
	local w = info and info.premium
	if not w then return end
	for _, cle in ipairs({ "recharge", "inspect", "sortie", "attenteToilette", "attenteVisiteuse" }) do B.arreter(w, cle) end
end

-- KILL : l'arme boit. Une perle remonte l'aiguille (0,40 s), une bande du thorax s'allume, les ailes s'ouvrent d'un cran
function M.kill(info, rang)
	local w = info and info.premium
	if not w then return end
	w.killT = os.clock()
	w.killRang = math.max(1, math.floor(tonumber(rang) or 1))
end

---------------------------------------------------------------------------
-- LUMIÈRES : v = 0 éteint, 1 allumé, 1,5 plein feu (la couleur n'est réécrite que si elle change à l'œil)
---------------------------------------------------------------------------
local function teinte(v)
	if v <= 1 then return ETEINT:Lerp(ALLUME, math.max(v, 0)) end
	return ALLUME:Lerp(PLEIN, math.min((v - 1) * 2, 1))
end
local function eclairer(w, p, v, second) -- second (0..1) = part de la seconde lumière (5 kills et plus)
	if not p then return end
	local q = math.floor(math.clamp(v, 0, 1.5) * 30 + 0.5)
	local r = second and math.floor(math.clamp(second, 0, 1) * 16 + 0.5) or 0
	if w.lum[p] ~= q + r * 100 then
		w.lum[p] = q + r * 100
		local c = teinte(q / 30)
		p.Color = r > 0 and c:Lerp(VIOLET, r / 16) or c
	end
end

-- LA GORGÉE : u = 0 (la pointe) -> 1 (le col) ; perle = pièce à part, fenêtres de l'aiguille allumées à son passage
local function creerPerle(w, vue)
	local G = M.gabarits()
	local g = G and G.Perle
	if not (g and w.ech) then return nil end
	n3D += 1
	local long = 0.044 * w.S
	local c = g.src:Clone()
	c.Size = g.taille * long * w.ech
	c.Material = Enum.Material.Neon
	c.Color = PLEIN
	c.Transparency = 1
	local cle = "MQ_Perle" .. n3D
	O.ajouterPiece(vue, c, cle)
	return { p = c, cle = cle, rel = CFrame.new(g.rel.Position * long) * g.rel.Rotation }
end
local function gorgee(w, i, u, ex, vue, cachee)
	w.perles = w.perles or {}
	local perle = w.perles[i]
	if perle == nil then
		if not u then return end
		perle = creerPerle(w, vue) or false
		w.perles[i] = perle
	end
	if not perle then return end
	local vu = u ~= nil and u > 0 and u < 1 and not cachee
	local tr = vu and math.max(0.05, 0.9 * math.max(1 - seg(u, 0, 0.12), seg(u, 0.86, 1))) or 1
	if math.abs(perle.p.Transparency - tr) > 0.01 then perle.p.Transparency = tr end
	if vu then
		ex[perle.cle] = CFrame.new(w.pt(Vector3.new(0, DESSUS, BOUT_Z + (COL_Z - BOUT_Z) * u))) * CFrame.Angles(0, math.pi, 0) * perle.rel
	end
end
local function lueurTrompe(i, u) -- la fenêtre i (1 = près de la pointe) quand la gorgée est en u
	if not u or u <= 0 or u >= 1.15 then return 0 end
	return math.max(0, 1 - math.abs(u - (i * 0.215 - 0.02)) / 0.22)
end

---------------------------------------------------------------------------
-- LES MOUSTIQUES DE LUMIÈRE
---------------------------------------------------------------------------
local function battreAiles(t, i) return 0.35 + 0.55 * math.sin(t * 95 + i * 2) end
-- sa place posée : sur le dessus du canon, près de la pointe, tourné vers nous de trois quarts
local function placePose(w) return CFrame.new(w.pt(Vector3.new(0, 0.0715, -0.182))) * CFrame.Angles(0, 2.45, 0) * CFrame.new(0, 0.262 * 0.30, 0) end
local LONG = 0.30
local function versLe(p, q, incline)
	local d = q - p
	if d.Magnitude < 1e-4 then return CFrame.new(p) end
	return CFrame.lookAt(p, q) * CFrame.Angles(-0.25, 0, incline or 0)
end

-- l'inspection : trois tournent autour de l'arme ; le premier se pose sur la bouche du canon, puis s'en va
local function insectesInspection(w, vue, ti, t, ex)
	local a, b = INSP.insectes[1], INSP.insectes[2]
	local actif = ti ~= nil and ti >= a and ti < b
	if not actif then
		if w.essaim and w.essaimVu then
			w.essaimVu = false
			for _, mo in ipairs(w.essaim) do placerMoustique(mo, nil, nil, 0, ex) end
		end
		return
	end
	if not w.essaim then
		w.essaim = {}
		for i = 1, 3 do table.insert(w.essaim, creerMoustique(w, vue, i == 1 and LONG or LONG * (0.72 + 0.1 * i))) end
	end
	w.essaimVu = true
	local C = w.pt(Vector3.new(0, 0.07, -0.12))
	for i, mo in ipairs(w.essaim) do
		local da = a + (i - 1) * 0.16
		local db = b - (3 - i) * 0.14
		local x = seg(ti, da, db)
		if x <= 0 or x >= 1 then
			placerMoustique(mo, nil, nil, 0, ex)
		else
			local function orbite(s)
				local y = seg(s, da, db)
				local loin = 1 + 2.2 * (1 - out3(seg(y, 0, 0.30))) + 2.6 * in2(seg(y, 0.78, 1))
				local ang = i * 2.1 + (s - da) * (i % 2 == 0 and -2.7 or 2.4)
				return C + Vector3.new(0.62 * loin * math.cos(ang), (0.20 + 0.10 * i) * loin * 0.8 + 0.09 * math.sin(s * 5 + i), 0.80 * loin * math.sin(ang))
			end
			local fondu = math.max(1 - seg(x, 0, 0.12), seg(x, 0.86, 1))
			local p = orbite(ti)
			local cf = versLe(p, orbite(ti + 0.03), 0.3)
			local pose = false
			if i == 1 then
				-- il se pose (0,30 s d'approche), reste, repart
				local but = placePose(w)
				local u = doux(seg(ti, INSP.pose[1] - 0.35, INSP.pose[1])) * (1 - doux(seg(ti, INSP.pose[2], INSP.pose[2] + 0.35)))
				pose = u >= 0.999
				cf = cf:Lerp(but, u)
			end
			placerMoustique(mo, cf, pose, battreAiles(t, i), ex, fondu)
		end
	end
end

-- l'attente « la visiteuse » : une seule
local function visiteuse(w, vue, g, t, ex)
	if g == nil then
		if w.visite and w.visiteVue then
			w.visiteVue = false
			placerMoustique(w.visite, nil, nil, 0, ex)
		end
		return
	end
	w.visite = w.visite or creerMoustique(w, vue, LONG)
	w.visiteVue = true
	local but = placePose(w)
	if g < 0.20 or g >= VISI.dissout + 0.12 then
		placerMoustique(w.visite, nil, nil, 0, ex)
	elseif g < VISI.arrive then
		local function chemin(s)
			local r = 1 - doux(seg(s, 0.10, VISI.arrive))
			return but.Position + Vector3.new(-1.9 * r + 0.22 * math.sin(s * 9) * r, 1.0 * r + 0.10 * math.sin(s * 14) * r, -1.0 * r + 0.5 * math.sin(s * 5) * r)
		end
		local u = seg(g, VISI.arrive - 0.22, VISI.arrive)
		placerMoustique(w.visite, versLe(chemin(g), chemin(g + 0.03), 0.2):Lerp(but, doux(u)), false, battreAiles(t, 1), ex, 1 - seg(g, 0.20, 0.40))
	else
		local bat = seg(g, VISI.bat[1], VISI.bat[2])
		local leve = bat > 0 and bat < 1
		placerMoustique(w.visite, but * CFrame.new(0, leve and 0.02 or 0, 0), not leve, battreAiles(t, 1), ex, seg(g, VISI.dissout, VISI.dissout + 0.12))
	end
end

---------------------------------------------------------------------------
-- CHAQUE IMAGE : décalage de chaque pièce (repère de l'outil)
---------------------------------------------------------------------------
function M.offsets(info, vue, etat, t)
	local w = info.premium or preparer(info, vue, etat)
	local vol = etat.volume or 0.8
	local dt = math.clamp(t - (w.tPrec or t), 0, 0.1)
	w.tPrec = t
	local ads = etat.ads or 0
	M.enVisee = ads > 0.5
	local ex = {}
	local serie = math.max(0, math.floor(tonumber(etat.serie) or 0))
	local s = etat.sortie and (t - etat.sortie) or 99
	local dtTir = t - (etat.tir or -99)
	local dtKill = t - w.killT

	-- sortie
	if s >= 0 and s < 0.7 and unique(w, "sortie", etat.sortie) then B.anim(w, "sortie", vol, 1, 1.8) end

	-- tir : la détonation d'abord, nette ; le dard, le verre et la mécanique dessous
	if dtTir >= 0 and dtTir < 0.3 and unique(w, "tir", etat.tir) then
		if not Tirs.jouer("Mosquito", vol) then -- son tir à lui ; sinon (pas encore chargé) l'ancien
			if B.pret(M.SONS.tir) then B.jouer(M.SONS.tir, VOL.tir * vol, 1.02 + math.random() * 0.04, 2) end
			if B.pret(M.SONS.tirCouche) then B.jouer(M.SONS.tirCouche, VOL.tirCouche * vol, 1, 1.5) end
		end
		if B.pret(M.SONS.tirMeca) then B.jouer(M.SONS.tirMeca, VOL.tirMeca * vol, 1, 1) end
	end

	-- recharge
	local pR
	if etat.recharge then
		local duree = etat.rechargeDuree or 2
		pR = math.clamp((t - etat.recharge) / duree, 0, 1)
		if pR < 1 and unique(w, "recharge", etat.recharge) then B.anim(w, "recharge", vol, 2 / duree, duree + 0.8) end
		if pR >= RECH.ejection and pR < RECH.cache and unique(w, "brume", etat.recharge) then emettre(w.eBrume, 10) end
		if pR >= RECH.pret and pR < 1 and unique(w, "pret", etat.recharge) then emettre(w.eOnde, 1) end
	elseif w.faits.recharge then
		w.faits.recharge = nil
		B.arreter(w, "recharge")
	end

	-- inspection
	local ti = etat.inspect and (t - etat.inspect) * (INSP.duree / (etat.inspectDuree or INSP.duree)) or nil
	if ti then
		local duree = etat.inspectDuree or INSP.duree
		if ti >= 0 and unique(w, "inspect", etat.inspect) then B.anim(w, "inspect", vol, INSP.duree / duree, duree + 0.8) end
		if ti >= INSP.gorgee[2] and ti < INSP.gorgee[2] + 0.2 and unique(w, "verre", etat.inspect) then emettre(w.eOnde, 1) end
	elseif w.faits.inspect then
		w.faits.inspect = nil
		B.arreter(w, "inspect")
	end

	-- attentes
	local geste = etat.gesteDebut and etat.geste or nil
	local cle = (geste == "attenteMosqToilette" and "attenteToilette") or (geste == "attenteMosqVisiteuse" and "attenteVisiteuse") or nil
	if cle and unique(w, "attente", etat.gesteDebut) then
		if w.attente then B.arreter(w, w.attente) end
		w.attente = cle
		-- (le geste revient toutes les 8 à 12 s ; son petit son, au plus une fois toutes les 40 s : jamais un bourdon qui se répète)
		-- (2026-12-23, le user : « parfois je n'entends pas le son ») dans l'aperçu, il se joue à chaque clic
		if etat.vitrine or os.clock() - (M.sonAttenteA or -100) > 40 then
			if not etat.vitrine then M.sonAttenteA = os.clock() end
			B.anim(w, cle, vol, 1, 3.4)
		end
	elseif not cle and w.attente then
		B.arreter(w, w.attente, 0.12)
		w.attente = nil
	end
	local gA = cle and (t - etat.gesteDebut) or nil
	local gT = cle == "attenteToilette" and gA or nil
	local gV = cle == "attenteVisiteuse" and gA or nil
	if w.ech then
		if gV or w.visite then visiteuse(w, vue, gV, t, ex) end
		if gV and gV >= VISI.dissout and gV < VISI.dissout + 0.2 and unique(w, "etincelle", etat.gesteDebut) then emettre(w.eEtincelle, 10) end
		if ti or w.essaim then insectesInspection(w, vue, ti, t, ex) end
	end

	-- kill : la nuée s'échappe des ailes
	if w.killT > 0 and unique(w, "kill", w.killT) and not M.enVisee then
		local n = w.killRang >= 5 and 5 or 1 + math.floor(math.min(w.killRang, 4) / 2)
		emettre(w.eG, n)
		emettre(w.eD, n)
	end
	-- 5 kills et plus : par petites salves, jamais en continu (et rien en visée)
	if t > w.prochain then
		w.prochain = t + (serie >= 5 and hasard(1.3, 2.4) or hasard(5, 8))
		w.frissonT, w.frissonF = t, serie >= 5 and 1 or 0.45
		if serie >= 5 and not M.enVisee and not etat.recharge then emettre(math.random() < 0.5 and w.eG or w.eD, 1) end
	end

	-- LES AILES -------------------------------------------------------------
	local cible = OUVERTURE[math.min(serie, 5)]
	w.ouv = w.ouv and (w.ouv + (cible - w.ouv) * (1 - math.exp(-dt * 7))) or cible
	local ouv = w.ouv + 1.2 * math.sin(t * 1.5)
	local frisson = 0 -- force du battement rapide (degrés)
	if s < 1.2 then
		local o = outBack(seg(s, SORTIE.ailes[1], SORTIE.ailes[2]), 1.2) * (1 - doux(seg(s, SORTIE.ailes[2], SORTIE.ailes[3])))
		ouv = ouv * seg(s, SORTIE.ailes[1], SORTIE.ailes[3]) + 46 * o
	end
	if dtKill < 1 then
		ouv += 12 * pic(dtKill, 0.06, 0.45)
		frisson = math.max(frisson, 7 * (1 - seg(dtKill, 0.05, 0.42)))
	end
	if dtTir >= 0 and dtTir < 0.4 then ouv += 7 * pic(dtTir, 0.02, 0.22) end
	if t - w.frissonT < 0.35 then frisson = math.max(frisson, 6 * w.frissonF * (1 - seg(t - w.frissonT, 0.05, 0.32))) end
	if pR then
		ouv += 16 * cloche(pR, RECH.frisson[1], RECH.frisson[2])
		frisson = math.max(frisson, 8 * cloche(pR, RECH.frisson[1], RECH.frisson[2]))
	end
	if gT then
		for _, f in ipairs(TOIL.frissons) do
			local c = cloche(gT, f[1], f[2])
			ouv += 14 * c
			frisson = math.max(frisson, 8 * c)
		end
	end
	if gV then
		local c = cloche(gV, VISI.repond[1], VISI.repond[2])
		ouv += 14 * c
		frisson = math.max(frisson, 8 * c)
	end
	ouv *= 1 - 0.92 * ads -- (en visée elles se recouchent : rien près de la mire)
	if ti then
		local o = outBack(seg(ti, INSP.deploie[1], INSP.deploie[2]), 1.1) * (1 - doux(seg(ti, INSP.replie[1], INSP.replie[2])))
		ouv = ouv + (75 - ouv) * o
		frisson = math.max(frisson, 3 * cloche(ti, 1.45, 1.75), 8 * cloche(ti, INSP.frisson[1], INSP.frisson[2]))
		ouv += 10 * cloche(ti, INSP.frisson[1], INSP.frisson[2])
	end
	ouv = math.clamp(ouv + frisson * (1 - 0.8 * ads) * math.sin(t * 118), 0, 75)
	w.a1 = ouv
	w.a2 += (ouv - w.a2) * (1 - math.exp(-dt * 26))
	w.a2 = math.clamp(w.a2, w.a1 - 6, w.a1 + 6) -- (le petit lobe suit avec un léger retard, jamais plus de 6°)
	local g1, g2 = math.rad(w.a1 - 18), math.rad(w.a2 - 18)
	local cfG = { autour(w.pt(AILE_G.p), CFrame.fromAxisAngle(AILE_G.a, g1)), autour(w.pt(AILE_G.p), CFrame.fromAxisAngle(AILE_G.a, g2)) }
	local cfD = { autour(w.pt(AILE_D.p), CFrame.fromAxisAngle(AILE_D.a, g1)), autour(w.pt(AILE_D.p), CFrame.fromAxisAngle(AILE_D.a, g2)) }
	-- leur lumière : les nervures s'allument au kill, à l'inspection et avec la série ; à 5 kills le bord vire au violet
	local nerf = math.max(0.12 * math.min(serie, 5), 0.9 * (1 - seg(dtKill, 0.1, 0.9)), ti and seg(ti, 1.2, 1.5) * (1 - seg(ti, 2.05, 2.4)) or 0)
	local viole = serie >= 5 and (0.30 + 0.25 * math.sin(t * 2.6)) or 0
	local qA = math.floor(nerf * 20 + 0.5) * 100 + math.floor(viole * 20 + 0.5)
	local change = w.qAiles ~= qA
	w.qAiles = qA
	for _, a in ipairs(w.ailes) do
		ex[a.nom] = (a.d == AILE_G and cfG or cfD)[a.lobe]
		if change then
			if a.nerf then
				local neon = nerf > 0.3
				a.p.Material = neon and Enum.Material.Neon or Enum.Material.SmoothPlastic
				a.p.Color = a.c0:Lerp(ALLUME, math.clamp(nerf, 0, 1) * 0.75):Lerp(VIOLET, viole * 0.6)
			else
				a.p.Color = a.c0:Lerp(VIOLET, viole)
			end
		end
	end

	-- LE BARILLET, SES CARTOUCHES ET SES AMPOULES -----------------------------
	local C = etat.centre
	local souffle = 0.06 * math.sin(t * 2.1)
	if C then
		local ang = O.barillet(w, etat, t)
		if ti and ti >= INSP.crans[1] - 0.06 and ti < INSP.crans[6] + 0.1 then
			-- le tour lent : six crans qui ralentissent, chacun allume son ampoule
			for _, c in ipairs(INSP.crans) do ang += math.rad(60) * outBack(seg(ti, c - 0.06, c + 0.02), 1.2) end
		end
		local cfBar = autour(C, CFrame.Angles(0, 0, ang))
		for _, nom in ipairs(w.barillet) do ex[nom] = cfBar end
		for k = 0, 5 do
			local tiree, rang = O.tiree(w, etat, k)
			local ch = w.cartouches and w.cartouches[k]
			local plein, tr, decal = tiree and 0 or 1, tiree and 1 or 0, nil
			if pR then
				local cale = RECH.chargement + rang * RECH.pas
				if pR < RECH.ejection then
					-- (rien encore)
				elseif pR < RECH.cache then
					-- les douilles tirées s'évaporent en brume, en reculant à peine
					local u = seg(pR, RECH.ejection + 0.012 * rang, RECH.cache)
					tr, plein = math.max(tr, u), plein * (1 - u)
					decal = ch and Vector3.new(0, 0, ch.r * 0.9 * u) or nil
				else
					local u = seg(pR, cale - 0.012, cale + 0.03)
					tr = 1 - u
					plein = u + 0.45 * pic((pR - cale) * 2, 0.03, 0.25)
				end
			elseif tiree and rang == 5 and dtTir < 0.25 then
				plein = 1 - out3(seg(dtTir, 0, 0.22)) -- la dernière tirée se vide
			end
			if ti and ti < INSP.replie[1] then
				-- à l'inspection elles s'éteignent un instant, puis s'allument une à une
				local o = seg(ti, INSP.crans[rang + 1] - 0.02, INSP.crans[rang + 1] + 0.06)
				plein *= (1 - seg(ti, 0.10, 0.35)) + o
				plein += (not tiree and 0.45 or 0) * pic(ti - INSP.crans[rang + 1], 0.04, 0.35)
			end
			if ch then
				if math.abs(ch.piece.p.Transparency - tr) > 0.01 then ch.piece.p.Transparency = tr end
				if decal then ex[ch.piece.nom] = cfBar * CFrame.new(decal) end
			end
			local am = w.serum and w.serum[k]
			if am then eclairer(w, am.piece.p, plein > 0 and plein * (0.92 + souffle) + (serie >= 5 and 0.12 or 0) or 0) end
		end
	end

	-- LA GORGÉE ---------------------------------------------------------------
	local uKill = dtKill < 0.6 and dtKill / 0.40 or nil
	local uInsp = ti and ti > INSP.gorgee[1] and ti < INSP.gorgee[2] + 0.1 and seg(ti, INSP.gorgee[1], INSP.gorgee[2]) * 1.0001 or nil
	local u1 = uKill or uInsp
	local fen = { 0, 0, 0, 0 }
	for i = 1, 4 do fen[i] = lueurTrompe(i, u1) end
	if pR then
		-- à la recharge : six perles, trois pièces suffisent (0,26 s de montée, une toutes les 0,10 s)
		for j = 0, 5 do
			local u = (pR - (RECH.chargement + j * RECH.pas - 0.13)) / 0.13
			if u > 0 and u < 1 then
				gorgee(w, j % 3 + 1, u, ex, vue, false)
				for i = 1, 4 do fen[i] = math.max(fen[i], lueurTrompe(i, u)) end
				w["perle" .. (j % 3 + 1)] = t
			end
		end
		for i = 1, 3 do if w["perle" .. i] ~= t then gorgee(w, i, nil, ex, vue) end end
	else
		gorgee(w, 1, u1, ex, vue, M.enVisee)
		if w.perles then
			gorgee(w, 2, nil, ex, vue)
			gorgee(w, 3, nil, ex, vue)
		end
	end
	local fond = 0.10 + 0.07 * math.min(serie, 5) + souffle * 0.5
	local eclairTir = dtTir >= 0 and dtTir < 0.2 and 0.9 * (1 - seg(dtTir, 0.02, 0.18)) or 0
	for i = 1, 4 do eclairer(w, w.trompe[i], fond + 1.35 * fen[i] + eclairTir * (1.15 - 0.2 * i)) end

	-- LE THORAX : une bande par kill ; à 5 et plus, un cœur lent ----------------
	local coeur = 0
	if serie >= 5 then
		local x = t % 1.25
		coeur = 0.45 * pic(x, 0.05, 0.28) + 0.30 * pic(x - 0.24, 0.05, 0.34)
	end
	if pR then coeur = math.max(coeur, 0.6 * pic((pR - RECH.pret) * 2, 0.03, 0.12)) end
	-- à 5, l'abdomen a DEUX lumières : la seconde le parcourt en vague, de la taille au dos (elle arrive avec la 5e gorgée)
	local cinq = (serie >= 5 and (serie > 5 or dtKill >= 0.36)) and 1 or 0
	w.cinq = (w.cinq or cinq) + (cinq - (w.cinq or cinq)) * (1 - math.exp(-dt * 6))
	for i = 1, 5 do
		local but = serie >= i and 1 or 0
		if i == math.min(serie, 5) and dtKill < 0.36 and i <= w.killRang then but = w.niveau[i] or 0 end -- (elle attend la gorgée)
		w.niveau[i] = (w.niveau[i] or but) + (but - (w.niveau[i] or but)) * (1 - math.exp(-dt * 14))
		local v = 0.06 + 0.88 * w.niveau[i] + souffle * w.niveau[i] + coeur
		if dtKill >= 0.34 and dtKill < 1.2 then v += 0.55 * pic(dtKill - 0.34 - 0.03 * (5 - i), 0.05, 0.45) end
		if s < 1.4 then v += 0.6 * pic(s - 0.42 - 0.04 * i, 0.05, 0.4) end
		if ti then v = math.max(v, 0.9 * seg(ti, INSP.gorgee[2] - 0.05 + 0.04 * i, INSP.gorgee[2] + 0.05 + 0.04 * i) * (1 - seg(ti, 3.7, 4.2))) end
		eclairer(w, w.thorax[i], v, w.cinq > 0.03 and w.cinq * (0.12 + 0.88 * (0.5 + 0.5 * math.sin(t * 3.2 - i * 1.55))) or nil)
	end
	-- les yeux : sombres au repos, ils luisent avec la série
	local regard = math.clamp(0.30 + 0.09 * math.min(serie, 5) + 0.5 * (1 - seg(dtKill, 0.1, 0.8)) + souffle, 0, 1)
	local cY = ETEINT:Lerp(w.yeux0, regard):Lerp(VIOLET, viole * 0.7)
	for _, p in ipairs(w.yeux) do p.Color = cY end

	-- PALPES, AIGUILLE, PATTES --------------------------------------------------
	local ecarte = dtTir >= 0 and dtTir < 0.2 and out3(seg(dtTir, 0, 0.018)) * (1 - doux(seg(dtTir, 0.04, 0.15))) or 0
	local tate = 0.10 + 0.08 * math.sin(t * 1.9) * math.sin(t * 0.7) -- (au repos elles tâtent à peine)
	if ti then tate += 0.7 * cloche(ti, 2.15, 2.9) end
	if pR then tate += 0.6 * seg(pR, 0.30, 0.38) * (1 - seg(pR, 0.64, 0.68)) end
	local pa = math.rad(14 * math.clamp(ecarte + tate, 0, 1))
	ex.Palpe_G = autour(w.pt(PALPE_G.p), CFrame.fromAxisAngle(PALPE_G.a, pa))
	ex.Palpe_D = autour(w.pt(PALPE_D.p), CFrame.fromAxisAngle(PALPE_D.a, pa))
	if ecarte > 0.001 then ex.Aiguille = CFrame.new(0, 0, -AVANCE * w.S * ecarte) end
	local serre = 8 * pic(dtTir, 0.02, 0.16) * (dtTir >= 0 and 1 or 0) + 5 * pic(dtKill, 0.05, 0.4)
	if ti then serre -= 7 * cloche(ti, 1.2, 2.2) end
	for nom, d in pairs(PATTES) do
		local a = serre + 0.8 * math.sin(t * 1.7 + d.s)
		if gT and string.sub(nom, -1) == "1" then
			local c = seg(gT, TOIL.frotte[1] - 0.08, TOIL.frotte[1]) * (1 - seg(gT, TOIL.frotte[2], TOIL.frotte[2] + 0.1))
			a += c * (3 + 6.5 * d.s * math.sin((gT - TOIL.frotte[1]) * 32))
		end
		ex[nom] = autour(w.pt(d.p), CFrame.fromAxisAngle(d.a, math.rad(math.clamp(a, -10, 10))))
	end

	-- détente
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
--   0,12-0,32  canon levé, les 6 douilles s'évaporent (0,36 s)
--   0,31-0,67  la pointe vers le bas, l'arme BOIT : 6 perles remontent l'aiguille, 6 ampoules se remplissent (0,80 ... 1,30 s)
--   0,68       coup de poignet, le barillet se referme (1,36 s)
--   0,75-0,86  elle s'ébroue ; 0,90 chien armé ; 0,94 un battement de cœur : prêt
---------------------------------------------------------------------------
function M.recharge(p)
	local ouvre = outBack(seg(p, 0.00, 0.08), 1.1) * (1 - doux(seg(p, 0.67, 0.74)))
	local leve = doux(seg(p, 0.10, 0.18)) * (1 - doux(seg(p, 0.25, 0.35)))
	local boit = doux(seg(p, 0.28, 0.40)) * (1 - doux(seg(p, 0.63, 0.70)))
	local lampe = 0
	for j = 0, 5 do
		local c = RECH.chargement + j * RECH.pas
		lampe += cloche(p, c - 0.008, c + 0.040)
	end
	local ferme = cloche(p, 0.665, 0.735)
	local ebroue = cloche(p, 0.74, 0.90)
	local chien = cloche(p, 0.885, 0.915)
	local tremble = ebroue * math.sin(p * 170) * 0.020
	local x = -0.18 * ouvre + 0.02 * leve - 0.05 * boit + 0.10 * ferme - 0.04 * ebroue
	local y = 0.06 * ouvre + 0.12 * leve + 0.17 * boit + 0.010 * lampe + 0.03 * ferme + 0.05 * ebroue
	local z = 0.08 * ouvre + 0.05 * leve + 0.10 * boit - 0.04 * ebroue
	local rx = 0.18 * ouvre + 0.52 * leve - 0.62 * boit + 0.022 * lampe + 0.05 * ferme + 0.10 * ebroue - 0.05 * chien
	local ry = 0.18 * ouvre + 0.05 * leve + 0.26 * boit - 0.10 * ferme + 0.22 * ebroue
	local rz = 0.80 * ouvre + 0.05 * leve - 0.12 * boit - 0.42 * ferme - 0.12 * ebroue + tremble
	local bascule = outBack(seg(p, 0.03, 0.10), 1.4) * (1 - seg(p, RECH.ferme, RECH.ferme + 0.04))
	return CFrame.new(x, y, z) * CFrame.Angles(rx, ry, rz), bascule, 0
end

---------------------------------------------------------------------------
-- TIR : une piqûre de lumière à cinq crocs, une onde fine, deux silhouettes qui filent ; tout a disparu en 0,25 s
---------------------------------------------------------------------------
function M.tir(position, direction, echelle, parent)
	local k = echelle or 1
	local vise = k < 1 and M.enVisee
	local dir = (typeof(direction) == "Vector3" and direction.Magnitude > 1e-3) and direction.Unit or Vector3.zAxis
	local p = O.hote(CFrame.lookAt(position, position + dir), Vector3.one * 0.05, parent or workspace)
	p.Name = "MosquitoTir"
	local g = vise and 0.55 or 1 -- en visée la bouche est juste sous la cible : tout est plus petit
	O.emetteur(p, {
		Texture = IMG.eclair, Color = ColorSequence.new(CLAIR, ROUGE), LightEmission = 0.5, Lifetime = nombre(0.07, 0.09), Speed = nombre(0.5 * k, 0.5 * k),
		EmissionDirection = Enum.NormalId.Front, Rotation = nombre(0, 360), RotSpeed = nombre(-90, 90),
		Size = suite(0, 0.7 * k * g, 0.4, 1.35 * k * g, 1, 1.5 * k * g), Transparency = suite(0, 0.05, 0.4, 0.3, 1, 1),
	}):Emit(1)
	O.emetteur(p, {
		Texture = IMG.lueur, Color = ColorSequence.new(CLAIR, ROUGE), LightEmission = 0.6, Lifetime = nombre(0.06, 0.06), Speed = nombre(0, 0),
		Size = suite(0, 0.6 * k * g, 1, 0.9 * k * g), Transparency = suite(0, 0.35, 1, 1),
	}):Emit(1)
	O.emetteur(p, {
		Texture = IMG.onde, Color = ColorSequence.new(CLAIR, ROUGE), LightEmission = 0.35, Lifetime = nombre(0.17, 0.17), Speed = nombre(2 * k, 2 * k),
		EmissionDirection = Enum.NormalId.Front, Rotation = nombre(0, 360),
		Size = suite(0, 0.25 * k * g, 0.5, 1.1 * k * g, 1, 1.5 * k * g), Transparency = suite(0, 0.2, 0.5, 0.5, 1, 1),
	}):Emit(1)
	if not vise then
		O.emetteur(p, {
			Texture = IMG.silhouette, FlipbookLayout = Enum.ParticleFlipbookLayout.Grid2x2, FlipbookMode = Enum.ParticleFlipbookMode.OneShot,
			FlipbookFramerate = nombre(0), FlipbookStartRandom = true, Color = ColorSequence.new(ROUGE), LightEmission = 0.3,
			Lifetime = nombre(0.18, 0.25), Speed = nombre(8 * k, 16 * k), EmissionDirection = Enum.NormalId.Front, SpreadAngle = Vector2.new(32, 32), Drag = 5,
			Rotation = nombre(-30, 30), Size = suite(0, 0.2 * k, 0.4, 0.5 * k, 1, 0.3 * k), Transparency = suite(0, 0.1, 0.6, 0.2, 1, 1),
		}):Emit(2)
	end
	local l = O.lumiere(p, ROUGE, 9 * math.max(k, 0.4))
	l.Brightness = 2.6
	TweenService:Create(l, TweenInfo.new(0.12), { Brightness = 0 }):Play()
	Debris:AddItem(p, 0.5)
end
-- tir d'un AUTRE joueur : le dard en 3D au bout de son canon
function M.tirDistant(position, volume)
	return B.distant("tirCouche", position, 0.55 * (volume or 0.8))
end

return M
