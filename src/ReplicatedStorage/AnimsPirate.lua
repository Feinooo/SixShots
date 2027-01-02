--[[
	SIX SHOTS — « CURSED TREASURE », le PIRATE (revolver LEGENDARY, 2026-12-23) : tout ce qui bouge et tout ce qui sonne.
	ModuleScript « AnimsPirate » dans ReplicatedStorage, branché par SkinsPremium (interface décrite là-bas).
	Modèle : blender/pirate/sheriff ; direction artistique : docs/pirate/DIRECTION_ARTISTIQUE.md ; sons : docs/pirate/CONTRAT_SONS.md
	(les moments ci-dessous sont les siens : changer les deux ensemble).

	Son idée : le revolver d'un capitaine maudit. Chaque balle est une pièce de son trésor, chaque kill rouvre un sabord.
	  - 6 DOUBLONS sur le barillet, un par balle : tirée, son liseré s'éteint ; à la recharge six pièces d'or rentrent une à une ;
	  - LES SABORDS du fût, comme un flanc de navire : un de plus s'ouvre par kill de la vie (les deux flancs), l'or luit derrière ;
	  - LE CHÂTEAU ARRIÈRE, face au joueur : une fenêtre de plus allumée par kill ;
	  - LA MALÉDICTION : un filet turquoise court dans les gravures (sortie, kill, inspection), presque éteint en combat ;
	  - LE SILEX du chien : une braise, une étincelle à chaque tir.
	Règles du user : inspection à la main droite SEULE, l'arme ne quitte jamais la main ; rien ne pend, jamais ; aucun son de mer
	ni de vent continu. Purement cosmétique : mêmes durées et mêmes délais que les autres Sheriffs.
]]
local M = {}
local Color3 = require(game:GetService("ReplicatedStorage"):WaitForChild("CouleursSkins")).pour(script) -- couleurs à 10 Robux : voir CouleursSkins

local ReplicatedStorage = game:GetService("ReplicatedStorage")
local TweenService = game:GetService("TweenService")
local Debris = game:GetService("Debris")
local O = require(ReplicatedStorage:WaitForChild("OutilsPremium"))
local Tirs = require(game:GetService("ReplicatedStorage"):WaitForChild("TirsSkins")) -- (2027-01-02) le tir de chaque skin
local seg, out3, in2, doux, outBack, cloche, pic, autour = O.seg, O.out3, O.in2, O.doux, O.outBack, O.cloche, O.pic, O.autour
local nombre, suite, unique, emettre, hasard = O.nombre, O.suite, O.unique, O.emettre, O.hasard

