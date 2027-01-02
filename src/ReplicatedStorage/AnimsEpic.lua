--[[
	SIX SHOTS — « EPIC v2 » (Tier 4 Violet — Refonte complète des 10 Sheriffs Épiques) :
	Astral, Obsidian, Seraph, Specter, Plasma, Kitsune, Kraken, Titan, Nova, Frostwyrm.
	ModuleScript « AnimsEpic » dans ReplicatedStorage, chargé par AnimsSkins (profil « Epic »).

	Chaque skin possède :
	  1. Ses propres GESTES FPS exportés dans M.GESTES (fusionnés dans GESTES de ClientJeu) :
	     - sortieEpic_<Id>   (0.64..0.80 s, fenêtre bloque homogène 0.34..0.38 s)
	     - inspectEpic_<Id>  (3.90..4.30 s, mise en valeur dédiée du design & des pièces mobiles)
	     - attenteEpic_<Id>  (1.80..2.50 s, annulable instantanément)
	  2. Sa propre manipulation de RECHARGE (M.recharge(vue, p), durée compétitive fixe 2.00 s)
	     avec 6 cartouches individuelles Barillet_Cartouche_1..6.
	  3. Sa propre cinématique mécanique par image (M.offsets(vue, etat, t)) pilotant les pièces
	     articulées exclusives du modèle autour de ses marqueurs Marqueur_Axe*, atténuée proprement
	     en ADS pour garder une ligne de mire irréprochable.
	  4. Sa propre identité sonore (E_<Id>_{Sortie,Inspect,Recharge,TirMeca,Kill}.wav + secours
	     sculpté si non chargé) et son effet de bouche dédié (M.tir / M.tirDistant) sans jamais
	     modifier les mécaniques ou l'équilibrage du Sheriff.
]]
local M = {}
local Color3 = require(game:GetService("ReplicatedStorage"):WaitForChild("CouleursSkins")).pour(script) -- (2026-12-23) couleurs à 10 Robux : voir CouleursSkins
local Tirs = require(game:GetService("ReplicatedStorage"):WaitForChild("TirsSkins")) -- (2027-01-02) le tir de chaque skin

local SoundService = game:GetService("SoundService")
local TweenService = game:GetService("TweenService")
local Debris = game:GetService("Debris")
local ContentProvider = game:GetService("ContentProvider")

local BLANC = Color3.new(1, 1, 1)
local SOMBRE_LUEUR = Color3.fromRGB(16, 18, 26)

---------------------------------------------------------------------------
-- 1. IDENTITÉS VISUELLES & AUDIO PAR SKIN
---------------------------------------------------------------------------
local IDS_EPICS = {
	"Astral", "Obsidian", "Seraph", "Specter", "Plasma",
	"Kitsune", "Kraken", "Titan", "Nova", "Frostwyrm",
}
M.IDS = IDS_EPICS

local PALETTES = {
	Astral    = { lueur = Color3.fromRGB(110, 232, 255), sec = Color3.fromRGB(228, 190, 102), repos = 0.72 },
	Obsidian  = { lueur = Color3.fromRGB(255, 96, 26),   sec = Color3.fromRGB(186, 110, 68),  repos = 0.58 },
	Seraph    = { lueur = Color3.fromRGB(255, 224, 118), sec = Color3.fromRGB(236, 230, 218), repos = 0.76 },
	Specter   = { lueur = Color3.fromRGB(48, 255, 202),  sec = Color3.fromRGB(174, 184, 192), repos = 0.62 },
	Plasma    = { lueur = Color3.fromRGB(196, 74, 255),  sec = Color3.fromRGB(214, 136, 74),  repos = 0.78 },
	Kitsune   = { lueur = Color3.fromRGB(255, 76, 148),  sec = Color3.fromRGB(226, 184, 92),  repos = 0.70 },
	Kraken    = { lueur = Color3.fromRGB(28, 238, 224),  sec = Color3.fromRGB(202, 152, 84),  repos = 0.68 },
	Titan     = { lueur = Color3.fromRGB(255, 174, 34),  sec = Color3.fromRGB(234, 170, 44),  repos = 0.66 },
	Nova      = { lueur = Color3.fromRGB(255, 76, 224),  sec = Color3.fromRGB(216, 222, 234), repos = 0.74 },
	Frostwyrm = { lueur = Color3.fromRGB(92, 208, 255),  sec = Color3.fromRGB(202, 234, 255), repos = 0.70 },
}

-- Détonation compétitive du Sheriff (AS_gun_shot-02 sous licence, lisible en duel) + sons de secours sous licence
local BASE_SON = {
	tir      = "rbxassetid://128598607431847",
	tirMeca  = "rbxassetid://81686495303344",
	vide     = "rbxassetid://99566714306299",
	sortie   = "rbxassetid://115637968934869",
	recharge = "rbxassetid://100163426508771",
	inspect  = "rbxassetid://90802374665041",
	whoosh   = "rbxassetid://9125517884",
	clic     = "rbxassetid://9116785204",
	clac     = "rbxassetid://16480551554",
	carillon = "rbxassetid://97831431233822",
	tic      = "rbxassetid://99779642647996",
	clunk    = "rbxassetid://9125626478",
	verre    = "rbxassetid://9114604477",
	cristal  = "rbxassetid://9125611419",
	bulles   = "rbxassetid://9120310416",
	pression = "rbxassetid://9113044832",
	kills = {
		"rbxassetid://138356951982818",
		"rbxassetid://115427401611639",
		"rbxassetid://114121044742102",
		"rbxassetid://113301510869130",
		"rbxassetid://117606746407196",
	},
}

-- Pistes audio 100 % sur mesure par skin (audio/epic_v2/E_<Id>_*.wav, dont 50 pistes crescendo Kill_1..5)
local SONS_CUSTOM = {
	Astral = {
		sortie = "rbxassetid://122356440715492", inspect = "rbxassetid://91284367506026",
		recharge = "rbxassetid://89871630782299", tirMeca = "rbxassetid://70650252293981",
		kill = "rbxassetid://119764401687273",
		kills = {
			"rbxassetid://136785183616448", "rbxassetid://106576023020469", "rbxassetid://84982027719638",
			"rbxassetid://85091016570392", "rbxassetid://93923286988650",
		},
	},
	Obsidian = {
		sortie = "rbxassetid://76957181046742", inspect = "rbxassetid://72712102027872",
		recharge = "rbxassetid://111585184997661", tirMeca = "rbxassetid://87387642602710",
		kill = "rbxassetid://101153699214889",
		kills = {
			"rbxassetid://101866584551982", "rbxassetid://133888195868240", "rbxassetid://78580538600476",
			"rbxassetid://92733445738003", "rbxassetid://97218557998761",
		},
	},
	Seraph = {
		sortie = "rbxassetid://84712453193187", inspect = "rbxassetid://98349923001743",
		recharge = "rbxassetid://111266160460704", tirMeca = "rbxassetid://93566224621620",
		kill = "rbxassetid://139779408126245",
		kills = {
			"rbxassetid://119228183818984", "rbxassetid://90039851691485", "rbxassetid://119822847697897",
			"rbxassetid://131503454228314", "rbxassetid://128076358079878",
		},
	},
	Specter = {
		sortie = "rbxassetid://106505397696375", inspect = "rbxassetid://119448355629667",
		recharge = "rbxassetid://71198403456545", tirMeca = "rbxassetid://109501555757574",
		kill = "rbxassetid://92663966239371",
		kills = {
			"rbxassetid://135312103395467", "rbxassetid://114921975595807", "rbxassetid://88946960864735",
			"rbxassetid://110789396185906", "rbxassetid://90620668801234",
		},
	},
	Plasma = {
		sortie = "rbxassetid://74384020133793", inspect = "rbxassetid://137521836431503",
		recharge = "rbxassetid://87579428241127", tirMeca = "rbxassetid://137216214012483",
		kill = "rbxassetid://117559392728350",
		kills = {
			"rbxassetid://109072538162354", "rbxassetid://119709232514804", "rbxassetid://76833741586293",
			"rbxassetid://127887540941779", "rbxassetid://136939209580205",
		},
	},
	Kitsune = {
		sortie = "rbxassetid://107601730396612", inspect = "rbxassetid://126376548407046",
		recharge = "rbxassetid://123713289629061", tirMeca = "rbxassetid://99776287727946",
		kill = "rbxassetid://125377743387137",
		kills = {
			"rbxassetid://94363395841401", "rbxassetid://84764527517692", "rbxassetid://136846088334190",
			"rbxassetid://90905827032364", "rbxassetid://106194636588267",
		},
	},
	Kraken = {
		sortie = "rbxassetid://74665823639089", inspect = "rbxassetid://92830802536739",
		recharge = "rbxassetid://77296587885213", tirMeca = "rbxassetid://84176329747690",
		kill = "rbxassetid://78956695039596",
		kills = {
			"rbxassetid://111764788672315", "rbxassetid://96665052882532", "rbxassetid://135110250119494",
			"rbxassetid://95734516456036", "rbxassetid://105518455054917",
		},
	},
	Titan = {
		sortie = "rbxassetid://115928329883162", inspect = "rbxassetid://74582903095713",
		recharge = "rbxassetid://122234578930352", tirMeca = "rbxassetid://126918582642863",
		kill = "rbxassetid://101706888897502",
		kills = {
			"rbxassetid://107597311293843", "rbxassetid://133973673953982", "rbxassetid://96654471495358",
			"rbxassetid://76844783099297", "rbxassetid://84366421548149",
		},
	},
	Nova = {
		sortie = "rbxassetid://82309080959017", inspect = "rbxassetid://87920720900150",
		recharge = "rbxassetid://113256791069513", tirMeca = "rbxassetid://97086378140196",
		kill = "rbxassetid://138617757273702",
		kills = {
			"rbxassetid://87067116900235", "rbxassetid://134733756730788", "rbxassetid://84803814008417",
			"rbxassetid://125751727241275", "rbxassetid://132065479745196",
		},
	},
	Frostwyrm = {
		sortie = "rbxassetid://98237942504552", inspect = "rbxassetid://79267518753025",
		recharge = "rbxassetid://77834833615593", tirMeca = "rbxassetid://121385841873440",
		kill = "rbxassetid://138273492969396",
		kills = {
			"rbxassetid://86900914835269", "rbxassetid://92831450924677", "rbxassetid://83027672604407",
			"rbxassetid://110006576051863", "rbxassetid://113296074062756",
		},
	},
}
M.SONS_CUSTOM = SONS_CUSTOM

-- Réglages de mixage du coup de feu par skin (garde toujours la détonation Sheriff lisible en duel)
local MIX_TIR = {
	Astral    = { tirVol = 2.95, tirVit = 1.03, mecaVol = 0.95, fbId = BASE_SON.carillon, fbVol = 0.14, fbVit = 2.15 },
	Obsidian  = { tirVol = 3.15, tirVit = 0.95, mecaVol = 1.05, fbId = BASE_SON.clunk,    fbVol = 0.42, fbVit = 0.78 },
	Seraph    = { tirVol = 2.95, tirVit = 1.04, mecaVol = 0.92, fbId = BASE_SON.carillon, fbVol = 0.16, fbVit = 1.78 },
	Specter   = { tirVol = 2.35, tirVit = 1.18, mecaVol = 1.10, fbId = BASE_SON.whoosh,   fbVol = 0.24, fbVit = 2.40, eqHigh = -6 },
	Plasma    = { tirVol = 2.90, tirVit = 1.07, mecaVol = 1.05, fbId = BASE_SON.tic,      fbVol = 0.30, fbVit = 1.75 },
	Kitsune   = { tirVol = 2.95, tirVit = 1.05, mecaVol = 0.95, fbId = BASE_SON.carillon, fbVol = 0.14, fbVit = 2.52 },
	Kraken    = { tirVol = 3.05, tirVit = 0.96, mecaVol = 1.02, fbId = BASE_SON.pression, fbVol = 0.28, fbVit = 1.12 },
	Titan     = { tirVol = 3.20, tirVit = 0.92, mecaVol = 1.12, fbId = BASE_SON.clunk,    fbVol = 0.52, fbVit = 0.86 },
	Nova      = { tirVol = 2.95, tirVit = 1.06, mecaVol = 0.98, fbId = BASE_SON.verre,    fbVol = 0.14, fbVit = 1.85 },
	Frostwyrm = { tirVol = 3.00, tirVit = 1.01, mecaVol = 1.02, fbId = BASE_SON.cristal,  fbVol = 0.24, fbVit = 1.48 },
}

