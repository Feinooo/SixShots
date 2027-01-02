--[[
	SIX SHOTS — « RARE » (Tier 3 Bleu — Sheriffs cinétiques & lumineux : Valkyrie, Tempest, Phantom,
	Inferno, Chronos, Ronin, Pulse, Eclipse).
	ModuleScript « AnimsRare » dans ReplicatedStorage, chargé par AnimsSkins quand l'arme a le profil « Rare »
	(champ `profil = "Rare"` de la fiche SKINS -> attribut « Profil » de l'outil -> vue.profil dans ClientJeu).

	Progression nette au-dessus des tiers Commun / Peu Commun (statiques), tout en restant calibré sous Épique /
	Légendaire / Mythique :
	  - Ailes / volets latéraux cinétiques (Corps_Mobile_G/D + Corps_Mobile_Lueur_G/D autour de AxeMobileG/D)
	  - Glissière supérieure cinétique de recul (Corps_Glissiere + Corps_Glissiere_Lueur) révélant le noyau interne
	  - Néons vivants réactifs à la teinte AccentRGX de chaque arme (respiration, vague de sortie, flash de tir,
	    montée progressive balle par balle à la recharge, surtension au kill)
	  - Indexation réelle 60° du barillet + 6 cartouches individuelles (Barillet_Cartouche_1..6) + détente
	  - Flash de bouche et étincelles teintés à la couleur signature du skin + suite sonore cinétique superposée
]]
local M = {}

local SoundService = game:GetService("SoundService")
local TweenService = game:GetService("TweenService")
local Debris = game:GetService("Debris")
local ContentProvider = game:GetService("ContentProvider")
local Tirs = require(game:GetService("ReplicatedStorage"):WaitForChild("TirsSkins")) -- (2027-01-02) le tir de chaque skin

local BLANC = Color3.new(1, 1, 1)
local SOMBRE_LED = Color3.fromRGB(16, 20, 26)
local ACCENT_DEFAUT = Color3.fromRGB(64, 214, 255)

-- Sons déjà sous licence / dans le jeu (créateur + Pro Sound Effects) : zéro ID inconnu
local SON = {
	tir = "rbxassetid://128598607431847",      -- détonation Audioscape
	tirMeca = "rbxassetid://81686495303344",   -- chien + index
	vide = "rbxassetid://99566714306299",      -- clic à vide
	sortie = "rbxassetid://115637968934869",   -- dégainé mécanique
	recharge = "rbxassetid://100163426508771", -- 6 clics de recharge (2.0 s)
	inspect = "rbxassetid://90802374665041",   -- inspection mécanique (4.4 s)
	whoosh = "rbxassetid://9125517884",        -- ouverture volets cinétiques
	clic = "rbxassetid://9116785204",          -- verrouillage cinétique
	clac = "rbxassetid://16480551554",         -- claquement glissière
	carillon = "rbxassetid://97831431233822",  -- harmonique énergie Rare
	tic = "rbxassetid://99779642647996",       -- impulsion numérique douce
	kills = {
		"rbxassetid://138356951982818",
		"rbxassetid://115427401611639",
		"rbxassetid://114121044742102",
		"rbxassetid://113301510869130",
		"rbxassetid://117606746407196",
	},
}

local dossierSons = SoundService:FindFirstChild("AnimsRareCache")
if not dossierSons then
	dossierSons = Instance.new("Folder")
	dossierSons.Name = "AnimsRareCache"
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
task.spawn(function()
	local liste = {}
	for _, v in pairs(SON) do
		if type(v) == "table" then
			for _, id in ipairs(v) do table.insert(liste, modeleSon(id)) end
		elseif type(v) == "string" and v ~= "" then
			table.insert(liste, modeleSon(v))
		end
	end
	if #liste > 0 then pcall(function() ContentProvider:PreloadAsync(liste) end) end
end)

local function seg(x, a, b)
	if x <= a then return 0 elseif x >= b then return 1 end
	return (x - a) / (b - a)
end
local function out3(x) return 1 - (1 - x) ^ 3 end
local function in2(x) return x * x end
local function io3(x) return x < 0.5 and 4 * x ^ 3 or 1 - (-2 * x + 2) ^ 3 / 2 end
local function outBack(x, s) s = s or 1.65 return 1 + (s + 1) * (x - 1) ^ 3 + s * (x - 1) ^ 2 end
local function autour(p, rot) return CFrame.new(p) * rot * CFrame.new(-p) end

local function jouer2D(id, vol, vit, duree)
	if not id or id == "" or vol <= 0.002 then return nil end
	local s = modeleSon(id):Clone()
	s.Volume = vol
	s.PlaybackSpeed = vit or 1
	s.Parent = SoundService
	s:Play()
	Debris:AddItem(s, math.max(0.35, (duree or 1.4) / math.max(0.35, vit or 1) + 0.25))
	return s
end

local function couperPiste(info, piste)
	local liste = info.pistes[piste]
	if not liste then return end
	for _, s in ipairs(liste) do
		if s and s.Parent then
			pcall(function() s:Stop() end)
			s:Destroy()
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

local function sequence(info, piste, debut, dt, couches, vol)
	if info.seqDebut[piste] ~= debut then
		couperPiste(info, piste)
		info.seqDebut[piste] = debut
		info.seqFait[piste] = {}
	end
	local fait = info.seqFait[piste]
	for i, c in ipairs(couches) do
		if not fait[i] and dt >= c[1] then
			fait[i] = true
			if dt <= c[1] + 0.16 then
				ajouterPiste(info, piste, c[2], c[3] * vol, c[4], c[5])
			end
		end
	end
end

-- Couches sonores cinétiques (calées sur sortieSheriffRare 0.68 s, recharge 2.0 s, inspectionSheriffRare 4.0 s)
local COUCHES_SORTIE = {
	{ 0.00, SON.sortie, 0.86, 1.07, 0.9 },
	{ 0.06, SON.whoosh, 0.16, 1.40, 0.30 },
	{ 0.34, SON.clac, 0.24, 1.28, 0.25 },
	{ 0.36, SON.carillon, 0.12, 1.75, 0.45 },
}
local COUCHES_RECHARGE = {
	{ 0.00, SON.recharge, 1.00, 1.00, 2.2 },
	{ 0.12, SON.whoosh, 0.18, 1.15, 0.35 },
	{ 1.36, SON.clac, 0.28, 1.18, 0.28 },
	{ 1.38, SON.carillon, 0.16, 1.50, 0.55 },
}
local COUCHES_INSPECT = {
	{ 0.00, SON.inspect, 0.72, 1.10, 4.1 },
	{ 0.52, SON.whoosh, 0.20, 1.08, 0.45 },
	{ 0.58, SON.carillon, 0.11, 1.35, 0.50 },
	{ 1.85, SON.tic, 0.16, 1.25, 0.30 },
	{ 2.98, SON.clac, 0.30, 1.22, 0.30 },
	{ 3.02, SON.carillon, 0.15, 1.85, 0.60 },
}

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

local function etatDe(vue)
	local info = ETATS[vue]
	if info then return info end
	local pieces = {}
	local lueurs = {}
	local attr = vue.attributs
	local accent = vue.accentRGX or (attr and typeof(attr.AccentRGX) == "Color3" and attr.AccentRGX) or nil
	for _, piece in ipairs(vue.parts or {}) do
		if piece.nom then
			pieces[piece.nom] = piece
			if piece.p and string.find(piece.nom, "Lueur", 1, true) then
				if not accent then accent = piece.p.Color end
				local zone = "corps"
				if string.find(piece.nom, "Barillet", 1, true) then
					zone = "barillet"
				elseif string.find(piece.nom, "Mobile", 1, true) then
					zone = "mobile"
				elseif string.find(piece.nom, "Glissiere", 1, true) then
					zone = "glissiere"
				end
				table.insert(lueurs, { p = piece.p, zone = zone })
			end
		end
	end
	info = {
		pieces = pieces,
		lueurs = lueurs,
		accent = accent or ACCENT_DEFAUT,
		angleBarillet = 0,
		angleBarilletPrec = 0,
		dernierTir = nil,
		tirDebut = nil,
		killFlashT = nil,
		killTier = 1,
		pistes = {},
		seqDebut = {},
		seqFait = {},
		cartouches = nil,
	}
	ETATS[vue] = info
	return info
end

local function appliquerLueurs(info, lCorps, lBar, lMob, lGliss)
	local acc = info.accent
	for _, item in ipairs(info.lueurs) do
		local p = item.p
		if p and p.Parent then
			local b = (item.zone == "barillet" and lBar)
				or (item.zone == "mobile" and lMob)
				or (item.zone == "glissiere" and lGliss)
				or lCorps
			if p.Material ~= Enum.Material.Neon then p.Material = Enum.Material.Neon end
			if b <= 1 then
				p.Color = SOMBRE_LED:Lerp(acc, math.clamp(b, 0.08, 1))
			else
				p.Color = acc:Lerp(BLANC, math.clamp((b - 1) * 0.62, 0, 0.74))
			end
		end
	end
end

local function cartouchesRare(info, etat, t, cfBar, ex)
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
		else
			local age = (n - k) % 6
			if age >= 1 and age <= tirees then visible = false end
		end
		ch.piece.p.Transparency = visible and 0 or 1
		if visible then
			if decal then
				local m = cfBar * CFrame.new(decal)
				if tourne then m = m * CFrame.new(ch.c0) * tourne * CFrame.new(-ch.c0) end
				ex[ch.piece.nom] = m
			else
				ex[ch.piece.nom] = cfBar
			end
		end
	end
end

---------------------------------------------------------------------------
-- BOUCLE PAR IMAGE (offsets cinétiques + néons vivants + sons synchronisés)
---------------------------------------------------------------------------
function M.offsets(vue, etat, t)
	local info = etatDe(vue)
	local C = etat.centre or Vector3.new(0, 0.5, -0.42)
	local k = math.max(C.Y / 0.0605, 4) -- facteur d'échelle outil (mètres -> studs)
	local attr = vue.attributs
	local hG = (attr and typeof(attr.AxeMobileG) == "Vector3" and attr.AxeMobileG)
		or (C + Vector3.new(-0.0110, 0.0260, -0.1115) * k)
	local hD = (attr and typeof(attr.AxeMobileD) == "Vector3" and attr.AxeMobileD)
		or (C + Vector3.new(0.0110, 0.0260, -0.1115) * k)
	local pD = (typeof(vue.axeDetente) == "Vector3" and vue.axeDetente)
		or (attr and typeof(attr.AxeDetente) == "Vector3" and attr.AxeDetente)
		or (C + Vector3.new(0, -0.0310, 0.0110) * k)

	local ads = etat.ads or 0
	local dampAds = 1 - ads * 0.90
	local glisse = etat.glisse or 0
	local vitesseH = etat.vitesseH or 0
	local atterri = etat.atterrissage or 0
	local vol = etat.volume or 0.8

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
			local u = outBack(seg(dtIdx, 0.015, 0.135), 1.15)
			tourBar = info.angleBarilletPrec + (info.angleBarillet - info.angleBarilletPrec) * u
		end
	end

	-- 1) REPOS : micro-respiration cinétique + onde néon vivante
	local pulse = 0.5 + 0.5 * math.sin(t * 2.4)
	local mvBoost = math.clamp(vitesseH / 26, 0, 1) * 0.12 + glisse * 0.18
	local aile = (1.4 * pulse + 2.8 * atterri + 1.8 * glisse) * dampAds
	local ecart = (0.00018 * pulse) * k * dampAds
	local glissY = (0.00025 * pulse) * k * dampAds
	local glissZ = 0
	local detente = 0

	local lCorps = 0.86 + 0.14 * (0.5 + 0.5 * math.sin(t * 2.5)) + mvBoost
	local lBar = 0.88 + 0.16 * (0.5 + 0.5 * math.sin(t * 2.5 - 0.7)) + mvBoost
	local lMob = 0.86 + 0.16 * (0.5 + 0.5 * math.sin(t * 2.5 - 1.3)) + mvBoost
	local lGliss = 0.86 + 0.16 * (0.5 + 0.5 * math.sin(t * 2.5 - 1.9)) + mvBoost

	-- 2) SORTIE (sortieSheriffRare — 0.68 s) : déploiement ailes + cycle glissière + vague d'allumage
	local s = etat.sortie and (t - etat.sortie) or 99
	if s >= 0 and s < 0.72 then
		sequence(info, "sortie", etat.sortie, s, COUCHES_SORTIE, vol)
		local ouv = out3(seg(s, 0.04, 0.24)) * (1 - in2(seg(s, 0.30, 0.38)))
		local reb = 3.5 * math.sin(math.pi * seg(s, 0.38, 0.48))
		aile += 28 * ouv + reb
		ecart += 0.0014 * k * ouv
		local g = out3(seg(s, 0.05, 0.22)) * (1 - in2(seg(s, 0.28, 0.36)))
		glissZ += 0.0085 * k * g
		glissY += 0.0018 * k * g
		-- Vague d'allumage progressive (sombre pendant la levée -> allumage en vague au verrouillage)
		local w0 = out3(seg(s, 0.16, 0.34))
		local w1 = out3(seg(s, 0.24, 0.42))
		local w2 = out3(seg(s, 0.30, 0.50))
		local w3 = out3(seg(s, 0.34, 0.56))
		local pic = 0.55 * math.sin(math.pi * seg(s, 0.34, 0.56))
		lCorps = 0.22 + 0.74 * w0 + pic * 0.7
		lBar = 0.18 + 0.78 * w1 + pic * 0.85
		lMob = 0.15 + 0.80 * w2 + pic
		lGliss = 0.15 + 0.80 * w3 + pic * 1.1
	end

	-- 3) TIR : gros recul glissière + ouverture éclair des ailes + flash néon blanc-chaud
	local dtTir = t - (etat.tir or -99)
	if dtTir >= 0 and dtTir < 0.30 then
		local rec = out3(seg(dtTir, 0, 0.042)) * (1 - out3(seg(dtTir, 0.042, 0.24)))
		glissZ += 0.0110 * k * rec * (0.45 + 0.55 * dampAds)
		glissY += 0.0022 * k * rec * dampAds
		local fl = out3(seg(dtTir, 0, 0.05)) * (1 - out3(seg(dtTir, 0.05, 0.26)))
		aile += 24 * fl * (0.35 + 0.65 * dampAds)
		ecart += 0.0016 * k * fl * (0.35 + 0.65 * dampAds)
		local tr = out3(seg(dtTir, 0, 0.032)) * (1 - out3(seg(dtTir, 0.05, 0.14)))
		detente = 26 * tr
		local flash = (1 - out3(seg(dtTir, 0, 0.22))) * 0.95
		lCorps += flash * 0.65
		lBar += flash * 0.85
		lMob += flash
		lGliss += flash * 1.15
	end

	-- 4) RECHARGE (2.0 s) : volets grands ouverts + glissière ouverte + montée lumineuse par cartouche
	if etat.recharge then
		local duree = etat.rechargeDuree or 2.0
		local dtR = t - etat.recharge
		local p = math.clamp(dtR / duree, 0, 1)
		if p < 1 then
			sequence(info, "recharge", etat.recharge, dtR, COUCHES_RECHARGE, vol)
			local ouv = out3(seg(p, 0.06, 0.16)) * (1 - in2(seg(p, 0.66, 0.74)))
			local claq = 4.0 * math.sin(math.pi * seg(p, 0.74, 0.84))
			aile += 34 * ouv + claq
			ecart += 0.0018 * k * ouv
			glissZ += 0.0095 * k * ouv
			glissY += 0.0020 * k * ouv
			if p < 0.38 then
				local baisse = seg(p, 0.14, 0.32)
				local niv = 0.88 - 0.55 * baisse
				lCorps, lBar, lMob, lGliss = niv, niv * 0.85, niv, niv
			elseif p < 0.72 then
				local charge = seg(p, 0.40, 0.68)
				local step = math.floor(charge * 6) / 6
				local niv = 0.36 + 0.68 * step
				lCorps, lBar, lMob, lGliss = niv, niv + 0.15, niv, niv + 0.1
			else
				local surge = 0.75 * math.sin(math.pi * seg(p, 0.70, 0.96))
				lCorps += surge * 0.7
				lBar += surge * 0.9
				lMob += surge
				lGliss += surge * 1.15
			end
		end
	elseif info.seqDebut.recharge then
		couperPiste(info, "recharge")
		info.seqDebut.recharge = nil
	end

	-- 5) INSPECTION (inspectionSheriffRare — 4.0 s) : grand déploiement cinétique + respiration mécanique + verrouillage
	if etat.inspect then
		local duree = etat.inspectDuree or 4.0
		local dtI = t - etat.inspect
		local p = math.clamp(dtI / duree, 0, 1)
		if p < 1 then
			sequence(info, "inspect", etat.inspect, dtI, COUCHES_INSPECT, vol)
			local env = io3(seg(p, 0.11, 0.22)) * (1 - in2(seg(p, 0.70, 0.78)))
			local resp = 0.5 + 0.5 * math.sin((p - 0.22) * math.pi * 4.5)
			local claq = 5.0 * math.sin(math.pi * seg(p, 0.78, 0.86))
			aile += (28 + 11 * resp) * env + claq
			ecart += (0.0014 + 0.0006 * resp) * k * env
			glissZ += (0.0085 + 0.0020 * resp) * k * env
			glissY += 0.0022 * k * env
			-- Vague néon continue pendant la mise en vitrine
			local onde = 0.45 * env
			lCorps += onde * (0.5 + 0.5 * math.sin(dtI * 6.0))
			lBar += onde * (0.5 + 0.5 * math.sin(dtI * 6.0 - 0.8))
			lMob += onde * (0.5 + 0.5 * math.sin(dtI * 6.0 - 1.6)) + 0.55 * math.sin(math.pi * seg(p, 0.75, 0.92))
			lGliss += onde * (0.5 + 0.5 * math.sin(dtI * 6.0 - 2.4)) + 0.65 * math.sin(math.pi * seg(p, 0.75, 0.92))
		end
	elseif info.seqDebut.inspect then
		couperPiste(info, "inspect")
		info.seqDebut.inspect = nil
	end

	-- 6) ATTENTE RARE (attenteRare — flexion cinétique au repos)
	if etat.geste == "attenteRare" and etat.gesteDebut then
		local dtA = t - etat.gesteDebut
		if dtA >= 0 and dtA < 2.2 then
			local f1 = math.sin(math.pi * seg(dtA, 0.35, 1.05))
			local f2 = math.sin(math.pi * seg(dtA, 1.15, 1.75))
			local fl = math.max(f1, f2 * 0.75) * dampAds
			aile += 18 * fl
			ecart += 0.0010 * k * fl
			glissZ += 0.0060 * k * fl
			glissY += 0.0014 * k * fl
			lMob += 0.45 * fl
			lGliss += 0.55 * fl
		end
	end

	-- 7) SURTENSION AU KILL (1..5+ kills)
	if info.killFlashT then
		local dtk = t - info.killFlashT
		if dtk >= 0 and dtk < 0.52 then
			local tier = math.clamp(info.killTier or 1, 1, 5)
			local u = 1 - out3(seg(dtk, 0, 0.52))
			local kick = out3(seg(dtk, 0, 0.07)) * (1 - out3(seg(dtk, 0.07, 0.44)))
			aile += (16 + tier * 3) * kick * dampAds
			ecart += 0.0011 * k * kick * dampAds
			glissZ += 0.0070 * k * kick * dampAds
			local pk = (0.55 + (tier - 1) * 0.14) * u
			lCorps += pk * 0.75
			lBar += pk * 0.95
			lMob += pk * 1.15
			lGliss += pk * 1.25
		else
			info.killFlashT = nil
		end
	end

	appliquerLueurs(info, lCorps, lBar, lMob, lGliss)

	local rad = math.rad(aile)
	local cfG = CFrame.new(-ecart, 0, 0) * autour(hG, CFrame.Angles(0, 0, -rad))
	local cfD = CFrame.new(ecart, 0, 0) * autour(hD, CFrame.Angles(0, 0, rad))
	local cfGliss = CFrame.new(0, glissY, glissZ)
	local cfBar = autour(C, CFrame.Angles(0, 0, tourBar))
	local cfDet = (detente > 0.05) and autour(pD, CFrame.Angles(-math.rad(detente), 0, 0)) or CFrame.new()

	local ex = {
		Corps_Mobile_G = cfG,
		Corps_Mobile_Lueur_G = cfG,
		Corps_Mobile_D = cfD,
		Corps_Mobile_Lueur_D = cfD,
		Corps_Glissiere = cfGliss,
		Corps_Glissiere_Lueur = cfGliss,
		Barillet = cfBar,
		Barillet_Lueur = cfBar,
		Detente = cfDet,
	}

	if info.cartouches == nil then
		info.cartouches = preparerCartouches(info.pieces, vue, C)
	end
	if info.cartouches then
		cartouchesRare(info, etat, t, cfBar, ex)
	elseif info.pieces.Barillet_Cartouches then
		ex.Barillet_Cartouches = cfBar
	end

	return ex