---------------------------------------------------------------------------
-- SONS (faits maison : audio/pirate) et IMAGES des particules (blender/pirate/textures)
---------------------------------------------------------------------------
M.SONS = {
	tir = "rbxassetid://128598607431847", -- détonation sous licence du Creator Store (AS_gun_shot-02), comme les autres premium
	tirCouche = "rbxassetid://105030688974034", -- PI_Tir_Couche
	tirMeca = "rbxassetid://108023390453761",   -- PI_Tir_Meca
	vide = "rbxassetid://85192057535729",       -- PI_Vide
	sortie = "rbxassetid://71910852393659",     -- PI_Sortie (0,85 s)
	recharge = "rbxassetid://133699643659679",  -- PI_Recharge (2,00 s)
	inspect = "rbxassetid://75072213426154",    -- PI_Inspect (4,60 s)
	attentePiece = "rbxassetid://124199427218279",  -- PI_Attente_Piece (2,40 s)
	attenteNavire = "rbxassetid://71197637313476",  -- PI_Attente_Navire (2,60 s)
	-- PI_Kill_1..5 V2 (2026-12-23, le user n'aimait pas la V1) : un coup de canon sec + des pièces d'or claires qui montent
	-- V1 : 77238512799113, 89422262408497, 105277227666962, 139270740839285, 135760838959804
	kills = { "rbxassetid://87118323781935", "rbxassetid://130110950142840", "rbxassetid://115365529544269", "rbxassetid://110901554851792",
		"rbxassetid://137462419022659" },
}
local VOL = { tir = 3.0, tirCouche = 3.0, tirMeca = 1.0, vide = 0.6, sortie = 0.9, recharge = 1.0, inspect = 0.85,
	attentePiece = 0.8, attenteNavire = 0.8, kill = 1.25 }
local P = O.PSE
local B = O.banque("Pirate", M.SONS, VOL, {
	vide = { { 0, P.CLIC, 0.6, 1.0, 0.2 } },
	sortie = { { 0.05, P.WHOOSH, 0.3, 0.75, 0.3 }, { 0.40, P.CLAC, 0.5, 0.8, 0.3 }, { 0.50, P.CLIC, 0.35, 0.95, 0.15 } },
	recharge = { { 0.10, P.CLAC, 0.45, 1.0, 0.3 }, { 0.80, P.CLIC, 0.35, 0.9, 0.12 }, { 0.90, P.CLIC, 0.35, 0.95, 0.12 },
		{ 1.00, P.CLIC, 0.35, 1.0, 0.12 }, { 1.10, P.CLIC, 0.35, 1.05, 0.12 }, { 1.20, P.CLIC, 0.35, 1.1, 0.12 },
		{ 1.30, P.CLIC, 0.35, 1.15, 0.12 }, { 1.36, P.CLUNK, 0.5, 0.9, 0.3 }, { 1.80, P.CLIC, 0.35, 1.0, 0.15 } },
	inspect = { { 0.0, P.WHOOSH, 0.2, 0.7, 0.4 }, { 1.95, P.CLIC, 0.25, 1.3, 0.15 }, { 4.05, P.CLAC, 0.4, 0.9, 0.3 } },
})
M.son, M.sonKill = B.son, B.kill

M.IMAGES = {
	eclair = "rbxassetid://131552552266718", flamme = "rbxassetid://77684785687958", fumee = "rbxassetid://75562094751698",
	lueur = "rbxassetid://116346130098554", onde = "rbxassetid://85009590196893",
	piece = "rbxassetid://130115719802676", -- planche 4 x 4 : une pièce qui fait un tour sur elle-même
	poussiere = "rbxassetid://115614252751258", spectre = "rbxassetid://130779782397933",
}
local IMG = M.IMAGES

-- deux lumières : le trésor (doublons, sabords, fenêtres) et la malédiction (gravures, silex) ; éteint, allumé, plein feu.
-- Chaque couleur à 10 Robux a les siennes (CouleursSkins : rôles eteint, allume, plein_feu, maudit_...)
local TRESOR = { Color3.fromRGB(70, 44, 16), Color3.fromRGB(255, 146, 34), Color3.fromRGB(255, 172, 74) } -- (plus orangé que sur le papier : le néon du jeu pousse l'or vers le jaune citron)
local MAUDIT = { Color3.fromRGB(12, 60, 58), Color3.fromRGB(38, 214, 190), Color3.fromRGB(120, 250, 226) }
local OR = Color3.fromRGB(255, 186, 78)      -- étincelles et poussière d'or
local CLAIR = Color3.fromRGB(255, 236, 190)
local SUIE = Color3.fromRGB(62, 50, 44)      -- poudre noire
local BLANC = Color3.new(1, 1, 1)
M.TRAINEE = OR
local VARIANTE = script:GetAttribute("Variante")

---------------------------------------------------------------------------
-- CHARNIÈRES (blender/pirate/sheriff/fiche.json) : points en mètres du modèle, axes de Roblox. Les 5 volets d'un flanc sont sur la
-- même droite : un point et un axe par flanc suffisent ; positif = s'ouvre
---------------------------------------------------------------------------
local REF = Vector3.new(-0.012072, 0.055663, -0.104009) -- Marqueur_AxeSabord_G, pour retrouver l'échelle et l'origine de l'outil
local FLANCS = {
	G = { p = REF, a = Vector3.new(0.022494, 0, -0.999747) },
	D = { p = Vector3.new(0.012072, 0.055663, -0.104009), a = Vector3.new(0.022494, 0, 0.999747) },
}
local OUVERT = 72 -- degrés (75 au plus)
local BOUCHE = Vector3.new(0, 0.060, -0.2385)
-- le dessus du canon (mesuré sur le modèle) : hauteur à la profondeur z
local function dessus(z)
	if z > -0.06 then return 0.0700 + (z + 0.06) * 0.11 end
	return 0.0700 + (z + 0.06) * 0.0145 + 0.0012 * math.max(0, 1 - math.abs(z + 0.13) / 0.008)
end

---------------------------------------------------------------------------
-- MOMENTS (s depuis le début du geste ; recharge : fractions des 2 s) = docs/pirate/CONTRAT_SONS.md
---------------------------------------------------------------------------
local SORTIE = { silex = 0.44, filet = { 0.44, 0.70 } }
local RECH = { ejection = 0.18, cache = 0.30, chargement = 0.40, pas = 0.05, ferme = 0.68, silex = { 0.75, 0.86 }, pret = 0.94 }
local INSP = { duree = 4.6, crans = { 0.45, 0.52, 0.61, 0.725, 0.87, 1.05 }, sabords = { 1.20, 1.30, 1.40, 1.50, 1.60 }, claque = 4.05,
	filet = { 1.20, 1.75 }, saute = 1.95, sommet = 2.30, touche = 2.65, spectre = 3.70 }
local PIEC = { roule = { 0.30, 1.50 }, hesite = 1.55, poudre = 1.70 }
local NAVI = { craque = { 0.40, 1.50 }, volets = { 0.70, 1.05 }, silex = { 1.30, 1.45 }, filet = { 1.50, 2.00 } }

M.SORTIE, M.INSPECT = "sortiePirate", "inspectionPirate"
M.ATTENTES = { "attentePiratePiece", "attentePirateNavire" }

---------------------------------------------------------------------------
-- GESTES (format de ClientJeu : { moment 0..1, x, y, z, tangage, lacet, roulis [, courbe] }) : la main DROITE seulement
---------------------------------------------------------------------------
M.GESTES = {
	-- SORTIE (0,85 s) : tirée de la ceinture, canon haut, d'un seul trait assuré ; elle bascule vers la cible et se cale de tout son
	-- poids (0,40 s) ; le silex prend (0,44), le filet turquoise file du chien à la bouche (0,44 -> 0,70), chien armé à 0,50 s
	sortiePirate = {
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
	-- INSPECTION (T, 4,60 s), main droite SEULE : flanc gauche vers soi, le barillet fait un tour, les doublons brillent l'un après
	-- l'autre (0,45 -> 1,05) ; le poignet s'incline, les sabords s'ouvrent en cascade et le filet remonte le canon (1,20 -> 1,75) ;
	-- petit coup de poignet, une pièce de lumière saute de la bouche (1,95), tourne en l'air (2,30) et retombe sur le canon (2,65) ;
	-- un tour autour de l'index (3,00 -> 3,55) ; flanc droit, un crâne de fumée sort de la bouche (3,70 -> 4,05) ; les sabords
	-- claquent (4,05), calée (4,25)
	inspectionPirate = {
		duree = 4.6,
		barillet = { debut = 0, fin = 1, tours = 0 },
		tour = { debut = 0.652, fin = 0.772, tours = 1, souple = true },
		droite = {
			{ 0.000, 0, 0, 0, 0, 0, 0, "vif" },
			{ 0.090, 0.07, 0.185, -0.40, 0.05, 1.00, -0.12 },            -- le flanc gauche, le barillet devant soi
			{ 0.228, 0.08, 0.200, -0.42, 0.07, 1.08, -0.16, "tenu" },    -- (6e doublon, 1,05 s)
			{ 0.285, 0.05, 0.205, -0.44, 0.16, 0.86, 0.12 },             -- on couche un peu le flanc vers la lumière : les sabords
			{ 0.375, 0.04, 0.210, -0.45, 0.20, 0.74, 0.20, "tenu" },
			{ 0.408, 0.03, 0.165, -0.45, 0.10, 0.52, 0.06, "lent" },     -- elle plie...
			{ 0.430, 0.02, 0.235, -0.45, 0.34, 0.48, 0.02, "vif" },      -- ... et la pièce saute (1,95 s)
			{ 0.500, 0.02, 0.205, -0.46, 0.24, 0.50, 0.02, "tenu" },     -- on la regarde tourner (2,30 s)
			{ 0.572, 0.02, 0.215, -0.46, 0.26, 0.50, 0.02, "tenu" },
			{ 0.592, 0.02, 0.180, -0.45, 0.19, 0.50, 0.02, "vif" },      -- elle touche le canon (2,65 s)
			{ 0.645, 0.00, 0.140, -0.30, 0.16, 0.16, 0.02, "tenu" },
			{ 0.772, -0.02, 0.115, -0.24, 0.10, -0.06, 0.00, "tenu" },   -- (le tour autour de l'index)
			{ 0.822, -0.20, 0.190, -0.38, 0.16, -0.56, 0.10 },           -- le flanc droit, la bouche souffle (3,70 s)
			{ 0.876, -0.22, 0.200, -0.38, 0.18, -0.64, 0.14, "tenu" },   -- (4,05 s : les sabords claquent)
			{ 0.924, 0, -0.016, 0.014, -0.030, 0, 0, "vif" },            -- calée en main (4,25 s)
			{ 0.962, 0, 0.004, 0, 0.006, 0, 0 },
			{ 1.000, 0, 0, 0, 0, 0, 0 },
		},
	},
	-- ATTENTE « LA PIÈCE » (2,40 s) : une pièce de lumière roule sur le canon jusqu'à la bouche, hésite, et devient poussière
	attentePiratePiece = {
		duree = 2.4, bloque = 0, annulable = true,
		droite = {
			{ 0.00, 0, 0, 0, 0, 0, 0, "tenu" },
			{ 0.13, -0.03, 0.050, -0.06, -0.02, 0.44, -0.10 },
			{ 0.40, -0.03, 0.058, -0.06, -0.05, 0.50, -0.12, "tenu" },   -- la bouche un rien plus bas : elle roule toute seule
			{ 0.62, -0.03, 0.060, -0.06, -0.07, 0.48, -0.10, "tenu" },
			{ 0.66, -0.03, 0.066, -0.06, 0.03, 0.46, -0.08, "vif" },     -- on la retient : elle hésite (1,55 s)
			{ 0.72, -0.02, 0.060, -0.05, 0.01, 0.42, -0.06, "tenu" },
			{ 0.854, 0, -0.010, 0.008, -0.016, 0, 0, "vif" },            -- calée (2,05 s)
			{ 1.00, 0, 0, 0, 0, 0, 0 },
		},
	},
	-- ATTENTE « LE NAVIRE RESPIRE » (2,60 s) : le bois craque et l'arme roule comme une coque, deux volets battent, le silex crépite,
	-- le filet passe
	attentePirateNavire = {
		duree = 2.6, bloque = 0, annulable = true,
		droite = {
			{ 0.00, 0, 0, 0, 0, 0, 0, "tenu" },
			{ 0.17, -0.02, 0.040, 0.00, 0.05, 0.20, -0.17 },
			{ 0.31, -0.01, 0.056, 0.00, 0.08, 0.24, 0.10, "tenu" },
			{ 0.45, -0.02, 0.040, 0.00, 0.04, 0.25, -0.13, "tenu" },
			{ 0.58, -0.02, 0.052, 0.00, 0.07, 0.22, 0.05, "tenu" },
			{ 0.77, -0.01, 0.045, 0.00, 0.05, 0.18, -0.02, "tenu" },
			{ 0.885, 0, -0.012, 0.008, -0.018, 0, 0, "vif" },            -- calée (2,30 s)
			{ 1.00, 0, 0, 0, 0, 0, 0 },
		},
	},
}

---------------------------------------------------------------------------
-- LA PIÈCE DE LUMIÈRE (blender/pirate/effets : Doublon). Pour une couleur à 10 Robux : la même en gris, teintée
---------------------------------------------------------------------------
local gab
function M.gabarits()
	if gab == nil then
		gab = O.gabarits(ReplicatedStorage:FindFirstChild(VARIANTE and "PirateEffetsNeutres" or "PirateEffets"))
			or O.gabarits(ReplicatedStorage:FindFirstChild("PirateEffets")) or false
	end
	return gab or nil
end
local n3D = 0
local function creerPiece(w, vue, diametre, nomGab)
	local G = M.gabarits()
	local g = G and (G[nomGab or "Doublon"] or G.Doublon)
	if not (g and w.ech) then return nil end
	n3D += 1
	local long = diametre * w.S
	local c = g.src:Clone()
	c.Size = g.taille * long * w.ech
	c.Material = Enum.Material.Neon
	c.Color = VARIANTE and TRESOR[2] or BLANC
	c.Transparency = 1
	local cle = "PI_Doublon" .. n3D
	O.ajouterPiece(vue, c, cle)
	return { p = c, cle = cle, r = long / 2, vu = 1, rel = CFrame.new(g.rel.Position * long) * g.rel.Rotation }
end
-- cf = sa place dans le repère de l'outil (faces vers -Z et +Z) ; nil = cachée. (0,05 et jamais 0 : à peine transparente, elle échappe
-- au contour noir de l'arme en main)
local function placerPiece(pc, cf, ex, tr)
	if not pc then return end
	local v = cf and math.max(tr or 0, 0.05) or 1
	if math.abs(pc.vu - v) > 0.01 then
		pc.vu = v
		pc.p.Transparency = v
	end
	if cf then ex[pc.cle] = cf * pc.rel end
end

---------------------------------------------------------------------------
-- PRÉPARATION D'UNE VUE
---------------------------------------------------------------------------
local function preparer(info, vue, etat)
	local w = {
		pistes = {}, faits = {}, sabords = {}, lSabord = {}, vitrail = {}, gravure = {}, silex = {}, barillet = {}, detente = {},
		angle = 0, killT = -99, killRang = 0, ouv = {}, niveau = {}, lum = {}, prochain = os.clock() + 5, filetT = -99,
	}
	local attr = vue.attributs or {}
	local function v3(x) return (typeof(x) == "Vector3") and x or nil end
	local vG, vD = v3(attr.AxeSabord_G), v3(attr.AxeSabord_D)
	w.S = vG and vD and (vD - vG).Magnitude / 0.024144 or 9
	w.o = (vG or Vector3.new(-0.11, 0.63, -1.1)) - REF * w.S
	w.pt = function(p) return w.o + p * w.S end -- un point du modèle (mètres) dans le repère de l'outil
	for nom, piece in pairs(info.pieces) do
		local p = piece.p
		if p then
			local cote, i = string.match(nom, "^Sabord_(%a)_(%d)$")
			if cote then
				table.insert(w.sabords, { nom = nom, f = FLANCS[cote], i = tonumber(i) })
			elseif string.sub(nom, 1, 6) == "Lueur_" then
				local quoi, n = string.match(nom, "^Lueur_(%a+)_.-(%d)$")
				n = tonumber(n)
				p.Material = Enum.Material.Neon
				if quoi == "Sabord" then
					table.insert(w.lSabord, { p = p, i = n })
				elseif quoi == "Vitrail" then
					w.vitrail[n] = p
				elseif quoi == "Gravure" then
					w.gravure[n] = p
				end
			elseif nom == "Chien_Silex" then
				p.Material = Enum.Material.Neon
				table.insert(w.silex, p)
			elseif string.sub(nom, 1, 8) == "Barillet" then
				table.insert(w.barillet, nom)
				if string.sub(nom, 1, 14) == "Barillet_Halo_" then p.Material = Enum.Material.Neon end
			elseif string.sub(nom, 1, 7) == "Detente" then
				table.insert(w.detente, nom)
			end
		end
	end
	local centre = etat.centre
	w.cartouches = centre and O.chambres(info, centre, "Barillet_Cartouche_") or nil
	w.halos = centre and O.chambres(info, centre, "Barillet_Halo_") or nil
	if w.cartouches then vue.cartouchesModele = true end -- (ClientJeu : pas de douilles « génériques » en plus)

	local aB, ech = O.repere(info, "PI_Bouche", w.pt(BOUCHE))
	if aB then
		local e = ech
		w.ech = ech
		local aS = O.repere(info, "PI_Silex", w.pt(Vector3.new(0, 0.082, 0.022)))
		local aC = O.repere(info, "PI_Barillet", centre or w.pt(Vector3.new(0, 0.0465, -0.0185)))
		local aG = O.repere(info, "PI_FlancG", w.pt(Vector3.new(-0.022, 0.054, -0.104)))
		local aD = O.repere(info, "PI_FlancD", w.pt(Vector3.new(0.022, 0.054, -0.104)))
		w.aPiece = O.repere(info, "PI_Piece", w.pt(BOUCHE))
		local function poussiere(a, vie, vit, taille, cone)
			return O.emetteur(a, {
				Texture = IMG.poussiere, Color = ColorSequence.new(CLAIR, OR), LightEmission = 0.6, Lifetime = nombre(vie[1], vie[2]),
				Speed = nombre(vit[1] * e, vit[2] * e), SpreadAngle = Vector2.new(cone, cone), EmissionDirection = Enum.NormalId.Top,
				Acceleration = Vector3.new(0, -0.7 * e, 0), Drag = 2.4, Rotation = nombre(0, 360), RotSpeed = nombre(-90, 90),
				Size = suite(0, taille * e, 0.6, taille * 0.7 * e, 1, 0), Transparency = suite(0, 0.05, 0.6, 0.25, 1, 1),
			})
		end
		w.eG, w.eD = poussiere(aG, { 0.4, 0.8 }, { 0.3, 1.1 }, 0.085, 70), poussiere(aD, { 0.4, 0.8 }, { 0.3, 1.1 }, 0.085, 70)
		w.ePiece = poussiere(w.aPiece, { 0.35, 0.75 }, { 0.6, 1.9 }, 0.12, 120)
		w.eSilex = O.emetteur(aS, {
			Texture = IMG.flamme, Color = ColorSequence.new(MAUDIT[3], MAUDIT[2]), LightEmission = 0.7, Lifetime = nombre(0.12, 0.26), Speed = nombre(0.5 * e, 1.5 * e),
			SpreadAngle = Vector2.new(50, 50), EmissionDirection = Enum.NormalId.Top, Drag = 3, Rotation = nombre(-20, 20),
			Size = suite(0, 0.13 * e, 1, 0.03 * e), Transparency = suite(0, 0.1, 0.6, 0.3, 1, 1),
		})
		w.eSuie = O.emetteur(aC, {
			Texture = IMG.fumee, Color = ColorSequence.new(SUIE), LightEmission = 0, Lifetime = nombre(0.35, 0.6), Speed = nombre(0.4 * e, 1.0 * e),
			SpreadAngle = Vector2.new(40, 40), EmissionDirection = Enum.NormalId.Back, Acceleration = Vector3.new(0, -1.4 * e, 0), Drag = 1.5,
			Rotation = nombre(0, 360), RotSpeed = nombre(-60, 60), Size = suite(0, 0.10 * e, 1, 0.36 * e), Transparency = suite(0, 0.5, 0.4, 0.65, 1, 1),
		})
		w.eSouffle = O.emetteur(aB, { -- la malédiction qui sort de la bouche, juste avant le crâne
			Texture = IMG.fumee, Color = ColorSequence.new(MAUDIT[3], MAUDIT[2]), LightEmission = 0.35, Lifetime = nombre(0.45, 0.8), Speed = nombre(0.3 * e, 0.9 * e),
			SpreadAngle = Vector2.new(35, 35), EmissionDirection = Enum.NormalId.Top, Drag = 1.5, Rotation = nombre(0, 360), RotSpeed = nombre(-50, 50),
			Size = suite(0, 0.12 * e, 1, 0.50 * e), Transparency = suite(0, 0.7, 0.3, 0.72, 1, 1),
		})
		w.eCrane = O.emetteur(aB, {
			Texture = IMG.spectre, Color = ColorSequence.new(MAUDIT[3], MAUDIT[2]), LightEmission = 0.35, Lifetime = nombre(0.62, 0.62), Speed = nombre(0.55 * e, 0.55 * e),
			SpreadAngle = Vector2.new(0, 0), EmissionDirection = Enum.NormalId.Top, ZOffset = 0.1 * e,
			Size = suite(0, 0.30 * e, 0.35, 0.78 * e, 1, 1.05 * e), Transparency = suite(0, 1, 0.25, 0.25, 0.55, 0.35, 1, 1),
		})
	end
	info.premium = w
	return w
end

function M.nettoyer(info)
	local w = info and info.premium
	if not w then return end
	for _, cle in ipairs({ "recharge", "inspect", "sortie", "attentePiece", "attenteNavire" }) do B.arreter(w, cle) end
end

-- KILL : le filet remonte de la bouche au chien (0,35 s), un sabord de plus s'ouvre, une fenêtre s'allume
function M.kill(info, rang)
	local w = info and info.premium
	if not w then return end
	w.killT = os.clock()
	w.killRang = math.max(1, math.floor(tonumber(rang) or 1))
end

---------------------------------------------------------------------------
-- LUMIÈRES : v = 0 éteint, 1 allumé, 1,5 plein feu (la couleur n'est réécrite que si elle change à l'œil)
---------------------------------------------------------------------------
local function eclairer(w, p, jeu, v)
	if not p then return end
	local q = math.floor(math.clamp(v, 0, 1.5) * 30 + 0.5)
	if w.lum[p] ~= q then
		w.lum[p] = q
		local x = q / 30
		p.Color = x <= 1 and jeu[1]:Lerp(jeu[2], x) or jeu[2]:Lerp(jeu[3], (x - 1) * 2)
	end
end
-- le filet : force du tronçon i (1 = la bouche, 4 = le chien) quand l'énergie est en u (0 = la bouche, 1 = le chien)
local function filet(i, u)
	if not u or u <= -0.2 or u >= 1.2 then return 0 end
	return math.max(0, 1 - math.abs(u - (i - 1) / 3) / 0.34)
end

---------------------------------------------------------------------------
-- LA PIÈCE : où elle est, dans le repère de l'outil
---------------------------------------------------------------------------
-- elle saute de la bouche, monte en tournant, retombe à plat sur le canon
local function pieceSautee(w, pc, ti)
	local a, b = INSP.saute, INSP.touche
	local x = seg(ti, a, b)
	local z = -0.232 + (0.112 * x)                                 -- (de la bouche vers le milieu du canon)
	local y0, y1 = 0.066, dessus(-0.12) + 0.0015
	local y = y0 + (y1 - y0) * x + 4 * 0.066 * x * (1 - x)         -- vraie parabole, sommet à mi-chemin (2,30 s)
	local tours = 4.25 * math.pi * 2 * x                           -- (finit à plat : quart de tour)
	return CFrame.new(w.pt(Vector3.new(0, y, z))) * CFrame.Angles(0, 0.35 * (1 - x), 0) * CFrame.Angles(tours, 0, 0)
end
-- elle roule debout sur le canon, de la carcasse à la bouche, irrégulière ; puis hésite et se couche vers l'avant
local function pieceRoulante(w, pc, g)
	local a, b = PIEC.roule[1], PIEC.roule[2]
	local u = seg(g, a, b)
	local av = doux(u) * 0.82 + 0.18 * u + 0.028 * math.sin(u * math.pi * 3) * (1 - u)
	local z = -0.040 - 0.160 * av
	local couche = in2(seg(g, PIEC.hesite, PIEC.poudre + 0.05))
	local hesite = 0.12 * math.sin((g - b) * 38) * (1 - seg(g, b, PIEC.hesite + 0.05)) * seg(g, b - 0.02, b)
	local r = pc.r / w.S
	local balance = 0.09 * math.sin(g * 11) * (1 - seg(g, b, PIEC.poudre))
	return CFrame.new(w.pt(Vector3.new(0, dessus(z), z)))
		* CFrame.Angles(0, 0, balance + 1.25 * couche)              -- elle penche, puis bascule sur le côté
		* CFrame.new(0, r * w.S, 0)
		* CFrame.Angles(0, math.pi / 2, 0) * CFrame.Angles(0, 0, av * 0.160 / r + hesite)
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
	if s >= SORTIE.silex and s < 0.8 and unique(w, "sortieSilex", etat.sortie) then emettre(w.eSilex, 4) end

	-- tir : la détonation d'abord, nette ; la poudre ancienne et la mécanique dessous
	if dtTir >= 0 and dtTir < 0.3 and unique(w, "tir", etat.tir) then
		if not Tirs.jouer("Pirate", vol) then -- son tir à lui ; sinon (pas encore chargé) l'ancien
			if B.pret(M.SONS.tir) then B.jouer(M.SONS.tir, VOL.tir * vol, 0.98 + math.random() * 0.04, 2) end
			if B.pret(M.SONS.tirCouche) then B.jouer(M.SONS.tirCouche, VOL.tirCouche * vol, 1, 1.5) end
		end
		if B.pret(M.SONS.tirMeca) then B.jouer(M.SONS.tirMeca, VOL.tirMeca * vol, 1, 1) end
		if not M.enVisee then emettre(w.eSilex, 3) end
	end

	-- recharge
	local pR
	if etat.recharge then
		local duree = etat.rechargeDuree or 2
		pR = math.clamp((t - etat.recharge) / duree, 0, 1)
		if pR < 1 and unique(w, "recharge", etat.recharge) then B.anim(w, "recharge", vol, 2 / duree, duree + 0.8) end
		if pR >= RECH.ejection and pR < RECH.cache and unique(w, "suie", etat.recharge) then emettre(w.eSuie, 9) end
		if pR >= RECH.silex[1] and pR < RECH.pret and unique(w, "ranime", etat.recharge) then emettre(w.eSilex, 6) end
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
	local cle = (geste == "attentePiratePiece" and "attentePiece") or (geste == "attentePirateNavire" and "attenteNavire") or nil
	if cle and unique(w, "attente", etat.gesteDebut) then
		if w.attente then B.arreter(w, w.attente) end
		w.attente = cle
		-- (le geste revient toutes les 8 à 12 s ; son petit son, au plus une fois toutes les 40 s ; dans l'aperçu, à chaque clic)
		if etat.vitrine or os.clock() - (M.sonAttenteA or -100) > 40 then
			if not etat.vitrine then M.sonAttenteA = os.clock() end
			B.anim(w, cle, vol, 1, 3.4)
		end
	elseif not cle and w.attente then
		B.arreter(w, w.attente, 0.12)
		w.attente = nil
	end
	local gA = cle and (t - etat.gesteDebut) or nil
	local gP = cle == "attentePiece" and gA or nil
	local gN = cle == "attenteNavire" and gA or nil

	-- 5 kills et plus : le filet repasse de temps en temps, un peu de poussière d'or tombe des sabords (rien en visée)
	if t > w.prochain then
		w.prochain = t + (serie >= 5 and hasard(1.6, 2.8) or hasard(5, 9))
		if serie >= 3 then w.filetT = t end
		if serie >= 5 and not M.enVisee and not etat.recharge then
			emettre(w.eG, 1)
			emettre(w.eD, 1)
		end
	end

	-- LA PIÈCE DE LUMIÈRE -----------------------------------------------------
	if w.ech then
		local pose, fondu
		if ti and ti >= INSP.saute and ti < INSP.touche then
			w.piece = w.piece or creerPiece(w, vue, 0.030) or false
			if w.piece then pose, fondu = pieceSautee(w, w.piece, ti), 1 - seg(ti, INSP.saute, INSP.saute + 0.05) end
		elseif gP and gP >= PIEC.roule[1] - 0.12 and gP < PIEC.poudre + 0.05 then
			w.piece = w.piece or creerPiece(w, vue, 0.030) or false
			if w.piece then
				pose = pieceRoulante(w, w.piece, gP)
				fondu = math.max(1 - seg(gP, PIEC.roule[1] - 0.12, PIEC.roule[1] + 0.05), seg(gP, PIEC.poudre - 0.02, PIEC.poudre + 0.05))
			end
		end
		if w.piece then placerPiece(w.piece, pose, ex, fondu) end
		local function poudre(quand, n)
			if w.piece and unique(w, "poudre", quand) then emettre(w.ePiece, n) end
		end
		if pose then w.aPiece.Position = pose.Position * w.ech end -- (il suit la pièce : déplacé à la dernière image, il poudrait la bouche)
		if ti and ti >= INSP.touche and ti < INSP.touche + 0.3 then poudre(etat.inspect, 22) end
		if gP and gP >= PIEC.poudre and gP < PIEC.poudre + 0.3 then poudre(etat.gesteDebut, 16) end
		-- le crâne de fumée
		if ti and ti >= INSP.spectre + 0.03 and ti < INSP.spectre + 0.3 and unique(w, "souffle", etat.inspect) then emettre(w.eSouffle, 6) end
		if ti and ti >= INSP.spectre and ti < INSP.spectre + 0.3 and unique(w, "crane", etat.inspect) then emettre(w.eCrane, 1) end
	end
	if gN then
		for k, m in ipairs(NAVI.silex) do
			if gN >= m and gN < m + 0.2 and unique(w, "crepite" .. k, etat.gesteDebut) then emettre(w.eSilex, 3) end
		end
	end

	-- LES SABORDS ---------------------------------------------------------------
	local change = 1 - 0.45 * ads -- (en visée ils se rabattent en partie : rien n'attire l'œil)
	for i = 1, 5 do
		local but = serie >= i and 1 or 0
		if i == math.min(serie, 5) and dtKill < 0.14 and i <= w.killRang then but = w.niveau[i] or 0 end -- (il attend le filet)
		w.niveau[i] = (w.niveau[i] or but) + (but - (w.niveau[i] or but)) * (1 - math.exp(-dt * 16))
		local o = w.niveau[i] * (0.94 + 0.03 * math.sin(t * 1.3 + i))
		if dtKill < 0.9 and i <= math.min(w.killRang, 5) then o += 0.10 * pic(dtKill - 0.12 - 0.02 * i, 0.05, 0.35) * (serie >= i and 1 or 0) end
		if dtTir >= 0 and dtTir < 0.35 then o += 0.16 * pic(dtTir, 0.02, 0.24) * (0.4 + 0.6 * w.niveau[i]) end -- le recul les secoue
		if ti then
			local m = INSP.sabords[i]
			local ouvre = outBack(seg(ti, m - 0.05, m + 0.13), 1.6)
			local ferme = in2(seg(ti, INSP.claque - 0.09, INSP.claque))
			local base = o * (1 - seg(ti, 0.1, 0.35)) -- (ils se ferment d'abord : on les verra s'ouvrir)
			o = math.max(base, ouvre * (1 - ferme))
			if ti > INSP.claque then o = math.max(w.niveau[i] * doux(seg(ti, INSP.claque + 0.1, INSP.claque + 0.35)), 0.10 * pic(ti - INSP.claque, 0.03, 0.12)) end
		end
		if gN then
			for k, m in ipairs(NAVI.volets) do
				if i == (k == 1 and 2 or 4) then
					local b = pic(gN - m + 0.10, 0.10, 0.10)
					o = w.niveau[i] > 0.5 and o * (1 - 0.8 * b) or math.max(o, 0.75 * b)
				end
			end
		end
		w.ouv[i] = math.clamp(o * change, 0, 1.04)
	end
	for _, v in ipairs(w.sabords) do
		ex[v.nom] = autour(w.pt(v.f.p), CFrame.fromAxisAngle(v.f.a, math.rad(OUVERT * w.ouv[v.i])))
	end
	local souffle = 0.06 * math.sin(t * 2.1)
	for _, l in ipairs(w.lSabord) do
		local v = 0.95 * math.min(w.ouv[l.i] * 1.4, 1) + souffle * w.niveau[l.i]
		if ti and ti > INSP.sabords[l.i] then v += 0.5 * pic(ti - INSP.sabords[l.i], 0.08, 0.5) end
		if dtKill < 0.9 and l.i <= serie then v += 0.5 * pic(dtKill - 0.15, 0.05, 0.6) end
		eclairer(w, l.p, TRESOR, v)
	end
	-- un peu de poussière d'or quand un sabord s'ouvre
	if w.killT > 0 and dtKill >= 0.14 and dtKill < 0.5 and unique(w, "kill", w.killT) and not M.enVisee then
		local n = math.min(1 + w.killRang, 5)
		emettre(w.eG, n)
		emettre(w.eD, n)
	end
	if ti then
		for i, m in ipairs(INSP.sabords) do
			if ti >= m and ti < m + 0.2 and unique(w, "sabord" .. i, etat.inspect) then
				emettre(w.eG, 2)
				emettre(w.eD, 1)
			end
		end
	end

	-- LE BARILLET, SES CARTOUCHES ET SES DOUBLONS -------------------------------
	local C = etat.centre
	if C then
		local ang = O.barillet(w, etat, t)
		if ti and ti >= INSP.crans[1] - 0.06 and ti < INSP.crans[6] + 0.1 then
			-- le tour lent : six crans qui ralentissent, chacun fait briller son doublon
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
					-- les six douilles glissent, noires de poudre, et se défont en poussière
					local u = seg(pR, RECH.ejection + 0.012 * rang, RECH.cache)
					tr, plein = seg(u, 0.45, 1), plein * (1 - u)
					decal = ch and Vector3.new(0, -0.6 * ch.r * u * u, ch.r * 3.0 * out3(u)) or nil
				else
					local u = seg(pR, cale - 0.004, cale + 0.02)
					tr = 1 - u
					plein = u + 0.5 * pic((pR - cale) * 2, 0.03, 0.30)
				end
			elseif tiree and rang == 5 and dtTir < 0.30 then
				plein = 1.3 * (1 - out3(seg(dtTir, 0, 0.26))) -- la pièce qu'on vient de dépenser jette un dernier feu
			end
			if ti and ti < 2 then
				-- à l'inspection ils s'éteignent un instant, puis brillent l'un après l'autre
				local c = INSP.crans[rang + 1]
				plein *= (1 - seg(ti, 0.10, 0.35)) + seg(ti, c - 0.02, c + 0.06)
				plein += (tiree and 0 or 0.5) * pic(ti - c, 0.04, 0.40)
			end
			if ch then
				if math.abs(ch.piece.p.Transparency - tr) > 0.01 then ch.piece.p.Transparency = tr end
				if decal then ex[ch.piece.nom] = cfBar * CFrame.new(decal) end
			end
			local h = w.halos and w.halos[k]
			if h then eclairer(w, h.piece.p, TRESOR, plein > 0 and plein * (0.86 + souffle) + (serie >= 5 and 0.10 or 0) or 0) end
		end
		-- la recharge : six pièces d'or plongent dans les chambres, l'une après l'autre (trois pièces suffisent, à tour de rôle)
		if pR and w.ech and w.cartouches then
			w.pluie = w.pluie or {}
			for j = 1, 3 do w.pluie[j] = w.pluie[j] or creerPiece(w, vue, 0.013, "Doublon_Simple") or false end
			local vues = {}
			for k = 0, 5 do
				local _, rang = O.tiree(w, etat, k)
				local cale = RECH.chargement + rang * RECH.pas
				local u = seg(pR, cale - 0.085, cale)
				if u > 0 and u < 1 then
					local ch = w.cartouches[k]
					local j = rang % 3 + 1
					vues[j] = true
					local but = CFrame.new(ch.c0 + Vector3.new(0, 0, ch.r * 0.75))
					local loin = (1 - in2(u))
					local cf = (vue.bascule or CFrame.identity) * cfBar * but * CFrame.new(0, 0, ch.r * 3.4 * loin) * CFrame.new(0, ch.r * 2.2 * (1 - u) ^ 2, 0)
						* CFrame.Angles(0, 9 * loin, 0)
					placerPiece(w.pluie[j] or nil, cf, ex, 1 - seg(u, 0, 0.2))
				end
			end
			for j = 1, 3 do if not vues[j] then placerPiece(w.pluie[j] or nil, nil, ex) end end
		elseif w.pluie then
			for j = 1, 3 do placerPiece(w.pluie[j] or nil, nil, ex) end
		end
	end

	-- LE FILET DE LA MALÉDICTION : de la bouche (0) au chien (1), dans les gravures ------------------
	local u, force = nil, 1.35
	if dtKill < 0.55 then
		u = dtKill / 0.35 -- au kill : la vie de l'autre remonte le canon
	elseif ti and ti > INSP.filet[1] and ti < INSP.filet[2] + 0.12 then
		u = (ti - INSP.filet[1]) / (INSP.filet[2] - INSP.filet[1])
	elseif s > SORTIE.filet[1] and s < SORTIE.filet[2] + 0.08 then
		u = 1 - (s - SORTIE.filet[1]) / (SORTIE.filet[2] - SORTIE.filet[1]) -- à la sortie : du chien à la bouche
	elseif gN and gN > NAVI.filet[1] and gN < NAVI.filet[2] + 0.1 then
		u, force = (gN - NAVI.filet[1]) / (NAVI.filet[2] - NAVI.filet[1]), 1.1
	elseif t - w.filetT < 0.9 then
		u, force = (t - w.filetT) / 0.75, (serie >= 5 and 0.75 or 0.4) * (1 - ads)
	end
	local fond = 0.05 + 0.035 * math.min(serie, 5) + (serie >= 5 and 0.12 or 0) * (1 - ads)
	if ti then fond += 0.45 * seg(ti, INSP.filet[2] - 0.1, INSP.filet[2] + 0.1) * (1 - seg(ti, INSP.claque - 0.1, INSP.claque + 0.15)) end
	for i = 1, 4 do eclairer(w, w.gravure[i], MAUDIT, fond + force * filet(i, u) + souffle * 0.4) end

	-- LE SILEX : une braise ; vive au tir, au kill, à la recharge
	local braise = 0.40 + 0.07 * math.min(serie, 5) + 0.08 * math.sin(t * 5.3) * math.sin(t * 3.1)
	if dtTir >= 0 and dtTir < 0.4 then braise += 1.0 * (1 - seg(dtTir, 0.03, 0.30)) * (1 - 0.5 * ads) end
	if dtKill < 1.2 then braise += 0.7 * pic(dtKill - 0.33, 0.04, 0.6) end
	if s < 1.4 then braise = braise * seg(s, SORTIE.silex - 0.02, SORTIE.silex + 0.04) + 0.8 * pic(s - SORTIE.silex, 0.03, 0.4) end
	if pR then braise = pR < RECH.silex[1] and braise * (1 - 0.8 * seg(pR, 0.05, 0.25)) or braise * (0.2 + 0.8 * seg(pR, RECH.silex[1], RECH.silex[2])) + 0.9 * cloche(pR, RECH.silex[1], RECH.pret) end
	if gN then for _, m in ipairs(NAVI.silex) do braise += 0.8 * pic(gN - m, 0.02, 0.14) end end
	if ti then braise += 0.5 * cloche(ti, INSP.filet[2] - 0.15, INSP.filet[2] + 0.6) end
	for _, p in ipairs(w.silex) do eclairer(w, p, MAUDIT, braise) end

	-- LE CHÂTEAU ARRIÈRE : une fenêtre par kill (elle s'allume quand le filet arrive) ----------------
	for i = 1, 5 do
		local v = 0.05 + 0.90 * w.niveau[i] + souffle * w.niveau[i]
		if dtKill < 1.4 then v += 0.5 * pic(dtKill - 0.33 - 0.03 * (i - 1), 0.05, 0.5) * (serie >= i and 1 or 0.25) end
		if s < 1.5 then v += 0.55 * pic(s - 0.46 - 0.05 * i, 0.05, 0.45) end
		if pR then v += 0.6 * pic((pR - RECH.pret) * 2 - 0.0, 0.03, 0.12) end
		if ti then v = math.max(v, 0.9 * seg(ti, INSP.filet[2] - 0.05 + 0.05 * i, INSP.filet[2] + 0.05 + 0.05 * i) * (1 - seg(ti, INSP.claque - 0.05, INSP.claque + 0.2))) end
		eclairer(w, w.vitrail[i], TRESOR, v)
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
--   0,00-0,08  le barillet bascule (loquet 0,10 s)
--   0,12-0,32  canon levé d'un coup sec, les six douilles noircies glissent et se défont en poussière (0,36 -> 0,60 s)
--   0,34-0,66  canon baissé : six pièces d'or plongent dans les chambres (0,80 ... 1,30 s), l'arme s'alourdit un peu à chacune
--   0,68       un revers du poignet, le barillet se referme : CLAC (1,36 s)
--   0,75-0,86  le silex se ranime, elle se redresse ; 0,90 chien armé ; 0,94 prêt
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
-- TIR : un éclat de poudre à canon doré, une langue de feu froid, trois grains d'or ; tout a disparu en 0,3 s
---------------------------------------------------------------------------
function M.tir(position, direction, echelle, parent)
	local k = echelle or 1
	local vise = k < 1 and M.enVisee
	local dir = (typeof(direction) == "Vector3" and direction.Magnitude > 1e-3) and direction.Unit or Vector3.zAxis
	local p = O.hote(CFrame.lookAt(position, position + dir), Vector3.one * 0.05, parent or workspace)
	p.Name = "PirateTir"
	local g = vise and 0.55 or 1 -- en visée la bouche est juste sous la cible : tout est plus petit
	O.emetteur(p, {
		Texture = IMG.eclair, Color = ColorSequence.new(CLAIR, OR), LightEmission = 0.55, Lifetime = nombre(0.07, 0.09), Speed = nombre(0.5 * k, 0.5 * k),
		EmissionDirection = Enum.NormalId.Front, Rotation = nombre(0, 360), RotSpeed = nombre(-90, 90),
		Size = suite(0, 0.8 * k * g, 0.4, 1.45 * k * g, 1, 1.6 * k * g), Transparency = suite(0, 0.05, 0.4, 0.3, 1, 1),
	}):Emit(1)
	O.emetteur(p, {
		Texture = IMG.flamme, Color = ColorSequence.new(MAUDIT[3], MAUDIT[2]), LightEmission = 0.6, Lifetime = nombre(0.09, 0.13), Speed = nombre(1.5 * k, 3 * k),
		EmissionDirection = Enum.NormalId.Front, SpreadAngle = Vector2.new(20, 20), Rotation = nombre(-40, 40),
		Size = suite(0, 0.35 * k * g, 0.5, 0.60 * k * g, 1, 0.2 * k * g), Transparency = suite(0, 0.25, 0.5, 0.4, 1, 1),
	}):Emit(2)
	O.emetteur(p, {
		Texture = IMG.lueur, Color = ColorSequence.new(CLAIR, OR), LightEmission = 0.6, Lifetime = nombre(0.06, 0.06), Speed = nombre(0, 0),
		Size = suite(0, 0.6 * k * g, 1, 0.95 * k * g), Transparency = suite(0, 0.35, 1, 1),
	}):Emit(1)
	if not vise then
		O.emetteur(p, {
			Texture = IMG.poussiere, Color = ColorSequence.new(CLAIR, OR), LightEmission = 0.6, Lifetime = nombre(0.16, 0.30), Speed = nombre(7 * k, 15 * k),
			EmissionDirection = Enum.NormalId.Front, SpreadAngle = Vector2.new(30, 30), Drag = 5, Rotation = nombre(0, 360),
			Size = suite(0, 0.16 * k, 1, 0), Transparency = suite(0, 0, 0.7, 0.2, 1, 1),
		}):Emit(5)
		O.emetteur(p, { -- un souffle de poudre noire, très léger : il ne cache jamais la cible
			Texture = IMG.fumee, Color = ColorSequence.new(SUIE), LightEmission = 0, Lifetime = nombre(0.22, 0.32), Speed = nombre(1.5 * k, 3 * k),
			EmissionDirection = Enum.NormalId.Top, SpreadAngle = Vector2.new(40, 40), Drag = 3, Rotation = nombre(0, 360),
			Size = suite(0, 0.3 * k, 1, 0.9 * k), Transparency = suite(0, 0.75, 0.4, 0.82, 1, 1),
		}):Emit(1)
	end
	local l = O.lumiere(p, OR, 9 * math.max(k, 0.4))
	l.Brightness = 2.6
	TweenService:Create(l, TweenInfo.new(0.12), { Brightness = 0 }):Play()
	Debris:AddItem(p, 0.5)
end
-- tir d'un AUTRE joueur : la couche de poudre en 3D au bout de son canon
function M.tirDistant(position, volume)
	return B.distant("tirCouche", position, 0.55 * (volume or 0.8))
end

return M