-- Signatures sonores de secours (utilisées uniquement si un WAV custom n'est pas encore chargé)
local SECOURS_SORTIE = {
	Astral    = { { 0.04, BASE_SON.whoosh, 0.18, 1.35, 0.3 }, { 0.38, BASE_SON.clac, 0.30, 1.32, 0.22 }, { 0.42, BASE_SON.carillon, 0.18, 1.90, 0.45 } },
	Obsidian  = { { 0.04, BASE_SON.whoosh, 0.24, 0.72, 0.35 }, { 0.24, BASE_SON.clac, 0.26, 0.84, 0.22 }, { 0.42, BASE_SON.clunk, 0.46, 0.76, 0.30 } },
	Seraph    = { { 0.06, BASE_SON.whoosh, 0.20, 1.48, 0.32 }, { 0.22, BASE_SON.carillon, 0.15, 1.50, 0.45 }, { 0.38, BASE_SON.clac, 0.26, 1.28, 0.22 }, { 0.44, BASE_SON.carillon, 0.20, 2.00, 0.55 } },
	Specter   = { { 0.04, BASE_SON.clic, 0.32, 1.75, 0.14 }, { 0.30, BASE_SON.clac, 0.34, 1.58, 0.18 }, { 0.36, BASE_SON.clic, 0.26, 2.10, 0.14 } },
	Plasma    = { { 0.12, BASE_SON.tic, 0.20, 1.15, 0.14 }, { 0.19, BASE_SON.tic, 0.22, 1.32, 0.14 }, { 0.26, BASE_SON.tic, 0.24, 1.50, 0.14 }, { 0.33, BASE_SON.tic, 0.26, 1.70, 0.16 }, { 0.40, BASE_SON.clac, 0.32, 1.30, 0.24 } },
	Kitsune   = { { 0.04, BASE_SON.whoosh, 0.22, 1.55, 0.32 }, { 0.28, BASE_SON.carillon, 0.20, 2.38, 0.35 }, { 0.38, BASE_SON.clac, 0.28, 1.42, 0.20 } },
	Kraken    = { { 0.06, BASE_SON.clunk, 0.30, 0.82, 0.26 }, { 0.24, BASE_SON.pression, 0.32, 1.15, 0.30 }, { 0.44, BASE_SON.clac, 0.32, 1.02, 0.24 } },
	Titan     = { { 0.06, BASE_SON.clunk, 0.34, 0.72, 0.28 }, { 0.28, BASE_SON.pression, 0.30, 0.92, 0.24 }, { 0.48, BASE_SON.clunk, 0.52, 0.85, 0.32 } },
	Nova      = { { 0.05, BASE_SON.whoosh, 0.20, 1.42, 0.30 }, { 0.24, BASE_SON.verre, 0.16, 1.60, 0.36 }, { 0.42, BASE_SON.clac, 0.28, 1.38, 0.22 }, { 0.48, BASE_SON.carillon, 0.16, 2.24, 0.45 } },
	Frostwyrm = { { 0.05, BASE_SON.whoosh, 0.20, 1.20, 0.30 }, { 0.26, BASE_SON.cristal, 0.28, 1.42, 0.34 }, { 0.42, BASE_SON.clac, 0.32, 1.24, 0.24 } },
}

local SECOURS_INSPECT = {
	Astral    = { { 0.55, BASE_SON.clic, 0.28, 1.55, 0.22 }, { 1.85, BASE_SON.carillon, 0.18, 1.60, 0.65 }, { 2.45, BASE_SON.carillon, 0.16, 2.00, 0.65 }, { 3.45, BASE_SON.clac, 0.30, 1.30, 0.25 } },
	Obsidian  = { { 0.85, BASE_SON.clunk, 0.34, 0.82, 0.24 }, { 1.05, BASE_SON.clunk, 0.36, 0.88, 0.24 }, { 1.25, BASE_SON.clunk, 0.38, 0.94, 0.24 }, { 1.50, BASE_SON.whoosh, 0.26, 0.62, 0.60 }, { 2.85, BASE_SON.clac, 0.32, 0.82, 0.22 }, { 3.15, BASE_SON.clunk, 0.40, 0.78, 0.28 } },
	Seraph    = { { 0.65, BASE_SON.whoosh, 0.22, 1.45, 0.42 }, { 0.85, BASE_SON.carillon, 0.20, 1.50, 0.75 }, { 1.55, BASE_SON.clic, 0.24, 1.45, 0.26 }, { 2.65, BASE_SON.whoosh, 0.24, 1.62, 0.36 }, { 3.45, BASE_SON.carillon, 0.20, 2.00, 0.65 } },
	Specter   = { { 0.65, BASE_SON.clic, 0.30, 1.85, 0.16 }, { 0.95, BASE_SON.clac, 0.28, 1.65, 0.18 }, { 1.35, BASE_SON.whoosh, 0.18, 1.80, 0.30 }, { 2.80, BASE_SON.tic, 0.22, 1.55, 0.20 }, { 3.45, BASE_SON.clac, 0.32, 1.62, 0.20 } },
	Plasma    = { { 0.75, BASE_SON.tic, 0.24, 1.15, 0.16 }, { 0.95, BASE_SON.tic, 0.26, 1.40, 0.16 }, { 1.15, BASE_SON.tic, 0.28, 1.68, 0.16 }, { 1.60, BASE_SON.whoosh, 0.22, 1.38, 0.45 }, { 3.55, BASE_SON.clac, 0.34, 1.28, 0.24 } },
	Kitsune   = { { 0.85, BASE_SON.carillon, 0.18, 2.38, 0.40 }, { 1.85, BASE_SON.whoosh, 0.26, 1.60, 0.45 }, { 2.30, BASE_SON.carillon, 0.20, 2.68, 0.40 }, { 3.30, BASE_SON.clac, 0.34, 1.48, 0.22 } },
	Kraken    = { { 0.95, BASE_SON.verre, 0.24, 1.42, 0.22 }, { 1.12, BASE_SON.verre, 0.22, 1.50, 0.22 }, { 1.75, BASE_SON.pression, 0.32, 1.05, 0.45 }, { 2.30, BASE_SON.bulles, 0.26, 1.10, 0.50 }, { 3.60, BASE_SON.clunk, 0.36, 0.88, 0.28 } },
	Titan     = { { 0.85, BASE_SON.pression, 0.32, 0.90, 0.26 }, { 0.98, BASE_SON.clunk, 0.44, 0.78, 0.24 }, { 1.45, BASE_SON.pression, 0.32, 0.95, 0.26 }, { 1.58, BASE_SON.clunk, 0.46, 0.82, 0.24 }, { 2.00, BASE_SON.clac, 0.34, 0.95, 0.28 }, { 3.60, BASE_SON.clunk, 0.50, 0.80, 0.30 } },
	Nova      = { { 0.80, BASE_SON.verre, 0.18, 1.45, 0.48 }, { 1.45, BASE_SON.carillon, 0.18, 1.80, 0.60 }, { 2.65, BASE_SON.whoosh, 0.24, 1.52, 0.36 }, { 3.45, BASE_SON.clac, 0.30, 1.40, 0.24 } },
	Frostwyrm = { { 0.80, BASE_SON.cristal, 0.30, 1.32, 0.55 }, { 1.25, BASE_SON.whoosh, 0.22, 1.35, 0.45 }, { 2.10, BASE_SON.clic, 0.26, 1.65, 0.24 }, { 3.40, BASE_SON.cristal, 0.28, 1.58, 0.30 }, { 3.44, BASE_SON.clac, 0.32, 1.24, 0.22 } },
}

local PITCH_KILL_SKIN = {
	Astral    = { base = 1.04, timbre = BASE_SON.carillon, tPitch = 1.20 },
	Obsidian  = { base = 0.92, timbre = BASE_SON.clunk,    tPitch = 0.78 },
	Seraph    = { base = 1.06, timbre = BASE_SON.carillon, tPitch = 1.35 },
	Specter   = { base = 1.12, timbre = BASE_SON.tic,      tPitch = 1.45 },
	Plasma    = { base = 1.08, timbre = BASE_SON.tic,      tPitch = 1.28 },
	Kitsune   = { base = 1.10, timbre = BASE_SON.carillon, tPitch = 1.68 },
	Kraken    = { base = 0.94, timbre = BASE_SON.pression, tPitch = 0.96 },
	Titan     = { base = 0.90, timbre = BASE_SON.clunk,    tPitch = 0.74 },
	Nova      = { base = 1.06, timbre = BASE_SON.verre,    tPitch = 1.32 },
	Frostwyrm = { base = 1.00, timbre = BASE_SON.cristal,  tPitch = 1.22 },
}

---------------------------------------------------------------------------
-- 2. CACHE AUDIO & LECTURE PROPRE (ANNULABLE PAR PISTE)
---------------------------------------------------------------------------
local dossierSons = SoundService:FindFirstChild("AnimsEpicCache")
if not dossierSons then
	dossierSons = Instance.new("Folder")
	dossierSons.Name = "AnimsEpicCache"
	dossierSons.Parent = SoundService
end
local modelesSons = {}
local function valide(id) return type(id) == "string" and id ~= "" and id ~= "rbxassetid://0" end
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
local function pret(id)
	if not valide(id) then return false end
	local m = modeleSon(id)
	return m.IsLoaded and m.TimeLength > 0
end

task.spawn(function()
	local liste, vus = {}, {}
	local function add(id)
		if valide(id) and not vus[id] then
			vus[id] = true
			table.insert(liste, modeleSon(id))
		end
	end
	for _, v in pairs(BASE_SON) do
		if type(v) == "table" then
			for _, id in ipairs(v) do add(id) end
		else
			add(v)
		end
	end
	for _, cfg in pairs(SONS_CUSTOM) do
		for _, v in pairs(cfg) do
			if type(v) == "table" then
				for _, id in ipairs(v) do add(id) end
			else
				add(v)
			end
		end
	end
	if #liste > 0 then pcall(function() ContentProvider:PreloadAsync(liste) end) end
end)

local function jouer2D(id, vol, vit, duree, eqHigh)
	if not valide(id) or (vol or 0) <= 0.002 then return nil end
	local s = modeleSon(id):Clone()
	s.Volume = vol
	s.PlaybackSpeed = vit or 1
	if eqHigh then
		local eq = Instance.new("EqualizerSoundEffect")
		eq.HighGain = eqHigh
		eq.Parent = s
	end
	s.Parent = SoundService
	s:Play()
	Debris:AddItem(s, math.max(0.35, (duree or 1.8) / math.max(0.35, vit or 1) + 0.35))
	return s
end

local function couperPiste(info, piste)
	local liste = info.pistes[piste]
	if not liste then return end
	for _, s in ipairs(liste) do
		if s and s.Parent then
			pcall(function()
				TweenService:Create(s, TweenInfo.new(0.06), { Volume = 0 }):Play()
			end)
			Debris:AddItem(s, 0.09)
		end
	end
	info.pistes[piste] = nil
end

local function ajouterPiste(info, piste, id, vol, vit, duree)
	local s = jouer2D(id, vol, vit, duree)
	if s then
		info.pistes[piste] = info.pistes[piste] or {}
		table.insert(info.pistes[piste], s)
	end
end

-- Joue le WAV custom si chargé, sinon déroule la séquence de secours calée à la milliseconde
local function declencherPiste(info, piste, debut, dt, customId, customVol, customDuree, couchesSecours, vol)
	if info.seqDebut[piste] ~= debut then
		couperPiste(info, piste)
		info.seqDebut[piste] = debut
		info.seqFait[piste] = {}
		info.seqMode[piste] = nil
	end
	if info.seqMode[piste] == nil then
		if pret(customId) then
			info.seqMode[piste] = "custom"
			if dt < 0.22 then
				ajouterPiste(info, piste, customId, (customVol or 0.92) * vol, 1, customDuree or 2.5)
			end
			return
		else
			info.seqMode[piste] = "secours"
		end
	end
	if info.seqMode[piste] == "custom" then return end
	local fait = info.seqFait[piste]
	for i, c in ipairs(couchesSecours or {}) do
		if not fait[i] and dt >= c[1] then
			fait[i] = true
			if dt <= c[1] + 0.16 then
				ajouterPiste(info, piste, c[2], c[3] * vol, c[4], c[5])
			end
		end
	end
end

---------------------------------------------------------------------------
-- 3. UTILITAIRES MATHÉMATIQUES
---------------------------------------------------------------------------
local function seg(x, a, b)
	if x <= a then return 0 elseif x >= b then return 1 end
	return (x - a) / (b - a)
end
local function out3(x) return 1 - (1 - x) ^ 3 end
local function in2(x) return x * x end
local function io3(x) return x < 0.5 and 4 * x ^ 3 or 1 - (-2 * x + 2) ^ 3 / 2 end
local function doux(x) return x * x * (3 - 2 * x) end
local function cloche(x, a, b) return math.sin(math.pi * seg(x, a, b)) end
local function outBack(x, s) s = s or 1.6 return 1 + (s + 1) * (x - 1) ^ 3 + s * (x - 1) ^ 2 end
local function autour(p, rot) return CFrame.new(p) * rot * CFrame.new(-p) end

local function skinDe(vue, skinId)
	local id = skinId or (vue and vue.skinId)
	if type(id) == "string" then
		id = string.match(id, "^(.-)_") or id -- (2026-12-23) « Kitsune_Matcha » : les gestes et les sons du Kitsune
		if PALETTES[id] then return id end
	end
	return "Astral"
end

---------------------------------------------------------------------------
-- 4. LES 30 GESTES SUR MESURE (10 sorties + 10 inspections + 10 attentes)
--    Fusionnés dans GESTES de ClientJeu au démarrage (0 local en plus !).
---------------------------------------------------------------------------
M.GESTES = {
	-- ======================= 1. ASTRAL (« Astrolabe Céleste ») =======================
	-- Présentation horlogère en arc pendulaire : montre les anneaux d'astrolabe de profil puis quart de tour précis
	sortieEpic_Astral = {
		duree = 0.72, bloque = 0.36, cale = 0.44, chien = 0.56,
		droite = {
			{ 0.000, -0.38, -1.18,  0.22, -0.14,  0.82, -0.46, "vif" },  -- monte de profil bas-gauche (horlogerie)
			{ 0.220,  0.08,  0.08, -0.12,  0.06,  0.64, -0.18 },         -- pause d'astrolabe : les anneaux tournent face vue
			{ 0.440, -0.01, -0.025, 0.01, -0.035, 0.02,  0.02, "vif" },  -- quart de tour horloger net (0.317 s = pic audio)
			{ 0.640,  0.00,  0.012,-0.01,  0.016, 0.00, -0.01, "tenu" },
			{ 1.000,  0, 0, 0, 0, 0, 0 },
		},
		camera = {
			{ 0.00, 0, 0, 0,  0,      0,     0 },
			{ 0.24, 0, 0, 0,  0.004,  0.004,-0.006 },
			{ 0.45, 0, 0, 0, -0.008,  0,     0.003, "vif" },
			{ 1.00, 0, 0, 0,  0,      0,     0 },
		},
	},
	inspectEpic_Astral = {
		duree = 4.10,
		barillet = { debut = 0.13, fin = 0.38, tours = 2 },
		droite = {
			{ 0.00,  0,     0,     0,     0,     0,     0,    "tenu" },
			{ 0.11,  0.12,  0.22, -0.50,  0.10,  0.86, -0.26 },          -- flanc gauche : barillet étoilé
			{ 0.38,  0.09,  0.24, -0.52,  0.14,  0.84, -0.30, "tenu" },
			{ 0.48, -0.18,  0.34, -0.44,  0.52,  0.28,  0.34 },          -- présente l'astrolabe armillaire au soleil
			{ 0.70, -0.22,  0.36, -0.46,  0.58, -0.18,  0.46, "tenu" },  -- lente rotation astronomique
			{ 0.84, -0.04,  0.03, -0.04, -0.05,  0.06, -0.04, "vif" },   -- alignement d'éclipse (3.45 s)
			{ 0.91,  0.00, -0.02,  0.01, -0.03,  0.00,  0.00 },          -- posé en paume (3.72 s)
			{ 1.00,  0,     0,     0,     0,     0,     0 },
		},
	},
	attenteEpic_Astral = {
		duree = 2.40, bloque = 0, annulable = true,
		droite = {
			{ 0.00,  0,     0,     0,     0,     0,     0,    "tenu" },
			{ 0.25, -0.04,  0.08, -0.10,  0.18,  0.24, -0.16 },
			{ 0.62, -0.06,  0.09, -0.12,  0.22, -0.14,  0.12, "tenu" },
			{ 1.00,  0,     0,     0,     0,     0,     0 },
		},
	},

	-- ======================= 2. OBSIDIAN (« Forge Basaltique ») =======================
	-- Balancier horizontal bas et lourd d'enclume (aucun levé vertical façon Wyrmfire) + claquement pesant à 0.50 s
	sortieEpic_Obsidian = {
		duree = 0.78, bloque = 0.38, cale = 0.64, chien = 0.72,
		droite = {
			{ 0.000, -0.52, -1.08,  0.24, -0.26, -0.72, -0.62, "vif" },  -- surgit à plat bas-gauche, masse de basalte
			{ 0.280, -0.14, -0.44,  0.10, -0.18, -0.18, -0.22 },         -- lourd balayage horizontal ras de hanche
			{ 0.480,  0.16, -0.22,  0.06, -0.12,  0.30,  0.26 },         -- pivote en force vers la droite, évents ouverts
			{ 0.640,  0.01, -0.07,  0.04, -0.11, -0.02,  0.03, "vif" },  -- claquement d'enclume dans la paume (0.499 s)
			{ 0.800,  0.00,  0.016,-0.01,  0.026, 0.00, -0.01, "tenu" },
			{ 1.000,  0, 0, 0, 0, 0, 0 },
		},
		camera = {
			{ 0.00, 0, 0, 0,  0,      0,     0 },
			{ 0.44, 0, 0, 0, -0.004,  0.005, 0.006 },
			{ 0.65, 0, 0, 0, -0.016,  0,     0.006, "vif" },
			{ 0.84, 0, 0, 0,  0.004,  0,    -0.002, "tenu" },
			{ 1.00, 0, 0, 0,  0,      0,     0 },
		},
	},
	inspectEpic_Obsidian = {
		duree = 4.00,
		barillet = { debut = 0.40, fin = 0.62, tours = 1 },
		droite = {
			{ 0.00,  0,     0,     0,     0,     0,     0,    "tenu" },
			{ 0.14,  0.10,  0.20, -0.46,  0.22,  0.72, -0.34 },          -- canon basaltique en biais face caméra
			{ 0.23,  0.10,  0.22, -0.47,  0.24,  0.74, -0.36, "vif" },   -- évent 1 claque ouvert
			{ 0.32,  0.11,  0.24, -0.48,  0.27,  0.76, -0.38, "vif" },   -- évents 2 & 3 ouverts : souffle thermique
			{ 0.54,  0.08,  0.25, -0.49,  0.26,  0.72, -0.34, "tenu" },
			{ 0.66, -0.30,  0.24, -0.34,  0.34, -0.52,  0.60 },          -- bascule flanc droit : bronze martelé & hexagone
			{ 0.72, -0.28,  0.21, -0.34,  0.30, -0.50,  0.58, "vif" },   -- fermeture séquentielle des 3 évents
			{ 0.80, -0.26,  0.19, -0.32,  0.25, -0.44,  0.52, "vif" },
			{ 0.89,  0.01, -0.04,  0.02, -0.06,  0.02,  0.02, "vif" },   -- calage lourd
			{ 1.00,  0,     0,     0,     0,     0,     0 },
		},
	},
	attenteEpic_Obsidian = {
		duree = 2.20, bloque = 0, annulable = true,
		droite = {
			{ 0.00, 0,    0,    0,     0,    0,    0,    "tenu" },
			{ 0.28, 0.03, 0.05,-0.08,  0.14, 0.26,-0.14 },
			{ 0.56, 0.03, 0.06,-0.09,  0.16, 0.28,-0.16, "tenu" },
			{ 0.76, 0.01, 0.01,-0.03, -0.03, 0.06,-0.02, "vif" },
			{ 1.00, 0,    0,    0,     0,    0,    0 },
		},
	},

	-- ======================= 3. SERAPH (« Reliquaire Séraphique ») =======================
	sortieEpic_Seraph = {
		duree = 0.70, bloque = 0.35, cale = 0.46, chien = 0.58,
		droite = {
			{ 0.000, -0.54, -1.16,  0.18, -0.18, -0.52, -0.42, "vif" },  -- balayage en croissant depuis la gauche
			{ 0.220, -0.12,  0.14, -0.10,  0.08,  0.34, -0.22 },         -- plumes dorées déployées au sommet de l'arc
			{ 0.460,  0.00, -0.02,  0.01, -0.03, -0.02,  0.02, "vif" },  -- pose ailée cristalline (0.322 s = pic audio)
			{ 0.680,  0.00,  0.01, -0.005, 0.014, 0.00, -0.006,"tenu" },
			{ 1.000,  0, 0, 0, 0, 0, 0 },
		},
		camera = {
			{ 0.00, 0, 0, 0,  0,     0,     0 },
			{ 0.24, 0, 0, 0,  0.005, 0.006, 0.008 },
			{ 0.47, 0, 0, 0, -0.008, 0,    -0.003, "vif" },
			{ 1.00, 0, 0, 0,  0,     0,     0 },
		},
	},
	inspectEpic_Seraph = {
		duree = 4.20,
		barillet = { debut = 0.36, fin = 0.57, tours = 2 },
		tour = { debut = 0.63, fin = 0.77, tours = 1 },
		droite = {
			{ 0.00,  0,     0,     0,     0,     0,     0,    "tenu" },
			{ 0.14, -0.06,  0.30, -0.46,  0.42,  0.42, -0.08 },          -- dressé en reliquaire : plumes + halo
			{ 0.34, -0.04,  0.32, -0.48,  0.46,  0.54, -0.14, "tenu" },
			{ 0.42,  0.12,  0.24, -0.50,  0.16,  0.88, -0.28 },          -- profil gauche : arches ogivales du barillet
			{ 0.58,  0.10,  0.25, -0.50,  0.18,  0.86, -0.30, "tenu" },
			{ 0.64, -0.08,  0.20, -0.26,  0.16,  0.22,  0.08, "vif" },   -- flip gracieux autour du doigt
			{ 0.78, -0.22,  0.22, -0.32,  0.18, -0.48,  0.52 },          -- profil droit ivoire & or champagne
			{ 0.85, -0.06,  0.04, -0.06, -0.04,  0.06, -0.04, "vif" },   -- repli soyeux des plumes
			{ 1.00,  0,     0,     0,     0,     0,     0 },
		},
	},
	attenteEpic_Seraph = {
		duree = 2.30, bloque = 0, annulable = true,
		droite = {
			{ 0.00,  0,     0,     0,     0,     0,     0,    "tenu" },
			{ 0.28, -0.04,  0.10, -0.08,  0.24,  0.18, -0.10 },
			{ 0.66, -0.05,  0.11, -0.09,  0.26,  0.12, -0.06, "tenu" },
			{ 1.00,  0,     0,     0,     0,     0,     0 },
		},
	},

	-- ======================= 4. SPECTER (« Ombre Tactique ») =======================
	sortieEpic_Specter = {
		duree = 0.64, bloque = 0.34, cale = 0.49, chien = 0.58,
		droite = {
			{ 0.000,  0.18, -1.12,  0.38, -0.28,  0.14,  0.34, "vif" },  -- dégainé bas ultra-serré tactique
			{ 0.250,  0.05, -0.20,  0.08, -0.05,  0.10,  0.16 },         -- press-out droit sur la ligne
			{ 0.490, -0.01,  0.01, -0.04,  0.03, -0.02, -0.04, "vif" },  -- verrouillage net du silencieux (0.314 s)
			{ 0.680,  0.00, -0.01,  0.01, -0.02,  0.00,  0.01, "tenu" },
			{ 1.000,  0, 0, 0, 0, 0, 0 },
		},
		camera = {
			{ 0.00, 0, 0, 0,  0,     0,     0 },
			{ 0.49, 0, 0, 0, -0.006, 0,     0.004, "vif" },
			{ 1.00, 0, 0, 0,  0,     0,     0 },
		},
	},
	inspectEpic_Specter = {
		duree = 3.90,
		barillet = { debut = 0.68, fin = 0.82, tours = 1 },
		droite = {
			{ 0.00,  0,     0,     0,     0,     0,     0,    "tenu" },
			{ 0.14, -0.18,  0.16, -0.44,  0.04, -0.48,  0.34 },          -- vérifie le manchon silencieux carré
			{ 0.20, -0.18,  0.16, -0.44,  0.06, -0.50,  0.46, "vif" },   -- micro-twist baïonnette
			{ 0.28, -0.18,  0.16, -0.44,  0.04, -0.48,  0.32, "tenu" },
			{ 0.36,  0.06,  0.26, -0.50,  0.48,  0.66, -0.12 },          -- ouvre le capot dorsal : cœur tritium menthe
			{ 0.63,  0.04,  0.27, -0.52,  0.52,  0.68, -0.14, "tenu" },
			{ 0.72,  0.14,  0.20, -0.48,  0.10,  0.86, -0.26 },          -- contrôle discret du barillet lisse
			{ 0.88, -0.02,  0.02, -0.04, -0.04,  0.04, -0.02, "vif" },   -- clac furtif en main
			{ 1.00,  0,     0,     0,     0,     0,     0 },
		},
	},
	attenteEpic_Specter = {
		duree = 1.85, bloque = 0, annulable = true,
		droite = {
			{ 0.00,  0,     0,     0,     0,     0,     0,    "tenu" },
			{ 0.26, -0.06,  0.05, -0.10,  0.04, -0.24,  0.24 },
			{ 0.52, -0.06,  0.05, -0.10,  0.05, -0.24,  0.32, "vif" },
			{ 0.76, -0.04,  0.04, -0.06,  0.02, -0.16,  0.16, "tenu" },
			{ 1.00,  0,     0,     0,     0,     0,     0 },
		},
	},

	-- ======================= 5. PLASMA (« Accélérateur Magnétique ») =======================
	-- Bascule magnétique inclinée à 45° depuis la droite puis redressement sec en cascade des 4 bobines (0.266 s)
	sortieEpic_Plasma = {
		duree = 0.74, bloque = 0.36, cale = 0.36, chien = 0.52,
		droite = {
			{ 0.000,  0.48, -0.66,  0.22, -0.42,  0.66, -0.72, "vif" },  -- entre incliné 45° depuis la droite, nez bas
			{ 0.200,  0.16, -0.14, -0.02, -0.10,  0.28, -0.34 },         -- redressement en ligne pendant le balayage des bobines
			{ 0.360, -0.05,  0.04, -0.07,  0.04, -0.08,  0.10, "vif" },  -- verrouillage magnétique sec (0.266 s = pic audio)
			{ 0.560,  0.01, -0.02,  0.02, -0.03,  0.02, -0.02, "tenu" },
			{ 1.000,  0, 0, 0, 0, 0, 0 },
		},
		camera = {
			{ 0.00, 0, 0, 0,  0,      0,     0 },
			{ 0.20, 0, 0, 0, -0.004, -0.005, 0.008 },
			{ 0.37, 0, 0, 0, -0.010,  0,    -0.004, "vif" },
			{ 1.00, 0, 0, 0,  0,      0,     0 },
		},
	},
	inspectEpic_Plasma = {
		duree = 4.10,
		barillet = { debut = 0.38, fin = 0.59, tours = 3 },
		droite = {
			{ 0.00,  0,     0,     0,     0,     0,     0,    "tenu" },
			{ 0.14,  0.16,  0.22, -0.52,  0.14,  0.96, -0.18 },          -- long profil rail ouvert + 4 bobines cuivre
			{ 0.34,  0.14,  0.24, -0.54,  0.18,  0.92, -0.22, "tenu" },  -- cascade des 4 bobines
			{ 0.44, -0.12,  0.30, -0.42,  0.62,  0.32,  0.54 },          -- tambour ouvert 6 cellules en rotation rapide
			{ 0.60, -0.16,  0.31, -0.42,  0.66,  0.26,  0.58, "tenu" },
			{ 0.70, -0.34,  0.22, -0.30,  0.22, -0.54,  0.66 },          -- flanc droit céramique blanche & arc violet
			{ 0.87, -0.04,  0.04, -0.04, -0.06,  0.06, -0.04, "vif" },   -- verrouillage magnétique
			{ 1.00,  0,     0,     0,     0,     0,     0 },
		},
	},
	attenteEpic_Plasma = {
		duree = 2.15, bloque = 0, annulable = true,
		droite = {
			{ 0.00, 0,     0,     0,     0,    0,    0,    "tenu" },
			{ 0.24, 0.04,  0.07, -0.10,  0.12, 0.30,-0.16 },
			{ 0.62, 0.04,  0.08, -0.12,  0.14, 0.32,-0.18, "tenu" },
			{ 1.00, 0,     0,     0,     0,    0,    0 },
		},
	},

	-- ======================= 6. KITSUNE (« Renard de Porcelaine ») =======================
	sortieEpic_Kitsune = {
		duree = 0.72, bloque = 0.36, cale = 0.43, chien = 0.56,
		tour = { debut = 0.0, fin = 0.40, tours = 1.00 },
		droite = {
			{ 0.000,  0.48, -1.16,  0.26, -0.12,  0.36,  0.24, "vif" },  -- tour complet vif autour du doigt (l'ofuda vole !)
			{ 0.190,  0.16, -0.24,  0.02,  0.08,  0.66, -0.12 },
			{ 0.340, -0.08,  0.06, -0.08,  0.08,  0.48, -0.18 },
			{ 0.430,  0.01, -0.03,  0.01, -0.055, 0.03,  0.03, "vif" },  -- rattrapé sec (clochette suzu à 0.310 s)
			{ 0.640,  0.00,  0.014,-0.01,  0.022, 0.00, -0.012,"tenu" },
			{ 1.000,  0, 0, 0, 0, 0, 0 },
		},
		camera = {
			{ 0.00, 0, 0, 0,  0,      0,     0 },
			{ 0.20, 0, 0, 0, -0.005, -0.004,-0.012 },
			{ 0.44, 0, 0, 0, -0.011,  0,     0.005, "vif" },
			{ 1.00, 0, 0, 0,  0,      0,     0 },
		},
	},
	inspectEpic_Kitsune = {
		duree = 4.30,
		barillet = { debut = 0.20, fin = 0.40, tours = 1 },
		tour = { debut = 0.43, fin = 0.62, tours = 2 },
		droite = {
			{ 0.00,  0,     0,     0,     0,     0,     0,    "tenu" },
			{ 0.14,  0.08,  0.26, -0.48,  0.14,  0.86, -0.24 },          -- présente le masque-renard & joues ouvertes
			{ 0.28,  0.16,  0.24, -0.46,  0.16,  0.82, -0.40 },          -- doux balancement faisant danser l'ofuda
			{ 0.39, -0.02,  0.26, -0.48,  0.18,  0.76, -0.08, "tenu" },
			{ 0.44, -0.10,  0.24, -0.24,  0.12,  0.24,  0.06, "vif" },   -- double tour virtuose autour du doigt
			{ 0.63, -0.34,  0.24, -0.34,  0.22, -0.56,  0.62 },          -- profil droit vermillon & or sanctuaire
			{ 0.77, -0.08,  0.06, -0.08, -0.08,  0.12, -0.08, "vif" },   -- claquement hyoshigi (3.30 s)
			{ 0.90,  0.00, -0.02,  0.01, -0.03,  0.00,  0.00, "tenu" },
			{ 1.00,  0,     0,     0,     0,     0,     0 },
		},
	},
	attenteEpic_Kitsune = {
		duree = 2.10, bloque = 0, annulable = true,
		droite = {
			{ 0.00,  0,     0,     0,     0,     0,     0,    "tenu" },
			{ 0.22,  0.06,  0.06, -0.08,  0.08,  0.24, -0.28 },
			{ 0.52, -0.06,  0.07, -0.08,  0.10, -0.18,  0.24 },          -- fait gentiment balancer le talisman ofuda
			{ 0.78,  0.03,  0.04, -0.05,  0.05,  0.10, -0.10, "tenu" },
			{ 1.00,  0,     0,     0,     0,     0,     0 },
		},
	},

	-- ======================= 7. KRAKEN (« Bathyscaphe Abyssal ») =======================
	-- Roulis nautique de bathyscaphe (flanc droit manomètre -> contre-roulis flanc gauche vanne -> calage 0.274 s)
	sortieEpic_Kraken = {
		duree = 0.76, bloque = 0.37, cale = 0.36, chien = 0.52,
		droite = {
			{ 0.000,  0.54, -0.96,  0.22, -0.22, -0.64,  0.88, "vif" },  -- émerge incliné flanc droit (manomètre en vue)
			{ 0.210, -0.08, -0.08, -0.04,  0.05,  0.38, -0.34 },         -- contre-roulis marin : vanne tourne + purge
			{ 0.360,  0.02, -0.05,  0.03, -0.07, -0.02,  0.05, "vif" },  -- calage pressurisé de scaphandre (0.274 s)
			{ 0.580,  0.00,  0.016,-0.01,  0.022, 0.00, -0.01, "tenu" },
			{ 1.000,  0, 0, 0, 0, 0, 0 },
		},
		camera = {
			{ 0.00, 0, 0, 0,  0,      0,     0 },
			{ 0.22, 0, 0, 0,  0.005, -0.005, 0.009 },
			{ 0.37, 0, 0, 0, -0.014,  0,    -0.005, "vif" },
			{ 1.00, 0, 0, 0,  0,      0,     0 },
		},
	},
	inspectEpic_Kraken = {
		duree = 4.20,
		barillet = { debut = 0.44, fin = 0.68, tours = 1 },
		droite = {
			{ 0.00,  0,     0,     0,     0,     0,     0,    "tenu" },
			{ 0.13, -0.34,  0.22, -0.44,  0.14, -0.78,  0.58 },          -- FLANC DROIT D'ABORD : gros plan sur le hublot manomètre !
			{ 0.22, -0.34,  0.23, -0.45,  0.15, -0.78,  0.58, "tenu" },
			{ 0.24, -0.31,  0.18, -0.44,  0.11, -0.76,  0.66, "vif" },   -- 1re tapote sur le verre du manomètre (0.95 s)
			{ 0.27, -0.35,  0.23, -0.45,  0.16, -0.79,  0.55, "vif" },   -- 2e tapote : l'aiguille frémit
			{ 0.34, -0.34,  0.22, -0.44,  0.14, -0.78,  0.58, "tenu" },
			{ 0.44,  0.12,  0.24, -0.48,  0.14,  0.88, -0.26 },          -- bascule FLANC GAUCHE : volant de vanne en rotation !
			{ 0.68,  0.10,  0.26, -0.50,  0.18,  0.86, -0.30, "tenu" },
			{ 0.86, -0.02, -0.04,  0.02, -0.06,  0.04,  0.02, "vif" },   -- verrouillage pressurisé
			{ 1.00,  0,     0,     0,     0,     0,     0 },
		},
	},
	attenteEpic_Kraken = {
		duree = 2.30, bloque = 0, annulable = true,
		droite = {
			{ 0.00,  0,     0,     0,     0,     0,     0,    "tenu" },
			{ 0.26, -0.16,  0.08, -0.12,  0.08, -0.46,  0.34 },          -- coup d'œil rapide au manomètre
			{ 0.60, -0.16,  0.09, -0.12,  0.10, -0.46,  0.36, "tenu" },
			{ 1.00,  0,     0,     0,     0,     0,     0 },
		},
	},

	-- ======================= 8. TITAN (« Bélier Hydraulique ») =======================
	-- Armement hydraulique plat en 2 temps (recul de compression puis poussée horizontale lourde à 0.584 s)
	sortieEpic_Titan = {
		duree = 0.80, bloque = 0.38, cale = 0.73, chien = 0.82,
		droite = {
			{ 0.000,  0.44, -1.04,  0.46, -0.16, -0.22, -0.36, "vif" },  -- émerge bas-droit à l'horizontale (fonte brute)
			{ 0.280,  0.14, -0.26,  0.34, -0.08, -0.06, -0.14 },         -- mise à plat face poitrine
			{ 0.500,  0.04, -0.10,  0.28, -0.04,  0.04, -0.06, "tenu" }, -- recul de compression hydraulique (vérins reculent)
			{ 0.730,  0.00, -0.05, -0.06, -0.03, -0.02,  0.04, "vif" },  -- verrouillage hydraulique franc en ligne (0.584 s)
			{ 0.860,  0.00,  0.02,  0.02,  0.025, 0.00, -0.01, "tenu" },
			{ 1.000,  0, 0, 0, 0, 0, 0 },
		},
		camera = {
			{ 0.00, 0, 0, 0,  0,     0, 0 },
			{ 0.50, 0, 0, 0,  0.005, 0, -0.004 },
			{ 0.74, 0, 0, 0, -0.018, 0,  0.007, "vif" },
			{ 0.88, 0, 0, 0,  0.004, 0, -0.002, "tenu" },
			{ 1.00, 0, 0, 0,  0,     0,  0 },
		},
	},
	inspectEpic_Titan = {
		duree = 4.10,
		barillet = { debut = 0.56, fin = 0.74, tours = 1 },
		droite = {
			{ 0.00,  0,     0,     0,     0,     0,     0,    "tenu" },
			{ 0.14,  0.12,  0.18, -0.46,  0.08,  0.84, -0.22 },          -- profil massif : double vérin chromé
			{ 0.21,  0.10,  0.21, -0.40,  0.16,  0.82, -0.26, "vif" },   -- 1re pompe hydraulique (0.85 s)
			{ 0.28,  0.12,  0.18, -0.46,  0.08,  0.84, -0.22 },
			{ 0.35,  0.10,  0.22, -0.39,  0.18,  0.82, -0.28, "vif" },   -- 2e pompe hydraulique (1.45 s)
			{ 0.48, -0.22,  0.34, -0.36,  0.76,  0.26,  0.64 },          -- vue dorsale : capot jaune coulisse, voyants ambre !
			{ 0.74, -0.24,  0.35, -0.36,  0.78,  0.22,  0.66, "tenu" },
			{ 0.88,  0.02, -0.05,  0.04, -0.08,  0.04,  0.04, "vif" },   -- verrouillage industriel sec (3.60 s)
			{ 1.00,  0,     0,     0,     0,     0,     0 },
		},
	},
	attenteEpic_Titan = {
		duree = 2.00, bloque = 0, annulable = true,
		droite = {
			{ 0.00, 0,     0,     0,     0,    0,    0,    "tenu" },
			{ 0.26, 0.02,  0.04, -0.06,  0.10, 0.18,-0.08 },
			{ 0.42, 0.02,  0.06,  0.02,  0.14, 0.18,-0.10, "vif" },      -- petite purge des vérins
			{ 0.68, 0.01,  0.03, -0.04,  0.06, 0.12,-0.06, "tenu" },
			{ 1.00, 0,     0,     0,     0,    0,    0 },
		},
	},

	-- ======================= 9. NOVA (« Prisme Solaire ») =======================
	-- Lévitation orbitale en courbe S fluide sans aucune vrille axiale (vrilleCanon reste exclusif à Hollyquill)
	sortieEpic_Nova = {
		duree = 0.70, bloque = 0.35, cale = 0.61, chien = 0.68,
		droite = {
			{ 0.000, -0.56, -0.58,  0.18,  0.08, -0.82,  0.54, "vif" },  -- glisse à plat depuis la gauche en apesanteur
			{ 0.280, -0.08,  0.16, -0.12,  0.12, -0.12,  0.18 },         -- flottement haut-centre (les 2 anneaux s'écartent !)
			{ 0.460,  0.10,  0.14, -0.10,  0.06,  0.34, -0.24 },         -- glissement courbe S vers la droite
			{ 0.610, -0.01,  0.015,-0.02,  0.03, -0.02, -0.02, "vif" },  -- verrouillage prismatique magnétique (0.427 s)
			{ 0.800,  0.00, -0.008, 0.00, -0.012, 0.00,  0.00, "tenu" },
			{ 1.000,  0, 0, 0, 0, 0, 0 },
		},
		camera = {
			{ 0.00, 0, 0, 0,  0,      0,     0 },
			{ 0.30, 0, 0, 0,  0.005,  0.004, 0.008 },
			{ 0.62, 0, 0, 0, -0.009,  0,    -0.004, "vif" },
			{ 1.00, 0, 0, 0,  0,      0,     0 },
		},
	},
	inspectEpic_Nova = {
		duree = 4.20,
		barillet = { debut = 0.22, fin = 0.52, tours = 2 },
		droite = {
			{ 0.00,  0,     0,     0,     0,     0,     0,    "tenu" },
			{ 0.14,  0.08,  0.24, -0.50,  0.18,  0.76, -0.22 },          -- silhouette goutte d'eau + couronne orbitale
			{ 0.48,  0.04,  0.28, -0.52,  0.24,  0.64, -0.14, "tenu" },  -- les 2 anneaux s'écartent le long du canon fendu
			{ 0.62, -0.10,  0.34, -0.44,  0.54,  0.08,  0.38 },          -- inclinaison prismatique lente face lumière
			{ 0.76, -0.28,  0.22, -0.34,  0.18, -0.52,  0.56, "tenu" },  -- flanc droit platine satiné
			{ 0.84, -0.05,  0.04, -0.05, -0.05,  0.06, -0.04, "vif" },   -- les anneaux claquent ensemble (3.45 s)
			{ 0.92,  0.00, -0.015, 0.00, -0.02,  0.00,  0.00, "tenu" },
			{ 1.00,  0,     0,     0,     0,     0,     0 },
		},
	},
	attenteEpic_Nova = {
		duree = 2.45, bloque = 0, annulable = true,
		droite = {
			{ 0.00,  0,     0,     0,     0,     0,     0,    "tenu" },
			{ 0.30, -0.05,  0.09, -0.12,  0.16,  0.22,  0.18 },
			{ 0.65, -0.06,  0.10, -0.12,  0.18, -0.16, -0.12, "tenu" },
			{ 1.00,  0,     0,     0,     0,     0,     0 },
		},
	},

	-- ======================= 10. FROSTWYRM (« Croc Boréal ») =======================
	-- Fauche de givre horizontale rasante gauche -> droite (aucun dressé vertical ni piqué façon Wyrmfire S1)
	sortieEpic_Frostwyrm = {
		duree = 0.74, bloque = 0.36, cale = 0.36, chien = 0.52,
		droite = {
			{ 0.000, -0.62, -0.88,  0.16, -0.22,  0.92,  0.90, "vif" },  -- entre à plat sur le flanc depuis bas-gauche
			{ 0.210,  0.20, -0.14, -0.08, -0.06, -0.32, -0.30 },         -- taille horizontale glacée (les 2 crocs s'écartent !)
			{ 0.360, -0.02, -0.025, 0.02,  0.03,  0.03,  0.03, "vif" },  -- coup de poignet givré en joue (0.266 s = pic audio)
			{ 0.580,  0.00,  0.012, 0.00, -0.015, 0.00, -0.01, "tenu" },
			{ 1.000,  0, 0, 0, 0, 0, 0 },
		},
		camera = {
			{ 0.00, 0, 0, 0,  0,      0,     0 },
			{ 0.21, 0, 0, 0, -0.004,  0.007,-0.009 },
			{ 0.37, 0, 0, 0, -0.011, -0.002, 0.004, "vif" },
			{ 1.00, 0, 0, 0,  0,      0,     0 },
		},
	},
	inspectEpic_Frostwyrm = {
		duree = 4.10,
		barillet = { debut = 0.51, fin = 0.72, tours = 2 },
		droite = {
			{ 0.00,  0,     0,     0,     0,     0,     0,    "tenu" },
			{ 0.14,  0.06,  0.26, -0.46,  0.34,  0.78, -0.18 },          -- présente les nervures givrées : crocs + crête s'ouvrent
			{ 0.45,  0.04,  0.28, -0.48,  0.38,  0.80, -0.22, "tenu" },  -- brume cryo s'échappe
			{ 0.54, -0.26,  0.28, -0.38,  0.48, -0.28,  0.54 },          -- bascule sur le barillet facetté + crête runique
			{ 0.72, -0.30,  0.25, -0.36,  0.32, -0.52,  0.62, "tenu" },
			{ 0.83, -0.05,  0.04, -0.05, -0.06,  0.06, -0.04, "vif" },   -- les crocs claquent ensemble (3.40 s)
			{ 0.92,  0.00, -0.02,  0.01, -0.025, 0.00,  0.00, "tenu" },
			{ 1.00,  0,     0,     0,     0,     0,     0 },
		},
	},
	attenteEpic_Frostwyrm = {
		duree = 2.15, bloque = 0, annulable = true,
		droite = {
			{ 0.00, 0,     0,     0,     0,    0,    0,    "tenu" },
			{ 0.24, 0.02,  0.06, -0.08,  0.14, 0.22,-0.10 },
			{ 0.48, 0.02,  0.07, -0.09,  0.16, 0.24,-0.12, "tenu" },
			{ 0.66, 0.00,  0.02, -0.04, -0.02, 0.06,-0.02, "vif" },
			{ 1.00, 0,     0,     0,     0,    0,    0 },
		},
	},
}

-- Helpers de nommage appelés par ClientJeu & Vitrine
function M.nomSortie(skinId)
	local k = "sortieEpic_" .. skinDe(nil, skinId)
	return M.GESTES[k] and k or "sortieEpic_Astral"
end
function M.nomInspect(skinId)
	local k = "inspectEpic_" .. skinDe(nil, skinId)
	return M.GESTES[k] and k or "inspectEpic_Astral"
end
function M.nomAttente(skinId)
	local k = "attenteEpic_" .. skinDe(nil, skinId)
	return M.GESTES[k] and k or "attenteEpic_Astral"
end

---------------------------------------------------------------------------
-- 5. RECHARGE COMPÉTITIVE PERSONNALISÉE PAR SKIN (2.00 s FIXE)
--    Même fenêtres 0.04..0.13 (ouverture), 0.18..0.38 (éjection), 0.40..0.65 (6 balles),
--    0.68..0.74 (claquement), mais toucher / poids / angles propres à chaque revolver.
---------------------------------------------------------------------------
function M.recharge(vue, p)
	local id = skinDe(vue)
	local penche = outBack(seg(p, 0, 0.10), 1.3) * (1 - doux(seg(p, 0.82, 1)))
	local leve = doux(seg(p, 0.13, 0.24)) * (1 - doux(seg(p, 0.33, 0.46)))
	local charge = doux(seg(p, 0.36, 0.42)) * (1 - doux(seg(p, 0.64, 0.70)))
	local bal = 0
	for j = 0, 5 do
		local c = 0.40 + j * 0.05
		bal += cloche(p, c - 0.012, c + 0.020)
	end
	local coupFerme = cloche(p, 0.68, 0.75)
	local bascule = math.max(0, outBack(seg(p, 0.04, 0.13), 1.45)) * (1 - seg(p, 0.68, 0.73))
	local tours = (1 - (1 - seg(p, 0.69, 0.88)) ^ 2) * math.pi * 2

	-- Nuances de caractère par skin (poids, angle d'inclinaison, fermeté du claquement)
	local x, y, z, rx, ry, rz
	if id == "Obsidian" or id == "Titan" then
		-- Lourd & mécanique : levé plus vertical, claquement massif avec petit rebond
		local reb = cloche(p, 0.75, 0.84) * 0.25
		x = -0.22 * penche + 0.12 * coupFerme - 0.03 * reb
		y = 0.09 * penche + 0.18 * leve - 0.05 * charge - 0.012 * bal + 0.04 * coupFerme
		z = 0.11 * penche + 0.10 * charge + 0.04 * coupFerme
		rx = 0.22 * penche + 0.88 * leve - 0.30 * charge - 0.04 * bal + 0.18 * coupFerme - 0.05 * reb
		ry = 0.12 * penche - 0.08 * coupFerme
		rz = 0.86 * penche - 0.52 * coupFerme + 0.10 * reb
		tours *= 1.0
	elseif id == "Specter" then
		-- Tactique compact : mouvements courts et secs, peu d'amplitude
		x = -0.14 * penche + 0.09 * coupFerme
		y = 0.08 * penche + 0.10 * leve - 0.04 * charge - 0.008 * bal + 0.02 * coupFerme
		z = 0.06 * penche + 0.08 * charge
		rx = 0.16 * penche + 0.56 * leve - 0.22 * charge - 0.025 * bal + 0.12 * coupFerme
		ry = 0.22 * penche - 0.14 * coupFerme
		rz = 0.72 * penche - 0.44 * coupFerme
		tours *= 0.75
	elseif id == "Kitsune" or id == "Nova" or id == "Seraph" then
		-- Fluide & agile : bascule élégante, fouet vif au claquement, barillet qui file
		x = -0.21 * penche + 0.15 * coupFerme
		y = 0.13 * penche + 0.16 * leve - 0.06 * charge - 0.010 * bal + 0.05 * coupFerme
		z = 0.09 * penche + 0.11 * charge
		rx = 0.24 * penche + 0.74 * leve - 0.34 * charge - 0.03 * bal + 0.16 * coupFerme
		ry = 0.20 * penche - 0.16 * coupFerme
		rz = 1.02 * penche - 0.64 * coupFerme
		tours *= 1.5
	elseif id == "Kraken" then
		-- Pressurisé : pause légère après éjection + légère contre-bascule pendant purge de la vanne
		local purge = cloche(p, 0.74, 0.88)
		x = -0.20 * penche + 0.12 * coupFerme - 0.04 * purge
		y = 0.10 * penche + 0.16 * leve - 0.05 * charge - 0.011 * bal + 0.03 * purge
		z = 0.10 * penche + 0.09 * charge
		rx = 0.22 * penche + 0.78 * leve - 0.28 * charge - 0.03 * bal + 0.14 * coupFerme + 0.08 * purge
		ry = 0.18 * penche + 0.10 * purge
		rz = 0.90 * penche - 0.52 * coupFerme - 0.12 * purge
		tours *= 1.0
	else
		-- Astral, Plasma, Frostwyrm : précis, équilibré et fluide
		x = -0.19 * penche + 0.13 * coupFerme
		y = 0.11 * penche + 0.16 * leve - 0.06 * charge - 0.010 * bal + 0.03 * coupFerme
		z = 0.09 * penche + 0.10 * charge
		rx = 0.24 * penche + 0.76 * leve - 0.32 * charge - 0.032 * bal + 0.15 * coupFerme
		ry = 0.18 * penche - 0.12 * coupFerme
		rz = 0.94 * penche - 0.56 * coupFerme
		tours *= 1.25
	end

	return CFrame.new(x, y, z) * CFrame.Angles(rx, ry, rz), bascule, tours
end

---------------------------------------------------------------------------
-- 6. ÉTAT PAR VUE + CARTOUCHES INDIVIDUELLES + ÉMETTEURS SUBTILS
---------------------------------------------------------------------------
local CARTOUCHES_CFG = { ejection = 0.18, cache = 0.38, chargement = 0.40, pas = 0.05, glisse = 0.03 }
local ETATS = setmetatable({}, { __mode = "k" })

local function preparerCartouches(pieces, vue, C)
	local liste = {}
	for nom, piece in pairs(pieces) do
		if string.match(nom, "^Barillet_Cartouche_%d$") and piece.p and piece.o then
			table.insert(liste, piece)
		end
	end
	if #liste ~= 6 then return false end
	local canon = pieces.Corps_Canon
	local arriere = Vector3.new(0, 0, 1)
	if canon and canon.o and canon.o.Position.Z > C.Z then arriere = Vector3.new(0, 0, -1) end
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

local function emetteurSubtil(parent, props)
	local e = Instance.new("ParticleEmitter")
	e.Enabled = false
	e.LightInfluence = 0
	for k, v in pairs(props) do e[k] = v end
	e.Parent = parent
	return e
end

local function etatDe(vue)
	local info = ETATS[vue]
	if info then return info end
	local id = skinDe(vue)
	local pal = PALETTES[id] or PALETTES.Astral
	local pieces, lueurs = {}, {}
	for _, piece in ipairs(vue.parts or {}) do
		if piece.nom then
			pieces[piece.nom] = piece
			if piece.p and string.find(piece.nom, "Lueur", 1, true) then
				table.insert(lueurs, {
					p = piece.p,
					nom = piece.nom,
					barillet = string.sub(piece.nom, 1, 8) == "Barillet",
				})
			end
		end
	end

	-- Micro-particules ponctuelles (uniquement pendant les moments clés d'inspection/tir, jamais intrusives)
	local emet = nil
	local poignee = pieces.Handle and pieces.Handle.p
	if poignee and (id == "Obsidian" or id == "Frostwyrm" or id == "Kraken") then
		local ech = math.max(poignee.Size.X / 0.25, 0.08)
		local e = ech / 0.25
		local att = Instance.new("Attachment")
		att.Name = "EpicVent"
		att.Position = Vector3.new(0, 0.58 * ech, -1.25 * ech)
		att.Parent = poignee
		if id == "Obsidian" then
			emet = emetteurSubtil(att, {
				Texture = "rbxasset://textures/particles/sparkles_main.dds",
				Color = ColorSequence.new(Color3.fromRGB(255, 196, 80), Color3.fromRGB(255, 76, 18)),
				LightEmission = 0.8, Lifetime = NumberRange.new(0.28, 0.55),
				Speed = NumberRange.new(0.25 * e, 0.65 * e), SpreadAngle = Vector2.new(45, 45),
				Acceleration = Vector3.new(0, 0.75 * e, 0), Drag = 2,
				Size = NumberSequence.new({ NumberSequenceKeypoint.new(0, 0.022 * e), NumberSequenceKeypoint.new(1, 0) }),
			})
		elseif id == "Frostwyrm" then
			emet = emetteurSubtil(att, {
				Texture = "rbxasset://textures/particles/smoke_main.dds",
				Color = ColorSequence.new(Color3.fromRGB(200, 240, 255), Color3.fromRGB(110, 200, 255)),
				LightEmission = 0.35, Lifetime = NumberRange.new(0.24, 0.45),
				Speed = NumberRange.new(0.18 * e, 0.45 * e), SpreadAngle = Vector2.new(55, 55),
				Acceleration = Vector3.new(0, -0.35 * e, 0), Drag = 3,
				Size = NumberSequence.new({ NumberSequenceKeypoint.new(0, 0.035 * e), NumberSequenceKeypoint.new(1, 0.095 * e) }),
				Transparency = NumberSequence.new({ NumberSequenceKeypoint.new(0, 0.55), NumberSequenceKeypoint.new(1, 1) }),
			})
		elseif id == "Kraken" then
			emet = emetteurSubtil(att, {
				Texture = "rbxasset://textures/particles/smoke_main.dds",
				Color = ColorSequence.new(Color3.fromRGB(160, 248, 240), Color3.fromRGB(48, 190, 185)),
				LightEmission = 0.3, Lifetime = NumberRange.new(0.20, 0.38),
				Speed = NumberRange.new(0.22 * e, 0.55 * e), SpreadAngle = Vector2.new(40, 40),
				Acceleration = Vector3.new(0, 0.40 * e, 0), Drag = 4,
				Size = NumberSequence.new({ NumberSequenceKeypoint.new(0, 0.028 * e), NumberSequenceKeypoint.new(1, 0.075 * e) }),
				Transparency = NumberSequence.new({ NumberSequenceKeypoint.new(0, 0.60), NumberSequenceKeypoint.new(1, 1) }),
			})
		end
	end

	info = {
		id = id,
		pal = pal,
		pieces = pieces,
		lueurs = lueurs,
		emet = emet,
		angleBarillet = 0,
		angleBarilletPrec = 0,
		tPrec = nil,
		dernierTir = nil,
		tirDebut = nil,
		killFlashT = nil,
		killTier = 1,
		-- États dynamiques persistants par skin
		angA = 0,          -- Astral ext / Nova orbite 1 / Seraph halo / Kraken valve
		angB = 0,          -- Astral int / Nova orbite 2
		pendP = 0, pendVP = 0, -- Kitsune ofuda pitch
		pendR = 0, pendVR = 0, -- Kitsune ofuda roll
		aiguille = 1.0,    -- Kraken manomètre lissé (0..1.25)
		pistes = {},
		seqDebut = {},
		seqFait = {},
		seqMode = {},
		cartouches = nil,
	}
	ETATS[vue] = info
	return info
end

local function appliquerLueurs(info, nivCorps, nivBar)
	local base = info.pal.lueur
	for _, item in ipairs(info.lueurs) do
		local p = item.p
		if p and p.Parent then
			local b = item.barillet and (nivBar or nivCorps) or nivCorps
			if p.Material ~= Enum.Material.Neon then p.Material = Enum.Material.Neon end
			if b <= 1 then
				p.Color = SOMBRE_LUEUR:Lerp(base, math.clamp(b, 0.06, 1))
			else
				p.Color = base:Lerp(BLANC, math.clamp((b - 1) * 0.55, 0, 0.72))
			end
		end
	end
end

local function cartouchesEpic(info, etat, t, cfBar, ex)
	local K, R = info.cartouches, CARTOUCHES_CFG
	local n = math.floor(info.angleBarillet / math.rad(60) + 0.5)
	local tirees = math.clamp(6 - math.floor(tonumber(etat.balles) or 6), 0, 6)
	local duree = etat.rechargeDuree or 2
	local p = etat.recharge and math.clamp((t - etat.recharge) / duree, 0, 1) or nil
	for k = 0, 5 do
		local ch = K.chambres[k]
		local visible, decal, tourne = true, nil, nil
		if p and p >= R.ejection then
			if p < R.cache then
				local tau = (p - R.ejection) * duree - ((k * 5) % 6) * 0.007
				if tau > 0 then
					local libre = math.max(tau - 0.05, 0)
					local s = ch.r * (1.2 * math.min(tau / 0.05, 1) + 18 * libre + 45 * libre * libre)
					local sortie = math.max(libre - 0.09, 0)
					decal = K.arriere * s + ch.radial * (ch.r * 2.2 * sortie / 0.3)
					tourne = CFrame.fromAxisAngle(ch.radial:Cross(K.arriere), sortie * (8 + (k % 3) * 3))
				end
			else
				local j = (k - n) % 6
				local cale = R.chargement + j * R.pas
				if p < cale - R.glisse then
					visible = false
				elseif p < cale then
					local u = (p - (cale - R.glisse)) / R.glisse
					decal = K.arriere * (ch.r * 2.4 * (1 - out3(u)))
				end
			end
		elseif ((n - 1 - k) % 6) < tirees then
			visible = false
		end
		ch.piece.p.Transparency = visible and 0 or 1
		if visible then
			if decal or tourne then
				local c0 = ch.c0
				ex[ch.piece.nom] = cfBar * CFrame.new(c0 + (decal or Vector3.zero)) * (tourne or CFrame.identity) * CFrame.new(-c0)
			else
				ex[ch.piece.nom] = cfBar
			end
		end
	end
end

---------------------------------------------------------------------------
-- 7. BOUCLE PAR IMAGE : 10 CINÉMATIQUES MÉCANIQUES UNIQUES
---------------------------------------------------------------------------
local function axeDe(attr, nom, defaut)
	local v = attr and attr[nom]
	return (typeof(v) == "Vector3") and v or defaut
end

function M.offsets(vue, etat, t)
	local info = etatDe(vue)
	local id = info.id
	local dt = info.tPrec and math.clamp(t - info.tPrec, 0, 0.05) or (1 / 60)
	info.tPrec = t

	local C = etat.centre or Vector3.new(0, 0.5, -0.42)
	local k = math.max(C.Y / 0.0605, 4)
	local attr = vue.attributs or {}
	local pD = (typeof(vue.axeDetente) == "Vector3" and vue.axeDetente)
		or axeDe(attr, "AxeDetente", C + Vector3.new(0, -0.035, 0.011) * k)

	local ads = etat.ads or 0
	local dampAds = 1 - ads * 0.92
	local glisse = etat.glisse or 0
	local vitesseH = etat.vitesseH or 0
	local vol = etat.volume or 0.8
	local serie = math.clamp(math.floor(tonumber(etat.serie) or 0), 0, 5)
	local custom = SONS_CUSTOM[id] or {}

	-- Indexation cumulative 60° du barillet à chaque tir
	if etat.tir and etat.tir > 0 and etat.tir ~= info.dernierTir then
		info.dernierTir = etat.tir
		info.angleBarilletPrec = info.angleBarillet
		info.angleBarillet += math.rad(60)
		info.tirDebut = etat.tir
	end
	local tourBar = info.angleBarillet
	if info.tirDebut then
		local dtIdx = t - info.tirDebut
		if dtIdx >= 0 and dtIdx < 0.16 then
			local u = outBack(seg(dtIdx, 0.015, 0.135), 1.18)
			tourBar = info.angleBarilletPrec + (info.angleBarillet - info.angleBarilletPrec) * u
		end
	end

	-- États temporels communs
	local s = etat.sortie and (t - etat.sortie) or 99
	local defS = M.GESTES[M.nomSortie(id)]
	local dSortie = defS and defS.duree or 0.74
	local enSortie = (s >= 0 and s < dSortie + 0.05)

	local dtTir = t - (etat.tir or -99)
	local enTir = (dtTir >= 0 and dtTir < 0.34)
	local detente = enTir and (26 * out3(seg(dtTir, 0, 0.025)) * (1 - out3(seg(dtTir, 0.045, 0.14)))) or 0

	local pRech = nil
	if etat.recharge then
		local dureeR = etat.rechargeDuree or 2.0
		local dtR = t - etat.recharge
		pRech = math.clamp(dtR / dureeR, 0, 1)
		if pRech < 1 then
			local secoursR = {
				{ 0.00, BASE_SON.recharge, 0.96, 1.00, 2.15 },
				{ 1.38, BASE_SON.clac,     0.24, PITCH_KILL_SKIN[id].base * 1.1, 0.25 },
			}
			declencherPiste(info, "recharge", etat.recharge, dtR, custom.recharge, 0.96, 2.25, secoursR, vol)
		end
	elseif info.seqDebut.recharge then
		couperPiste(info, "recharge")
		info.seqDebut.recharge = nil
	end

	local dtI, pI = nil, nil
	if etat.inspect then
		local dureeI = etat.inspectDuree or 4.1
		dtI = t - etat.inspect
		pI = math.clamp(dtI / dureeI, 0, 1)
		if pI < 1 then
			declencherPiste(info, "inspect", etat.inspect, dtI, custom.inspect, 0.88, dureeI + 0.3, SECOURS_INSPECT[id], vol)
		end
	elseif info.seqDebut.inspect then
		couperPiste(info, "inspect")
		info.seqDebut.inspect = nil
	end

	if enSortie then
		declencherPiste(info, "sortie", etat.sortie, s, custom.sortie, 0.90, dSortie + 0.3, SECOURS_SORTIE[id], vol)
	end

	local dtA = (etat.geste == M.nomAttente(id) and etat.gesteDebut) and (t - etat.gesteDebut) or nil
	local dtk, killKick = nil, 0
	if info.killFlashT then
		dtk = t - info.killFlashT
		if dtk >= 0 and dtk < 0.65 then
			killKick = out3(seg(dtk, 0, 0.08)) * (1 - out3(seg(dtk, 0.08, 0.60)))
		else
			info.killFlashT = nil
			dtk = nil
		end
	end

	local lCorps = info.pal.repos + 0.12 * (0.5 + 0.5 * math.sin(t * 2.4)) + serie * 0.04
	local lBar = lCorps
	if enTir then
		local fl = (1 - out3(seg(dtTir, 0, 0.22))) * 0.65
		lCorps += fl
		lBar += fl * 0.85
	end
	if killKick > 0 then
		lCorps += killKick * (0.45 + 0.10 * (info.killTier or 1))
		lBar += killKick * 0.55
	end

	local ex = {}
	local cfBar = autour(C, CFrame.Angles(0, 0, tourBar))
	local cfDet = (detente > 0.05) and autour(pD, CFrame.Angles(-math.rad(detente), 0, 0)) or CFrame.new()
	ex.Barillet = cfBar
	ex.Barillet_Lueur = cfBar
	ex.Detente = cfDet

	-- ================= CINÉMATIQUE PROPRE À CHAQUE SKIN =================
	if id == "Astral" then
		local pAst = axeDe(attr, "AxeAstrolabe", C + Vector3.new(0, -0.008, -0.1015) * k)
		local vitA = 28 + serie * 14 + (enSortie and 260 * (1 - seg(s, 0.06, 0.40)) or 0)
			+ (enTir and 320 * (1 - seg(dtTir, 0, 0.28)) or 0)
			+ (killKick * 420)
		local tilt = 0.20 * math.sin(t * 1.4) * dampAds
		if dtI then
			local act = io3(seg(dtI, 1.75, 2.05)) * (1 - in2(seg(dtI, 3.20, 3.50)))
			vitA += 210 * act
			tilt += 0.55 * act
			lCorps += 0.42 * act + 0.55 * cloche(dtI, 3.40, 3.70)
		elseif dtA and dtA < 2.4 then
			local fl = cloche(dtA, 0.25, 2.05) * dampAds
			vitA += 150 * fl
			tilt += 0.35 * fl
		end
		info.angA = (info.angA + math.rad(vitA) * dt) % (math.pi * 200)
		info.angB = (info.angB - math.rad(vitA * 1.65) * dt) % (math.pi * 200)
		local rExt = CFrame.Angles(tilt, info.angA * dampAds, 0)
		local rInt = CFrame.Angles(-tilt * 0.8, 0, info.angB * dampAds)
		ex.Corps_Astrolabe_Ext = autour(pAst, rExt)
		ex.Corps_Astrolabe_Int = autour(pAst, rInt)
		ex.Corps_Astrolabe_Lueur = autour(pAst, rInt)

	elseif id == "Obsidian" then
		-- 3 persiennes thermiques obliques qui s'ouvrent en cascade pour évacuer la chaleur de la forge
		local ventEmit = false
		for i = 1, 3 do
			local pEv = axeDe(attr, "AxeEvent_" .. i, C + Vector3.new(0, 0.0215, -0.0765 - (i - 1) * 0.040) * k)
			local ouv = (0.04 + 0.04 * serie) * dampAds
			if enSortie then
				ouv += 0.62 * cloche(s, 0.14 + (i - 1) * 0.05, 0.54 + (i - 1) * 0.04)
			end
			if enTir then
				ouv += 0.78 * out3(seg(dtTir, 0, 0.04)) * (1 - out3(seg(dtTir, 0.05, 0.28))) * (0.4 + 0.6 * dampAds)
			end
			if pRech then
				ouv += 0.82 * out3(seg(pRech, 0.12, 0.22)) * (1 - in2(seg(pRech, 0.66, 0.74)))
			end
			if dtI then
				local tOuv = 0.85 + (i - 1) * 0.20
				local tFerm = 2.85 + (i - 1) * 0.15
				local o = outBack(seg(dtI, tOuv, tOuv + 0.16), 1.3) * (1 - in2(seg(dtI, tFerm, tFerm + 0.12)))
				ouv += 0.95 * o
				if dtI >= 1.35 and dtI <= 2.30 then ventEmit = true end
			elseif dtA and dtA < 2.2 then
				ouv += 0.65 * cloche(dtA, 0.35 + (i - 1) * 0.08, 1.55 + (i - 1) * 0.08) * dampAds
			end
			ouv += 0.75 * killKick * dampAds
			local ang = math.rad(28 * math.clamp(ouv, 0, 1.15))
			ex["Corps_Event_" .. i] = CFrame.new(0, 0.0014 * k * ouv, 0) * autour(pEv, CFrame.Angles(ang, 0, 0))
			if i == 2 then lCorps += 0.68 * ouv end
		end
		if info.emet then
			info.emet.Rate = ventEmit and 22 or 0
			info.emet.Enabled = ventEmit
		end

	elseif id == "Seraph" then
		-- 2 plumes-gardes dorées latérales + halo dorsal rotatif
		local pG = axeDe(attr, "AxePlume_G", C + Vector3.new(-0.014, 0.018, -0.095) * k)
		local pD2 = axeDe(attr, "AxePlume_D", C + Vector3.new(0.014, 0.018, -0.095) * k)
		local pH = axeDe(attr, "AxeHalo", C + Vector3.new(0, 0.025, 0.028) * k)
		local ouv = (0.06 * (0.5 + 0.5 * math.sin(t * 2.2)) + 0.05 * serie) * dampAds
		local vitH = 26 + serie * 16
		local haloY = 0
		if enSortie then
			ouv += 0.85 * cloche(s, 0.12, 0.44)
			vitH += 260 * cloche(s, 0.10, 0.55)
		end
		if enTir then
			local fl = out3(seg(dtTir, 0, 0.04)) * (1 - out3(seg(dtTir, 0.045, 0.28)))
			ouv += 0.62 * fl * (0.35 + 0.65 * dampAds)
			vitH += 340 * fl
		end
		if pRech then
			ouv += 0.72 * out3(seg(pRech, 0.08, 0.18)) * (1 - in2(seg(pRech, 0.68, 0.76)))
			vitH += 180 * cloche(pRech, 0.08, 0.82)
		end
		if dtI then
			local env = outBack(seg(dtI, 0.62, 0.92), 1.35) * (1 - in2(seg(dtI, 3.35, 3.60)))
			ouv += 1.00 * env
			haloY += 0.0032 * k * env
			vitH += 220 * env
			lCorps += 0.52 * env
		elseif dtA and dtA < 2.3 then
			local fl = cloche(dtA, 0.30, 1.95) * dampAds
			ouv += 0.70 * fl
			haloY += 0.0020 * k * fl
			vitH += 140 * fl
		end
		ouv += 0.80 * killKick * dampAds
		vitH += 380 * killKick
		info.angA = (info.angA + math.rad(vitH) * dt) % (math.pi * 200)
		local yaw = math.rad(22 * math.clamp(ouv, 0, 1.15))
		local roll = math.rad(10 * math.clamp(ouv, 0, 1.15))
		local cfPG = autour(pG, CFrame.Angles(0, yaw, roll))
		local cfPD = autour(pD2, CFrame.Angles(0, -yaw, -roll))
		ex.Corps_Plume_G = cfPG
		ex.Corps_Plume_Lueur_G = cfPG
		ex.Corps_Plume_D = cfPD
		ex.Corps_Plume_Lueur_D = cfPD
		ex.Corps_Halo = CFrame.new(0, haloY, 0) * autour(pH, CFrame.Angles(0, 0, info.angA * dampAds))

	elseif id == "Specter" then
		-- Silencieux carré furtif (coulisse + quart de tour baïonnette) + capot dorsal articulé
		local pSil = axeDe(attr, "AxeSilencieux", C + Vector3.new(0, 0.0135, -0.175) * k)
		local pCap = axeDe(attr, "AxeCapot", C + Vector3.new(0, 0.032, -0.085) * k)
		local silZ, silRot, capAng = 0, 0, 0
		if enSortie then
			local lock = 1 - out3(seg(s, 0.04, 0.30))
			silZ -= 0.0075 * k * lock
			silRot = math.rad(22 * lock)
		end
		if enTir then
			local rec = out3(seg(dtTir, 0, 0.035)) * (1 - out3(seg(dtTir, 0.04, 0.20)))
			silZ += 0.0068 * k * rec
		end
		if pRech then
			capAng = math.rad(26 * out3(seg(pRech, 0.08, 0.18)) * (1 - in2(seg(pRech, 0.67, 0.74))))
		end
		if dtI then
			-- Vérification baïonnette du silencieux (0.65..1.15 s) puis ouverture capot dorsal (1.35..3.45 s)
			local chk = cloche(dtI, 0.62, 1.10)
			silZ -= 0.0060 * k * chk
			silRot += math.rad(18 * chk)
			local ouv = outBack(seg(dtI, 1.35, 1.62), 1.2) * (1 - in2(seg(dtI, 3.25, 3.48)))
			capAng = math.rad(40 * ouv)
			lCorps += 0.58 * ouv
		elseif dtA and dtA < 1.85 then
			local chk = cloche(dtA, 0.45, 1.35) * dampAds
			silRot += math.rad(12 * chk)
			capAng = math.rad(14 * chk)
		end
		capAng += math.rad(18 * killKick * dampAds)
		ex.Corps_Silencieux = CFrame.new(0, 0, silZ) * autour(pSil, CFrame.Angles(0, 0, silRot))
		ex.Corps_Capot = autour(pCap, CFrame.Angles(capAng, 0, 0))

	elseif id == "Plasma" then
		-- 4 bobines de cuivre en onde magnétique séquentielle le long du double rail
		for i = 1, 4 do
			local phase = (i - 1) * 0.07
			local zOff = 0.0005 * k * math.sin(t * 4.5 - i * 1.1) * dampAds
			if enSortie then
				local u = cloche(s, 0.04 + (i - 1) * 0.045, 0.22 + (i - 1) * 0.045)
				zOff += 0.0080 * k * u
			end
			if enTir then
				local u = cloche(dtTir, (i - 1) * 0.018, 0.16 + (i - 1) * 0.025)
				zOff += 0.0085 * k * u * (0.4 + 0.6 * dampAds)
			end
			if pRech then
				local u = cloche(pRech, 0.40 + (i - 1) * 0.06, 0.68 + (i - 1) * 0.04)
				zOff -= 0.0055 * k * u
			end
			if dtI then
				local w1 = cloche(dtI, 0.72 + (i - 1) * 0.14, 1.28 + (i - 1) * 0.14)
				local w2 = cloche(dtI, 2.55 + (4 - i) * 0.10, 3.10 + (4 - i) * 0.10)
				zOff += 0.0092 * k * (w1 - 0.75 * w2)
				if i == 2 then lCorps += 0.55 * (w1 + w2) end
			elseif dtA and dtA < 2.15 then
				local w = cloche(dtA, 0.35 + (i - 1) * 0.14, 1.35 + (i - 1) * 0.14) * dampAds
				zOff += 0.0065 * k * w
			end
			zOff += 0.0065 * k * killKick * dampAds * math.sin(math.pi * i / 4)
			ex["Corps_Bobine_" .. i] = CFrame.new(0, 0, zOff)
		end

	elseif id == "Kitsune" then
		-- Pendule dynamique 2 axes sur le talisman ofuda + joues de porcelaine articulées
		local pOf = axeDe(attr, "AxeOfuda", C + Vector3.new(0, -0.024, -0.125) * k)
		local pJG = axeDe(attr, "AxeJoue_G", C + Vector3.new(-0.015, 0.012, -0.075) * k)
		local pJD = axeDe(attr, "AxeJoue_D", C + Vector3.new(0.015, 0.012, -0.075) * k)

		-- Excitation physique réaliste du pendule ofuda (brise + déplacement + tir + spin)
		local cibleP = 0.06 * math.sin(t * 2.1) + math.clamp(vitesseH / 26, 0, 1) * 0.32 + glisse * 0.38
		local cibleR = 0.08 * math.sin(t * 1.7 + 0.8)
		if enSortie then
			cibleP += 0.95 * cloche(s, 0.02, 0.45)
			cibleR += 0.75 * math.sin(s * 18) * (1 - seg(s, 0.25, 0.70))
		end
		if enTir then
			cibleP += 0.85 * (1 - out3(seg(dtTir, 0, 0.26)))
		end
		if dtI then
			cibleR += 0.65 * math.sin(dtI * 5.2) * cloche(dtI, 0.55, 3.30)
			cibleP += 0.90 * cloche(dtI, 1.80, 2.75)
		elseif dtA and dtA < 2.1 then
			cibleR += 0.55 * math.sin(dtA * 5.6) * cloche(dtA, 0.15, 1.85)
		end
		cibleP *= dampAds
		cibleR *= dampAds
		-- Oscillateur amorti stable (raideur 68, amortissement 6.5)
		info.pendVP += ((cibleP - info.pendP) * 68 - info.pendVP * 6.5) * dt
		info.pendP = math.clamp(info.pendP + info.pendVP * dt, -1.15, 1.25)
		info.pendVR += ((cibleR - info.pendR) * 58 - info.pendVR * 5.8) * dt
		info.pendR = math.clamp(info.pendR + info.pendVR * dt, -0.95, 0.95)

		local joue = (0.04 * serie) * dampAds
		if enSortie then joue += 0.65 * cloche(s, 0.16, 0.44) end
		if enTir then joue += 0.52 * out3(seg(dtTir, 0, 0.04)) * (1 - out3(seg(dtTir, 0.05, 0.26))) * dampAds end
		if dtI then
			local env = outBack(seg(dtI, 0.80, 1.05), 1.35) * (1 - in2(seg(dtI, 3.22, 3.38)))
			joue += 1.00 * env
			lCorps += 0.52 * env
		elseif dtA and dtA < 2.1 then
			joue += 0.55 * cloche(dtA, 0.25, 1.75) * dampAds
		end
		joue += 0.72 * killKick * dampAds
		local jAng = math.rad(20 * math.clamp(joue, 0, 1.15))
		ex.Corps_Ofuda = autour(pOf, CFrame.Angles(info.pendP, 0, info.pendR))
		ex.Corps_Joue_G = autour(pJG, CFrame.Angles(0, jAng, 0))
		ex.Corps_Joue_D = autour(pJD, CFrame.Angles(0, -jAng, 0))

	elseif id == "Kraken" then
		-- Manomètre vivant (aiguille indexée sur les munitions + pics de pression) & volant de vanne rotatif
		local pAig = axeDe(attr, "AxeAiguille", C + Vector3.new(0.017, 0.016, -0.095) * k)
		local pVal = axeDe(attr, "AxeValve", C + Vector3.new(-0.018, 0.010, -0.088) * k)
		local cibleAig = math.clamp((tonumber(etat.balles) or 6) / 6, 0, 1)
		local vitValve = 0
		local mist = false
		if enSortie then
			vitValve += 380 * cloche(s, 0.06, 0.36)
			cibleAig = seg(s, 0.08, 0.36) * cibleAig
		end
		if enTir then
			cibleAig += 0.35 * (1 - out3(seg(dtTir, 0, 0.24)))
			vitValve += 260 * (1 - out3(seg(dtTir, 0, 0.22)))
		end
		if pRech then
			if pRech < 0.40 then
				cibleAig = (1 - seg(pRech, 0.08, 0.32)) * 0.2
				vitValve -= 280 * cloche(pRech, 0.05, 0.36)
			else
				cibleAig = seg(pRech, 0.40, 0.72)
				vitValve += 320 * cloche(pRech, 0.68, 0.90)
				if pRech > 0.72 and pRech < 0.86 then mist = true end
			end
		end
		if dtI then
			-- Tapote manomètre (0.95..1.25) -> aiguille vibre ; puis rotation franche du volant de vanne (1.75..2.95)
			if dtI >= 0.92 and dtI <= 1.45 then
				cibleAig += 0.24 * math.sin((dtI - 0.92) * 32) * (1 - seg(dtI, 0.92, 1.45))
				lCorps += 0.45 * cloche(dtI, 0.90, 1.50)
			end
			if dtI >= 1.72 and dtI <= 3.00 then
				local v = cloche(dtI, 1.72, 2.95)
				vitValve += 460 * v
				cibleAig = math.clamp(cibleAig + 0.32 * v, 0, 1.25)
				mist = v > 0.35
				lCorps += 0.55 * v
			end
		elseif dtA and dtA < 2.3 then
			local fl = cloche(dtA, 0.35, 1.85) * dampAds
			vitValve += 180 * fl
			cibleAig += 0.16 * fl
		end
		cibleAig += 0.30 * killKick
		vitValve += 420 * killKick
		info.aiguille += (cibleAig - info.aiguille) * math.min(1, dt * 14)
		info.angA = (info.angA + math.rad(vitValve) * dt) % (math.pi * 200)
		local aigRad = math.rad(-115 + 230 * math.clamp(info.aiguille, 0, 1.25))
		ex.Corps_Aiguille = autour(pAig, CFrame.Angles(aigRad, 0, 0))
		ex.Corps_Valve = autour(pVal, CFrame.Angles(info.angA, 0, 0))
		if info.emet then
			info.emet.Rate = mist and 20 or 0
			info.emet.Enabled = mist
		end

	elseif id == "Titan" then
		-- Double vérin hydraulique chromé + capot blindé supérieur coulissant
		local verinZ, capotZ, capotY = 0, 0, 0
		if enSortie then
			local pmp = cloche(s, 0.28, 0.62)
			verinZ += 0.0120 * k * pmp
			capotZ += 0.0075 * k * pmp
		end
		if enTir then
			local rec = out3(seg(dtTir, 0, 0.04)) * (1 - out3(seg(dtTir, 0.05, 0.28)))
			verinZ += 0.0135 * k * rec
			capotZ += 0.0085 * k * rec * (0.45 + 0.55 * dampAds)
		end
		if pRech then
			local ouv = out3(seg(pRech, 0.08, 0.18)) * (1 - in2(seg(pRech, 0.68, 0.75)))
			verinZ += 0.0100 * k * ouv
			capotZ += 0.0095 * k * ouv
			capotY += 0.0014 * k * ouv
		end
		if dtI then
			-- 2 coups de pompe hydrauliques (0.85 s & 1.45 s) puis recul du capot jaune (1.95..3.55 s)
			local p1 = cloche(dtI, 0.80, 1.12)
			local p2 = cloche(dtI, 1.40, 1.72)
			verinZ += 0.0145 * k * math.max(p1, p2)
			local hood = outBack(seg(dtI, 1.95, 2.22), 1.15) * (1 - in2(seg(dtI, 3.38, 3.60)))
			capotZ += 0.0130 * k * hood
			capotY += 0.0018 * k * hood
			lCorps += 0.60 * math.max(hood, p1 * 0.6, p2 * 0.8)
		elseif dtA and dtA < 2.0 then
			local pmp = cloche(dtA, 0.52, 1.15) * dampAds
			verinZ += 0.0105 * k * pmp
			capotZ += 0.0055 * k * pmp
		end
		verinZ += 0.0110 * k * killKick * dampAds
		local cfV = CFrame.new(0, 0, verinZ)
		ex.Corps_Verin_G = cfV
		ex.Corps_Verin_D = cfV
		ex.Corps_Capot_Titan = CFrame.new(0, capotY, capotZ)

	elseif id == "Nova" then
		-- Double anneau orbital contrarotatif qui s'écarte le long du canon fendu
		local pOrb = axeDe(attr, "AxeOrbite", C + Vector3.new(0, 0.0135, -0.175) * k)
		local vitO = 46 + serie * 24 + (enSortie and 360 * cloche(s, 0.06, 0.48) or 0)
			+ (enTir and 420 * (1 - seg(dtTir, 0, 0.28)) or 0) + killKick * 520
		local sepZ = (0.0006 * math.sin(t * 2.6)) * k * dampAds
		local tilt = 0.14 * dampAds
		if enSortie then
			local fl = cloche(s, 0.06, 0.45)
			sepZ += 0.0095 * k * fl
			tilt += 0.24 * fl
		end
		if pRech then
			sepZ += 0.0085 * k * cloche(pRech, 0.08, 0.78)
		end
		if dtI then
			local env = outBack(seg(dtI, 0.78, 1.10), 1.25) * (1 - in2(seg(dtI, 3.30, 3.52)))
			sepZ += 0.0140 * k * env
			vitO += 260 * env
			tilt += 0.34 * env
			lCorps += 0.58 * env + 0.45 * cloche(dtI, 3.42, 3.68)
		elseif dtA and dtA < 2.45 then
			local fl = cloche(dtA, 0.35, 2.05) * dampAds
			sepZ += 0.0075 * k * fl
			vitO += 180 * fl
		end
		sepZ += 0.0060 * k * killKick * dampAds
		info.angA = (info.angA + math.rad(vitO) * dt) % (math.pi * 200)
		info.angB = (info.angB - math.rad(vitO * 1.45) * dt) % (math.pi * 200)
		local cfO1 = CFrame.new(0, 0, -sepZ) * autour(pOrb, CFrame.Angles(tilt, 0, info.angA))
		local cfO2 = CFrame.new(0, 0, sepZ) * autour(pOrb, CFrame.Angles(-tilt, 0, info.angB))
		ex.Corps_Orbite_1 = cfO1
		ex.Corps_Orbite_2 = cfO2
		ex.Corps_Orbite_Lueur = cfO1

	elseif id == "Frostwyrm" then
		-- Crocs-ailerons boréaux latéraux qui s'écartent + crête cryo dorsale qui glisse & givre
		local pCG = axeDe(attr, "AxeCroc_G", C + Vector3.new(-0.015, 0.016, -0.105) * k)
		local pCD = axeDe(attr, "AxeCroc_D", C + Vector3.new(0.015, 0.016, -0.105) * k)
		local ouv = (0.04 * (0.5 + 0.5 * math.sin(t * 2.2)) + 0.05 * serie) * dampAds
		local creteZ, creteY = 0, 0
		local mist = false
		if enSortie then
			ouv += 0.88 * cloche(s, 0.06, 0.34)
			creteZ += 0.0068 * k * cloche(s, 0.06, 0.32)
		end
		if enTir then
			local fl = out3(seg(dtTir, 0, 0.04)) * (1 - out3(seg(dtTir, 0.045, 0.28)))
			ouv += 0.72 * fl * (0.35 + 0.65 * dampAds)
			creteZ += 0.0082 * k * fl
		end
		if pRech then
			local o = out3(seg(pRech, 0.08, 0.18)) * (1 - in2(seg(pRech, 0.68, 0.76)))
			ouv += 0.78 * o
			creteZ += 0.0085 * k * o
			if pRech > 0.70 and pRech < 0.86 then mist = true end
		end
		if dtI then
			local env = outBack(seg(dtI, 0.78, 1.05), 1.35) * (1 - in2(seg(dtI, 3.28, 3.46)))
			ouv += 1.00 * env
			creteZ += 0.0105 * k * env
			creteY += 0.0016 * k * env
			mist = (dtI >= 0.90 and dtI <= 2.15)
			lCorps += 0.56 * env
		elseif dtA and dtA < 2.15 then
			local fl = cloche(dtA, 0.28, 1.55) * dampAds
			ouv += 0.70 * fl
			creteZ += 0.0060 * k * fl
		end
		ouv += 0.85 * killKick * dampAds
		local yaw = math.rad(24 * math.clamp(ouv, 0, 1.15))
		local roll = math.rad(8 * math.clamp(ouv, 0, 1.15))
		ex.Corps_Croc_G = autour(pCG, CFrame.Angles(0, yaw, roll))
		ex.Corps_Croc_D = autour(pCD, CFrame.Angles(0, -yaw, -roll))
		ex.Corps_Crete = CFrame.new(0, creteY, creteZ)
		if info.emet then
			info.emet.Rate = mist and 22 or 0
			info.emet.Enabled = mist
		end
	end

	appliquerLueurs(info, lCorps, lBar)

	if info.cartouches == nil then
		info.cartouches = preparerCartouches(info.pieces, vue, C)
	end
	if info.cartouches then
		cartouchesEpic(info, etat, t, cfBar, ex)
	elseif info.pieces.Barillet_Cartouches then
		ex.Barillet_Cartouches = cfBar
	end

	return ex
end

function M.nettoyer(vue)
	local info = ETATS[vue]
	if not info then return end
	for piste in pairs(info.pistes) do couperPiste(info, piste) end
	if info.emet then info.emet.Enabled = false end
	ETATS[vue] = nil
end

---------------------------------------------------------------------------
-- 8. EFFETS DE BOUCHE & AUDIO DE TIR / VIDE (10 SIGNATURES DISTINCTES)
---------------------------------------------------------------------------
function M.son(cle, vol, skinId)
	vol = vol or 0.8
	local id = skinDe(nil, skinId)
	local pk = PITCH_KILL_SKIN[id] or PITCH_KILL_SKIN.Astral
	if cle == "vide" then
		jouer2D(BASE_SON.vide, 0.62 * vol, pk.base, 0.32)
		jouer2D(BASE_SON.clic, 0.22 * vol, pk.base * 1.25, 0.18)
	end
end

local function flashBoucheSkin(pos, dir, couleur, echelle, parent, skinId)
	if typeof(pos) ~= "Vector3" then return end
	local id = skinDe(nil, skinId)
	local pal = PALETTES[id] or PALETTES.Astral
	local acc = (typeof(couleur) == "Color3") and couleur or pal.lueur
	local clair = acc:Lerp(BLANC, 0.58)
	local k = echelle or 1
	local hote = (typeof(parent) == "Instance" and parent.Parent) and parent or workspace
	local dUnit = (typeof(dir) == "Vector3" and dir.Magnitude > 0.01) and dir.Unit or Vector3.new(0, 0, -1)
	local baseCF = CFrame.lookAt(pos, pos + dUnit)

	-- Specter : silencieux furtif — flash minimal, discret, léger souffle menthe (jamais aveuglant)
	local multTaille = (id == "Specter") and 0.48 or ((id == "Titan" or id == "Obsidian") and 1.12 or 0.92)
	local flash = Instance.new("Part")
	flash.Name = "EpicFlash_" .. id
	flash.Anchored = true
	flash.CanCollide = false
	flash.CanQuery = false
	flash.CanTouch = false
	flash.CastShadow = false
	flash.Shape = Enum.PartType.Ball
	flash.Material = Enum.Material.Neon
	flash.Color = clair
	flash.Transparency = (id == "Specter") and 0.35 or 0.16
	flash.Size = Vector3.one * (0.24 * k * multTaille)
	flash.CFrame = CFrame.new(pos)
	flash.Parent = hote

	local light = Instance.new("PointLight")
	light.Color = acc
	light.Range = ((id == "Specter") and 5 or 9.5) * math.max(k, 0.55)
	light.Brightness = (id == "Specter") and 1.4 or 2.6
	light.Shadows = false
	light.Parent = flash

	TweenService:Create(flash, TweenInfo.new(0.075, Enum.EasingStyle.Quad, Enum.EasingDirection.Out), {
		Size = Vector3.one * (0.88 * k * multTaille),
		Transparency = 1,
	}):Play()
	TweenService:Create(light, TweenInfo.new(0.085, Enum.EasingStyle.Quad, Enum.EasingDirection.Out), {
		Brightness = 0,
	}):Play()
	Debris:AddItem(flash, 0.12)

	-- Détail de bouche unique par famille de design
	if id == "Titan" then
		-- Double jet latéral sortant des évents du frein de bouche perforé !
		for _, cote in ipairs({ -1, 1 }) do
			local jet = Instance.new("Part")
			jet.Name = "TitanBrakeJet"
			jet.Anchored, jet.CanCollide, jet.CanQuery, jet.CanTouch, jet.CastShadow = true, false, false, false, false
			jet.Material = Enum.Material.Neon
			jet.Color = pal.sec:Lerp(BLANC, 0.45)
			jet.Size = Vector3.new(0.28 * k, 0.08 * k, 0.08 * k)
			jet.CFrame = baseCF * CFrame.new(cote * 0.22 * k, 0, 0.12 * k)
			jet.Parent = hote
			TweenService:Create(jet, TweenInfo.new(0.08), {
				Size = Vector3.new(0.75 * k, 0.03 * k, 0.03 * k),
				CFrame = baseCF * CFrame.new(cote * 0.44 * k, 0, 0.12 * k),
				Transparency = 1,
			}):Play()
			Debris:AddItem(jet, 0.10)
		end
	elseif id == "Astral" or id == "Seraph" or id == "Nova" or id == "Plasma" then
		-- Fin anneau prismatique/solaire propre (jamais épais ni gênant en ADS)
		local ring = Instance.new("Part")
		ring.Name = "EpicMuzzleHalo"
		ring.Anchored, ring.CanCollide, ring.CanQuery, ring.CanTouch, ring.CastShadow = true, false, false, false, false
		ring.Shape = Enum.PartType.Cylinder
		ring.Material = Enum.Material.Neon
		ring.Color = (id == "Astral" or id == "Seraph") and pal.sec or acc
		ring.Transparency = 0.28
		ring.Size = Vector3.new(0.03 * k, 0.20 * k, 0.20 * k)
		ring.CFrame = baseCF * CFrame.Angles(0, math.pi / 2, 0)
		ring.Parent = hote
		TweenService:Create(ring, TweenInfo.new(0.095, Enum.EasingStyle.Quad, Enum.EasingDirection.Out), {
			Size = Vector3.new(0.02 * k, 0.98 * k, 0.98 * k),
			Transparency = 1,
		}):Play()
		Debris:AddItem(ring, 0.12)
	end

	-- Particules de bouche dosées (8 à 12 max, nettes et lisibles)
	local att = Instance.new("Attachment")
	att.WorldPosition = pos
	att.Parent = workspace.Terrain
	local pe = Instance.new("ParticleEmitter")
	pe.Enabled = false
	pe.LightEmission = (id == "Specter") and 0.4 or 0.9
	pe.LightInfluence = 0
	pe.Color = ColorSequence.new(clair, acc)
	pe.Size = NumberSequence.new({ NumberSequenceKeypoint.new(0, ((id == "Specter") and 0.09 or 0.14) * k), NumberSequenceKeypoint.new(1, 0) })
	pe.Lifetime = NumberRange.new(0.09, 0.22)
	pe.Speed = NumberRange.new(7 * k, 16 * k)
	pe.SpreadAngle = Vector2.new(36, 36)
	pe.Drag = 7
	if id == "Obsidian" or id == "Kitsune" then
		pe.Acceleration = Vector3.new(0, 6 * k, 0)
	elseif id == "Frostwyrm" or id == "Kraken" then
		pe.Acceleration = Vector3.new(0, -4 * k, 0)
	end
	pe.Parent = att
	pe:Emit((id == "Specter") and 5 or 10)
	Debris:AddItem(att, 0.30)
end

function M.tir(pos, dir, echelle, parent, couleur, vol, skinId)
	vol = vol or 0.8
	local id = skinDe(nil, skinId)
	local mix = MIX_TIR[id] or MIX_TIR.Astral
	local custom = SONS_CUSTOM[id] or {}
	-- 1) Détonation compétitive du Sheriff (toujours nette et lisible)
	-- (2027-01-02) son tir à lui (TirsSkins) ; sinon (pas encore chargé) l'ancienne détonation commune
	local propre = Tirs.jouer(id, vol)
	if not propre then jouer2D(BASE_SON.tir, mix.tirVol * vol, mix.tirVit, 1.1, mix.eqHigh) end
	-- 2) Couche mécanique / matériau dédiée au skin (plus discrète sous son tir à lui, qui a déjà la sienne)
	if pret(custom.tirMeca) then
		jouer2D(custom.tirMeca, mix.mecaVol * vol * (propre and 0.45 or 1), 1.0, 0.85)
	elseif not propre then
		jouer2D(BASE_SON.tirMeca, 0.92 * vol, mix.tirVit, 0.45)
		if mix.fbId then
			jouer2D(mix.fbId, mix.fbVol * vol, mix.fbVit, 0.38)
		end
	end
	flashBoucheSkin(pos, dir, couleur, echelle or 1, parent, id)
end

function M.tirDistant(pos, dir, couleur, parent, skinId)
	flashBoucheSkin(pos, dir, couleur, 1.15, parent, skinId)
end

---------------------------------------------------------------------------
-- 9. KILL CRESCENDO 1..5+ (50 PISTES SUR MESURE E_<Id>_Kill_1..5)
---------------------------------------------------------------------------
-- Crescendo 1 -> 5 franc (montée musicale, durée 0.72 -> 1.70 s et RMS dans les fichiers + courbe volume dédiée)
local VOL_KILL_EPIC = { 1.00, 1.16, 1.34, 1.54, 1.78 }
local PITCH_SECOURS = { 0.96, 1.05, 1.15, 1.26, 1.38 }
local pisteKillAct = nil

local function vitesseSerieEpic(n)
	if n <= 5 or n % 5 == 0 then return 1 end
	return 1 + 0.03 * (n % 5)
end

function M.kill(vue, serie, vol, skinId)
	vol = vol or 0.8
	local id = skinDe(vue, skinId)
	local custom = SONS_CUSTOM[id] or {}
	local pk = PITCH_KILL_SKIN[id] or PITCH_KILL_SKIN.Astral
	local n = math.max(1, math.floor(tonumber(serie) or 1))
	local idx = math.clamp(n, 1, 5)
	local vitSerie = vitesseSerieEpic(n)

	if pisteKillAct and pisteKillAct.Parent then
		pcall(function() TweenService:Create(pisteKillAct, TweenInfo.new(0.05), { Volume = 0 }):Play() end)
		Debris:AddItem(pisteKillAct, 0.08)
	end

	local idPalier = custom.kills and custom.kills[idx]
	if pret(idPalier) then
		-- Piste crescendo dédiée E_<Id>_Kill_1..5 (sans accélérer 1..5 : vraie apothéose longue au 5e kill)
		pisteKillAct = jouer2D(idPalier, (VOL_KILL_EPIC[idx] or 1.45) * vol, vitSerie, 2.3)
	else
		-- Secours crescendo net si le WAV dédié est encore en chargement ou modération
		local idSec = BASE_SON.kills[idx]
		local vitSec = (n <= 5 and idx < 5) and (1.00 + (idx - 1) * 0.04) or vitSerie
		pisteKillAct = jouer2D(idSec, (0.90 + (idx - 1) * 0.24) * vol, vitSec, 2.0)
		if pret(custom.kill) then
			jouer2D(custom.kill, (0.45 + (idx - 1) * 0.14) * vol, PITCH_SECOURS[idx] * vitSerie, 1.8)
		else
			jouer2D(pk.timbre, (0.24 + idx * 0.06) * vol, pk.tPitch * PITCH_SECOURS[idx] * vitSerie, 1.0)
		end
	end

	if vue then
		local info = etatDe(vue)
		info.killFlashT = os.clock()
		info.killTier = idx
	end
end

return M
