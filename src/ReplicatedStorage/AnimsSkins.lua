--[[
	SIX SHOTS — animations propres aux skins 3D (ModuleScript dans ReplicatedStorage, nommé « AnimsSkins »).
	Appelé chaque image par ClientJeu (vue de l'arme) : renvoie, pour certaines pièces (par leur nom),
	une transformation à ajouter, exprimée dans le repère de l'outil (prise = origine, X droite, Y haut, Z arrière).
	ClientJeu fait :  a = W [* chien] [* barillet] * extras[nom]  puis  rel = a * piece.o

	Skins supportés :
	  1. Sheriff GAIA (Wing_Left / Wing_Right, Barillet_Neon_CrystalCore / Shards, Trigger)
	  2. Sheriff RGX HYPERCORE PRIME (Aile_Gauche / Aile_Droite gullwing vitrées, Shroud_Haut / Shroud_Bas
	     cinétiques, Barillet_Cylinder / Barillet_Cartouches / Barillet_Neon_Core turbine, Trigger) :
	     - repos     : micro-rotation turbine lente + respiration subtile des évents supérieurs
	     - sortie    : ailes gullwing s'ouvrent 28° puis claquent, lames railgun se déploient et verrouillent, turbine 120°
	     - tir       : recul cinétique de Shroud_Haut (+4.8 mm) et Shroud_Bas (-2.8 mm), vibration des ailes gullwing, turbine 60°
	     - recharge  : ailes gullwing grand ouvertes (72°), lames ventilées, éjection latérale du cœur turbine puis claquement magnétique
	     - inspection: mode Overclock déployé (ailes 48°, lames ouvertes sur les 7 bobines cuivre, turbine 1080° haute vitesse)
	     - chromas   : respecte automatiquement la couleur néon du chroma équipé (Vert Cyber #2BFF6E par défaut).
	Chaque geste utilise uniquement des sons sous licence Creator Store / Roblox.
]]
local M = {}

local GAIA = {
	prise = Vector3.new(0, 0.028, -0.014),
	centre = Vector3.new(0, -0.019, 0.052),
	charniere = Vector3.new(0.0165, 0, 0.0775), -- axe des ailes (parallèle au canon)
	detente = Vector3.new(0, -0.0075, 0.0115),
}

local RGX = {
	prise = Vector3.new(0, 0.028, -0.014),
	centre = Vector3.new(0, -0.0185, 0.0465),
	charniere = Vector3.new(0.0178, -0.0185, 0.0775), -- charnière haute gullwing
	shroudH = Vector3.new(0, -0.065, 0.076),
	shroudB = Vector3.new(0, -0.065, 0.032),
	detente = Vector3.new(0, -0.0075, 0.0115),
}

local function seg(x, a, b)
	if x <= a then return 0 elseif x >= b then return 1 end
	return (x - a) / (b - a)
end
local function out3(x) return 1 - (1 - x) ^ 3 end
local function in2(x) return x * x end
local function io3(x) return x < 0.5 and 4 * x ^ 3 or 1 - (-2 * x + 2) ^ 3 / 2 end
local function outBack(x, s) s = s or 1.7 return 1 + (s + 1) * (x - 1) ^ 3 + s * (x - 1) ^ 2 end

-- point Blender -> repère de l'outil (k = mise à l'échelle faite par le serveur)
local function versOutil(v, k, prise)
	local d = v - (prise or GAIA.prise)
	return Vector3.new(-d.X, d.Z, d.Y) * k
end
local function autour(p, rot)
	return CFrame.new(p) * rot * CFrame.new(-p)
end

local ROUGE_GAIA = Color3.fromRGB(255, 8, 24)
local VERT_RGX = Color3.fromRGB(43, 255, 110)

local function analyser(vue)
	local info = { pieces = {} }
	for _, piece in ipairs(vue.parts) do
		info.pieces[piece.nom] = piece
	end
	info.gaia = info.pieces.Wing_Left ~= nil and info.pieces.Barillet_Neon_CrystalCore ~= nil
	info.rgx = info.pieces.Aile_Gauche ~= nil and info.pieces.Shroud_Haut ~= nil
	-- Gaia : cristaux et veines toujours en néon rouge rubis (quel que soit le skin choisi)
	if info.gaia then
		for nom, piece in pairs(info.pieces) do
			if nom:find("Neon") and piece.p then
				piece.p.Material = Enum.Material.Neon
				piece.p.Color = ROUGE_GAIA
			end
		end
	elseif info.rgx then
		-- RGX : garantit le verre fumé translucide et le matériau Neon (en respectant la couleur du chroma équipé !)
		for nom, piece in pairs(info.pieces) do
			if piece.p then
				if nom:find("Neon") then
					piece.p.Material = Enum.Material.Neon
					if piece.p.Color == Color3.fromRGB(196, 198, 204) then
						piece.p.Color = VERT_RGX
					end
				elseif nom:find("Verre") then
					piece.p.Material = Enum.Material.Glass
					piece.p.Color = Color3.fromRGB(16, 26, 32)
					piece.p.Transparency = 0.62
					piece.p.Reflectance = 0.25
				end
			end
		end
	end
	return info
end

-- SONS sous licence (Pro Sound Effects / Roblox Creator Store)
local WHOOSH, ESPRIT, CARILLON, CLIC, CLAC, CLUNK =
	"rbxassetid://9125517884", "rbxassetid://9119467553", "rbxassetid://97831431233822",
	"rbxassetid://9116785204", "rbxassetid://16480551554", "rbxassetid://9125626478"

-- ---- SONS GAIA ----
local SONS_RECHARGE_GAIA = {
	{ moment = 0.03, id = WHOOSH, volume = 0.45, vitesse = 1.15 },
	{ moment = 0.16, id = ESPRIT, volume = 0.30, vitesse = 1.45 },
	{ moment = 0.40, id = CARILLON, volume = 0.55, vitesse = 0.9 },
	{ moment = 0.63, id = CLIC, volume = 0.55, vitesse = 1.1 },
	{ moment = 0.635, id = CARILLON, volume = 0.30, vitesse = 1.6 },
	{ moment = 0.68, id = CLAC, volume = 0.8, vitesse = 0.85 },
	{ moment = 0.685, id = CLUNK, volume = 0.35, vitesse = 1.5 },
}
local SONS_SORTIE_GAIA = {
	{ moment = 0.04, id = WHOOSH, volume = 0.30, vitesse = 1.5 },
	{ moment = 0.20, id = CLAC, volume = 0.60, vitesse = 1.0 },
	{ moment = 0.22, id = CARILLON, volume = 0.35, vitesse = 1.35 },
}
local SONS_TIR_GAIA = {
	{ moment = 0, id = CLUNK, volume = 0.9, vitesse = 2.4 },
	{ moment = 0, id = CLAC, volume = 0.9, vitesse = 0.7 },
	{ moment = 0, id = WHOOSH, volume = 0.55, vitesse = 2.6 },
	{ moment = 0.03, id = CARILLON, volume = 0.22, vitesse = 1.9 },
}
local SONS_INSPECT_GAIA = {
	{ moment = 0.14, id = WHOOSH, volume = 0.40, vitesse = 1.0 },
	{ moment = 0.19, id = CARILLON, volume = 0.45, vitesse = 0.8 },
	{ moment = 0.36, id = ESPRIT, volume = 0.22, vitesse = 1.0 },
	{ moment = 0.55, id = ESPRIT, volume = 0.26, vitesse = 1.25 },
	{ moment = 0.75, id = CLIC, volume = 0.50, vitesse = 1.0 },
	{ moment = 0.78, id = CLAC, volume = 0.65, vitesse = 0.95 },
	{ moment = 0.80, id = CARILLON, volume = 0.35, vitesse = 1.5 },
}
local SONS_KILL_GAIA = {
	{ moment = 0, id = CLUNK, volume = 0.45, vitesse = 0.8 },
	{ moment = 0.03, id = CARILLON, volume = 0.48, vitesse = 1.5 },
	{ moment = 0.09, id = CARILLON, volume = 0.30, vitesse = 2.0 },
}
local SONS_ACE_GAIA = {
	{ moment = 0, id = CLUNK, volume = 0.75, vitesse = 0.6 },
	{ moment = 0, id = CLAC, volume = 0.70, vitesse = 0.8 },
	{ moment = 0, id = WHOOSH, volume = 0.45, vitesse = 0.75 },
	{ moment = 0.08, id = CARILLON, volume = 0.40, vitesse = 1.00, duree = 0.12 },
	{ moment = 0.16, id = CARILLON, volume = 0.42, vitesse = 1.26, duree = 0.12 },
	{ moment = 0.24, id = CARILLON, volume = 0.45, vitesse = 1.50, duree = 0.12 },
	{ moment = 0.32, id = CARILLON, volume = 0.48, vitesse = 2.00, duree = 0.12 },
	{ moment = 0.44, id = CLUNK, volume = 0.60, vitesse = 1.1 },
	{ moment = 0.44, id = CLAC, volume = 0.65, vitesse = 1.05 },
	{ moment = 0.45, id = CARILLON, volume = 0.55, vitesse = 1.00, duree = 1.1 },
	{ moment = 0.45, id = CARILLON, volume = 0.45, vitesse = 1.50, duree = 1.1 },
	{ moment = 0.45, id = CARILLON, volume = 0.50, vitesse = 2.00, duree = 1.1 },
	{ moment = 0.47, id = ESPRIT, volume = 0.35, vitesse = 1.3 },
	{ moment = 0.60, id = CARILLON, volume = 0.25, vitesse = 3.00, duree = 0.8 },
}

-- ---- SONS RGX HYPERCORE PRIME (signature mécanique / cyber-railgun / turbine haute précision) ----
local SONS_SORTIE_RGX = {
	{ moment = 0.03, id = WHOOSH, volume = 0.36, vitesse = 1.85 },   -- déploiement électrique des ailes & lames
	{ moment = 0.14, id = CLIC, volume = 0.52, vitesse = 1.55 },     -- rotation rapide de la turbine
	{ moment = 0.24, id = CLAC, volume = 0.70, vitesse = 1.20 },     -- claquement net des portes gullwing
	{ moment = 0.26, id = CLUNK, volume = 0.35, vitesse = 1.80 },    -- verrouillage magnétique des lames railgun
}
local SONS_TIR_RGX = {
	{ moment = 0, id = CLUNK, volume = 0.95, vitesse = 2.15 },       -- impulsion électromagnétique lourde
	{ moment = 0, id = CLAC, volume = 0.85, vitesse = 0.88 },        -- recul cinétique de Shroud_Haut
	{ moment = 0, id = WHOOSH, volume = 0.62, vitesse = 3.00 },      -- décharge plasma dans les 7 bobines
	{ moment = 0.04, id = CLIC, volume = 0.32, vitesse = 1.95 },     -- indexation 1/6 de tour de la turbine
}
local SONS_RECHARGE_RGX = {
	{ moment = 0.04, id = WHOOSH, volume = 0.48, vitesse = 1.35 },   -- ouverture gullwing 72° + ventilation lames
	{ moment = 0.08, id = CLIC, volume = 0.42, vitesse = 1.65 },     -- déverrouillage mécanique
	{ moment = 0.18, id = ESPRIT, volume = 0.34, vitesse = 1.70 },   -- éjection du cœur turbine
	{ moment = 0.44, id = WHOOSH, volume = 0.40, vitesse = 1.60 },   -- insertion du nouveau cœur plasma
	{ moment = 0.62, id = CLIC, volume = 0.60, vitesse = 1.40 },     -- accélération / blocage magnétique
	{ moment = 0.68, id = CLAC, volume = 0.86, vitesse = 1.05 },     -- claquement sec des ailes gullwing
	{ moment = 0.70, id = CLUNK, volume = 0.46, vitesse = 1.65 },    -- verrouillage des lames railgun
}
local SONS_INSPECT_RGX = {
	{ moment = 0.13, id = WHOOSH, volume = 0.46, vitesse = 1.25 },   -- passage en mode Overclock (ailes + lames)
	{ moment = 0.16, id = CLIC, volume = 0.48, vitesse = 1.50 },     -- déverrouillage turbine
	{ moment = 0.25, id = ESPRIT, volume = 0.28, vitesse = 1.35 },   -- montée en régime 1080°
	{ moment = 0.48, id = ESPRIT, volume = 0.34, vitesse = 1.85 },   -- régime max haute vitesse
	{ moment = 0.73, id = CLIC, volume = 0.56, vitesse = 1.30 },     -- rétraction des lames
	{ moment = 0.77, id = CLAC, volume = 0.72, vitesse = 1.12 },     -- fermeture gullwing
	{ moment = 0.80, id = CLUNK, volume = 0.40, vitesse = 1.75 },    -- armement final
}
local SONS_KILL_RGX = {
	{ moment = 0, id = CLUNK, volume = 0.48, vitesse = 1.15 },
	{ moment = 0.025, id = CLIC, volume = 0.45, vitesse = 1.80 },
	{ moment = 0.05, id = CARILLON, volume = 0.40, vitesse = 1.85, duree = 0.14 },
}
local SONS_ACE_RGX = {
	{ moment = 0, id = CLUNK, volume = 0.80, vitesse = 0.85 },
	{ moment = 0, id = CLAC, volume = 0.72, vitesse = 1.10 },
	{ moment = 0, id = WHOOSH, volume = 0.52, vitesse = 1.15 },
	{ moment = 0.07, id = CLIC, volume = 0.48, vitesse = 1.40 },
	{ moment = 0.14, id = CARILLON, volume = 0.42, vitesse = 1.26, duree = 0.11 },
	{ moment = 0.22, id = CARILLON, volume = 0.45, vitesse = 1.50, duree = 0.11 },
	{ moment = 0.30, id = CARILLON, volume = 0.48, vitesse = 2.00, duree = 0.11 },
	{ moment = 0.42, id = CLUNK, volume = 0.68, vitesse = 1.25 },
	{ moment = 0.42, id = CLAC, volume = 0.72, vitesse = 1.18 },
	{ moment = 0.44, id = CARILLON, volume = 0.52, vitesse = 1.50, duree = 0.95 },
	{ moment = 0.44, id = CARILLON, volume = 0.50, vitesse = 2.00, duree = 0.95 },
	{ moment = 0.46, id = ESPRIT, volume = 0.38, vitesse = 1.65 },
}

local SoundService = game:GetService("SoundService")
local Debris = game:GetService("Debris")
local TweenService = game:GetService("TweenService")

local function jouer(s, volume, fixe)
	local son = Instance.new("Sound")
	son.SoundId = s.id
	son.Volume = s.volume * (volume or 0.8)
	son.PlaybackSpeed = s.vitesse * ((fixe or s.duree) and 1 or (0.97 + math.random() * 0.06))
	son.Parent = SoundService
	son:Play()
	Debris:AddItem(son, 4)
	if s.duree then
		task.delay(s.duree, function()
			if son.Parent then TweenService:Create(son, TweenInfo.new(0.25), { Volume = 0 }):Play() end
		end)
	end
end

-- précharge des sons
task.spawn(function()
	local liste, vus = {}, {}
	for _, l in ipairs({ SONS_RECHARGE_GAIA, SONS_SORTIE_GAIA, SONS_TIR_GAIA, SONS_INSPECT_GAIA, SONS_KILL_GAIA, SONS_ACE_GAIA }) do
		for _, s in ipairs(l) do
			if not vus[s.id] then
				vus[s.id] = true
				local son = Instance.new("Sound")
				son.SoundId = s.id
				table.insert(liste, son)
			end
		end
	end
	pcall(function() game:GetService("ContentProvider"):PreloadAsync(liste) end)
end)

local function sequence(info, cle, debut, avance, liste, marge, volume)
	info.sons = info.sons or {}
	if not debut then info.sons[cle] = nil return end
	local st = info.sons[cle]
	if not st or st.debut ~= debut then st = { debut = debut, n = 0 } info.sons[cle] = st end
	while st.n < #liste and avance >= liste[st.n + 1].moment do
		st.n += 1
		if avance < liste[st.n].moment + marge then jouer(liste[st.n], volume) end
	end
end

local function doux(x) return x * x * (3 - 2 * x) end

-- touche sonore du KILL propre au skin (Gaia ou RGX)
function M.kill(vue, volume)
	if not vue or vue.type ~= "Sheriff" then return false end
	vue._skin = vue._skin or analyser(vue)
	local liste = vue._skin.gaia and SONS_KILL_GAIA or (vue._skin.rgx and SONS_KILL_RGX) or nil
	if not liste then return false end
	for _, s in ipairs(liste) do
		if s.moment <= 0 then jouer(s, volume, true) else task.delay(s.moment, jouer, s, volume, true) end
	end
	return true
end

-- le Sheriff en main a-t-il un skin Mythique avec ACE propre (Gaia ou RGX) ?
function M.gaia(vue)
	if not vue or vue.type ~= "Sheriff" then return false end
	vue._skin = vue._skin or analyser(vue)
	return vue._skin.gaia == true or vue._skin.rgx == true
end

function M.rgx(vue)
	if not vue or vue.type ~= "Sheriff" then return false end
	vue._skin = vue._skin or analyser(vue)
	return vue._skin.rgx == true
end

-- son d'ACE propre au skin (Gaia ou RGX)
function M.ace(vue, volume)
	if not vue or vue.type ~= "Sheriff" then return false end
	vue._skin = vue._skin or analyser(vue)
	local liste = vue._skin.gaia and SONS_ACE_GAIA or (vue._skin.rgx and SONS_ACE_RGX) or nil
	if not liste then return false end
	for _, s in ipairs(liste) do
		if s.moment <= 0 then jouer(s, volume, true) else task.delay(s.moment, jouer, s, volume, true) end
	end
	return true
end

-- GESTE de toute l'arme pendant la recharge (Gaia ou RGX Overclock)
function M.recharge(vue, p)
	if not vue or vue.type ~= "Sheriff" then return nil end
	vue._skin = vue._skin or analyser(vue)
	local info = vue._skin
	if not (info and (info.gaia or info.rgx)) then return nil end
	local a = outBack(seg(p, 0, 0.12), 1.6) * (1 - doux(seg(p, 0.80, 1)))
	local pouf = math.sin(math.pi * seg(p, 0.16, 0.25))
	local aimant = math.sin(math.pi * seg(p, 0.63, 0.67))
	local clac = math.sin(math.pi * seg(p, 0.68, 0.75))
	local elan = math.sin(math.pi * seg(p, 0.10, 0.16))
	local arrache = outBack(seg(p, 0.14, 0.22), 1.2) * (1 - io3(seg(p, 0.27, 0.44)))
	local cherche = io3(seg(p, 0.38, 0.50)) * (1 - io3(seg(p, 0.52, 0.60)))
	local remet = outBack(seg(p, 0.55, 0.64), 1.4) * (1 - io3(seg(p, 0.70, 0.86)))
	if info.rgx then
		-- Geste tactique sec et mécanique (un peu plus tendu/précis que Gaia, montre bien les ailes gullwing + HUD 06)
		local x = -0.18 * a + 0.10 * elan - 0.78 * arrache + 0.52 * remet
		local y = 0.12 * a + 0.03 * pouf - 0.03 * aimant + 0.18 * arrache - 0.26 * cherche + 0.08 * remet
		local z = 0.08 * a + 0.14 * arrache - 0.06 * cherche
		local rx = 0.18 * a + 0.08 * pouf - 0.05 * aimant + 0.09 * clac + 0.12 * arrache - 0.14 * cherche
		local ry = 0.34 * a + 0.28 * arrache - 0.22 * remet
		local rz = -0.48 * a + 0.16 * clac + 0.10 * elan - 0.42 * arrache + 0.38 * remet
		return CFrame.new(x, y, z) * CFrame.Angles(rx, ry, rz)
	end
	local x = -0.15 * a + 0.15 * elan - 1.20 * arrache + 0.70 * remet
	local y = 0.10 * a + 0.03 * pouf - 0.035 * aimant + 0.26 * arrache - 0.34 * cherche + 0.08 * remet
	local z = 0.05 * a + 0.20 * arrache - 0.08 * cherche
	local rx = 0.20 * a + 0.10 * pouf - 0.05 * aimant + 0.08 * clac + 0.15 * arrache - 0.16 * cherche
	local ry = 0.25 * a + 0.35 * arrache - 0.28 * remet
	local rz = -0.55 * a + 0.14 * clac + 0.15 * elan - 0.60 * arrache + 0.50 * remet
	return CFrame.new(x, y, z) * CFrame.Angles(rx, ry, rz)
end

-- OFFSETS ANIMÉS PAR IMAGE (GAIA + RGX HYPERCORE PRIME)
local function offsetsRGX(info, etat, t)
	local k = etat.centre.Y / (RGX.centre.Z - RGX.prise.Z)
	local C = etat.centre
	local hG = versOutil(RGX.charniere, k, RGX.prise)
	local hD = versOutil(Vector3.new(-RGX.charniere.X, RGX.charniere.Y, RGX.charniere.Z), k, RGX.prise)
	local pSH = versOutil(RGX.shroudH, k, RGX.prise)
	local pSB = versOutil(RGX.shroudB, k, RGX.prise)
	local pD = versOutil(RGX.detente, k, RGX.prise)

	local aile, tour, dx, dy, detente = 0, 0, 0, 0, 0
	local shH_y, shH_z, shH_p = 0, 0, 0
	local shB_y, shB_p = 0, 0
	local cache, ignorerBarillet = false, false

	-- 1) REPOS (Idle) : micro-rotation continue de la turbine + respiration subtile des lames & ailes
	local pulse = 0.5 + 0.5 * math.sin(t * math.pi * 1.1)
	tour = t * math.rad(28)
	shH_y += 0.00045 * k * pulse
	aile += 1.2 * pulse

	-- 2) SORTIE DE L'ARME (Equip)
	local s = etat.sortie and (t - etat.sortie) or 99
	if s >= 0 and s < 0.48 then
		local f = s * 60
		sequence(info, "sortie", etat.sortie, s, SONS_SORTIE_RGX, 0.15, etat.volume)
		local w = 28 * out3(seg(f, 4, 12)) * (1 - in2(seg(f, 14, 19)))
		w += 2.5 * math.sin(math.pi * seg(f, 19, 23))
		aile += w
		local sh = out3(seg(f, 5, 13)) * (1 - in2(seg(f, 14, 19)))
		shH_y += 0.0042 * k * sh
		shH_p += 2.5 * sh
		shB_y += 0.0028 * k * sh
		shB_p += 2.0 * sh
		tour += math.rad(120) * out3(seg(f, 6, 20))
	end

	-- 3) TIR (Fire) : recul cinétique de Shroud_Haut / Shroud_Bas + vibration gullwing + indexation turbine 60°
	local ft = (t - (etat.tir or -99)) * 60
	if ft >= 0 and ft < 18 then
		sequence(info, "tir", etat.tir, ft / 60, SONS_TIR_RGX, 0.1, etat.volume)
		local kick = out3(seg(ft, 0, 2)) * (1 - out3(seg(ft, 2, 15)))
		shH_y += 0.0048 * k * kick
		shH_z += 0.0030 * k * kick
		shH_p += 3.0 * kick
		shB_y += 0.0028 * k * kick
		shB_p += 2.0 * kick
		local vib = { 0, 5, 16, 8, 11, 4, 6, 2, 3, 0.5, 1.0, 0, 0, 0, 0, 0, 0, 0, 0 }
		local i = math.floor(ft)
		aile += vib[i + 1] + (vib[i + 2] - vib[i + 1]) * (ft - i)
		tour += math.rad(60) * out3(seg(ft, 1, 9))
		detente = 22 * seg(ft, 0, 1.2) * (1 - out3(seg(ft, 3, 10)))
	end

	-- 4) RECHARGE (Reload) : portes gullwing 72°, lames ouvertes, swap latéral du cœur turbine + claquement 68-73 %
	if etat.recharge then
		ignorerBarillet = true
		local p = math.clamp((t - etat.recharge) / (etat.rechargeDuree or 2), 0, 1)
		sequence(info, "recharge", etat.recharge, p, SONS_RECHARGE_RGX, 0.08, etat.volume)
		aile += 72 * outBack(seg(p, 0.05, 0.16), 1.3) * (1 - in2(seg(p, 0.67, 0.72)))
		aile += 4 * math.sin(math.pi * seg(p, 0.72, 0.78))
		local sh = out3(seg(p, 0.05, 0.16)) * (1 - in2(seg(p, 0.68, 0.73)))
		shH_y += 0.0052 * k * sh
		shH_p += 3.2 * sh
		shB_y += 0.0038 * k * sh
		shB_p += 2.4 * sh
		if p < 0.30 then
			local so = in2(seg(p, 0.16, 0.29))
			dx = -0.056 * k * so
			tour += math.rad(240) * so
			cache = p > 0.275
		elseif p < 0.39 then
			cache = true
		else
			local monte = out3(seg(p, 0.39, 0.53))
			local rentre = io3(seg(p, 0.50, 0.63))
			local saut = math.sin(math.pi * seg(p, 0.63, 0.68))
			dx = -0.048 * k * (1 - rentre) + 0.0015 * k * saut
			dy = (-0.036 + 0.036 * monte) * k + 0.0020 * k * saut
			tour += math.rad(-360) * (1 - out3(seg(p, 0.39, 0.68)))
		end
	end

	-- 5) INSPECTION (Inspect) : mode Overclock complet (ailes 48°, lames +6/-4.5 mm, turbine 1080° !)
	if etat.inspect and etat.inspectDuree then
		ignorerBarillet = true
		local p = math.clamp((t - etat.inspect) / etat.inspectDuree, 0, 1)
		sequence(info, "inspect", etat.inspect, p, SONS_INSPECT_RGX, 0.08, etat.volume)
		local ov = outBack(seg(p, 0.13, 0.24), 1.4) * (1 - in2(seg(p, 0.74, 0.79)))
		local snap = math.sin(math.pi * seg(p, 0.79, 0.84))
		aile += 48 * ov + 3 * snap
		shH_y += 0.0060 * k * ov
		shH_p += 3.5 * ov
		shB_y += 0.0045 * k * ov
		shB_p += 2.8 * ov
		tour += math.rad(1080) * io3(seg(p, 0.16, 0.78))
	end

	-- Visibilité du cœur turbine pendant le swap de recharge
	for _, nomB in ipairs({ "Barillet_Cylinder", "Barillet_Cartouches", "Barillet_Neon_Core" }) do
		local pc = info.pieces[nomB]
		if pc and pc.p then pc.p.Transparency = cache and 1 or 0 end
	end

	local r = math.rad(aile)
	local cfAG = autour(hG, CFrame.Angles(0, 0, -r))
	local cfAD = autour(hD, CFrame.Angles(0, 0, r))
	local cfSH = CFrame.new(0, shH_y, shH_z) * autour(pSH, CFrame.Angles(math.rad(shH_p), 0, 0))
	local cfSB = CFrame.new(0, -shB_y, 0) * autour(pSB, CFrame.Angles(-math.rad(shB_p), 0, 0))
	local cfBar = CFrame.new(dx, dy, 0) * autour(C, CFrame.Angles(0, 0, tour))

	return {
		Aile_Gauche = cfAG, Aile_Gauche_Verre = cfAG, Aile_Gauche_Neon = cfAG,
		Aile_Droite = cfAD, Aile_Droite_Verre = cfAD, Aile_Droite_Neon = cfAD,
		Shroud_Haut = cfSH, Shroud_Haut_Verre = cfSH, Shroud_Haut_Neon = cfSH,
		Shroud_Bas = cfSB,  Shroud_Bas_Verre = cfSB,  Shroud_Bas_Neon = cfSB,
		Barillet_Cylinder = cfBar, Barillet_Cartouches = cfBar, Barillet_Neon_Core = cfBar,
		Trigger = autour(pD, CFrame.Angles(-math.rad(detente), 0, 0)),
		ignorerBarillet = ignorerBarillet,
	}
