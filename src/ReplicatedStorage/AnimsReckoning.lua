--[[
	SIX SHOTS — « RECKONING » (revolver MYTHIC, l'arme du Juge du dernier jour, 2026-12-22) : tout ce qui bouge et tout ce qui
	sonne sur ce Sheriff. ModuleScript « AnimsReckoning » dans ReplicatedStorage, branché par SkinsPremium (interface
	décrite là-bas). Modèle : blender/reckoning/sheriff ; direction artistique : docs/reckoning/DIRECTION_ARTISTIQUE.md ; sons :
	docs/reckoning/CONTRAT_SONS.md (les moments ci-dessous sont les siens : changer les deux ensemble).

	Ses mécaniques à lui (rien du Hollyquill, ni du Seraph, ni du Requiem) :
	  - L'ŒIL (un sur chaque flanc) : clos à 0 kill, il s'ouvre d'un cran par kill de la vie ; à 5 et plus il est grand
	    ouvert, il brûle et il REGARDE autour de lui ;
	  - LA BALANCE : le fléau et ses deux plateaux pèsent vraiment (inertie, aplomb) ; elle penche avec la série ;
	  - LE MAILLET (le chien) frappe à chaque tir ;
	  - 6 SCEAUX de cire : celui de la chambre tirée se brise, ils sont réapposés un par un à la recharge ;
	  - LA LAME : sa lumière monte avec la série et court jusqu'à la pointe au tir.
	Purement cosmétique : mêmes durées et mêmes délais que les autres Sheriffs.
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
-- SONS (faits maison : audio/reckoning) et IMAGES des particules (blender/reckoning/textures)
---------------------------------------------------------------------------
M.SONS = {
	tir = "rbxassetid://128598607431847", -- détonation sous licence du Creator Store (AS_gun_shot-02), un peu plus grave
	tirCouche = "rbxassetid://112631455751769", -- RK_Tir_Couche
	tirMeca = "rbxassetid://79387139090075",    -- RK_Tir_Meca
	vide = "rbxassetid://135876500853790",      -- RK_Vide
	sortie = "rbxassetid://133629489055921",    -- RK_Sortie (0,85 s)
	recharge = "rbxassetid://101094120577793",  -- RK_Recharge (2,00 s)
	inspect = "rbxassetid://85556077326821",    -- RK_Inspect (4,20 s)
	attenteBalance = "rbxassetid://121136337417106", -- RK_Attente_Balance (2,20 s)
	attenteOeil = "rbxassetid://97694694502992", -- RK_Attente_Oeil (2,40 s)
	kills = { "rbxassetid://111316479596984", "rbxassetid://97736128875585", "rbxassetid://87574306470011", "rbxassetid://115601885257308",
		"rbxassetid://84256118350966" }, -- RK_Kill_1..5
}
local VOL = { tir = 3.0, tirCouche = 3.0, tirMeca = 1.0, vide = 0.6, sortie = 0.9, recharge = 1.0, inspect = 0.85,
	attenteBalance = 0.8, attenteOeil = 0.8, kill = 1.25 }
local P = O.PSE
local B = O.banque("Reckoning", M.SONS, VOL, {
	vide = { { 0, P.CLAC, 0.45, 0.7, 0.2 } },
	sortie = { { 0.05, P.WHOOSH, 0.35, 0.6, 0.4 }, { 0.40, P.CLUNK, 0.55, 0.8, 0.4 }, { 0.50, P.CLIC, 0.35, 0.9, 0.15 } },
	recharge = { { 0.10, P.CLAC, 0.5, 0.8, 0.3 }, { 0.80, P.CLIC, 0.4, 0.8, 0.12 }, { 0.90, P.CLIC, 0.4, 0.83, 0.12 },
		{ 1.00, P.CLIC, 0.4, 0.86, 0.12 }, { 1.10, P.CLIC, 0.4, 0.89, 0.12 }, { 1.20, P.CLIC, 0.4, 0.92, 0.12 },
		{ 1.30, P.CLIC, 0.4, 0.95, 0.12 }, { 1.36, P.CLUNK, 0.65, 0.75, 0.4 }, { 1.80, P.CLIC, 0.35, 0.9, 0.15 } },
	inspect = { { 0.0, P.WHOOSH, 0.25, 0.6, 0.5 }, { 2.05, P.WHOOSH, 0.25, 0.6, 0.5 }, { 3.20, P.CLAC, 0.35, 0.7, 0.2 },
		{ 3.38, P.CLAC, 0.4, 0.7, 0.2 }, { 3.95, P.CLUNK, 0.45, 0.8, 0.3 } },
})
M.son, M.sonKill = B.son, B.kill

M.IMAGES = { eclair = "rbxassetid://102063615265652", feuille = "rbxassetid://77610964172358",
	cire = "rbxassetid://114773389387918", choc = "rbxassetid://133836197746507",
	lueur = "rbxassetid://113374688455200", rayon = "rbxassetid://108828097340441" }
local IMG, TEINTE = require(game:GetService("ReplicatedStorage").CouleursSkins).images(script, M.IMAGES)

local LUMIERE = Color3.fromRGB(255, 226, 168)
local LUMIERE_VIVE = Color3.fromRGB(255, 246, 224)
local OR = Color3.fromRGB(255, 206, 120)
local IRIS = Color3.fromRGB(190, 98, 14)
local ETEINT = Color3.fromRGB(104, 78, 40) -- (or sombre : la gouttière et l'iris au repos)
local BLANC = Color3.new(1, 1, 1)
M.TRAINEE = Color3.fromRGB(255, 232, 178)

---------------------------------------------------------------------------
-- PAUPIÈRES : point c et axe a (repère de l'outil, studs), angles « clos » f et « grand ouvert » o en degrés (0 = pose du
-- modèle, à demi ouverte). Généré depuis blender/reckoning/sheriff/fiche.json. REGARD : course de l'iris (studs)
---------------------------------------------------------------------------
local PAUPIERES = {
	Paupiere_G_H = { c = Vector3.new(-0.1204, 0.5085, -0.0387), a = Vector3.new(-0.4508, 0.1851, -0.8732), f = -24, o = 14 },
	Paupiere_G_B = { c = Vector3.new(-0.1204, 0.5085, -0.0387), a = Vector3.new(0.4508, -0.1851, 0.8732), f = -26, o = 19 },
	Paupiere_D_H = { c = Vector3.new(0.1204, 0.5085, -0.0387), a = Vector3.new(-0.4508, -0.1851, 0.8732), f = -24, o = 14 },
	Paupiere_D_B = { c = Vector3.new(0.1204, 0.5085, -0.0387), a = Vector3.new(0.4508, 0.1851, -0.8732), f = -26, o = 19 },
}
local REGARD = 0.0154
-- l'œil regarde vers l'arrière et le côté : l'iris glisse dans SON plan (r = vers le coin arrière, h = vers le haut)
local PLAN_OEIL = {
	G = { r = Vector3.new(0.4508, -0.1851, 0.8732), h = Vector3.new(0.3011, 0.9525, 0.0465) },
	D = { r = Vector3.new(-0.4508, -0.1851, 0.8732), h = Vector3.new(-0.3011, 0.9525, 0.0465) },
}

---------------------------------------------------------------------------
-- MOMENTS (s depuis le début du geste ; recharge : fractions des 2 s) = docs/reckoning/CONTRAT_SONS.md
---------------------------------------------------------------------------
local SORTIE = { plateaux = { 0.30, 0.36 }, oeil = { 0.54, 0.70 } }
local RECH = { ejection = 0.18, cache = 0.325, chargement = 0.40, pas = 0.05, glisse = 0.03, ferme = 0.68, aplomb = 0.75, pret = 0.94 }
local INSP = { duree = 4.2, balance = 0.55, oeil = { 1.40, 1.70 }, lame = { 2.50, 2.90 }, maillet = { 3.20, 3.38 }, clos = { 3.60, 3.80 } }
local ATT_BALANCE = { penche = 0.30, bute = 0.85, repart = 1.30, aplomb = 1.75 }
local ATT_OEIL = { ouvre = 0.25, regards = { 0.60, 1.05, 1.50 }, clot = 2.05 }
-- selon les kills de la vie : ouverture de l'œil (0 clos, 0,5 pose du modèle, 1 grand ouvert), balance (degrés, vers la faute)
local OUVERTURE = { [0] = 0, 0.24, 0.42, 0.60, 0.80, 1 }
local PENCHE = { [0] = 0, 2.5, 5, 8, 11, 15 }

M.SORTIE, M.INSPECT = "sortieReckoning", "inspectionReckoning"
M.ATTENTES = { "attenteReckBalance", "attenteReckOeil" }

---------------------------------------------------------------------------
-- GESTES DES MAINS (format de ClientJeu : { moment 0..1, x, y, z, tangage, lacet, roulis [, courbe] })
---------------------------------------------------------------------------
M.GESTES = {
	-- SORTIE (0,85 s) : on tire l'arme « du fourreau » comme un glaive, de la gauche vers la droite, à plat ; elle s'arrête
	-- NET en main (0,40 s), lourde ; le maillet s'arme (0,50 s), l'Œil s'ouvre (0,54 -> 0,70 s)
	sortieReckoning = {
		duree = 0.85, bloque = 0.40, cale = 0.47, chien = 0.588,
		droite = {
			{ 0.00, -0.62, -1.40, 0.30, 0.05, 1.45, 0.30, "vif" },      -- au fourreau, sous l'écran, canon vers la gauche
			{ 0.20, -0.44, -0.44, 0.06, 0.04, 1.22, 0.22 },             -- la lame glisse
			{ 0.35, -0.13, 0.03, -0.07, 0.05, 0.52, 0.10, "lent" },     -- grand arc à plat
			{ 0.47, 0.015, -0.034, 0.030, -0.050, -0.03, -0.02, "vif" }, -- arrêt net (0,40 s), tout le poids dans la main
			{ 0.60, 0.00, 0.008, 0.00, 0.012, 0.00, 0.00, "tenu" },
			{ 0.80, 0, 0, 0, 0, 0, 0 },
			{ 1.00, 0, 0, 0, 0, 0, 0 },
		},
		camera = {
			{ 0.00, 0, 0, 0, 0, 0, 0 },
			{ 0.34, 0, 0, 0, 0.003, 0.005, 0.003 },
			{ 0.48, 0, 0, 0, -0.010, -0.002, 0, "vif" },
			{ 0.72, 0, 0, 0, 0, 0, 0, "tenu" },
			{ 1.00, 0, 0, 0, 0, 0, 0 },
		},
	},
	-- INSPECTION (T, 4,20 s) : on présente la balance, elle oscille et s'apaise (0,55 -> 1,30) ; on approche l'Œil, il s'ouvre
	-- en grand (1,40 -> 1,70) et nous fixe ; on tourne l'arme (2,05 -> 2,40), la lumière court le long de la lame (2,50 ->
	-- 2,90) ; deux petits coups de maillet (3,20 et 3,38), l'Œil se ferme (3,60), calée en main (3,95).
	inspectionReckoning = {
		duree = 4.2,
		barillet = { debut = 0, fin = 1, tours = 0 },
		droite = {
			{ 0.000, 0, 0, 0, 0, 0, 0, "vif" },
			{ 0.107, 0.06, 0.24, -0.42, 0.10, 0.62, -0.05 },             -- la balance devant soi
			{ 0.131, 0.06, 0.225, -0.42, 0.08, 0.60, 0.07, "tenu" },     -- on la fait pencher
			{ 0.310, 0.06, 0.235, -0.42, 0.09, 0.64, -0.02, "tenu" },
			{ 0.350, 0.12, 0.24, -0.36, 0.08, 1.20, -0.14, "vif" },      -- on approche l'Œil
			{ 0.480, 0.12, 0.245, -0.34, 0.09, 1.28, -0.16, "tenu" },    -- il nous fixe
			{ 0.571, -0.28, 0.20, -0.34, 0.06, -0.78, 0.06 },            -- on tourne : la lame sur toute sa longueur
			{ 0.690, -0.28, 0.215, -0.34, 0.10, -0.82, 0.08, "tenu" },
			{ 0.745, -0.06, 0.16, -0.28, 0.22, -0.20, 0.02 },            -- canon relevé, face à la salle
			{ 0.762, -0.06, 0.130, -0.28, 0.13, -0.20, 0.02, "vif" },    -- 1er coup de maillet (3,20 s)
			{ 0.792, -0.05, 0.155, -0.27, 0.20, -0.18, 0.02, "lent" },
			{ 0.805, -0.05, 0.118, -0.27, 0.10, -0.18, 0.02, "vif" },    -- 2e coup (3,38 s)
			{ 0.860, -0.04, 0.12, -0.22, 0.12, -0.12, 0.01, "tenu" },
			{ 0.940, 0, -0.020, 0.016, -0.028, 0, 0, "vif" },           -- calée en main (3,95 s)
			{ 0.970, 0, 0.003, 0, 0.005, 0, 0 },
			{ 1.000, 0, 0, 0, 0, 0, 0 },
		},
	},
	-- ATTENTE « LA PESÉE » (2,20 s) : on incline l'arme, la balance penche et bute (0,85 s), repart de l'autre côté (1,30 s),
	-- retrouve son aplomb (1,75 s)
	attenteReckBalance = {
		duree = 2.2, bloque = 0, annulable = true,
		droite = {
			{ 0.00, 0, 0, 0, 0, 0, 0, "tenu" },
			{ 0.14, -0.02, 0.05, 0.02, 0.05, 0.10, 0.02 },
			{ 0.36, -0.05, 0.05, 0.02, 0.05, 0.14, 0.30, "tenu" },
			{ 0.55, -0.04, 0.05, 0.02, 0.05, 0.14, 0.24, "tenu" },
			{ 0.72, 0.00, 0.05, 0.02, 0.05, 0.08, -0.16, "tenu" },
			{ 0.85, 0.00, 0.03, 0.01, 0.03, 0.04, -0.02 },
			{ 1.00, 0, 0, 0, 0, 0, 0 },
		},
	},
	-- ATTENTE « L'ŒIL » (2,40 s) : on ne bouge presque pas ; il s'entrouvre, regarde à gauche, à droite, puis VERS NOUS, et
	-- se referme
	attenteReckOeil = {
		duree = 2.4, bloque = 0, annulable = true,
		droite = {
			{ 0.00, 0, 0, 0, 0, 0, 0, "tenu" },
			{ 0.16, 0.00, 0.035, 0.03, 0.03, 0.20, -0.06, "tenu" },
			{ 0.60, 0.00, 0.040, 0.03, 0.035, 0.24, -0.07, "tenu" },
			{ 0.68, 0.01, 0.045, 0.05, 0.04, 0.36, -0.10, "tenu" },     -- (il se tourne vers nous)
			{ 0.84, 0.01, 0.040, 0.05, 0.035, 0.36, -0.10, "tenu" },
			{ 1.00, 0, 0, 0, 0, 0, 0 },
		},
	},
}

---------------------------------------------------------------------------
-- PRÉPARATION D'UNE VUE
---------------------------------------------------------------------------
local function neon(p, couleur)
	p.Material = Enum.Material.Neon
	p.Color = couleur
end
local function preparer(info, vue, etat)
	local w = {
		pistes = {}, faits = {}, paupieres = {}, iris = {}, pupilles = {}, lames = {}, barillet = {}, detente = {}, chien = {},
		angle = 0, killT = -99, killRang = 0, ouv = nil, penche = 0, vPenche = 0,
		regard = Vector2.zero, cible = Vector2.zero, prochain = 0, cligne = os.clock() + hasard(3, 6),
	}
	local attr = vue.attributs or {}
	local function v3(x, secours) return (typeof(x) == "Vector3") and x or secours end
	for nom, piece in pairs(info.pieces) do
		if piece.p then
			if PAUPIERES[nom] then
				table.insert(w.paupieres, { nom = nom, d = PAUPIERES[nom] })
			elseif string.sub(nom, 1, 5) == "Iris_" then
				neon(piece.p, ETEINT)
				table.insert(w.iris, { nom = nom, p = piece.p })
			elseif string.sub(nom, 1, 8) == "Pupille_" then
				table.insert(w.pupilles, { nom = nom, p = piece.p, taille = piece.p.Size, k = 1, centre = piece.o.Position })
			elseif string.sub(nom, 1, 11) == "Lueur_Lame_" then
				neon(piece.p, ETEINT)
				w.lames[tonumber(string.sub(nom, 12)) or 1] = piece.p
			elseif nom == "Lueur_Fissure" then
				neon(piece.p, Color3.fromRGB(255, 168, 56)) -- (or en fusion : en blanc, les fissures faisaient des griffures)
				piece.p.Transparency = 1
				w.fissure = piece.p
			elseif string.sub(nom, 1, 8) == "Barillet" then
				table.insert(w.barillet, nom)
			elseif string.sub(nom, 1, 7) == "Detente" then
				table.insert(w.detente, nom)
			elseif string.sub(nom, 1, 5) == "Chien" then
				table.insert(w.chien, nom)
			end
		end
	end
	local centre = etat.centre
	w.cartouches = centre and O.chambres(info, centre, "Barillet_Cartouche_") or nil
	w.sceaux = centre and O.chambres(info, centre, "Barillet_Sceau_") or nil
	if w.cartouches then vue.cartouchesModele = true end -- (ClientJeu : pas de douilles « génériques » en plus)
	if typeof(attr.AxeFleau) == "Vector3" and info.pieces.Fleau then
		w.axeFleau = attr.AxeFleau
		w.plateaux = {}
		for _, c in ipairs({ "G", "D" }) do
			local axe = attr["AxePlateau_" .. c]
			if typeof(axe) == "Vector3" and info.pieces["Plateau_" .. c] then
				table.insert(w.plateaux, { nom = "Plateau_" .. c, axe = axe, x = 0, z = 0, vx = 0, vz = 0 })
			end
		end
	end
	w.oeilG = v3(attr.AxeOeil_G, Vector3.new(-0.2, 0.55, 0.2))

	local bout = Vector3.new(0, 0.6, -2.3)
	local aB, ech = O.repere(info, "ReckBout", bout)
	if aB then
		if vue.bout then aB.Position = vue.bout.Position end
		local e = ech
		local aO = O.repere(info, "ReckOeil", w.oeilG + Vector3.new(-0.10, 0, 0))
		local aS = O.repere(info, "ReckSceau", (centre or Vector3.new(0, 0.5, -0.4)) + Vector3.new(-0.05, 0.22, 0))
		local aL = O.repere(info, "ReckLame", bout + Vector3.new(0, -0.25, 0.7))
		-- cire qui se brise
		w.eCire = O.emetteur(aS, {
			Texture = IMG.cire, Color = TEINTE.cire, LightEmission = 0, Lifetime = nombre(0.30, 0.6), Speed = nombre(1.6 * e, 4.2 * e), SpreadAngle = Vector2.new(48, 48),
			EmissionDirection = Enum.NormalId.Top, Acceleration = Vector3.new(0, -11 * e, 0), Rotation = nombre(0, 360), RotSpeed = nombre(-420, 420),
			Size = suite(0, 0.10 * e, 0.8, 0.09 * e, 1, 0), Transparency = suite(0, 0, 0.8, 0, 1, 1),
		})
		-- poussière de marbre (douilles)
		w.ePoussiere = O.emetteur(aS, {
			Texture = "rbxasset://textures/particles/smoke_main.dds", Color = ColorSequence.new(Color3.fromRGB(206, 206, 216)), LightEmission = 0,
			Lifetime = nombre(0.4, 0.8), Speed = nombre(0.4 * e, 1.3 * e), SpreadAngle = Vector2.new(180, 180), Acceleration = Vector3.new(0, -2.4 * e, 0),
			Drag = 2, Rotation = nombre(0, 360), RotSpeed = nombre(-60, 60),
			Size = suite(0, 0.10 * e, 1, 0.36 * e), Transparency = suite(0, 0.35, 0.5, 0.65, 1, 1),
		})
		-- feuilles d'or qui montent (kill, 5 kills et plus)
		local function feuilles(a, vie, vit)
			return O.emetteur(a, {
				Texture = IMG.feuille, Color = TEINTE.feuille, LightEmission = 0.15, Lifetime = nombre(vie[1], vie[2]), Speed = nombre(vit[1] * e, vit[2] * e),
				SpreadAngle = Vector2.new(50, 50), EmissionDirection = Enum.NormalId.Top, Acceleration = Vector3.new(0, 1.1 * e, 0), Drag = 1.8,
				Rotation = nombre(0, 360), RotSpeed = nombre(-170, 170),
				Size = suite(0, 0.02 * e, 0.2, 0.12 * e, 0.8, 0.10 * e, 1, 0), Transparency = suite(0, 0.1, 0.8, 0.15, 1, 1),
			})
		end
		w.eFeuilles = feuilles(aO, { 0.7, 1.2 }, { 0.8, 2.4 })
		w.eLame = feuilles(aL, { 0.8, 1.4 }, { 0.3, 0.9 })
		w.eRegard = O.emetteur(aO, {
			Texture = IMG.lueur, Color = ColorSequence.new(LUMIERE), LightEmission = 0.6, Lifetime = nombre(0.35, 0.35), Speed = nombre(0, 0),
			LockedToPart = true, ZOffset = 0.05,
			Size = suite(0, 0.15 * e, 0.3, 0.75 * e, 1, 0.95 * e), Transparency = suite(0, 0.35, 0.4, 0.55, 1, 1),
		})
		w.eChoc = O.emetteur(aS, {
			Texture = IMG.choc, Color = ColorSequence.new(OR), LightEmission = 0.4, Lifetime = nombre(0.28, 0.28), Speed = nombre(0, 0),
			LockedToPart = true, Size = suite(0, 0.10 * e, 1, 1.0 * e), Transparency = suite(0, 0.2, 0.5, 0.5, 1, 1),
		})
	end
	info.premium = w
	return w
end

function M.nettoyer(info)
	local w = info and info.premium
	if not w then return end
	for _, cle in ipairs({ "recharge", "inspect", "sortie", "attenteBalance", "attenteOeil" }) do B.arreter(w, cle) end
end

-- KILL : l'œil s'écarquille, la balance tombe d'un cran, la lame flambe
function M.kill(info, rang)
	local w = info and info.premium
	if not w then return end
	w.killT = os.clock()
	w.killRang = math.max(1, math.floor(tonumber(rang) or 1))
	w.vPenche += math.rad(70 + 30 * math.min(w.killRang, 5))
end

---------------------------------------------------------------------------
-- L'ŒIL
---------------------------------------------------------------------------
local function oeil(w, etat, t, dt, ti, ex)
	local serie = math.clamp(math.floor(tonumber(etat.serie) or 0), 0, 5)
	local cible = OUVERTURE[serie]
	w.ouv = w.ouv and (w.ouv + (cible - w.ouv) * (1 - math.exp(-dt * 8))) or cible
	local x = w.ouv + 0.35 * pic(t - w.killT, 0.05, 0.55)
	local vise = nil -- regard imposé par un geste
	local s = etat.sortie and (t - etat.sortie) or 99
	if s < 0.9 then
		-- à la sortie il s'ouvre pour voir qui le tient, puis revient à l'ouverture de la série
		x = math.max(x, 0.55 * (1 - doux(seg(s, 0.80, 0.90)))) * outBack(seg(s, SORTIE.oeil[1], SORTIE.oeil[2]), 1.3)
	elseif s < 1.5 then
		x = math.max(x, 0)
	end
	if ti then
		local o = outBack(seg(ti, INSP.oeil[1], INSP.oeil[2]), 1.2) * (1 - doux(seg(ti, INSP.clos[1], INSP.clos[2])))
		x = x + (1 - x) * o
		if ti < INSP.lame[1] then vise = Vector2.new(0.35, 0.05) end
		if ti > INSP.clos[1] then x = x * (1 - cloche(ti, INSP.clos[1], INSP.clos[2] + 0.12)) end
	end
	if etat.geste == "attenteReckOeil" and etat.gesteDebut then
		local g = t - etat.gesteDebut
		local R = ATT_OEIL.regards
		x = x + (math.max(x, 0.78) - x) * doux(seg(g, ATT_OEIL.ouvre, ATT_OEIL.ouvre + 0.18)) * (1 - doux(seg(g, ATT_OEIL.clot - 0.04, ATT_OEIL.clot + 0.03)))
		vise = (g >= R[3] and Vector2.new(0.9, 0.35)) or (g >= R[2] and Vector2.new(0.8, -0.1)) or (g >= R[1] and Vector2.new(-1, 0)) or Vector2.zero
	end
	if etat.recharge then
		local p = (t - etat.recharge) / (etat.rechargeDuree or 2)
		x = x * (1 - 0.6 * cloche(p, 0.02, 0.36)) -- il plisse pendant qu'on vide le barillet
	end
	-- il cligne (jamais quand un geste le commande)
	if not vise and t > w.cligne then
		w.cligneT, w.cligne = t, t + hasard(3, 7)
	end
	if w.cligneT and not vise then x = x * (1 - cloche(t, w.cligneT, w.cligneT + 0.15)) end
	x = math.clamp(x, 0, 1.04)
	-- regard : calme à petite série ; à 5 et plus il cherche sans cesse
	if vise then
		w.cible = vise
	elseif t > w.prochain then
		w.prochain = t + (serie >= 5 and hasard(0.35, 0.9) or hasard(1.2, 2.8))
		w.cible = math.random() < 0.35 and Vector2.zero or Vector2.new(hasard(-1, 1), hasard(-0.4, 0.4))
	end
	w.regard = w.regard:Lerp(w.cible, 1 - math.exp(-dt * 26))
	local glisse = {}
	for c, p in pairs(PLAN_OEIL) do glisse[c] = CFrame.new(p.r * (w.regard.X * REGARD) + p.h * (w.regard.Y * REGARD * 0.6)) end
	for _, i in ipairs(w.iris) do ex[i.nom] = glisse[string.sub(i.nom, -1)] or glisse.G end
	-- pupille : elle se resserre au tir et à 5 kills
	local k = 1 - 0.22 * (serie / 5) - 0.25 * pic(t - (etat.tir or -99), 0.02, 0.35) + 0.12 * pic(t - w.killT, 0.05, 0.5)
	for _, p in ipairs(w.pupilles) do
		ex[p.nom] = glisse[string.sub(p.nom, -1)] or glisse.G
		if math.abs(p.k - k) > 0.02 then
			p.k = k
			p.p.Size = p.taille * k
		end
	end
	for _, pa in ipairs(w.paupieres) do
		local d = pa.d
		local a = x < 0.5 and d.f * (1 - x * 2) or d.o * (x * 2 - 1)
		ex[pa.nom] = autour(d.c, CFrame.fromAxisAngle(d.a, math.rad(a)))
	end
	return x, serie
end

---------------------------------------------------------------------------
-- LA BALANCE : fléau à ressort, plateaux qui restent d'aplomb (vraie verticale du monde) et se balancent
---------------------------------------------------------------------------
local function balance(info, w, etat, t, dt, ti, ex)
	if not w.axeFleau then return end
	local serie = math.clamp(math.floor(tonumber(etat.serie) or 0), 0, 5)
	local cam = workspace.CurrentCamera.CFrame
	local poignee = info.pieces.Handle
	local monde = cam.Rotation * (poignee and poignee.dernier and poignee.dernier.Rotation or CFrame.identity)
	-- la verticale vue de l'arme : fait pencher le fléau (il cherche l'horizontale) et pendre les plateaux
	local bas = monde:VectorToObjectSpace(Vector3.new(0, -1, 0))
	local roulis = math.clamp(math.atan2(bas.X, math.max(-bas.Y, 0.2)), -0.26, 0.26)
	local prec = w.mondePrec or monde
	w.mondePrec = monde
	local d = prec:ToObjectSpace(monde).LookVector / math.max(dt, 1 / 240)
	local pousseX, pousseZ = math.clamp(d.X, -5, 5), math.clamp(d.Y, -5, 5)

	local cible = math.rad(PENCHE[serie]) + 0.75 * roulis
	if ti then cible += 0.24 * math.exp(-math.max(ti - INSP.balance, 0) * 2.4) * math.cos((ti - INSP.balance) * 8.4) * seg(ti, 0.40, INSP.balance) * (1 - seg(ti, 1.3, 1.5)) end
	if etat.geste == "attenteReckBalance" and etat.gesteDebut then
		local g, A = t - etat.gesteDebut, ATT_BALANCE
		cible = (g >= A.aplomb and cible * 0.2) or (g >= A.repart and -0.22) or (g >= A.penche and 0.28) or cible
	end
	local s = etat.sortie and (t - etat.sortie) or 99
	if s < 0.6 then
		for i, m in ipairs(SORTIE.plateaux) do
			if s >= m and unique(w, "plateau" .. i, etat.sortie) then w.vPenche += (i == 1 and 5 or -4) end
		end
	end
	if unique(w, "penchTir", (etat.tir or 0) > 0 and etat.tir or nil) then w.vPenche -= 3.4 end
	if etat.recharge then
		local p = (t - etat.recharge) / (etat.rechargeDuree or 2)
		if p >= RECH.aplomb and p < 0.9 and unique(w, "aplomb", etat.recharge) then w.vPenche += 5 end
	end
	w.vPenche += (-(w.penche - cible) * 95 - w.vPenche * 6.5 - pousseX * 1.6) * dt
	w.penche = math.clamp(w.penche + w.vPenche * dt, -0.28, 0.28)
	local cf = autour(w.axeFleau, CFrame.Angles(0, 0, w.penche))
	ex.Fleau = cf
	for i, pl in ipairs(w.plateaux) do
		local cx, cz = math.clamp(bas.X / math.max(-bas.Y, 0.35), -0.45, 0.45), math.clamp(bas.Z / math.max(-bas.Y, 0.35), -0.45, 0.45)
		pl.vx += (-(pl.x - cx) * 70 - pl.vx * 3.6 + pousseX * 3.2 + w.vPenche * (i == 1 and 0.9 or -0.9)) * dt
		pl.vz += (-(pl.z - cz) * 70 - pl.vz * 3.6 - pousseZ * 3.2) * dt
		pl.x, pl.z = math.clamp(pl.x + pl.vx * dt, -0.46, 0.46), math.clamp(pl.z + pl.vz * dt, -0.46, 0.46)
		local crochet = cf * pl.axe
		ex[pl.nom] = CFrame.new(crochet - pl.axe) * autour(pl.axe, CFrame.Angles(-math.atan(pl.z), 0, math.atan(pl.x)))
	end
end

---------------------------------------------------------------------------
-- LES 6 SCEAUX : brisé avec sa cartouche ; réapposés un par un à la recharge (coup de cachet)
---------------------------------------------------------------------------
local function sceaux(w, etat, t, cfBar, ex)
	local duree = etat.rechargeDuree or 2
	local p = etat.recharge and math.clamp((t - etat.recharge) / duree, 0, 1) or nil
	for k = 0, 5 do
		local ch = w.sceaux[k]
		local tiree, rang = O.tiree(w, etat, k)
		local tr, decal = tiree and 1 or 0, 0
		if p and p >= RECH.ejection then
			local pose = RECH.chargement + rang * RECH.pas
			tr = p < pose - RECH.glisse and 1 or 0
			if tr == 0 and p < pose then decal = ch.r * 1.5 * (1 - in2(seg(p, pose - RECH.glisse, pose))) end
		end
		if ch.piece.p.Transparency ~= tr then ch.piece.p.Transparency = tr end
		if decal > 0 then ex[ch.piece.nom] = cfBar * CFrame.new(ch.radial * decal) end
	end
end
-- les douilles tombent en poussière de marbre
local function sortieDouille(ch, k, tau)
	tau -= ((k * 5) % 6) * 0.010
	if tau <= 0 then return nil, nil, 0 end
	local libre = math.max(tau - 0.05, 0)
	return Vector3.new(0, -4 * libre * libre, ch.r * 1.3 * math.min(tau / 0.05, 1) + 1.4 * libre), nil, math.clamp((libre - 0.05) / 0.10, 0, 1)
end

---------------------------------------------------------------------------
-- CHAQUE IMAGE : décalage de chaque pièce (repère de l'outil)
---------------------------------------------------------------------------
function M.offsets(info, vue, etat, t)
	local w = info.premium or preparer(info, vue, etat)
	local vol = etat.volume or 0.8
	local dt = math.clamp(t - (w.tPrec or t), 0, 0.05)
	w.tPrec = t
	M.enVisee = (etat.ads or 0) > 0.5
	local ex = {}
	local s = etat.sortie and (t - etat.sortie) or 99
	local dtTir = t - (etat.tir or -99)

	if s >= 0 and s < 0.7 and unique(w, "sortie", etat.sortie) then B.anim(w, "sortie", vol, 1, 1.8) end
	if s >= SORTIE.oeil[2] - 0.04 and s < 0.95 and unique(w, "regard", etat.sortie) then emettre(w.eRegard, 1) end

	-- tir : détonation + maillet + mécanique ; un sceau se brise
	if dtTir >= 0 and dtTir < 0.3 and unique(w, "tir", etat.tir) then
		if not Tirs.jouer("Reckoning", vol) then -- son tir à lui ; sinon (pas encore chargé) l'ancien
			if B.pret(M.SONS.tir) then B.jouer(M.SONS.tir, VOL.tir * vol, 0.90 + math.random() * 0.03, 2) end
			if B.pret(M.SONS.tirCouche) then B.jouer(M.SONS.tirCouche, VOL.tirCouche * vol, 1, 1.5) end
		end
		if B.pret(M.SONS.tirMeca) then B.jouer(M.SONS.tirMeca, VOL.tirMeca * vol, 1, 1) end
		emettre(w.eCire, M.enVisee and 3 or 6)
	end

	-- recharge
	if etat.recharge then
		local duree = etat.rechargeDuree or 2
		local p = (t - etat.recharge) / duree
		if p >= 0 and p < 1 and unique(w, "recharge", etat.recharge) then B.anim(w, "recharge", vol, 2 / duree, duree + 0.8) end
		if p >= RECH.ejection and p < RECH.cache and unique(w, "douilles", etat.recharge) then
			emettre(w.ePoussiere, 12)
			emettre(w.eCire, 5)
		end
		for j = 0, 5 do
			local c = RECH.chargement + j * RECH.pas
			if p >= c and p < c + 0.04 and unique(w, "cachet" .. j, etat.recharge) then emettre(w.eChoc, 1) end
		end
		if p >= RECH.pret and p < 1 and unique(w, "pret", etat.recharge) then emettre(w.eRegard, 1) end
	elseif w.faits.recharge then
		w.faits.recharge = nil
		B.arreter(w, "recharge")
	end

	-- inspection
	local ti = etat.inspect and (t - etat.inspect) * (INSP.duree / (etat.inspectDuree or INSP.duree)) or nil
	if ti then
		local duree = etat.inspectDuree or INSP.duree
		if ti >= 0 and unique(w, "inspect", etat.inspect) then B.anim(w, "inspect", vol, INSP.duree / duree, duree + 0.8) end
		if ti >= INSP.oeil[2] and ti < INSP.oeil[2] + 0.2 and unique(w, "regardInsp", etat.inspect) then emettre(w.eRegard, 1) end
	elseif w.faits.inspect then
		w.faits.inspect = nil
		B.arreter(w, "inspect")
	end

	-- attentes
	local geste = etat.gesteDebut and etat.geste or nil
	local cle = (geste == "attenteReckBalance" and "attenteBalance") or (geste == "attenteReckOeil" and "attenteOeil") or nil
	if cle and unique(w, "attente", etat.gesteDebut) then
		if w.attente then B.arreter(w, w.attente) end
		w.attente = cle
		B.anim(w, cle, vol, 1, 3.2)
	elseif not cle and w.attente then
		B.arreter(w, w.attente, 0.12)
		w.attente = nil
	end

	-- kill
	if w.killT > 0 and unique(w, "kill", w.killT) then
		emettre(w.eRegard, 1)
		emettre(w.eFeuilles, 3 + 2 * math.min(w.killRang, 5))
		if w.killRang >= 4 then emettre(w.eCire, 8) end
	end

	local ouvert, serie = oeil(w, etat, t, dt, ti, ex)
	balance(info, w, etat, t, dt, ti, ex)
	regler(w.eLame, serie >= 5 and not M.enVisee and 5 or 0)

	-- lumière de l'iris, de la lame (elle court vers la pointe au tir et à l'inspection) et des fissures
	local flambe = pic(t - w.killT, 0.05, 0.7)
	local bat = 0.06 * math.sin(t * 2.1)
	local fi = math.clamp(0.25 * ouvert + 0.12 * serie + bat + 0.8 * flambe + 0.4 * pic(dtTir, 0.02, 0.2), 0, 1)
	-- (ambre profond : en blanc, le néon mangeait la pupille ; il ne blanchit qu'un instant, au kill et au tir)
	local ci = ETEINT:Lerp(IRIS, math.min(fi * 1.3, 1)):Lerp(LUMIERE, 0.55 * flambe + 0.35 * pic(dtTir, 0.02, 0.2))
	for _, i in ipairs(w.iris) do i.p.Color = ci end
	for i, p in pairs(w.lames) do
		local f = serie >= i and (0.62 + 0.08 * math.sin(t * 2.6 - i * 0.8)) or 0.05
		if serie >= 5 then f += 0.22 end
		f += 0.9 * pic(dtTir - 0.014 * i, 0.012, 0.16) + 0.6 * flambe
		if ti then
			local d = INSP.lame[1] + (i - 1) * 0.10
			f = math.max(f, seg(ti, d, d + 0.12) * (1 - 0.8 * seg(ti, 3.0, 3.5)))
		end
		f = math.clamp(f, 0, 1)
		p.Color = ETEINT:Lerp(LUMIERE, math.min(f * 1.4, 1)):Lerp(LUMIERE_VIVE, math.max(0, f - 0.65) * 2)
	end
	if w.fissure then
		local f = (serie >= 5 and 0.85 + 0.15 * math.sin(t * 3.1)) or (serie == 4 and 0.5) or 0
		local tr = 1 - math.clamp(f + 0.6 * flambe, 0, 1)
		if math.abs(w.fissure.Transparency - tr) > 0.02 then w.fissure.Transparency = tr end
	end

	-- maillet : deux petits coups à l'inspection
	if ti and vue.axeChien then
		local a = 0
		for _, m in ipairs(INSP.maillet) do a = math.max(a, doux(seg(ti, m - 0.13, m - 0.05)) * (1 - seg(ti, m - 0.03, m))) end
		if a > 0 then
			local cf = autour(vue.axeChien, CFrame.Angles(math.rad(30) * a, 0, 0))
			for _, nom in ipairs(w.chien) do ex[nom] = cf end
		end
	end

	-- barillet, douilles, sceaux, détente
	local C = etat.centre
	if C then
		local cfBar = autour(C, CFrame.Angles(0, 0, O.barillet(w, etat, t)))
		for _, nom in ipairs(w.barillet) do ex[nom] = cfBar end
		if w.cartouches then O.cartouches(w, etat, t, cfBar, ex, RECH, sortieDouille) end
		if w.sceaux then sceaux(w, etat, t, cfBar, ex) end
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
--   0,10-0,32  l'arme se dresse comme un glaive : les douilles tombent en poussière de marbre (0,36 s)
--   0,34-0,67  elle se couche devant nous, le pourtour du barillet en vue : 6 sceaux apposés un par un (0,80 ... 1,30 s),
--              un coup de cachet sec à chacun, de plus en plus appuyé
--   0,68       le barillet se referme (1,36 s)
--   0,75-0,87  l'arme à plat, immobile : la balance retrouve son aplomb
--   0,90       maillet armé ; 0,94 l'Œil luit : prêt
---------------------------------------------------------------------------
function M.recharge(p)
	local ouvre = outBack(seg(p, 0.00, 0.08), 0.8) * (1 - doux(seg(p, 0.67, 0.73)))
	local dresse = doux(seg(p, 0.09, 0.17)) * (1 - doux(seg(p, 0.29, 0.38)))
	local couche = doux(seg(p, 0.32, 0.40)) * (1 - doux(seg(p, 0.65, 0.71)))
	local cachet = 0
	for j = 0, 5 do
		local c = RECH.chargement + j * RECH.pas
		cachet += (0.7 + 0.1 * j) * in2(seg(p, c - 0.022, c)) * (1 - doux(seg(p, c, c + 0.024)))
	end
	local ferme = cloche(p, 0.665, 0.725)
	local plat = doux(seg(p, 0.71, 0.76)) * (1 - doux(seg(p, 0.87, 0.95)))
	local chien = cloche(p, 0.885, 0.915)
	local x = -0.16 * ouvre + 0.02 * dresse - 0.02 * couche + 0.12 * ferme - 0.05 * plat
	local y = 0.05 * ouvre + 0.17 * dresse + 0.02 * couche - 0.024 * cachet + 0.02 * ferme + 0.09 * plat
	local z = 0.06 * ouvre + 0.04 * dresse + 0.10 * couche - 0.012 * cachet - 0.12 * plat
	local rx = 0.12 * ouvre + 0.98 * dresse - 0.10 * couche - 0.055 * cachet + 0.04 * ferme + 0.04 * plat - 0.05 * chien
	local ry = 0.14 * ouvre + 0.04 * dresse + 0.42 * couche - 0.12 * ferme + 0.12 * plat
	local rz = 0.72 * ouvre - 0.20 * dresse - 0.16 * couche + 0.02 * cachet - 0.55 * ferme
	local bascule = outBack(seg(p, 0.03, 0.10), 1.1) * (1 - seg(p, RECH.ferme, RECH.ferme + 0.035))
	return CFrame.new(x, y, z) * CFrame.Angles(rx, ry, rz), bascule, 0
end

---------------------------------------------------------------------------
-- TIR : éclair blanc-or en losange, onde fine, deux ou trois éclats de cire ; tout a disparu en 0,2 s
---------------------------------------------------------------------------
function M.tir(position, direction, echelle, parent)
	local k = echelle or 1
	local vise = k < 1 and M.enVisee
	local dir = (typeof(direction) == "Vector3" and direction.Magnitude > 1e-3) and direction.Unit or Vector3.zAxis
	local p = O.hote(CFrame.lookAt(position, position + dir), Vector3.one * 0.05, parent or workspace)
	p.Name = "ReckoningTir"
	local g = vise and 0.55 or 1
	O.emetteur(p, {
		Texture = IMG.eclair, Color = TEINTE.eclair, LightEmission = 0.5, Lifetime = nombre(0.07, 0.09), Speed = nombre(0.5 * k, 0.5 * k),
		EmissionDirection = Enum.NormalId.Front, Rotation = nombre(-12, 12),
		Size = suite(0, 0.8 * k * g, 0.3, 1.45 * k * g, 1, 1.6 * k * g), Transparency = suite(0, 0, 0.4, 0.3, 1, 1), -- (la cible reste visible)
	}):Emit(1)
	O.emetteur(p, {
		Texture = IMG.choc, Color = ColorSequence.new(LUMIERE_VIVE, OR), LightEmission = 0.4, Lifetime = nombre(0.14, 0.14),
		Speed = nombre(5 * k, 5 * k), EmissionDirection = Enum.NormalId.Front,
		Size = suite(0, 0.2 * k * g, 1, 1.6 * k * g), Transparency = suite(0, 0.2, 0.5, 0.5, 1, 1),
	}):Emit(1)
	O.emetteur(p, {
		Texture = IMG.lueur, Color = ColorSequence.new(LUMIERE_VIVE, OR), LightEmission = 0.6, Lifetime = nombre(0.10, 0.20),
		Speed = nombre(16 * k, 34 * k), EmissionDirection = Enum.NormalId.Front, SpreadAngle = Vector2.new(9, 9), Drag = 4,
		Size = suite(0, 0.22 * k, 1, 0.05 * k), Transparency = suite(0, 0, 0.7, 0.2, 1, 1),
	}):Emit(vise and 4 or 8)
	O.emetteur(p, {
		Texture = IMG.cire, Color = TEINTE.cire, LightEmission = 0, Lifetime = nombre(0.15, 0.22), Speed = nombre(7 * k, 14 * k),
		EmissionDirection = Enum.NormalId.Front, SpreadAngle = Vector2.new(34, 34), Rotation = nombre(0, 360), RotSpeed = nombre(-500, 500),
		Size = suite(0, 0.16 * k, 1, 0.10 * k), Transparency = suite(0, 0, 0.7, 0, 1, 1),
	}):Emit(vise and 1 or 3)
	local l = O.lumiere(p, LUMIERE, 11 * math.max(k, 0.4))
	l.Brightness = 3.4
	TweenService:Create(l, TweenInfo.new(0.11), { Brightness = 0 }):Play()
	Debris:AddItem(p, 0.5)
end
-- tir d'un AUTRE joueur : le coup de maillet en 3D au bout de son canon
function M.tirDistant(position, volume)
	return B.distant("tirCouche", position, 0.55 * (volume or 0.8))
end

return M