end

function M.nettoyer(vue)
	local info = ETATS[vue]
	if not info then return end
	for piste in pairs(info.pistes) do couperPiste(info, piste) end
	ETATS[vue] = nil
end

---------------------------------------------------------------------------
-- EFFETS DE TIR (flash de bouche + étincelles teintés AccentRGX + son cinétique)
---------------------------------------------------------------------------
function M.son(cle, vol)
	vol = vol or 0.8
	if cle == "vide" then
		jouer2D(SON.vide, 0.62 * vol, 1.08, 0.35)
		jouer2D(SON.clic, 0.22 * vol, 1.35, 0.20)
	end
end

local function flashBouche(pos, couleur, echelle, parent)
	if typeof(pos) ~= "Vector3" then return end
	echelle = echelle or 1
	local acc = typeof(couleur) == "Color3" and couleur or ACCENT_DEFAUT
	local clair = acc:Lerp(BLANC, 0.52)
	local hote = (typeof(parent) == "Instance" and parent.Parent) and parent or workspace

	local flash = Instance.new("Part")
	flash.Name = "RareFlash"
	flash.Anchored = true
	flash.CanCollide = false
	flash.CanQuery = false
	flash.CanTouch = false
	flash.CastShadow = false
	flash.Shape = Enum.PartType.Ball
	flash.Material = Enum.Material.Neon
	flash.Color = clair
	flash.Transparency = 0.20
	flash.Size = Vector3.one * (0.26 * echelle)
	flash.CFrame = CFrame.new(pos)
	flash.Parent = hote

	local light = Instance.new("PointLight")
	light.Color = acc
	light.Range = 9 * math.max(echelle, 0.6)
	light.Brightness = 2.6
	light.Shadows = false
	light.Parent = flash

	TweenService:Create(flash, TweenInfo.new(0.075, Enum.EasingStyle.Quad, Enum.EasingDirection.Out), {
		Size = Vector3.one * (0.92 * echelle),
		Transparency = 1,
	}):Play()
	TweenService:Create(light, TweenInfo.new(0.08, Enum.EasingStyle.Quad, Enum.EasingDirection.Out), {
		Brightness = 0,
	}):Play()

	local att = Instance.new("Attachment")
	att.WorldPosition = pos
	att.Parent = workspace.Terrain

	local pe = Instance.new("ParticleEmitter")
	pe.Enabled = false
	pe.LightEmission = 1
	pe.LightInfluence = 0
	pe.Color = ColorSequence.new(BLANC, acc)
	pe.Size = NumberSequence.new({ NumberSequenceKeypoint.new(0, 0.14 * echelle), NumberSequenceKeypoint.new(1, 0) })
	pe.Lifetime = NumberRange.new(0.08, 0.18)
	pe.Speed = NumberRange.new(8 * echelle, 18 * echelle)
	pe.SpreadAngle = Vector2.new(45, 45)
	pe.Drag = 8
	pe.Parent = att
	pe:Emit(10)

	Debris:AddItem(flash, 0.12)
	Debris:AddItem(att, 0.28)
