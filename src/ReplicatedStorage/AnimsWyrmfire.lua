--[[
	SIX SHOTS — « WYRMFIRE » (le revolver dragon, 10e et dernier revolver du LOADOUT, MYTHIC) : tout ce qui bouge et tout
	ce qui sonne sur le Sheriff Wyrmfire en vue FPS. ModuleScript « AnimsWyrmfire » dans ReplicatedStorage, chargé par
	AnimsSkins, qui lui passe la main quand l'arme a le profil « Wyrmfire » (fiche SKINS du serveur -> attribut « Profil »
	de l'outil -> vue.profil dans ClientJeu). Les GESTES des mains (sortie, inspection, attentes) sont dans GESTES de
	ClientJeu (noms en « ...Wyrm ») ; la recharge est ici (M.recharge).
	Modèle : blender/wyrmfire/sheriff (Sheriff_Wyrmfire). Direction artistique : docs/wyrmfire/DIRECTION_ARTISTIQUE.md ;
	sons : docs/wyrmfire/CONTRAT_SONS.md (les moments ci-dessous sont les siens : changer les deux ensemble).

	Règle du user (2026-12-11) : le bundle de Noël HOLLYQUILL reste au-dessus de tout et on ne lui reprend rien. Le
	Wyrmfire a donc SES mécaniques :
	  - MÂCHOIRE (« Machoire », autour de Marqueur_AxeMachoire) : la gueule s'ouvre d'un coup et claque à chaque tir (la
	    balle sort de la gueule) ; elle frappe à la sortie, s'ouvre lentement pour expirer à l'inspection, claque deux
	    fois dans une attente, s'ouvre pour la vapeur de la recharge ; en RAGE (5 kills et plus) elle reste entrouverte.
	  - CHALEUR (« Lave_* », « Barillet_Lave ») : chaque tir fait monter la lave du rouge sombre au jaune-blanc, elle
	    refroidit quand on ne tire plus ; à la recharge le dragon EXPIRE la chaleur (jet de vapeur) et elle retombe ;
	    elle bat comme un cœur à l'inspection, flambe au kill.
	  - YEUX (« Yeux ») : s'allument avec la série de kills de la vie (1 -> 5) ; à 5 et plus : blanc-jaune, flammes qui
	    lèchent la gueule, braises qui s'envolent.
	  - TIR : un jet de feu sort de la gueule (M.tir), détonation sous licence (AS_gun_shot-01, que lui seul utilise) +
	    couche de feu et mécanique faites maison (audio/wyrmfire/wyrmfire_sons.py).
	  - BARILLET indexé de 60° à chaque tir, une BALLE par chambre (Barillet_Cartouche_1..6), DÉTENTE : la mécanique
	    commune des revolvers du jeu, avec ses moments à lui ; les douilles sortent fumantes.
]]
local M = {}
local Color3 = require(game:GetService("ReplicatedStorage"):WaitForChild("CouleursSkins")).pour(script) -- (2026-12-23) couleurs à 10 Robux : voir CouleursSkins
local Tirs = require(game:GetService("ReplicatedStorage"):WaitForChild("TirsSkins")) -- (2027-01-02) le tir de chaque skin

local SoundService = game:GetService("SoundService")
local TweenService = game:GetService("TweenService")
local Debris = game:GetService("Debris")
local ContentProvider = game:GetService("ContentProvider")

