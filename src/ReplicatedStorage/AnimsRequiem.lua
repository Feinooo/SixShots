--[[
	SIX SHOTS — Sheriff LÉGENDAIRE « REQUIEM » (Reliquaire Gothique Maudit)
	ModuleScript « AnimsRequiem » dans ReplicatedStorage, chargé par AnimsSkins (profil = "Requiem").

	Identité exclusive REQUIEM :
	  - GESTES EXCLUSIFS (`M.GESTES`, fusionnés dans GESTES de ClientJeu) :
	      * sortieSheriffRequiem      (0,78 s) : sortie télékinétique fluide depuis sous l'écran (transition sans saut),
	                                             verrouillage sépulcral à 0,36 s, armement du chien gothique à 0,48 s
	      * inspectionSheriffRequiem  (4,60 s) : rituel en 4 actes (ouverture des linceuls & couronne, lévitation du
	                                             barillet + halo étoilé des 6 cartouches maudites, présentation du
	                                             Sceau 3D avec double battement de cœur cathédrale, rappel & scellement)
	      * attenteRequiemAppel       (2,30 s) : « Appel des Âmes » — respiration des linceuls & pulsation du sceau
	      * attenteRequiemLame        (2,00 s) : « Couronne Sépulcrale » — rotation de la couronne et de l'anneau runique
	  - RECHARGE TÉLÉKINÉTIQUE (`M.recharge`, 2,00 s) : le barillet se détache et lévite à gauche de l'arme,
	    les 6 étuis sont expulsés, les 6 cartouches maudites rentrent en gamme Phrygienne ascendante, puis le barillet
	    claque télékinétiquement dans la carcasse à 1,38 s avant fermeture des linceuls (1,50 s) et chien armé (1,74 s).
	  - PIÈCES ANIMÉES DU MODÈLE :
	      * `Linceul_G`, `Ame_Linceul_G`, `Linceul_D`, `Ame_Linceul_D` (ailes-lames flottantes autour d'AxeLinceul_G/D)
	      * `Couronne_Avant` (crocs de bouche rotatifs & coulissants autour d'AxeCouronne)
	      * `Barillet`, `Barillet_Ame`, `Barillet_Cartouche_1..6` (indexation 60°, lévitation, balles individuelles)
	      * `Barillet_Anneau` (anneau runique contrarotatif continu)
	      * `Ame_Sceau` (sceau 3D réactif à la série de kills 1 -> 5+ avec volutes d'âmes dès 5+)
	      * `Ame_Pommeau` (cristal flottant en oscillation douce entre les 4 serres)
	      * `Ame_Conduit` (conduit spectral interne), `Detente` (détente autour d'AxeDetente)
	  - SONS (15 fichiers synthétisés dans audio/requiem, plafond <= 8,5 kHz) :
	      * Détonation balistique compétitive PRÉSERVÉE (`AS_gun_shot-02` intacte) + `RQ_Tir_Couche` (-8 dB dessous)
	        + `RQ_Tir_Meca` (claquement fer/linceuls à 0,105 s).
]]
local M = {}
local Color3 = require(game:GetService("ReplicatedStorage"):WaitForChild("CouleursSkins")).pour(script) -- (2026-12-23) couleurs à 10 Robux : voir CouleursSkins
local Tirs = require(game:GetService("ReplicatedStorage"):WaitForChild("TirsSkins")) -- (2027-01-02) le tir de chaque skin

local SoundService = game:GetService("SoundService")
local TweenService = game:GetService("TweenService")
local Debris = game:GetService("Debris")
local ContentProvider = game:GetService("ContentProvider")

---------------------------------------------------------------------------
-- 1. GESTES EXCLUSIFS REQUIEM (fusionnés dans GESTES par ClientJeu)
---------------------------------------------------------------------------
M.GESTES = {
	-- SORTIE REQUIEM (0,78 s) : départ propre sous l'écran (y=-1.56) -> transition 100 % fluide depuis le couteau,
	-- remontée noble avec léger roulis aristocratique, calage sec à 0,36 s (p=0,462), chien armé à 0,48 s (p=0,615)
	sortieSheriffRequiem = {
		duree = 0.78, bloque = 0.36, cale = 0.462, chien = 0.615,
		droite = {
			{ 0.000,  0.34, -1.56,  0.32,  0.52,  0.42,  0.26, "vif" },  -- sous l'écran (transition sans pop)
			{ 0.160,  0.22, -0.82,  0.14,  0.42,  0.54,  0.12 },          -- montée fluide
			{ 0.330,  0.04, -0.14, -0.06,  0.18,  0.36, -0.14 },          -- présentation du flanc en montant
			{ 0.462, -0.01, -0.032, 0.015, -0.065, 0.03,  0.045, "vif" }, -- VERROUILLAGE (0,360 s = RQ_Sortie)
			{ 0.615,  0.00,  0.014, -0.008, 0.032, -0.01, -0.018, "tenu" }, -- CHIEN ARMÉ (0,480 s)
			{ 0.820,  0.00, -0.004,  0.00, -0.006,  0.00,  0.00 },
			{ 1.000,  0.00,  0.00,   0.00,  0.00,   0.00,  0.00 },
		},
		camera = {
			{ 0.00, 0, 0, 0,  0.000,  0.000,  0.000 },
			{ 0.32, 0, 0, 0,  0.004, -0.003, -0.007 },
			{ 0.47, 0, 0, 0, -0.011,  0.000,  0.005, "vif" },
			{ 0.64, 0, 0, 0,  0.003,  0.000, -0.002, "tenu" },
			{ 1.00, 0, 0, 0,  0.000,  0.000,  0.000 },
		},
	},
	-- INSPECTION RITUELLE REQUIEM (T — 4,60 s) : chorégraphie en 4 actes calibrée à la milliseconde sur RQ_Inspect.wav
	--   Acte 1 (0,00-1,05 s, p=0,00-0,23) : levée noble, présentation 3/4 gauche, linceuls s'ouvrent (0,55 s), couronne tourne (0,72 s)
	--   Acte 2 (1,05-2,35 s, p=0,23-0,51) : inclinaison majestueuse, barillet en lévitation (1,12 s) + halo étoilé des 6 balles (1,75 s)
	--   Acte 3 (2,35-3,55 s, p=0,51-0,77) : pivot élégant présentant le Sceau 3D, 2 battements de cœur cathédrale (2,55 & 2,95 s)
	--   Acte 4 (3,55-4,60 s, p=0,77-1,00) : rappel télékinétique du barillet (3,65 s), scellement linceuls (3,82 s), retour net (4,12 s)
	inspectionSheriffRequiem = {
		duree = 4.60,
		barillet = { debut = 0, fin = 1, tours = 0 }, -- rotation & lévitation gérées finement par AnimsRequiem.offsets
		droite = {
			{ 0.000,  0.00,  0.00,  0.00,  0.00,  0.00,  0.00, "tenu" },
			{ 0.100,  0.05,  0.22, -0.50,  0.10,  0.80, -0.22 },          -- levée noble vers 3/4 gauche (0,46 s)
			{ 0.165,  0.03,  0.25, -0.54,  0.14,  0.86, -0.26, "tenu" },  -- linceuls s'ouvrent + couronne (0,76 s)
			{ 0.245, -0.02,  0.26, -0.54,  0.20,  0.74, -0.38 },          -- détachement du barillet (1,12 s)
			{ 0.380, -0.04,  0.27, -0.56,  0.22,  0.70, -0.42, "tenu" },  -- halo étoilé des 6 balles en gros plan (1,75 s)
			{ 0.470, -0.06,  0.25, -0.52,  0.18,  0.60, -0.34 },          -- transition fluide vers flanc droit (2,16 s)
			{ 0.545, -0.20,  0.22, -0.52,  0.12, -0.64,  0.32 },          -- hero 3/4 flanc droit / Sceau 3D (2,50 s)
			{ 0.558, -0.20,  0.238,-0.52,  0.15, -0.63,  0.33, "vif" },   -- 1er battement de cœur (2,55 s)
			{ 0.605, -0.20,  0.222,-0.52,  0.12, -0.64,  0.32 },
			{ 0.645, -0.20,  0.244,-0.52,  0.17, -0.62,  0.34, "vif" },   -- 2e battement plus profond (2,95 s)
			{ 0.720, -0.18,  0.21, -0.48,  0.14, -0.52,  0.26, "tenu" },  -- admiration du sceau (3,31 s)
			{ 0.793, -0.06,  0.08, -0.18, -0.05,  0.10, -0.08, "vif" },   -- CLAC télékinétique du barillet (3,65 s)
			{ 0.835, -0.03,  0.05, -0.08,  0.04,  0.04,  0.03, "vif" },   -- linceuls & couronne se scellent (3,82 s)
			{ 0.896,  0.00, -0.015, 0.01, -0.025, 0.00,  0.00, "vif" },   -- calage en main (4,12 s)
			{ 0.955,  0.00,  0.005, 0.00,  0.008, 0.00,  0.00 },
			{ 1.000,  0.00,  0.00,  0.00,  0.00,  0.00,  0.00 },
		},
	},
	-- ATTENTE 1 « APPEL DES ÂMES » (2,30 s) : l'arme se soulève légèrement, les linceuls respirent, le sceau pulse
	attenteRequiemAppel = {
		duree = 2.30, bloque = 0, annulable = true,
		droite = {
			{ 0.00,  0.00,  0.00,  0.00,  0.00,  0.00,  0.00, "tenu" },
			{ 0.22, -0.02,  0.05, -0.06,  0.10,  0.20, -0.08 },
			{ 0.46, -0.04,  0.07, -0.09,  0.14,  0.24, -0.12, "tenu" },
			{ 0.74, -0.01,  0.03, -0.03,  0.04,  0.06, -0.03 },
			{ 0.84,  0.00, -0.01,  0.01, -0.02,  0.00,  0.01, "vif" },
			{ 1.00,  0.00,  0.00,  0.00,  0.00,  0.00,  0.00 },
		},
	},
	-- ATTENTE 2 « COURONNE SÉPULCRALE » (2,00 s) : inclinaison du poignet tandis que la couronne et l'anneau tournent
	attenteRequiemLame = {
		duree = 2.00, bloque = 0, annulable = true,
		droite = {
			{ 0.00,  0.00,  0.00,  0.00,  0.00,  0.00,  0.00, "tenu" },
			{ 0.14,  0.03,  0.04, -0.08,  0.08,  0.30, -0.16 },
			{ 0.50,  0.01,  0.05, -0.10,  0.11,  0.28, -0.18, "tenu" },
			{ 0.58, -0.01,  0.02, -0.04, -0.04,  0.06,  0.05, "vif" },
			{ 0.80,  0.00,  0.01,  0.00,  0.02,  0.00,  0.00 },
			{ 1.00,  0.00,  0.00,  0.00,  0.00,  0.00,  0.00 },
		},
	},
}

---------------------------------------------------------------------------
-- 2. SONS REQUIEM (IDs Open Cloud + détonation licenciée préservée + secours)
---------------------------------------------------------------------------
local SON = {
	-- Détonation balistique compétitive PRÉSERVÉE (AS_gun_shot-02 identique au Sheriff de base, zéro dégradation !)
	tir          = "rbxassetid://128598607431847",
	-- Couches et identité sonore exclusives REQUIEM (audio/requiem/requiem_sons.py)
	tirCouche    = "rbxassetid://120013108766078", -- RQ_Tir_Couche (-8 dB sous le tir, queue spectrale sombre)
	tirMeca      = "rbxassetid://83408071031715",  -- RQ_Tir_Meca (fer forgé 0,000 + clac linceuls 0,105 s)
	vide         = "rbxassetid://79027570391374",  -- RQ_Vide
	sortie       = "rbxassetid://130380984938993", -- RQ_Sortie (0,78 s, verrou 0,360, chien 0,480)
	recharge     = "rbxassetid://101824801596112", -- RQ_Recharge (2,00 s, 6 cartouches Phrygiennes, clac 1,380)
	inspect      = "rbxassetid://72861592193418",  -- RQ_Inspect (4,60 s, 4 actes)
	attenteAppel = "rbxassetid://73941435308836",  -- RQ_Attente_Appel (2,30 s)
	attenteLame  = "rbxassetid://127575761525727", -- RQ_Attente_Lame (2,00 s)
	kills = { -- RQ_Kill_1..5 (crescendo Do mineur -> accord cathédrale REQUIEM)
		"rbxassetid://127048829057586",
		"rbxassetid://116552911547368",
		"rbxassetid://127858538096666",
		"rbxassetid://70884176299728",
		"rbxassetid://87371544012038",
	},
}

local VOL = {
	tir = 3.2, tirCouche = 3.0, tirMeca = 1.05, vide = 0.65,
	sortie = 0.92, recharge = 1.05, inspect = 0.88, attenteAppel = 0.78, attenteLame = 0.78,
}
local VOL_KILL = { 1.25, 1.25, 1.25, 1.25, 1.25 }

-- Secours sous licence déjà utilisés dans le jeu (uniquement si un son est encore en modération initiale)
local PSE = {
	CLUNK = "rbxassetid://9125626478",
	CLAC = "rbxassetid://16480551554",
	CLIC = "rbxassetid://9116785204",
	WHOOSH = "rbxassetid://9119467553",
}
local SECOURS = {
	vide = { { 0, PSE.CLIC, 0.55, 1.05, 0.2 } },
	sortie = { { 0.08, PSE.WHOOSH, 0.32, 0.62, 0.32 }, { 0.36, PSE.CLAC, 0.58, 0.78, 0.25 }, { 0.48, PSE.CLIC, 0.38, 1.05, 0.14 } },
	recharge = {
		{ 0.08, PSE.CLAC, 0.48, 1.10, 0.25 }, { 0.34, PSE.WHOOSH, 0.32, 0.65, 0.30 },
		{ 0.78, PSE.CLIC, 0.34, 0.96, 0.12 }, { 0.88, PSE.CLIC, 0.35, 1.02, 0.12 }, { 0.98, PSE.CLIC, 0.36, 1.08, 0.12 },
		{ 1.08, PSE.CLIC, 0.37, 1.14, 0.12 }, { 1.18, PSE.CLIC, 0.38, 1.20, 0.12 }, { 1.28, PSE.CLIC, 0.40, 1.26, 0.12 },
		{ 1.38, PSE.CLUNK, 0.65, 0.85, 0.32 }, { 1.74, PSE.CLIC, 0.40, 1.02, 0.15 },
	},
	inspect = {
		{ 0.55, PSE.CLAC, 0.45, 1.05, 0.25 }, { 1.12, PSE.WHOOSH, 0.35, 0.60, 0.65 },
		{ 2.55, PSE.CLUNK, 0.45, 0.55, 0.35 }, { 2.95, PSE.CLUNK, 0.52, 0.50, 0.38 },
		{ 3.65, PSE.CLUNK, 0.62, 0.85, 0.30 }, { 3.82, PSE.CLAC, 0.50, 0.95, 0.24 },
	},
	attenteAppel = { { 0.48, PSE.WHOOSH, 0.26, 0.58, 0.45 }, { 1.68, PSE.CLAC, 0.36, 0.88, 0.22 } },
	attenteLame = { { 0.22, PSE.CLIC, 0.35, 1.10, 0.18 }, { 1.12, PSE.CLAC, 0.46, 0.92, 0.25 } },
}

local dossierSons = SoundService:FindFirstChild("AnimsRequiemCache")
if not dossierSons then
	dossierSons = Instance.new("Folder")
	dossierSons.Name = "AnimsRequiemCache"
	dossierSons.Parent = SoundService
end
local modelesSons = {}
local function modeleSon(id)
	local m = modelesSons[id]
	if not (m and m.Parent) then
		m = Instance.new("Sound")
		m.SoundId = id
		m.Volume = 0
		m.Parent = dossierSons
		modelesSons[id] = m
	end
	return m
end
local function valide(id) return type(id) == "string" and id ~= "" and id ~= "rbxassetid://0" end

task.spawn(function()
	local liste = {}
	for _, id in pairs(SON) do
		if type(id) == "table" then
			for _, x in ipairs(id) do if valide(x) then table.insert(liste, modeleSon(x)) end end
		elseif valide(id) then
			table.insert(liste, modeleSon(id))
		end
	end
	for _, id in pairs(PSE) do table.insert(liste, modeleSon(id)) end
	pcall(function() ContentProvider:PreloadAsync(liste) end)
end)

local function pret(id)
	if not valide(id) then return false end
	local m = modeleSon(id)
	return m.IsLoaded and m.TimeLength > 0
end
local function jouerFichier(id, volume, vitesse, vie)
	local son = modeleSon(id):Clone()
	son.Name = "Requiem"
	son.Volume = volume
	son.PlaybackSpeed = vitesse or 1
	son.Parent = SoundService
	son:Play()
	Debris:AddItem(son, vie or 5)
	return son
end
local function couper(son, fondu)
	if son and son.Parent then
		TweenService:Create(son, TweenInfo.new(fondu or 0.08), { Volume = 0 }):Play()
		Debris:AddItem(son, (fondu or 0.08) + 0.05)
	end
end
local function jouerAnim(rq, cle, volume, vitesse, vie)
	if rq.pistes[cle] then
		for _, s in ipairs(rq.pistes[cle]) do couper(s, 0.05) end
	end
	local pistes = {}
	rq.pistes[cle] = pistes
	if pret(SON[cle]) then
		table.insert(pistes, jouerFichier(SON[cle], (VOL[cle] or 1) * volume, vitesse, vie))
		return
	end
	for _, s in ipairs(SECOURS[cle] or {}) do
		task.delay(s[1] / (vitesse or 1), function()
			if rq.pistes[cle] ~= pistes then return end
			local son = jouerFichier(s[2], s[3] * volume, s[4] * (0.97 + math.random() * 0.06), s[5] + 0.3)
			task.delay(s[5], couper, son, 0.12)
			table.insert(pistes, son)
		end)
	end
end
local function arreterAnim(rq, cle)
	if rq.pistes[cle] then
		for _, s in ipairs(rq.pistes[cle]) do couper(s, 0.09) end
		rq.pistes[cle] = nil
	end
end

-- Sons de kills (crescendo 1..5 puis 5+ légèrement haussé par cycle)
local pisteKill
local function vitesseSerie(n)
	if n <= 5 or n % 5 == 0 then return 1 end
	return 1 + 0.03 * (n % 5)
end
function M.sonKill(rang, volume)
	local n = math.max(1, math.floor(tonumber(rang) or 1))
	local id = SON.kills[math.min(n, 5)]
	if pisteKill then couper(pisteKill, 0.05) end
	if pret(id) then
		pisteKill = jouerFichier(id, (VOL_KILL[math.min(n, 5)] or 1.25) * (volume or 0.8), vitesseSerie(n), 3.2)
	else
		pisteKill = jouerFichier(PSE.CLUNK, 0.68 * (volume or 0.8), 0.72 + 0.07 * math.min(n, 6), 1.6)
	end
	return true
end
function M.son(cle, volume)
	local id = SON[cle]
	if pret(id) then
		jouerFichier(id, (VOL[cle] or 1) * (volume or 0.8), 1, 2)
		return true
	end
	for _, s in ipairs(SECOURS[cle] or {}) do
		task.delay(s[1], function() jouerFichier(s[2], s[3] * (volume or 0.8), s[4], s[5] + 0.3) end)
	end
	return SECOURS[cle] ~= nil
end
M.SONS = SON

---------------------------------------------------------------------------
-- 3. OUTILS MATH & PALETTE AMÉTHYSTE ROYALE
---------------------------------------------------------------------------
local function seg(x, a, b)
	if x <= a then return 0 elseif x >= b then return 1 end
	return (x - a) / (b - a)
end
local function out3(x) return 1 - (1 - x) ^ 3 end
local function in2(x) return x * x end
local function io3(x) return x < 0.5 and 4 * x ^ 3 or 1 - (-2 * x + 2) ^ 3 / 2 end
local function outBack(x, s) s = s or 1.5 return 1 + (s + 1) * (x - 1) ^ 3 + s * (x - 1) ^ 2 end
local function doux(x) return x * x * (3 - 2 * x) end
local function cloche(x, a, b) return math.sin(math.pi * seg(x, a, b)) end
local function autour(p, rot) return CFrame.new(p) * rot * CFrame.new(-p) end
local function pic(x, m, d)
	if x <= 0 then return 0 end
	if x < m then return out3(x / m) end
	return 1 - doux(math.clamp((x - m) / d, 0, 1))
end
local function plateau(x, a, b, c, d)
	if x <= a or x >= d then return 0 end
	if x < b then return out3(seg(x, a, b)) end
	if x < c then return 1 end
	return 1 - in2(seg(x, c, d))
end

-- Palette lumineuse subtile et profonde (jamais guirlande, jamais rose bonbon)
local AME_OMBRE   = Color3.fromRGB(78, 18, 198)   -- repos profond
local AME_ROYALE  = Color3.fromRGB(122, 36, 255)  -- énergie normale active
local AME_ECLAT   = Color3.fromRGB(196, 128, 255) -- surtension tir / kill / battement
local AME_BLANCHE = Color3.fromRGB(238, 212, 255) -- pic Requiem 5+ / cœur inspection
local BRUME_NOIRE = Color3.fromRGB(26, 16, 42)    -- volutes d'ombre discrètes

-- Paliers du Sceau 3D selon la série de kills (0 -> 5+)
local SCEAU_PALIERS = {
	[0] = Color3.fromRGB(88, 22, 212),
	[1] = Color3.fromRGB(114, 34, 245),
	[2] = Color3.fromRGB(134, 48, 255),
	[3] = Color3.fromRGB(156, 72, 255),
	[4] = Color3.fromRGB(184, 108, 255),
	[5] = Color3.fromRGB(228, 186, 255),
}

local function couleurAme(x)
	x = math.clamp(x, 0, 1)
	if x < 0.45 then return AME_OMBRE:Lerp(AME_ROYALE, x / 0.45) end
	if x < 0.82 then return AME_ROYALE:Lerp(AME_ECLAT, (x - 0.45) / 0.37) end
	return AME_ECLAT:Lerp(AME_BLANCHE, (x - 0.82) / 0.18)
end

-- Repères temporels synchronisés sur audio/requiem/requiem_sons.py
local RECH = {
	ouvre = 0.04,       -- 0,08 s : détachement télékinétique
	ejection = 0.17,    -- 0,34 s : expulsion des 6 étuis
	cache = 0.36,       -- 0,72 s : étuis dissipés
	chargement = 0.39,  -- 0,78 s : 1re cartouche Phrygienne (0,78 .. 1,28 s, pas 0,10 s = 0,05)
	pas = 0.05,
	glisse = 0.032,
	ferme = 0.69,       -- 1,38 s : le barillet claque télékinétiquement dans la carcasse !
	linceuls = 0.75,    -- 1,50 s : les linceuls se referment
	chien = 0.87,       -- 1,74 s : chien armé
}

local INSP = {
	linceulsOuv = 0.55, couronne = 0.72,
	barDetache = 1.12, etoile = 1.75,
	coeur1 = 2.55, coeur2 = 2.95,
	barClac = 3.65, linceulsFerme = 3.82, retour = 4.12,
}

---------------------------------------------------------------------------
-- 4. PRÉPARATION DE LA VUE & PARTICULES SUBTILES
---------------------------------------------------------------------------
local function emetteur(parent, props)
	local e = Instance.new("ParticleEmitter")
	e.Enabled = false
	e.LightInfluence = 0
	for k, v in pairs(props) do e[k] = v end
	e.Parent = parent
	return e
end
local function nombre(a, b) return NumberRange.new(a, b) end
local function suite(...)
	local pts, args = {}, { ... }
	for i = 1, #args, 2 do table.insert(pts, NumberSequenceKeypoint.new(args[i], args[i + 1])) end
	return NumberSequence.new(pts)
end

local function preparerCartouches(info, vue, C)
	local liste = {}
	for nom, piece in pairs(info.pieces) do
		if string.match(nom, "^Barillet_Cartouche_%d$") and piece.p and piece.o then
			table.insert(liste, piece)
		end
	end
	if #liste ~= 6 then return false end
	local arriere = Vector3.new(0, 0, 1)
	local chambres = {}
	for _, piece in ipairs(liste) do
		local d = piece.o.Position - C
		local plan = Vector3.new(d.X, d.Y, 0)
		if plan.Magnitude < 1e-4 then return false end
		local k = math.floor((90 - math.deg(math.atan2(d.Y, d.X))) / 60 + 0.5) % 6
		if chambres[k] then return false end
		chambres[k] = { piece = piece, c0 = piece.o.Position, radial = plan.Unit, r = plan.Magnitude }
	end
	vue.cartouchesModele = true
	return { chambres = chambres, arriere = arriere }
end

local function preparer(info, vue, centre)
	local rq = {
		ames = {}, sceau = {}, pistes = {}, faits = {},
		angleBarillet = 0, angleBarilletPrec = 0, dernierTirIndex = -99,
		killT = -99, killRang = 0, energie = 0.25, dernierTirE = -99,
		angleCouronne = 0, angleAnneau = 0,
	}
	local attr = vue.attributs or {}
	for nom, piece in pairs(info.pieces) do
		if piece.p then
			if nom == "Ame_Sceau" then
				table.insert(rq.sceau, piece.p)
				piece.p.Material = Enum.Material.Neon
				piece.p.Color = SCEAU_PALIERS[0]
			elseif string.sub(nom, 1, 4) == "Ame_" or nom == "Barillet_Ame" then
				table.insert(rq.ames, piece.p)
				piece.p.Material = Enum.Material.Neon
				piece.p.Color = AME_ROYALE
			end
		end
	end
	-- Repères exportés automatiquement par ArenaServer depuis Marqueur_Axe*
	rq.axeLG = (typeof(attr.AxeLinceul_G) == "Vector3") and attr.AxeLinceul_G or Vector3.new(-0.14, 0.76, -1.36)
	rq.axeLD = (typeof(attr.AxeLinceul_D) == "Vector3") and attr.AxeLinceul_D or Vector3.new(0.14, 0.76, -1.36)
	rq.axeCouronne = (typeof(attr.AxeCouronne) == "Vector3") and attr.AxeCouronne or Vector3.new(0, 0.74, -2.20)
	rq.axeSceau = (typeof(attr.AxeSceau) == "Vector3") and attr.AxeSceau or Vector3.new(0.15, 0.66, -0.08)

	-- Particules subtiles (volutes d'ombre + fines étincelles d'âme, atténuées à 92 % en ADS)
	local poignee = info.pieces.Handle and info.pieces.Handle.p
	if poignee then
		local ech = poignee.Size.X / 0.25
		local e = ech / 0.25
		local function repere(nom, pos)
			local a = Instance.new("Attachment")
			a.Name = nom
			a.Position = pos * ech
			a.Parent = poignee
			return a
		end
		local bout = vue.bout and vue.bout.Position / ech or Vector3.new(0, 0.74, -2.3)
		local aBout = repere("RqBout", bout)
		local aBar = repere("RqBarillet", centre or Vector3.new(0, 0.60, -0.45))
		local aSceau = repere("RqSceau", rq.axeSceau)

		-- Fines volutes d'ombre autour du barillet / canon (mystique, jamais envahissant)
		rq.brume = emetteur(aBar, {
			Texture = "rbxasset://textures/particles/smoke_main.dds",
			Color = ColorSequence.new(BRUME_NOIRE, Color3.fromRGB(72, 24, 138)),
			LightEmission = 0.25, LockedToPart = false,
			Lifetime = nombre(0.45, 0.85), Speed = nombre(0.08 * e, 0.24 * e), SpreadAngle = Vector2.new(180, 180),
			Acceleration = Vector3.new(0, 0.38 * e, 0), Drag = 2.2,
			Rotation = nombre(0, 360), RotSpeed = nombre(-50, 50),
			Size = suite(0, 0.024 * e, 0.4, 0.068 * e, 1, 0.11 * e),
			Transparency = suite(0, 0.72, 0.35, 0.62, 1, 1),
		})
		-- Étincelles d'âme améthyste (sursauts : sortie, tir, recharge, inspection, kill, série 5+)
		rq.amesPart = emetteur(aBout, {
			Texture = "rbxasset://textures/particles/sparkles_main.dds",
			EmissionDirection = Enum.NormalId.Front,
			Color = ColorSequence.new(AME_BLANCHE, AME_ROYALE),
			LightEmission = 0.9,
			Lifetime = nombre(0.32, 0.72), Speed = nombre(0.25 * e, 0.95 * e), SpreadAngle = Vector2.new(55, 55),
			Acceleration = Vector3.new(0, 0.75 * e, 0), Drag = 2.4,
			Rotation = nombre(0, 360),
			Size = suite(0, 0.022 * e, 0.5, 0.014 * e, 1, 0),
			Transparency = suite(0, 0.08, 0.7, 0.32, 1, 1),
		})
		-- Aura fine sur le Sceau 3D (activée sur kill, battements d'inspection et série 5+)
		rq.sceauPart = emetteur(aSceau, {
			Texture = "rbxasset://textures/particles/sparkles_main.dds",
			Color = ColorSequence.new(AME_BLANCHE, AME_ROYALE),
			LightEmission = 0.95, LockedToPart = true,
			Lifetime = nombre(0.28, 0.58), Speed = nombre(0.05 * e, 0.22 * e), SpreadAngle = Vector2.new(180, 180),
			Acceleration = Vector3.new(0, 0.35 * e, 0), Drag = 2.0,
			Size = suite(0, 0.016 * e, 1, 0),
			Transparency = suite(0, 0.1, 0.7, 0.35, 1, 1),
		})
	end
	info.requiem = rq
	return rq
end

function M.nettoyer(info)
	local rq = info and info.requiem
	if not rq then return end
	arreterAnim(rq, "recharge")
	arreterAnim(rq, "inspect")
	arreterAnim(rq, "sortie")
	arreterAnim(rq, "attenteAppel")
	arreterAnim(rq, "attenteLame")
end

function M.kill(info, rang)
	local rq = info and info.requiem
	if not rq then return end
	rq.killT = os.clock()
	rq.killRang = math.max(1, math.floor(tonumber(rang) or 1))
end

---------------------------------------------------------------------------
-- 5. CARTOUCHES INDIVIDUELLES (tir + recharge télékinétique + halo étoilé inspection)
---------------------------------------------------------------------------
local function animerCartouches(rq, etat, t, cfBar, ex, etoileFact)
	local K, R = rq.cartouches, RECH
	local n = math.floor(rq.angleBarillet / math.rad(60) + 0.5)
	local tirees = math.clamp(6 - math.floor(tonumber(etat.balles) or 6), 0, 6)
	local duree = etat.rechargeDuree or 2.0
	local p = etat.recharge and math.clamp((t - etat.recharge) / duree, 0, 1) or nil

	for k = 0, 5 do
		local ch = K.chambres[k]
		local visible, decal, tourne = true, nil, nil
		if p and p >= R.ejection then
			if p < R.cache then
				-- Éjection télékinétique : les 6 étuis reculent et s'évanouissent en spirale vers l'arrière
				local tau = (p - R.ejection) * duree - ((k * 5) % 6) * 0.009
				if tau > 0 then
					local s = ch.r * (2.5 * math.min(tau / 0.06, 1) + 22 * tau + 40 * tau * tau)
					decal = K.arriere * s + ch.radial * (ch.r * 3.4 * tau / 0.22)
					tourne = CFrame.fromAxisAngle(ch.radial:Cross(K.arriere), tau * 10)
				end
			else
				-- 6 cartouches maudites rentrant UNE PAR UNE (0,78 .. 1,28 s) avec arc télékinétique
				local j = (k - n) % 6
				local cale = R.chargement + j * R.pas
				if p < cale - R.glisse then
					visible = false
				elseif p < cale then
					local u = out3((p - (cale - R.glisse)) / R.glisse)
					decal = K.arriere * (ch.r * 2.8 * (1 - u)) + ch.radial * (ch.r * 1.6 * (1 - u))
				end
			end
		elseif etoileFact and etoileFact > 0.001 then
			-- Acte 2 de l'inspection : les balles présentes s'épanouissent en halo étoilé autour du barillet !
			if ((n - 1 - k) % 6) < tirees then
				visible = false
			else
				decal = ch.radial * (ch.r * 2.35 * etoileFact) + K.arriere * (ch.r * 1.15 * etoileFact)
				tourne = CFrame.Angles(0, 0, etoileFact * math.rad(42))
			end
		elseif ((n - 1 - k) % 6) < tirees then
			visible = false
		end

		local p0 = ch.piece.p
		local cible = visible and 0 or 1
		if p0.Transparency ~= cible then p0.Transparency = cible end
		if decal or tourne then
			local c0 = ch.c0
			ex[ch.piece.nom] = cfBar * CFrame.new(c0 + (decal or Vector3.zero)) * (tourne or CFrame.identity) * CFrame.new(-c0)
		end
	end
end

---------------------------------------------------------------------------
-- 6. BOUCLE PAR IMAGE (`M.offsets`)
---------------------------------------------------------------------------
local function unique(rq, cle, valeur)
	if valeur == nil or rq.faits[cle] == valeur then return false end
	rq.faits[cle] = valeur
	return true
end
local function emettre(e, n) if e and n > 0 then e:Emit(n) end end

function M.offsets(info, vue, etat, t)
	local rq = info.requiem or preparer(info, vue, etat.centre)
	local C = etat.centre
	local vol = etat.volume or 0.8
	local ads = etat.ads or 0
	local serie = math.clamp(math.floor(tonumber(etat.serie) or 0), 0, 5)
	local dt = math.clamp(t - (rq.tPrec or t), 0, 0.1)
	rq.tPrec = t
	local echK = C and math.max(C.Y / 0.060, 0.4) or 10 -- échelle Blender -> outil (~10)

	-- 1) Indexation cumulative réelle du barillet de 60° à chaque tir
	if etat.tir and etat.tir > 0 and etat.tir ~= rq.dernierTirIndex then
		rq.dernierTirIndex = etat.tir
		rq.angleBarilletPrec = rq.angleBarillet
		rq.angleBarillet += math.rad(60)
		rq.tirIndexDebut = etat.tir
	end
	local tourBar = rq.angleBarillet
	if rq.tirIndexDebut then
		local d = t - rq.tirIndexDebut
		if d >= 0 and d < 0.15 then
			tourBar = rq.angleBarilletPrec + (rq.angleBarillet - rq.angleBarilletPrec) * outBack(seg(d, 0.012, 0.125), 1.1)
		end
	end

	-- 2) État des mécanismes surnaturels : linceul (0..1), couronne (avance + rotation), barillet (lévitation)
	local linc = (0.04 + 0.03 * math.sin(t * 2.1)) * (1 - ads * 0.90) -- respiration spectrale vivante au repos
	if serie >= 5 then linc += (0.10 + 0.04 * math.sin(t * 3.8)) * (1 - ads * 0.88) end
	local courAv = 0
	local courRotExtra = 0
	local barLev = Vector3.zero
	local barRotExtra = 0
	local etoileFact = 0
	local detente = 0
	local ignorerBarillet = false

	-- Rotation continue lente & hypnotique de l'anneau runique du barillet
	local vitAnneau = (serie >= 5) and 1.35 or 0.65

	-- 3) SORTIE (0,78 s)
	local s = etat.sortie and (t - etat.sortie) or 99
	if s >= 0 and s < 0.85 then
		if unique(rq, "sortie", etat.sortie) then
			jouerAnim(rq, "sortie", vol, 1, 1.5)
		end
		-- Les linceuls flottent ouverts pendant la montée puis claquent proprement à 0,36 s !
		linc = math.max(linc, 0.68 * plateau(s, 0.02, 0.14, 0.29, 0.365))
		courAv = math.max(courAv, 0.45 * plateau(s, 0.02, 0.16, 0.28, 0.365))
		courRotExtra += math.rad(90) * (1 - out3(seg(s, 0.0, 0.36)))
		if s >= 0.355 and s < 0.50 and unique(rq, "sortieBurst", etat.sortie) then
			emettre(rq.amesPart, 7)
			emettre(rq.sceauPart, 6)
		end
	end

	-- 4) TIR : détonation compétitive PRÉSERVÉE + RQ_Tir_Couche (-8 dB) + RQ_Tir_Meca (clac linceuls 0,105 s)
	local dtTir = t - (etat.tir or -99)
	if dtTir >= 0 and dtTir < 0.32 then
		if unique(rq, "tir", etat.tir) then
			if not Tirs.jouer("Requiem", vol) then -- son tir à lui ; sinon (pas encore chargé) l'ancien
				if pret(SON.tir) then jouerFichier(SON.tir, VOL.tir * vol, 0.985 + math.random() * 0.03, 2.0) end
				if pret(SON.tirCouche) then jouerFichier(SON.tirCouche, VOL.tirCouche * vol, 1, 1.4) end
			end
			if pret(SON.tirMeca) then
				jouerFichier(SON.tirMeca, VOL.tirMeca * vol, 1, 0.9)
			else
				jouerFichier(PSE.CLAC, 0.35 * vol, 0.82, 0.5)
			end
		end
		local ft = dtTir * 60
		detente = 26 * seg(ft, 0, 1.1) * (1 - out3(seg(ft, 2.6, 9.5)))
		-- Les linceuls s'écartent sèchement à la détonation puis claquent à 0,105 s (synchro RQ_Tir_Meca !)
		local reculL = plateau(dtTir, 0.0, 0.022, 0.055, 0.108) * (1 - ads * 0.45)
		linc = math.max(linc, 0.82 * reculL)
		courAv = math.max(courAv, 0.65 * reculL)
		courRotExtra += math.rad(45) * reculL
	end

	-- 5) RECHARGE TÉLÉKINÉTIQUE (2,00 s)
	if etat.recharge then
		ignorerBarillet = true
		local duree = etat.rechargeDuree or 2.0
		local p = math.clamp((t - etat.recharge) / duree, 0, 1)
		if p >= 0 and p < 1 and unique(rq, "recharge", etat.recharge) then
			jouerAnim(rq, "recharge", vol, 2.0 / duree, duree + 0.8)
		end
		-- Lévitation hors de la carcasse (vers la gauche -X & un peu vers le haut +Y) de 0,04 à 0,69 (1,38 s)
		local lev = outBack(seg(p, RECH.ouvre, RECH.ouvre + 0.09), 1.15) * (1 - in2(seg(p, RECH.ferme - 0.045, RECH.ferme)))
		local oscY = math.sin(t * 7.5) * 0.0025 * echK * lev
		barLev = Vector3.new(-0.046 * echK * lev, 0.014 * echK * lev + oscY, -0.004 * echK * lev)
		barRotExtra += math.rad(540) * io3(seg(p, RECH.ouvre, RECH.ferme))
		vitAnneau = 5.5
		-- Les linceuls restent entrouverts pendant la lévitation et se scellent à p=0,75 (1,50 s)
		linc = math.max(linc, 0.58 * plateau(p, RECH.ouvre, RECH.ouvre + 0.08, RECH.ferme + 0.02, RECH.linceuls + 0.03))
		courAv = math.max(courAv, 0.40 * plateau(p, RECH.ouvre, RECH.ouvre + 0.10, RECH.ferme, RECH.linceuls))
		if p >= RECH.ejection and p < RECH.ejection + 0.08 and unique(rq, "rechEject", etat.recharge) then
			emettre(rq.brume, 9)
			emettre(rq.amesPart, 6)
		end
		if p >= RECH.ferme and p < RECH.ferme + 0.08 and unique(rq, "rechClac", etat.recharge) then
			emettre(rq.amesPart, 10)
			emettre(rq.sceauPart, 8)
		end
	elseif rq.faits.recharge then
		rq.faits.recharge = nil
		arreterAnim(rq, "recharge")
	end

	-- 6) INSPECTION RITUELLE EN 4 ACTES (4,60 s)
	local coeurBoost = 0
	if etat.inspect and etat.inspectDuree then
		ignorerBarillet = true
		local dureeI = etat.inspectDuree
		local ti = t - etat.inspect
		if ti >= 0 and unique(rq, "inspect", etat.inspect) then
			jouerAnim(rq, "inspect", vol, 4.60 / dureeI, dureeI + 0.8)
		end
		-- Acte 1 & 4 : linceuls majestueusement déployés (0,55 -> 3,82 s) + couronne avancée & tournante
		local ouvI = plateau(ti, INSP.linceulsOuv, INSP.linceulsOuv + 0.24, INSP.linceulsFerme - 0.10, INSP.linceulsFerme + 0.04)
		linc = math.max(linc, 0.96 * ouvI)
		courAv = math.max(courAv, 0.95 * plateau(ti, INSP.couronne, INSP.couronne + 0.22, INSP.linceulsFerme - 0.12, INSP.linceulsFerme))
		courRotExtra += math.rad(360) * io3(seg(ti, INSP.couronne, INSP.linceulsFerme))
		-- Acte 2 : barillet en lévitation télékinétique (1,12 -> 3,65 s) + halo étoilé des 6 cartouches (1,75 s)
		local levI = outBack(seg(ti, INSP.barDetache, INSP.barDetache + 0.24), 1.1) * (1 - in2(seg(ti, INSP.barClac - 0.14, INSP.barClac)))
		if levI > 0.001 then
			barLev = Vector3.new(-0.042 * echK * levI, (0.016 + 0.004 * math.sin(t * 5.2)) * echK * levI, 0)
			barRotExtra += math.rad(720) * io3(seg(ti, INSP.barDetache, INSP.barClac))
			vitAnneau = 4.2
		end
		etoileFact = plateau(ti, INSP.etoile - 0.06, INSP.etoile + 0.16, INSP.etoile + 0.56, INSP.etoile + 0.76)
		-- Acte 3 : 2 battements de cœur cathédrale sur le Sceau 3D (2,55 s & 2,95 s)
		coeurBoost = 0.72 * pic(ti - INSP.coeur1, 0.05, 0.30) + 0.95 * pic(ti - INSP.coeur2, 0.05, 0.36)
		if ti >= INSP.etoile and ti < INSP.etoile + 0.15 and unique(rq, "inspEtoile", etat.inspect) then
			emettre(rq.amesPart, 12)
		end
		if ti >= INSP.coeur1 and ti < INSP.coeur1 + 0.12 and unique(rq, "inspCoeur1", etat.inspect) then
			emettre(rq.sceauPart, 10)
			emettre(rq.brume, 6)
		end
		if ti >= INSP.coeur2 and ti < INSP.coeur2 + 0.12 and unique(rq, "inspCoeur2", etat.inspect) then
			emettre(rq.sceauPart, 14)
			emettre(rq.amesPart, 10)
		end
		if ti >= INSP.barClac and ti < INSP.barClac + 0.12 and unique(rq, "inspClac", etat.inspect) then
			emettre(rq.amesPart, 10)
		end
	elseif rq.faits.inspect then
		rq.faits.inspect = nil
		arreterAnim(rq, "inspect")
	end

	-- 7) ATTENTES PERSONNALISÉES (annulées proprement dès qu'on bouge ou tire)
	local gesteAct = etat.geste
	if gesteAct == "attenteRequiemAppel" and etat.gesteDebut then
		local g = t - etat.gesteDebut
		if unique(rq, "attAppel", etat.gesteDebut) then
			jouerAnim(rq, "attenteAppel", vol, 1, 2.8)
		end
		linc = math.max(linc, 0.58 * plateau(g, 0.42, 0.62, 1.50, 1.72))
		courAv = math.max(courAv, 0.42 * plateau(g, 0.48, 0.68, 1.48, 1.68))
		coeurBoost = math.max(coeurBoost, 0.70 * pic(g - 1.05, 0.08, 0.48))
		if g >= 1.05 and g < 1.20 and unique(rq, "attAppelB", etat.gesteDebut) then
			emettre(rq.sceauPart, 8)
			emettre(rq.brume, 6)
		end
	elseif rq.faits.attAppel then
		rq.faits.attAppel = nil
		arreterAnim(rq, "attenteAppel")
	end

	if gesteAct == "attenteRequiemLame" and etat.gesteDebut then
		local g = t - etat.gesteDebut
		if unique(rq, "attLame", etat.gesteDebut) then
			jouerAnim(rq, "attenteLame", vol, 1, 2.5)
		end
		courAv = math.max(courAv, 0.65 * plateau(g, 0.18, 0.30, 1.02, 1.15))
		courRotExtra += math.rad(720) * (1 - (1 - seg(g, 0.22, 1.12)) ^ 2.2)
		vitAnneau = 7.0 * plateau(g, 0.20, 0.28, 1.04, 1.14) + 0.65
		linc = math.max(linc, 0.36 * cloche(g, 0.20, 1.16))
		if g >= 1.12 and g < 1.24 and unique(rq, "attLameB", etat.gesteDebut) then
			emettre(rq.amesPart, 8)
		end
	elseif rq.faits.attLame then
		rq.faits.attLame = nil
		arreterAnim(rq, "attenteLame")
	end

	-- 8) KILLSTREAK & ÉNERGIE SPECTRALE
	if etat.tir and etat.tir > 0 and etat.tir ~= rq.dernierTirE then
		rq.dernierTirE = etat.tir
		rq.energie = math.min(1, rq.energie + 0.24)
	end
	if t - (etat.tir or -99) > 0.55 then
		rq.energie = math.max(0.22, rq.energie - 0.20 * dt)
	end
	local killBoost = ((rq.killRang >= 5) and 0.95 or 0.65) * pic(t - rq.killT, 0.04, 0.65)
	if rq.killT > 0 and unique(rq, "killFx", rq.killT) then
		emettre(rq.amesPart, (rq.killRang >= 5) and 18 or 9)
		emettre(rq.sceauPart, (rq.killRang >= 5) and 14 or 7)
		emettre(rq.brume, (rq.killRang >= 5) and 10 or 5)
	end

	-- Particules continues discrètes (série 5+ ou inspection ; quasi coupées en ADS pour zéro distraction)
	local visPart = 1 - ads * 0.92
	local auraActive = (serie >= 5 or (etat.inspect ~= nil)) and visPart > 0.2
	if rq.brume then
		rq.brume.Rate = auraActive and math.floor(((serie >= 5) and 7 or 4) * visPart) or 0
		rq.brume.Enabled = rq.brume.Rate > 0
	end
	if rq.sceauPart then
		rq.sceauPart.Rate = (serie >= 5 and visPart > 0.2) and math.floor(8 * visPart) or 0
		rq.sceauPart.Enabled = rq.sceauPart.Rate > 0
	end
	if rq.amesPart then
		rq.amesPart.Rate = (serie >= 5 and visPart > 0.2) and math.floor(4 * visPart) or 0
		rq.amesPart.Enabled = rq.amesPart.Rate > 0
	end

	-- Couleurs dynamiques des pièces Neon (`Ame_*`, `Barillet_Ame`, `Ame_Sceau`)
	local resp = 0.08 * math.sin(t * 2.2)
	local nivAme = math.clamp(rq.energie + resp + 0.30 * pic(dtTir, 0.015, 0.16) + killBoost + coeurBoost
		+ ((serie >= 5) and 0.22 or 0), 0, 1)
	local colAme = couleurAme(nivAme)
	for _, p in ipairs(rq.ames) do p.Color = colAme end

	local colSceau = SCEAU_PALIERS[serie]:Lerp(AME_BLANCHE, math.clamp(killBoost * 0.85 + coeurBoost * 0.90
		+ ((serie >= 5) and (0.14 + 0.10 * math.sin(t * 6.5)) or 0), 0, 0.95))
	for _, p in ipairs(rq.sceau) do p.Color = colSceau end

	-- 9) CONSTRUCTION DES OFFSETS DES PIÈCES (repère de l'outil : +X droite, +Y haut, -Z avant)
	rq.angleAnneau = (rq.angleAnneau - vitAnneau * dt) % (math.pi * 2)
	local ex = {}
	if ignorerBarillet then ex.ignorerBarillet = true end

	-- Linceuls flottants : s'écartent vers l'extérieur (+Y léger, -X pour G, +X pour D) et pivotent en ailes
	local angL = math.rad(25) * linc
	local ecX = 0.0082 * echK * linc
	local ecY = 0.0018 * echK * linc
	local cfLG = CFrame.new(-ecX, ecY, 0) * autour(rq.axeLG, CFrame.Angles(0, 0, angL))
	local cfLD = CFrame.new(ecX, ecY, 0) * autour(rq.axeLD, CFrame.Angles(0, 0, -angL))
	ex.Linceul_G, ex.Ame_Linceul_G = cfLG, cfLG
	ex.Linceul_D, ex.Ame_Linceul_D = cfLD, cfLD

	-- Couronne avant autour de la bouche : glisse vers l'avant (-Z) et tourne autour de Z
	local cfCour = CFrame.new(0, 0, -0.0095 * echK * courAv) * autour(rq.axeCouronne, CFrame.Angles(0, 0, courRotExtra))
	ex.Couronne_Avant = cfCour

	-- Cristal flottant du pommeau (oscillation verticale douce)
	ex.Ame_Pommeau = CFrame.new(0, math.sin(t * 3.0) * 0.0016 * echK, 0)

	-- Barillet + Anneau contrarotatif + Veines d'âme + 6 Cartouches individuelles
	if C then
		local cfBar = CFrame.new(barLev) * autour(C, CFrame.Angles(0, 0, tourBar + barRotExtra))
		local cfAnn = CFrame.new(barLev) * autour(C, CFrame.Angles(0, 0, rq.angleAnneau - barRotExtra * 0.5))
		local cfDet = vue.axeDetente and autour(vue.axeDetente, CFrame.Angles(-math.rad(detente), 0, 0)) or nil
		for nom, _ in pairs(info.pieces) do
			if nom == "Barillet_Anneau" then
				ex[nom] = cfAnn
			elseif string.sub(nom, 1, 8) == "Barillet" then
				ex[nom] = cfBar
			elseif cfDet and string.sub(nom, 1, 7) == "Detente" then
				ex[nom] = cfDet
			end
		end
		if rq.cartouches == nil then rq.cartouches = preparerCartouches(info, vue, C) end
		if rq.cartouches then animerCartouches(rq, etat, t, cfBar, ex, etoileFact) end
	end

	return ex
end

---------------------------------------------------------------------------
-- 7. RECHARGE TÉLÉKINÉTIQUE (2,00 s) — Geste de la main droite
---------------------------------------------------------------------------
function M.recharge(p)
	-- 0,00-0,10 : inclinaison aristocratique vers la gauche -> barillet se détache en lévitation
	-- 0,15-0,28 : légère levée télékinétique -> expulsion des 6 étuis (0,34 s = p=0,17)
	-- 0,35-0,66 : maintien stable face à soi, micro-impulsion douce à chaque cartouche (0,78..1,28 s)
	-- 0,68-0,75 : coup de poignet sec -> le barillet claque télékinétiquement (1,38 s = p=0,69)
	-- 0,76-0,92 : redressement noble, chien armé (1,74 s = p=0,87), retour parfait à 0
	local ouvre = outBack(seg(p, 0.00, 0.09), 1.1) * (1 - doux(seg(p, 0.67, 0.76)))
	local eject = cloche(p, 0.14, 0.25)
	local charge = doux(seg(p, 0.28, 0.38)) * (1 - doux(seg(p, 0.63, 0.69)))
	local bal = 0
	for j = 0, 5 do
		local c = RECH.chargement + j * RECH.pas
		bal += cloche(p, c - 0.012, c + 0.020)
	end
	local clac = cloche(p, 0.675, 0.745)
	local chien = cloche(p, 0.855, 0.895)

	local x = -0.16 * ouvre + 0.04 * charge + 0.12 * clac
	local y =  0.10 * ouvre + 0.07 * eject - 0.04 * charge - 0.009 * bal + 0.025 * clac
	local z =  0.06 * ouvre + 0.14 * charge - 0.04 * clac
	local rx =  0.18 * ouvre + 0.24 * eject - 0.22 * charge - 0.028 * bal + 0.06 * clac - 0.04 * chien
	local ry =  0.22 * ouvre + 0.12 * charge - 0.14 * clac
	local rz =  0.52 * ouvre + 0.08 * charge + 0.025 * bal - 0.42 * clac

	local geste = CFrame.new(x, y, z) * CFrame.Angles(rx, ry, rz)
	-- bascule=0 (le barillet lévite librement via M.offsets au lieu de simplement pivoter sur grue)
	return geste, 0, 0
end

---------------------------------------------------------------------------
-- 8. EFFET DE TIR EN BOUCHE (Éclair améthyste sombre + anneau spectral + fumée noire)
---------------------------------------------------------------------------
function M.tir(position, direction, echelle, parent)
	local k = echelle or 1
	parent = parent or workspace
	local dir = (typeof(direction) == "Vector3" and direction.Magnitude > 1e-3) and direction.Unit or Vector3.zAxis
	local p = Instance.new("Part")
	p.Name = "RequiemTir"
	p.Anchored, p.CanCollide, p.CanQuery, p.CanTouch, p.CastShadow = true, false, false, false, false
	p.Transparency = 1
	p.Size = Vector3.one * 0.05
	p.CFrame = CFrame.lookAt(position, position + dir)
	p.Parent = parent

	-- Flash spectral directionnel (élégant, court, ne bouche JAMAIS la visée en combat !)
	local etinc = emetteur(p, {
		Texture = "rbxasset://textures/particles/sparkles_main.dds",
		EmissionDirection = Enum.NormalId.Front,
		Color = ColorSequence.new(AME_BLANCHE, AME_ROYALE),
		LightEmission = 1,
		Lifetime = nombre(0.14, 0.34), Speed = nombre(7 * k, 16 * k), SpreadAngle = Vector2.new(26, 26),
		Drag = 4.5, Acceleration = Vector3.new(0, 1.4 * k, 0),
		Size = suite(0, 0.10 * k, 0.4, 0.06 * k, 1, 0),
		Transparency = suite(0, 0, 0.65, 0.25, 1, 1),
	})
	-- Courte bouffée de brume d'obsidienne
	local brume = emetteur(p, {
		Texture = "rbxasset://textures/particles/smoke_main.dds",
		EmissionDirection = Enum.NormalId.Front,
		Color = ColorSequence.new(Color3.fromRGB(48, 22, 86), BRUME_NOIRE),
		LightEmission = 0.2,
		Lifetime = nombre(0.24, 0.48), Speed = nombre(2.5 * k, 6.5 * k), SpreadAngle = Vector2.new(18, 18),
		Drag = 5, Acceleration = Vector3.new(0, 1.0 * k, 0),
		Rotation = nombre(0, 360), RotSpeed = nombre(-80, 80),
		Size = suite(0, 0.18 * k, 0.5, 0.48 * k, 1, 0.72 * k),
		Transparency = suite(0, 0.42, 0.45, 0.68, 1, 1),
	})
	etinc:Emit(9)
	brume:Emit(4)

	-- Étoile gothique 4 pointes éphémère à la bouche (0,09 s — écho direct au Sceau Requiem, zéro gêne ADS)
	local baseCF = CFrame.lookAt(position + dir * (0.14 * k), position + dir)
	for i = 0, 1 do
		local br = Instance.new("Part")
		br.Name = "RqEtoileTir"
		br.Material = Enum.Material.Neon
		br.Color = AME_ROYALE
		br.Anchored, br.CanCollide, br.CanQuery, br.CanTouch, br.CastShadow = true, false, false, false, false
		br.Size = Vector3.new(0.024 * k, 0.24 * k, 0.024 * k)
		br.CFrame = baseCF * CFrame.Angles(0, 0, i * math.pi / 2 + math.pi / 4)
		br.Transparency = 0.22
		br.Parent = parent
		TweenService:Create(br, TweenInfo.new(0.095, Enum.EasingStyle.Quad, Enum.EasingDirection.Out), {
			Size = Vector3.new(0.012 * k, 0.68 * k, 0.012 * k),
			Transparency = 1,
		}):Play()
		Debris:AddItem(br, 0.12)
	end

	local lum = Instance.new("PointLight")
	lum.Color = AME_ROYALE
	lum.Range = 8 * math.max(k, 0.45)
	lum.Brightness = 2.6
	lum.Shadows = false
	lum.Parent = p
	TweenService:Create(lum, TweenInfo.new(0.11), { Brightness = 0 }):Play()
	Debris:AddItem(p, 0.65)
end

-- Tir d'un AUTRE joueur au Requiem : couche spectrale en 3D (détonation adverse intacte)
function M.tirDistant(position, volume, parent)
	if not pret(SON.tirCouche) then return false end
	local a = Instance.new("Attachment")
	a.WorldPosition = position
	a.Parent = workspace.Terrain
	local son = modeleSon(SON.tirCouche):Clone()
	son.Name = "RequiemDistant"
	son.Volume = 0.55 * (volume or 0.8)
	son.PlaybackSpeed = 0.98 + math.random() * 0.04
	son.RollOffMode = Enum.RollOffMode.InverseTapered
	son.RollOffMinDistance = 18
	son.RollOffMaxDistance = 300
	son.Parent = a
	son:Play()
	Debris:AddItem(a, 1.4)
	return true
end

return M