end

function M.tir(pos, _dir, echelle, parent, couleur, vol, skinId)
	vol = vol or 0.8
	-- (2027-01-02) son tir à lui, complet (TirsSkins) ; sinon (pas encore chargé) l'ancien tir commun à tous les RARE
	if not Tirs.jouer(skinId, vol) then
		jouer2D(SON.tir, 3.0 * vol, 1.07, 1.1)
		jouer2D(SON.tirMeca, 1.05 * vol, 1.14, 0.5)
		jouer2D(SON.clac, 0.24 * vol, 1.38, 0.25)
	end
	flashBouche(pos, couleur, echelle or 1, parent)
end

function M.tirDistant(pos, couleur, parent)
	flashBouche(pos, couleur, 1.15, parent)
end

---------------------------------------------------------------------------
-- KILL (crescendo 1..5+ franc + impulsion lumineuse et cinétique sur l'arme)
---------------------------------------------------------------------------
local VOL_KILL_RARE = { 0.96, 1.16, 1.38, 1.62, 1.85 }
local VIT_KILL_RARE = { 1.00, 1.04, 1.08, 1.13, 1.00 }
local PITCH_CARILLON = { 1.00, 1.12, 1.26, 1.41, 1.59 }
local pisteKillRare = nil

local function vitesseSerieRare(n)
	if n <= 5 or n % 5 == 0 then return 1 end
	return 1 + 0.03 * (n % 5)
end

function M.kill(vue, serie, vol)
	vol = vol or 0.8
	local n = math.max(1, math.floor(tonumber(serie) or 1))
	local idx = math.clamp(n, 1, 5)
	local vitSerie = vitesseSerieRare(n)
	local vit = (n <= 5) and VIT_KILL_RARE[idx] or vitSerie

	if pisteKillRare and pisteKillRare.Parent then
		pcall(function() TweenService:Create(pisteKillRare, TweenInfo.new(0.05), { Volume = 0 }):Play() end)
		Debris:AddItem(pisteKillRare, 0.08)
	end

	pisteKillRare = jouer2D(SON.kills[idx], (VOL_KILL_RARE[idx] or 1.45) * vol, vit, 2.2)
	jouer2D(SON.carillon, (0.20 + idx * 0.06) * vol, PITCH_CARILLON[idx] * vitSerie, 1.15)
	jouer2D(SON.tic, (0.22 + idx * 0.04) * vol, (0.95 + idx * 0.12) * vitSerie, 0.4)
	if vue then
		local info = etatDe(vue)
		info.killFlashT = os.clock()
		info.killTier = idx
	end
end

return M