---------------------------------------------------------------------------
-- SONS : fichiers faits pour ce skin (compte du créateur, audio/wyrmfire) ; secours : sons sous licence du jeu
---------------------------------------------------------------------------
local SON = {
	tir = "rbxassetid://77455268208044", -- détonation : « AS_gun_shot-01 » (banque Audioscape du Creator Store, sous licence ;
	-- le -02 = skins de base, le -03 = Hollyquill, le -04 = tir des adversaires : le -01 n'est utilisé que par le Wyrmfire)
	tirCouche = "rbxassetid://100164021170480", -- WF_Tir_Couche : fwoomp d'embrasement + braises + petit grognement (~0,9 s)
	tirMeca = "rbxassetid://122512736886436",   -- WF_Tir_Meca : chien + index du barillet, la mâchoire claque à 0,11 s
	vide = "rbxassetid://118193597887437",      -- WF_Vide
	sortie = "rbxassetid://81555294990176",     -- WF_Sortie (0,85 s, calé sur sortieSheriffWyrm)
	recharge = "rbxassetid://118657356978131",  -- WF_Recharge (2,00 s, calé sur RECH)
	inspect = "rbxassetid://117078836717245",   -- WF_Inspect (3,40 s, calé sur inspectionSheriffWyrm)
	kills = { -- WF_Kill_1..5
		"rbxassetid://125238624029200", "rbxassetid://106637460978727", "rbxassetid://133017088700844",
		"rbxassetid://102611095831005", "rbxassetid://83049158081169",
	},
}
-- volume de chaque son (x réglage « effets » du joueur) ; la montée de la série de kills est DANS les fichiers
local VOL = { tir = 3.0, tirCouche = 3.0, tirMeca = 1.0, vide = 0.6, sortie = 0.9, recharge = 1.0, inspect = 0.8 }
local VOL_KILL = { 1.25, 1.25, 1.25, 1.25, 1.25 }
-- secours : sons sous licence déjà utilisés par le jeu (Pro Sound Effects, Roblox)
local PSE = {
	CLUNK = "rbxassetid://9125626478", CLAC = "rbxassetid://16480551554", CLIC = "rbxassetid://9116785204",
	WHOOSH = "rbxassetid://9119467553",
}
-- { moment (s), id, volume, hauteur, durée }
local SECOURS = {
	vide = { { 0, PSE.CLIC, 0.6, 1.2, 0.2 } },
	sortie = { { 0.26, PSE.WHOOSH, 0.35, 0.7, 0.4 }, { 0.40, PSE.CLAC, 0.6, 0.8, 0.3 }, { 0.48, PSE.CLIC, 0.35, 1.1, 0.15 } },
	recharge = { { 0.10, PSE.CLAC, 0.5, 1.2, 0.3 }, { 0.80, PSE.CLIC, 0.35, 1.0, 0.12 }, { 0.90, PSE.CLIC, 0.35, 1.05, 0.12 },
		{ 1.00, PSE.CLIC, 0.35, 1.1, 0.12 }, { 1.10, PSE.CLIC, 0.35, 1.15, 0.12 }, { 1.20, PSE.CLIC, 0.35, 1.2, 0.12 },
		{ 1.30, PSE.CLIC, 0.35, 1.25, 0.12 }, { 1.36, PSE.CLUNK, 0.6, 0.9, 0.3 }, { 1.48, PSE.WHOOSH, 0.3, 0.6, 0.5 } },
	inspect = { { 0.70, PSE.WHOOSH, 0.3, 0.55, 0.7 }, { 1.40, PSE.CLAC, 0.5, 0.8, 0.3 }, { 3.05, PSE.CLAC, 0.5, 1.0, 0.3 } },
}

local dossierSons = SoundService:FindFirstChild("AnimsWyrmfireCache")
if not dossierSons then
	dossierSons = Instance.new("Folder")
	dossierSons.Name = "AnimsWyrmfireCache"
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
	son.Name = "Wyrmfire"
	son.Volume = volume
	son.PlaybackSpeed = vitesse or 1
	son.Parent = SoundService
	son:Play()
	Debris:AddItem(son, vie or 4)
	return son
end
local function couper(son, fondu)
	if son and son.Parent then
		TweenService:Create(son, TweenInfo.new(fondu or 0.08), { Volume = 0 }):Play()
		Debris:AddItem(son, (fondu or 0.08) + 0.05)
	end
end
-- un son d'animation : le fichier dédié, sinon les sons de secours (planifiés, coupés avec l'animation)
local function jouerAnim(w, cle, volume, vitesse, vie)
	if w.pistes[cle] then
		for _, s in ipairs(w.pistes[cle]) do couper(s, 0.05) end
	end
	local pistes = {}
	w.pistes[cle] = pistes
	if pret(SON[cle]) then
		table.insert(pistes, jouerFichier(SON[cle], VOL[cle] * volume, vitesse, vie))
		return
	end
	for _, s in ipairs(SECOURS[cle] or {}) do
		task.delay(s[1] / (vitesse or 1), function()
			if w.pistes[cle] ~= pistes then return end -- animation coupée entre-temps
			local son = jouerFichier(s[2], s[3] * volume, s[4] * (0.97 + math.random() * 0.06), s[5] + 0.3)
			task.delay(s[5], couper, son, 0.12)
			table.insert(pistes, son)
		end)
	end
end
local function arreterAnim(w, cle)
	if w.pistes[cle] then
		for _, s in ipairs(w.pistes[cle]) do couper(s, 0.1) end
		w.pistes[cle] = nil
	end
end

---------------------------------------------------------------------------
-- SONS DE KILL (série de la partie, comme les autres skins : 1 -> 5, puis le 5e un cran plus haut à chaque kill)
---------------------------------------------------------------------------
local pisteKill
local function vitesseSerie(n)
	if n <= 5 or n % 5 == 0 then return 1 end
	return 1 + 0.03 * (n % 5)
end
function M.sonKill(rang, volume)
	local n = math.max(1, math.floor(tonumber(rang) or 1))
	local id = SON.kills[math.min(n, 5)]
	if pisteKill then couper(pisteKill, 0.05) end -- jamais deux sons de kill l'un sur l'autre
	if pret(id) then
		pisteKill = jouerFichier(id, (VOL_KILL[math.min(n, 5)] or 1.25) * (volume or 0.8), vitesseSerie(n), 3)
	else
		-- secours : le gros « clunk » métallique, de plus en plus aigu
		pisteKill = jouerFichier(PSE.CLUNK, 0.7 * (volume or 0.8), 0.75 + 0.08 * math.min(n, 6), 1.6)
	end
	return true
end
-- son ponctuel (ex. "vide" : tir à vide, joué par tirer de ClientJeu)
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
-- OUTILS
---------------------------------------------------------------------------
local function seg(x, a, b)
	if x <= a then return 0 elseif x >= b then return 1 end
	return (x - a) / (b - a)
end
local function out3(x) return 1 - (1 - x) ^ 3 end
local function in2(x) return x * x end
local function outBack(x, s) s = s or 1.7 return 1 + (s + 1) * (x - 1) ^ 3 + s * (x - 1) ^ 2 end
local function doux(x) return x * x * (3 - 2 * x) end
local function cloche(x, a, b) return math.sin(math.pi * seg(x, a, b)) end
local function autour(p, rot) return CFrame.new(p) * rot * CFrame.new(-p) end
-- impulsion : monte en `m` s (out3), redescend en `d` s (doux) ; x = temps depuis le départ
local function pic(x, m, d)
	if x <= 0 then return 0 end
	if x < m then return out3(x / m) end
	return 1 - doux(math.clamp((x - m) / d, 0, 1))
end
-- gueule qui s'ouvre (a -> b) puis claque (c -> d)
local function gueule(x, a, b, c, d)
	if x <= a or x >= d then return 0 end
	if x < b then return out3(seg(x, a, b)) end
	if x < c then return 1 end
	return 1 - in2(seg(x, c, d))
end