end

function M.offsets(vue, etat, t)
	if not vue or vue.type ~= "Sheriff" or not etat.centre then return nil end
	vue._skin = vue._skin or analyser(vue)
	local info = vue._skin
	if info.rgx then
		return offsetsRGX(info, etat, t)
	end
	if not info.gaia then return nil end

	local k = etat.centre.Y / (GAIA.centre.Z - GAIA.prise.Z)
	local C = etat.centre
	local hG = versOutil(Vector3.new(GAIA.charniere.X, GAIA.prise.Y, GAIA.charniere.Z), k, GAIA.prise)
	local hD = versOutil(Vector3.new(-GAIA.charniere.X, GAIA.prise.Y, GAIA.charniere.Z), k, GAIA.prise)
	local pD = versOutil(GAIA.detente, k, GAIA.prise)

	local aile, tour, dx, dy, orbite, detente, cache = 0, 0, 0, 0, 0, 0, false
	local ignorerBarillet = false

	tour = t * math.rad(60)
	dy = 0.002 * k * math.sin(t * math.pi)
	orbite = -t * math.rad(60)

	local s = etat.sortie and (t - etat.sortie) or 99
	if s >= 0 and s < 0.4 then
		local f = s * 60
		sequence(info, "sortie", etat.sortie, s, SONS_SORTIE_GAIA, 0.15, etat.volume)
		aile += 18 * out3(seg(f, 5, 11)) * (1 - in2(seg(f, 12, 15)))
		tour += math.rad(60) * out3(seg(f, 9, 16))
	end

	local ft = (t - (etat.tir or -99)) * 60
	if ft >= 0 and ft < 16 then
		sequence(info, "tir", etat.tir, ft / 60, SONS_TIR_GAIA, 0.1, etat.volume)
		local vib = { 0, 3, 10, 4, 7, 2, 4, 0.5, 1.5, 0, 0, 0, 0, 0, 0, 0, 0 }
		local i = math.floor(ft)
		aile += vib[i + 1] + (vib[i + 2] - vib[i + 1]) * (ft - i)
		tour += math.rad(60) * out3(seg(ft, 1, 8))
		detente = 20 * seg(ft, 0, 1) * (1 - out3(seg(ft, 3, 10)))
		orbite -= math.rad(40) * out3(seg(ft, 1, 12))
	end

	if etat.recharge then
		ignorerBarillet = true
		local p = math.clamp((t - etat.recharge) / (etat.rechargeDuree or 2), 0, 1)
		sequence(info, "recharge", etat.recharge, p, SONS_RECHARGE_GAIA, 0.08, etat.volume)
		aile += 80 * outBack(seg(p, 0.05, 0.15), 1.3) * (1 - in2(seg(p, 0.68, 0.72)))
		aile += 4 * math.sin(math.pi * seg(p, 0.72, 0.78))
		if p < 0.30 then
			local so = in2(seg(p, 0.15, 0.28))
			dx = -0.062 * k * so
			tour += math.rad(180) * so
			cache = p > 0.27
		elseif p < 0.40 then
			cache = true
		else
			local monte = out3(seg(p, 0.40, 0.55))
			local rentre = io3(seg(p, 0.52, 0.64))
			local saut = math.sin(math.pi * seg(p, 0.64, 0.69))
			dx = -0.045 * k * (1 - rentre) + 0.0018 * k * saut
			dy = (-0.04 + 0.04 * monte) * k + 0.0025 * k * saut
			tour += math.rad(-120) * (1 - out3(seg(p, 0.40, 0.66)))
		end
		orbite -= math.rad(240) * io3(seg(p, 0.1, 0.8))
	end

	if etat.inspect and etat.inspectDuree then
		local p = math.clamp((t - etat.inspect) / etat.inspectDuree, 0, 1)
		sequence(info, "inspect", etat.inspect, p, SONS_INSPECT_GAIA, 0.08, etat.volume)
		aile += 25 * outBack(seg(p, 0.15, 0.25), 1.6) * (1 - in2(seg(p, 0.76, 0.80)))
		local h = 0.004 * k * io3(seg(p, 0.19, 0.31)) * (1 - io3(seg(p, 0.74, 0.80)))
		local saut = math.sin(math.pi * seg(p, 0.80, 0.84))
		dy += h + 0.0015 * k * saut
		tour += math.rad(720) * io3(seg(p, 0.17, 0.82))
		orbite -= math.rad(1080) * io3(seg(p, 0.15, 0.83))
		info.hInspect = h
	else
		info.hInspect = 0
	end

	local coeur = info.pieces.Barillet_Neon_CrystalCore
	if coeur then coeur.p.Transparency = cache and 1 or 0 end

	local r = math.rad(aile)
	local ex = {}
	ex.Wing_Left = autour(hG, CFrame.Angles(0, 0, -r))
	ex.Wing_Right = autour(hD, CFrame.Angles(0, 0, r))
	ex.Neon_Wing_Left, ex.Neon_Wing_Right = ex.Wing_Left, ex.Wing_Right
	ex.Barillet_Neon_CrystalCore = CFrame.new(dx, dy, 0) * autour(C, CFrame.Angles(0, 0, tour))
	ex.Barillet_Neon_CrystalShards = CFrame.new(0, info.hInspect or 0, 0) * autour(C, CFrame.Angles(0, 0, orbite))
	ex.Trigger = autour(pD, CFrame.Angles(-math.rad(detente), 0, 0))
	ex.ignorerBarillet = ignorerBarillet
	return ex
end

return M