-- couleurs de la lave (chaleur 0 -> 0,5 -> 1) et des yeux (série 0 -> 5)
local LAVE_FROIDE = Color3.fromRGB(112, 22, 6)
local LAVE_CHAUDE = Color3.fromRGB(255, 92, 14)
local LAVE_BLANCHE = Color3.fromRGB(255, 214, 120)
local YEUX = {
	[0] = Color3.fromRGB(150, 56, 10), Color3.fromRGB(222, 92, 16), Color3.fromRGB(255, 122, 24),
	Color3.fromRGB(255, 152, 40), Color3.fromRGB(255, 190, 84), Color3.fromRGB(255, 240, 190),
}
local FEU = Color3.fromRGB(255, 120, 24)
local FEU_JAUNE = Color3.fromRGB(255, 206, 96)
local FUMEE = Color3.fromRGB(64, 58, 54)
local VAPEUR = Color3.fromRGB(226, 222, 216)
local function couleurLave(x)
	x = math.clamp(x, 0, 1)
	if x < 0.5 then return LAVE_FROIDE:Lerp(LAVE_CHAUDE, x / 0.5) end
	return LAVE_CHAUDE:Lerp(LAVE_BLANCHE, (x - 0.5) / 0.5)
end

-- mâchoire : angle « ouvert » par défaut (degrés) si le modèle n'en donne pas (attributs AngleMachoire /
-- AngleMaxMachoire de l'outil, copiés de Marqueur_AxeMachoire) ; SIGNE : l'angle du modèle est donné autour de +X de
-- Blender, qui est le -X de l'outil (même convention que les autres repères)
local OUVERT_DEFAUT, MAX_DEFAUT, SIGNE = 24, 30, -1

-- MOMENTS (s depuis le début du geste ; recharge : fractions de la recharge de 2 s) = docs/wyrmfire/CONTRAT_SONS.md
local SORTIE = { frappe = 0.28, gueule = { 0.27, 0.31, 0.37, 0.40 }, chauffe = { 0.50, 0.80 } }
local INSP = { yeux = 0.40, gueule = { 0.55, 0.80, 1.36, 1.40 }, souffle = { 0.70, 1.30 }, coeur = { 2.00, 2.35 }, secoue = 2.80, pret = 3.05 }
local RECH = {
	ouvre = { 0.02, 0.08 }, ejection = 0.18, cache = 0.38, chargement = 0.40, pas = 0.05, glisse = 0.03,
	ferme = 0.68, vapeur = { 0.73, 0.75, 0.86, 0.875 }, chien = 0.90, pret = 0.93,
}
local ATT_FUME = { inspire = { 0.10, 0.60 }, fume = { 0.70, 1.30 } }
local ATT_CROC = { { 0.13, 0.20, 0.22, 0.25 }, { 0.42, 0.50, 0.52, 0.55 } }

---------------------------------------------------------------------------
-- ÉTAT D'UNE VUE (Sheriff)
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
		if string.match(nom, "^Barillet_Cartouche_%d$") and piece.p and piece.o then table.insert(liste, piece) end
	end
	if #liste ~= 6 then return false end
	local arriere = Vector3.new(0, 0, 1) -- (outil : -Z = vers le canon)
	local chambres = {}
	for _, piece in ipairs(liste) do
		local d = piece.o.Position - C
		local plan = Vector3.new(d.X, d.Y, 0)
		if plan.Magnitude < 1e-4 then return false end
		local k = math.floor((90 - math.deg(math.atan2(d.Y, d.X))) / 60 + 0.5) % 6
		if chambres[k] then return false end
		chambres[k] = { piece = piece, c0 = piece.o.Position, radial = plan.Unit, r = plan.Magnitude }
	end
	vue.cartouchesModele = true -- (ClientJeu : pas de douilles « génériques » en plus des vraies balles qui tombent)
	return { chambres = chambres, arriere = arriere }
end

local function preparer(info, vue, centre)
	local w = {
		lave = {}, yeux = {}, machoire = {}, pistes = {}, faits = {},
		angleBarillet = 0, angleBarilletPrec = 0, dernierTirIndex = -99, killT = -99, killRang = 0,
		chaleur = 0, dernierTirChaleur = -99,
	}
	local attr = vue.attributs or {}
	for nom, piece in pairs(info.pieces) do
		if piece.p then
			if string.find(nom, "Lave", 1, true) then
				table.insert(w.lave, piece.p)
				piece.p.Material = Enum.Material.Neon
				piece.p.Color = LAVE_FROIDE
			elseif string.sub(nom, 1, 4) == "Yeux" then
				table.insert(w.yeux, piece.p)
				piece.p.Material = Enum.Material.Neon
				piece.p.Color = YEUX[0]
			elseif string.sub(nom, 1, 8) == "Machoire" then
				table.insert(w.machoire, nom)
			end
		end
	end
	local axe = attr.AxeMachoire
	w.axeMachoire = (typeof(axe) == "Vector3") and axe or nil
	w.ouvert = math.rad(tonumber(attr.AngleMachoire) or OUVERT_DEFAUT)
	w.max = math.rad(tonumber(attr.AngleMaxMachoire) or MAX_DEFAUT)
	if math.abs(w.max) < math.abs(w.ouvert) then w.max = w.ouvert end

	-- repères des effets, posés sur la copie de la poignée (son repère = celui de l'outil, positions réduites par
	-- l'échelle de la vue FPS) : la gueule (bout du canon), les naseaux, le barillet
	local poignee = info.pieces.Handle and info.pieces.Handle.p
	if poignee then
		local ech = poignee.Size.X / 0.25 -- (la poignée de l'outil fait 0,25 stud : c'est l'échelle de la vue)
		local function repere(nom, pos)
			local a = Instance.new("Attachment")
			a.Name = nom
			a.Position = pos * ech
			a.Parent = poignee
			return a
		end
		local bout = vue.bout and vue.bout.Position / ech or Vector3.new(0, 0.6, -2.3)
		local naseaux = (typeof(attr.Naseaux) == "Vector3") and attr.Naseaux or (bout + Vector3.new(0, 0.12, 0.05))
		local aG = repere("WyrmGueule", bout)
		local aN = repere("WyrmNaseaux", naseaux)
		local aB = repere("WyrmBarillet", centre or Vector3.new(0, 0.5, -0.42))
		local e = ech / 0.25 -- 1 = échelle de la vue FPS normale (0,25)
		-- jet de feu (rage, frappe de la sortie, souffle de l'inspection) : accroché à l'arme
		-- (réglé à l'écran : plus gros, plus dense, peu additif sinon il disparaît sur le ciel clair)
		w.flammes = emetteur(aG, {
			Texture = "rbxasset://textures/particles/fire_main.dds", EmissionDirection = Enum.NormalId.Front,
			Color = ColorSequence.new({
				ColorSequenceKeypoint.new(0, Color3.fromRGB(255, 236, 160)),
				ColorSequenceKeypoint.new(0.3, Color3.fromRGB(255, 150, 40)),
				ColorSequenceKeypoint.new(1, Color3.fromRGB(210, 50, 10)),
			}),
			LightEmission = 0.6, LockedToPart = true,
			Lifetime = nombre(0.14, 0.26), Speed = nombre(0.6 * e, 1.2 * e), SpreadAngle = Vector2.new(10, 10),
			Rotation = nombre(0, 360), RotSpeed = nombre(-90, 90), Drag = 2,
			Size = suite(0, 0.04 * e, 0.3, 0.09 * e, 1, 0.05 * e),
			Transparency = suite(0, 0, 0.5, 0.1, 1, 1),
		})
		pcall(function() w.flammes.Brightness = 2.2 end)
		-- braises qui s'envolent (tir, kill, rage, secousse de l'inspection)
		w.braises = emetteur(aG, {
			Texture = "rbxasset://textures/particles/sparkles_main.dds", EmissionDirection = Enum.NormalId.Front,
			Color = ColorSequence.new(FEU_JAUNE, FEU), LightEmission = 0.5,
			Lifetime = nombre(0.35, 0.8), Speed = nombre(0.3 * e, 1.1 * e), SpreadAngle = Vector2.new(60, 60),
			Acceleration = Vector3.new(0, 0.9 * e, 0), Drag = 2, Rotation = nombre(0, 360),
			Size = suite(0, 0.03 * e, 1, 0),
			Transparency = suite(0, 0, 0.7, 0.2, 1, 1),
		})
		-- fumée (naseaux : attente « le dragon fume », souffle de l'inspection)
		w.fumee = emetteur(aN, {
			Texture = "rbxasset://textures/particles/smoke_main.dds", EmissionDirection = Enum.NormalId.Front,
			Color = ColorSequence.new(FUMEE), LightEmission = 0,
			Lifetime = nombre(0.7, 1.3), Speed = nombre(0.15 * e, 0.4 * e), SpreadAngle = Vector2.new(25, 25),
			Acceleration = Vector3.new(0, 0.35 * e, 0), Drag = 1.5, Rotation = nombre(0, 360), RotSpeed = nombre(-40, 40),
			Size = suite(0, 0.025 * e, 1, 0.12 * e),
			Transparency = suite(0, 0.55, 0.3, 0.6, 1, 1),
		})
		-- vapeur de la recharge (le dragon expire la chaleur) : jet blanc par la gueule
		w.vapeur = emetteur(aG, {
			Texture = "rbxasset://textures/particles/smoke_main.dds", EmissionDirection = Enum.NormalId.Front,
			Color = ColorSequence.new(VAPEUR), LightEmission = 0.2,
			Lifetime = nombre(0.4, 0.8), Speed = nombre(0.9 * e, 1.8 * e), SpreadAngle = Vector2.new(14, 14),
			Acceleration = Vector3.new(0, 0.6 * e, 0), Drag = 3, Rotation = nombre(0, 360), RotSpeed = nombre(-60, 60),
			Size = suite(0, 0.03 * e, 1, 0.18 * e),
			Transparency = suite(0, 0.35, 0.4, 0.55, 1, 1),
		})
		-- douilles brûlantes qui fument à l'éjection
		w.fumeeBarillet = emetteur(aB, {
			Texture = "rbxasset://textures/particles/smoke_main.dds",
			Color = ColorSequence.new(FUMEE:Lerp(VAPEUR, 0.4)), LightEmission = 0,
			Lifetime = nombre(0.5, 0.9), Speed = nombre(0.1 * e, 0.35 * e), SpreadAngle = Vector2.new(180, 180),
			Acceleration = Vector3.new(0, 0.5 * e, 0), Drag = 2, Rotation = nombre(0, 360),
			Size = suite(0, 0.02 * e, 1, 0.09 * e),
			Transparency = suite(0, 0.5, 1, 1),
		})
		w.etincellesBarillet = emetteur(aB, {
			Texture = "rbxasset://textures/particles/sparkles_main.dds",
			Color = ColorSequence.new(FEU_JAUNE, FEU), LightEmission = 1,
			Lifetime = nombre(0.25, 0.6), Speed = nombre(0.4 * e, 1.2 * e), SpreadAngle = Vector2.new(180, 180),
			Acceleration = Vector3.new(0, -1.5 * e, 0), Drag = 2,
			Size = suite(0, 0.018 * e, 1, 0),
			Transparency = suite(0, 0, 1, 1),
		})
	end
	info.wyrm = w
	return w
end

function M.nettoyer(info)
	local w = info and info.wyrm
	if not w then return end
	arreterAnim(w, "recharge")
	arreterAnim(w, "inspect")
	arreterAnim(w, "sortie")
end

-- KILL (appelé par AnimsSkins.killWyrm) : la lave flambe, les yeux éclatent, gerbe de braises
function M.kill(info, rang)
	local w = info and info.wyrm
	if not w then return end
	w.killT = os.clock()
	w.killRang = math.max(1, math.floor(tonumber(rang) or 1))
end

---------------------------------------------------------------------------
-- MÂCHOIRE : combien la gueule est ouverte (0 = fermée, 1 = « ouverte » du modèle)
---------------------------------------------------------------------------
local function facteurMachoire(w, etat, t)
	local f = 0
	-- rage (5 kills et plus dans la vie) : entrouverte, elle respire
	local serie = tonumber(etat.serie) or 0
	if serie >= 5 then f = 0.10 + 0.04 * math.sin(t * 3.1) end
	-- tir : s'ouvre d'un coup (le feu sort), claque à 0,11 s (le « clac » de WF_Tir_Meca)
	local dt = t - (etat.tir or -99)
	if dt >= 0 and dt < 0.2 then f = math.max(f, 0.75 * gueule(dt, 0, 0.025, 0.055, 0.11)) end
	-- sortie : le dragon FRAPPE (0,27 -> 0,31 s), la gueule claque quand il se cale (0,40 s)
	local s = t - (etat.sortie or -99)
	if s >= 0 and s < 0.6 then
		local g = SORTIE.gueule
		f = math.max(f, gueule(s, g[1], g[2], g[3], g[4]))
	end
	-- inspection : s'ouvre lentement (0,55 -> 0,80 s), expire, CLAC à 1,40 s
	if etat.inspect then
		local ti = t - etat.inspect
		local g = INSP.gueule
		if ti > g[1] and ti < g[4] then
			local o = (ti < g[2]) and doux(seg(ti, g[1], g[2])) or 1
			if ti > g[3] then o = 1 - in2(seg(ti, g[3], g[4])) end
			f = math.max(f, 0.9 * o)
		end
	end
	-- recharge : la gueule s'ouvre pour la vapeur (le dragon expire la chaleur)
	if etat.recharge then
		local p = (t - etat.recharge) / (etat.rechargeDuree or 2)
		local g = RECH.vapeur
		f = math.max(f, 0.85 * gueule(p, g[1], g[2], g[3], g[4]))
	end
	-- attentes
	if etat.geste and etat.gesteDebut then
		local g = t - etat.gesteDebut
		if etat.geste == "attenteWyrmCroc" then
			for _, c in ipairs(ATT_CROC) do f = math.max(f, gueule(g, c[1], c[2], c[3], c[4])) end
		elseif etat.geste == "attenteWyrmFume" then
			f = math.max(f, 0.14 * cloche(g, ATT_FUME.fume[1] - 0.05, ATT_FUME.fume[2] + 0.05))
		end
	end
	return f
end

---------------------------------------------------------------------------
-- CHALEUR (0 = lave rouge sombre, 1 = jaune-blanc) et YEUX
---------------------------------------------------------------------------
local function majChaleur(w, etat, t, dt)
	-- chaque tir chauffe ; on refroidit doucement quand on ne tire plus
	if etat.tir and etat.tir > 0 and etat.tir ~= w.dernierTirChaleur then
		w.dernierTirChaleur = etat.tir
		w.chaleur = math.min(1, w.chaleur + 0.2)
	end
	if t - (etat.tir or -99) > 0.6 then w.chaleur = math.max(0, w.chaleur - 0.14 * dt) end
	-- recharge : le dragon EXPIRE la chaleur (la lave retombe pendant le jet de vapeur)
	if etat.recharge then
		local p = (t - etat.recharge) / (etat.rechargeDuree or 2)
		if p >= RECH.vapeur[1] and p < 1 then w.chaleur = w.chaleur * math.exp(-dt * 7) end
	end
	local serie = tonumber(etat.serie) or 0
	local base = (serie >= 5) and 0.38 or 0
	local x = math.max(w.chaleur, base) * 0.9
	x += 0.05 * math.sin(t * 1.7) -- la lave respire
	-- kill : la lave flambe
	x += ((w.killRang >= 5) and 0.75 or 0.5) * pic(t - w.killT, 0.05, 0.6)
	-- sortie : la lave chauffe puis retombe (0,50 -> 0,80 s)
	local s = t - (etat.sortie or -99)
	if s >= 0 and s < 1.2 then x += 0.45 * cloche(s, SORTIE.chauffe[1], SORTIE.chauffe[2] + 0.15) end
	-- inspection : deux BATTEMENTS de cœur
	if etat.inspect then
		local ti = t - etat.inspect
		x += 0.55 * pic(ti - INSP.coeur[1], 0.05, 0.26) + 0.7 * pic(ti - INSP.coeur[2], 0.05, 0.3)
		x += 0.25 * cloche(ti, INSP.souffle[1], INSP.souffle[2])
	end
	-- tir : flash très court
	x += 0.3 * pic(t - (etat.tir or -99), 0.02, 0.18)
	return math.clamp(x, 0, 1)
end

local function couleurYeux(w, etat, t)
	local serie = math.clamp(math.floor(tonumber(etat.serie) or 0), 0, 5)
	local c = YEUX[serie]
	local eclat = 0
	if serie >= 5 then eclat = 0.12 + 0.1 * math.sin(t * 9.0) * math.sin(t * 3.7) end -- rage : ils vacillent
	eclat += 0.8 * pic(t - w.killT, 0.04, 0.5)
	if etat.inspect then eclat += 0.7 * pic((t - etat.inspect) - INSP.yeux, 0.06, 0.7) end
	local s = t - (etat.sortie or -99)
	if s >= 0 and s < 1 then eclat += 0.6 * pic(s - SORTIE.frappe, 0.04, 0.4) end
	return c:Lerp(Color3.fromRGB(255, 248, 225), math.clamp(eclat, 0, 0.9))
end

---------------------------------------------------------------------------
-- BALLES (une par chambre) : la mécanique commune des revolvers du jeu, avec les moments du Wyrmfire
---------------------------------------------------------------------------
local function cartouches(w, etat, t, cfBar, ex)
	local K, R = w.cartouches, RECH
	local n = math.floor(w.angleBarillet / math.rad(60) + 0.5)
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
-- CHAQUE IMAGE (Sheriff) : renvoie le décalage de chaque pièce (repère de l'outil), comme AnimsSkins
---------------------------------------------------------------------------
local function unique(w, cle, valeur)
	if valeur == nil or w.faits[cle] == valeur then return false end
	w.faits[cle] = valeur
	return true
end
local function emettre(e, n) if e then e:Emit(n) end end

function M.offsets(info, vue, etat, t)
	local w = info.wyrm or preparer(info, vue, etat.centre)
	local C = etat.centre
	local vol = etat.volume or 0.8
	local dt = math.clamp(t - (w.tPrec or t), 0, 0.1)
	w.tPrec = t

	-- 1) barillet indexé de 60° à chaque tir (petit dépassement puis calage)
	if etat.tir and etat.tir > 0 and etat.tir ~= w.dernierTirIndex then
		w.dernierTirIndex = etat.tir
		w.angleBarilletPrec = w.angleBarillet
		w.angleBarillet += math.rad(60)
		w.tirIndexDebut = etat.tir
	end
	local tour = w.angleBarillet
	if w.tirIndexDebut then
		local d = t - w.tirIndexDebut
		if d >= 0 and d < 0.16 then
			tour = w.angleBarilletPrec + (w.angleBarillet - w.angleBarilletPrec) * outBack(seg(d, 0.015, 0.135), 1.15)
		end
	end

	-- 2) sortie : son calé sur vue.debut (geste sortieSheriffWyrm de ClientJeu) ; le dragon FRAPPE : flammes + braises
	local s = etat.sortie and (t - etat.sortie) or 99
	if s >= 0 and s < 0.7 and unique(w, "sortie", etat.sortie) then jouerAnim(w, "sortie", vol, 1, 1.6) end
	if s >= SORTIE.frappe and s < SORTIE.frappe + 0.2 and unique(w, "frappe", etat.sortie) then
		emettre(w.flammes, 9)
		emettre(w.braises, 8)
	end

	-- 3) tir : détonation + couche de feu + mécanique ; détente tirée puis relâchée
	local detente = 0
	local dtTir = t - (etat.tir or -99)
	if dtTir >= 0 and dtTir < 0.34 then
		if unique(w, "tir", etat.tir) then
			if not Tirs.jouer("Wyrmfire", vol) then -- son tir à lui ; sinon (pas encore chargé) l'ancien
				if pret(SON.tir) then jouerFichier(SON.tir, VOL.tir * vol, 0.98 + math.random() * 0.04, 2) end
				if pret(SON.tirCouche) then jouerFichier(SON.tirCouche, VOL.tirCouche * vol, 1, 1.5) end
			end
			if pret(SON.tirMeca) then
				jouerFichier(SON.tirMeca, VOL.tirMeca * vol, 1, 1)
			else
				jouerFichier(PSE.CLAC, 0.35 * vol, 0.75, 0.6)
			end
		end
		local ft = dtTir * 60
		detente = 26 * seg(ft, 0, 1.2) * (1 - out3(seg(ft, 2.8, 10)))
	end

	-- 4) recharge : son calé sur sa durée, douilles fumantes, jet de vapeur, braises « prêt »
	if etat.recharge then
		local duree = etat.rechargeDuree or 2
		local p = (t - etat.recharge) / duree
		if p >= 0 and p < 1 and unique(w, "recharge", etat.recharge) then jouerAnim(w, "recharge", vol, 2 / duree, duree + 0.8) end
		if p >= RECH.ejection and p < RECH.ejection + 0.1 and unique(w, "douilles", etat.recharge) then
			emettre(w.fumeeBarillet, 10)
		end
		if w.vapeur then
			local jet = p >= RECH.vapeur[2] - 0.01 and p < RECH.vapeur[3] - 0.02
			w.vapeur.Rate = jet and 70 or 0
			w.vapeur.Enabled = jet
		end
		if p >= RECH.pret and p < RECH.pret + 0.06 and unique(w, "pretRecharge", etat.recharge) then emettre(w.braises, 5) end
	else
		if w.vapeur and w.vapeur.Enabled then w.vapeur.Enabled = false end
		if w.pistes.recharge and w.faits.recharge then
			-- recharge interrompue (on range l'arme) : le son s'arrête avec elle
			arreterAnim(w, "recharge")
			w.faits.recharge = nil
		end
	end

	-- 5) inspection : son calé sur sa durée (coupé si l'inspection s'arrête), souffle de fumée et de feu, secousse
	local souffle = false
	if etat.inspect and etat.inspectDuree then
		local ti = t - etat.inspect
		if ti >= 0 and unique(w, "inspect", etat.inspect) then jouerAnim(w, "inspect", vol, 3.4 / etat.inspectDuree, etat.inspectDuree + 0.8) end
		souffle = ti >= INSP.souffle[1] and ti < INSP.souffle[2]
		if ti >= INSP.secoue and ti < INSP.secoue + 0.2 and unique(w, "secoue", etat.inspect) then
			emettre(w.braises, 16)
			emettre(w.etincellesBarillet, 10)
		end
		if ti >= INSP.pret and ti < INSP.pret + 0.2 and unique(w, "pretInspect", etat.inspect) then emettre(w.braises, 4) end
	elseif w.faits.inspect then
		w.faits.inspect = nil
		arreterAnim(w, "inspect")
	end

	-- 6) attentes (gestes de ClientJeu) : fumée par les naseaux, étincelles quand la mâchoire claque
	local fume = false
	if etat.geste and etat.gesteDebut then
		local g = t - etat.gesteDebut
		if etat.geste == "attenteWyrmFume" then
			fume = g >= ATT_FUME.fume[1] and g < ATT_FUME.fume[2]
		elseif etat.geste == "attenteWyrmCroc" then
			for i, c in ipairs(ATT_CROC) do
				if g >= c[4] and g < c[4] + 0.15 and unique(w, "croc" .. i, etat.gesteDebut) then
					emettre(w.braises, i == 1 and 5 or 9)
				end
			end
		end
	end
	if w.fumee then
		local actif = fume or souffle
		w.fumee.Rate = actif and (souffle and 26 or 16) or 0
		w.fumee.Enabled = actif
	end

	-- 7) feu à la gueule : souffle de l'inspection, RAGE (5 kills et plus)
	local serie = tonumber(etat.serie) or 0
	if w.flammes then
		local ti = etat.inspect and (t - etat.inspect) or -1
		local souffleFeu = ti >= INSP.souffle[1] + 0.05 and ti < INSP.souffle[2] - 0.1
		local rage = serie >= 5 and not etat.recharge
		local rate = (souffleFeu and 34) or (rage and 14) or 0
		w.flammes.Rate = rate
		w.flammes.Enabled = rate > 0
		if w.braises then
			w.braises.Rate = rage and 5 or 0
			w.braises.Enabled = rage
		end
	end

	-- 8) kill : gerbe de braises (et de flammes au 5e et plus)
	if w.killT > 0 and unique(w, "kill", w.killT) then
		emettre(w.braises, (w.killRang >= 5) and 20 or 8)
		if w.killRang >= 5 then emettre(w.flammes, 14) end
	end

	-- 9) lave et yeux
	local chaleur = majChaleur(w, etat, t, dt)
	local cl = couleurLave(chaleur)
	for _, p in ipairs(w.lave) do p.Color = cl end
	local cy = couleurYeux(w, etat, t)
	for _, p in ipairs(w.yeux) do p.Color = cy end

	-- 10) pièces
	local ex = {}
	if C then
		local cfBar = autour(C, CFrame.Angles(0, 0, tour))
		local cfDet = vue.axeDetente and autour(vue.axeDetente, CFrame.Angles(-math.rad(detente), 0, 0)) or nil
		for nom, piece in pairs(info.pieces) do
			if string.sub(nom, 1, 8) == "Barillet" then
				ex[nom] = cfBar
				if nom == "Barillet_Cartouches" and piece.p then
					local p = etat.recharge and (t - etat.recharge) / (etat.rechargeDuree or 2) or -1
					piece.p.Transparency = (p >= RECH.ejection and p < RECH.chargement) and 1 or 0
				end
			elseif cfDet and string.sub(nom, 1, 7) == "Detente" then
				ex[nom] = cfDet
			end
		end
		if w.cartouches == nil then w.cartouches = preparerCartouches(info, vue, C) end
		if w.cartouches then cartouches(w, etat, t, cfBar, ex) end
	end
	if w.axeMachoire and #w.machoire > 0 then
		local f = math.clamp(facteurMachoire(w, etat, t), 0, w.max / math.max(math.abs(w.ouvert), 1e-3))
		if f > 1e-4 then
			local cf = autour(w.axeMachoire, CFrame.Angles(SIGNE * w.ouvert * f, 0, 0))
			for _, nom in ipairs(w.machoire) do ex[nom] = cf end
		end
	end
	return ex
end

---------------------------------------------------------------------------
-- RECHARGE (2 s) : geste de toute l'arme (repère de la main), bascule du barillet (0..1 de 80°) et tours du barillet
-- (rad). Moments = RECH (et WF_Recharge) :
--   0,00-0,08  petit coup de poignet à gauche : le barillet s'ouvre (loquet 0,10 s)
--   0,10-0,30  canon vers le ciel, coup SEC vers le haut à 0,18 : les douilles brûlantes sortent en fumant (0,36 s)
--   0,34-0,66  l'arme pique du nez, barillet face à soi, plus près : les 6 balles rentrent une par une (0,80 ... 1,30 s),
--              la main pousse un peu à chacune
--   0,68       coup de poignet à droite : le barillet claque (1,36 s) et fait un tour qui ralentit
--   0,73-0,87  le canon se relève vers l'avant, la gueule s'ouvre : le dragon EXPIRE la chaleur (jet de vapeur)
--   0,90       le pouce arme le chien ; 0,93 : braises « prêt » ; retour en main
---------------------------------------------------------------------------
function M.recharge(p)
	local ouvre = outBack(seg(p, 0.00, 0.08), 1.2) * (1 - doux(seg(p, 0.67, 0.75)))
	local leve = doux(seg(p, 0.10, 0.17)) * (1 - doux(seg(p, 0.29, 0.38)))
	local coupHaut = cloche(p, 0.165, 0.20)
	local charge = doux(seg(p, 0.33, 0.41)) * (1 - doux(seg(p, 0.63, 0.69)))
	local bal = 0
	for j = 0, 5 do
		local c = RECH.chargement + j * RECH.pas
		bal += cloche(p, c - 0.012, c + 0.022)
	end
	local ferme = cloche(p, 0.67, 0.735)
	local vapeur = doux(seg(p, 0.72, 0.76)) * (1 - doux(seg(p, 0.85, 0.92)))
	local chien = cloche(p, 0.885, 0.915)
	local x = -0.22 * ouvre + 0.03 * leve + 0.06 * charge + 0.14 * ferme - 0.03 * vapeur
	local y = 0.07 * ouvre + 0.18 * leve + 0.04 * coupHaut - 0.08 * charge - 0.010 * bal + 0.03 * ferme + 0.06 * vapeur
	local z = 0.08 * ouvre + 0.03 * leve + 0.18 * charge - 0.10 * vapeur
	local rx = 0.20 * ouvre + 0.85 * leve + 0.10 * coupHaut - 0.42 * charge - 0.035 * bal + 0.05 * ferme + 0.30 * vapeur - 0.05 * chien
	local ry = 0.16 * ouvre + 0.06 * leve + 0.10 * charge - 0.12 * ferme + 0.04 * vapeur
	local rz = 0.85 * ouvre + 0.10 * charge + 0.03 * bal - 0.50 * ferme
	local geste = CFrame.new(x, y, z) * CFrame.Angles(rx, ry, rz)
	local bascule = outBack(seg(p, RECH.ouvre[1] + 0.01, RECH.ouvre[2] + 0.02), 1.5) * (1 - seg(p, RECH.ferme, RECH.ferme + 0.04))
	local tours = (1 - (1 - seg(p, RECH.ferme + 0.01, 0.80)) ^ 2) * math.pi * 2
	return geste, bascule, tours
end

---------------------------------------------------------------------------
-- EFFET DE TIR : JET DE FEU par la gueule (flammes, braises, fumée sombre, éclair orange), ~0,7 s
---------------------------------------------------------------------------
function M.tir(position, direction, echelle, parent)
	local k = echelle or 1
	parent = parent or workspace
	local dir = (typeof(direction) == "Vector3" and direction.Magnitude > 1e-3) and direction.Unit or Vector3.zAxis
	local p = Instance.new("Part")
	p.Name = "WyrmTir"
	p.Anchored = true
	p.CanCollide = false
	p.CanQuery = false
	p.CanTouch = false
	p.Transparency = 1
	p.Size = Vector3.one * 0.05
	p.CFrame = CFrame.lookAt(position, position + dir)
	p.Parent = parent
	-- (l'émetteur part vers sa face « Front » = le LookVector : le sens du tir)
	local feu = emetteur(p, {
		Texture = "rbxasset://textures/particles/fire_main.dds", EmissionDirection = Enum.NormalId.Front,
		Color = ColorSequence.new({ ColorSequenceKeypoint.new(0, Color3.fromRGB(255, 236, 170)),
			ColorSequenceKeypoint.new(0.35, FEU_JAUNE), ColorSequenceKeypoint.new(1, Color3.fromRGB(230, 70, 14)) }),
		LightEmission = 1, Lifetime = nombre(0.12, 0.24), Speed = nombre(9 * k, 20 * k), SpreadAngle = Vector2.new(13, 13),
		Drag = 7, Rotation = nombre(0, 360), RotSpeed = nombre(-180, 180),
		Size = suite(0, 0.22 * k, 0.35, 0.7 * k, 1, 0.35 * k),
		Transparency = suite(0, 0.05, 0.6, 0.3, 1, 1),
	})
	local braises = emetteur(p, {
		Texture = "rbxasset://textures/particles/sparkles_main.dds", EmissionDirection = Enum.NormalId.Front,
		Color = ColorSequence.new(FEU_JAUNE, FEU), LightEmission = 1,
		Lifetime = nombre(0.3, 0.65), Speed = nombre(7 * k, 17 * k), SpreadAngle = Vector2.new(32, 32),
		Drag = 3, Acceleration = Vector3.new(0, 2.5 * k, 0),
		Size = suite(0, 0.11 * k, 1, 0),
		Transparency = suite(0, 0, 0.8, 0.2, 1, 1),
	})
	local fumee = emetteur(p, {
		Texture = "rbxasset://textures/particles/smoke_main.dds", EmissionDirection = Enum.NormalId.Front,
		Color = ColorSequence.new(FUMEE), LightEmission = 0,
		Lifetime = nombre(0.4, 0.75), Speed = nombre(2.5 * k, 6 * k), SpreadAngle = Vector2.new(20, 20),
		Drag = 4, Acceleration = Vector3.new(0, 1.2 * k, 0), Rotation = nombre(0, 360), RotSpeed = nombre(-60, 60),
		Size = suite(0, 0.3 * k, 1, 1.4 * k),
		Transparency = suite(0, 0.45, 0.4, 0.6, 1, 1),
	})
	feu:Emit(9)
	braises:Emit(9)
	fumee:Emit(4)
	local lumiere = Instance.new("PointLight")
	lumiere.Color = FEU
	lumiere.Range = 9 * math.max(k, 0.4)
	lumiere.Brightness = 3
	lumiere.Shadows = false
	lumiere.Parent = p
	TweenService:Create(lumiere, TweenInfo.new(0.12), { Brightness = 0 }):Play()
	Debris:AddItem(p, 0.9)
end

-- tir d'un AUTRE joueur au Wyrmfire : sa couche de feu en 3D au bout du canon (la détonation reste celle des
-- adversaires, jouée par ClientJeu)
function M.tirDistant(position, volume, parent)
	if not pret(SON.tirCouche) then return false end
	local a = Instance.new("Attachment")
	a.WorldPosition = position
	a.Parent = workspace.Terrain
	local son = modeleSon(SON.tirCouche):Clone()
	son.Name = "WyrmfireDistant"
	son.Volume = 0.55 * (volume or 0.8)
	son.PlaybackSpeed = 0.98 + math.random() * 0.04
	son.RollOffMode = Enum.RollOffMode.InverseTapered
	son.RollOffMinDistance = 18
	son.RollOffMaxDistance = 300
	son.Parent = a
	son:Play()
	Debris:AddItem(a, 1.5)
	return true
end

return M
