--[[
	SIX SHOTS — « HOLLYQUILL » (bundle exclusif Noël 2026, le « hérisson de Noël ») : tout ce qui bouge et tout ce qui
	sonne sur le Sheriff et le couteau du bundle en vue FPS. ModuleScript « AnimsHollyquill » dans ReplicatedStorage,
	chargé par AnimsSkins, qui lui passe la main quand l'arme a le profil « Hollyquill » (fiche SKINS du serveur ->
	attribut « Profil » de l'outil -> vue.profil dans ClientJeu). Les GESTES des mains (sortie, inspection, attentes,
	couteau) sont dans GESTES de ClientJeu (noms en « ...Holly ») ; la recharge est ici (M.recharge).
	Modèles : blender/hollyquill/sheriff (Sheriff_Hollyquill), blender/hollyquill/couteau (Knife_Hollyquill).
	Direction artistique : docs/hollyquill/DIRECTION_ARTISTIQUE.md ; sons : docs/hollyquill/CONTRAT_SONS.md.

	SHERIFF :
	  - PIQUANTS (« Epines_1..N » : crêtes qui tournent autour de leur Marqueur_AxeEpines_i) : couchés au repos, ils se
	    hérissent EN VAGUE (de l'arrière vers l'avant) : un peu au tir, fort au kill (avec un frisson), à la sortie, à
	    l'inspection, quand on s'ébroue (recharge, attente). Plus la série de kills monte, plus ils restent un peu
	    dressés : le hérisson s'énerve.
	  - AMPOULES (« Ampoule_1..6 », la guirlande ; 1 = la plus à l'arrière) = LES BALLES RESTANTES : elles s'allument
	    une par une à la sortie (avec les notes du son), s'éteignent une par une au tir (la plus à l'avant d'abord), se
	    rallument une par une à la recharge en même temps que chaque balle rentre ; au repos elles scintillent
	    doucement, au kill elles font une farandole.
	  - BARILLET indexé de 60° à chaque tir, une BALLE par chambre (Barillet_Cartouche_1..6), DÉTENTE : la même
	    mécanique que les skins de base (AnimsSkins, profil « Basique »), avec ses moments à lui.
	  - RECHARGE (2 s, M.recharge) : son propre geste (voir RECH).
	  - TIR : neige poudreuse + paillettes d'or au bout du canon (M.tir) ; détonation sous licence du Creator Store +
	    couche d'hiver et mécanique faites maison (audio/hollyquill/hollyquill_sons.py).
	  - NEIGE qui tombe de l'arme quand on s'ébroue, ÉTINCELLES dorées à l'étoile du guidon quand l'arme est prête.
	COUTEAU : le grelot (« Grelot », Marqueur_AxeGrelot) se balance comme un pendule quand le couteau bouge ; givre qui
	scintille sur la lame pendant l'inspection.
	Les moments ci-dessous sont ceux de CONTRAT_SONS.md (et du générateur des sons) : changer les deux ensemble.
]]
local M = {}
local Color3 = require(game:GetService("ReplicatedStorage"):WaitForChild("CouleursSkins")).pour(script) -- (2026-12-23) couleurs à 10 Robux : voir CouleursSkins
local Tirs = require(game:GetService("ReplicatedStorage"):WaitForChild("TirsSkins")) -- (2027-01-02) le tir de chaque skin

local SoundService = game:GetService("SoundService")
local TweenService = game:GetService("TweenService")
local Debris = game:GetService("Debris")
local ContentProvider = game:GetService("ContentProvider")

---------------------------------------------------------------------------
-- SONS : fichiers faits pour ce bundle (compte du créateur, audio/hollyquill) ; secours : sons sous licence du jeu
---------------------------------------------------------------------------
local SON = {
	tir = "rbxassetid://86036041526253", -- détonation : « AS_gun_shot-03 » (banque Audioscape du Creator Store, sous licence ;
	-- le -02 = skins de base, le -04 = tir des adversaires : le -03 n'est utilisé que par le Hollyquill)
	tirCouche = "rbxassetid://128034381178199", -- HQ_Tir_Couche : grelots + neige qui crisse + cloche de cristal (~0,8 s)
	tirMeca = "rbxassetid://79804414876845",    -- HQ_Tir_Meca : chien + index du barillet en bois (~0,15 s)
	vide = "rbxassetid://73511356033340",       -- HQ_Vide
	sortie = "rbxassetid://120057674048256",    -- HQ_Sortie (0,80 s, calé sur sortieSheriffHolly)
	recharge = "rbxassetid://91292310319322",   -- HQ_Recharge (2,00 s, calé sur RECH)
	inspect = "rbxassetid://82945583825211",    -- HQ_Inspect (3,60 s, calé sur inspectionSheriffHolly)
	kills = { "rbxassetid://95600198971894", "rbxassetid://133625422182036", "rbxassetid://93449939907217",
		"rbxassetid://74564243464244", "rbxassetid://89736049723554" }, -- HQ_Kill_1..5 (1-4 refaits le 2026-12-15 : vrai crescendo mélodique, orchestral et dynamique)
}
-- volume de chaque son (x réglage « effets » du joueur)
-- (2026-12-15, audio/hollyquill/SONS.md) HQ_Tir_Couche est déjà 8 dB sous la détonation : MÊME Volume qu'elle ;
-- HQ_Tir_Meca au niveau de Basique_Tir_Meca (1,0) ; crescendo des kills dans les fichiers ET renforcé par VOL_KILL (1 -> 5)
local VOL = { tir = 3.0, tirCouche = 3.0, tirMeca = 1.0, vide = 0.6, sortie = 0.9, recharge = 1.0, inspect = 0.8 }
local VOL_KILL = { 1.15, 1.28, 1.42, 1.56, 1.72 }
-- secours : sons sous licence déjà utilisés par le jeu (Pro Sound Effects, Audioscape)
local PSE = {
	TIR = "rbxassetid://128598607431847", CARILLON = "rbxassetid://97831431233822", CLIC = "rbxassetid://9116785204",
	CLAC = "rbxassetid://16480551554", ESPRIT = "rbxassetid://9119467553", CLUNK = "rbxassetid://9125626478",
}
-- { moment (s), id, volume, hauteur, durée }
local SECOURS = {
	tir = { { 0, PSE.TIR, 3.0, 1.0, 0.6 }, { 0, PSE.CARILLON, 0.12, 2.0, 0.5 } },
	vide = { { 0, PSE.CLIC, 0.6, 1.4, 0.2 } },
	sortie = { { 0.34, PSE.CLAC, 0.5, 1.3, 0.3 }, { 0.44, PSE.CARILLON, 0.25, 1.5, 0.7 } },
	recharge = { { 0.10, PSE.CLAC, 0.5, 1.6, 0.3 }, { 0.80, PSE.CLIC, 0.35, 1.3, 0.12 }, { 0.90, PSE.CLIC, 0.35, 1.4, 0.12 },
		{ 1.00, PSE.CLIC, 0.35, 1.5, 0.12 }, { 1.10, PSE.CLIC, 0.35, 1.6, 0.12 }, { 1.20, PSE.CLIC, 0.35, 1.7, 0.12 },
		{ 1.30, PSE.CLIC, 0.35, 1.8, 0.12 }, { 1.36, PSE.CLAC, 0.7, 1.2, 0.3 }, { 1.80, PSE.CARILLON, 0.2, 1.8, 0.6 } },
	inspect = { { 0.45, PSE.CARILLON, 0.3, 1.4, 0.8 }, { 2.35, PSE.ESPRIT, 0.3, 1.5, 0.6 }, { 3.28, PSE.CLAC, 0.5, 1.4, 0.3 } },
}

local dossierSons = SoundService:FindFirstChild("AnimsHollyquillCache")
if not dossierSons then
	dossierSons = Instance.new("Folder")
	dossierSons.Name = "AnimsHollyquillCache"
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
	son.Name = "Hollyquill"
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
local function jouerAnim(h, cle, volume, vitesse, vie)
	if h.pistes[cle] then
		for _, s in ipairs(h.pistes[cle]) do couper(s, 0.05) end
	end
	local pistes = {}
	h.pistes[cle] = pistes
	if pret(SON[cle]) then
		table.insert(pistes, jouerFichier(SON[cle], VOL[cle] * volume, vitesse, vie))
		return
	end
	for _, s in ipairs(SECOURS[cle] or {}) do
		task.delay(s[1] / (vitesse or 1), function()
			if h.pistes[cle] ~= pistes then return end -- animation coupée entre-temps
			local son = jouerFichier(s[2], s[3] * volume, s[4] * (0.97 + math.random() * 0.06), s[5] + 0.3)
			task.delay(s[5], couper, son, 0.12)
			table.insert(pistes, son)
		end)
	end
end
local function arreterAnim(h, cle)
	if h.pistes[cle] then
		for _, s in ipairs(h.pistes[cle]) do couper(s, 0.1) end
		h.pistes[cle] = nil
	end
end

---------------------------------------------------------------------------
-- SONS DE KILL (série de la partie, comme le RGX et le Water Gun : 1 -> 5, puis le 5e un cran plus haut à chaque kill)
---------------------------------------------------------------------------
local pisteKill
local function vitesseSerie(n)
	if n <= 5 then return 1 end
	if n % 5 == 0 then return 1 end
	return 1 + 0.03 * (n % 5)
end
function M.sonKill(rang, volume)
	local n = math.max(1, math.floor(tonumber(rang) or 1))
	local id = SON.kills[math.min(n, 5)]
	if pisteKill then couper(pisteKill, 0.05) end -- jamais deux sons de kill l'un sur l'autre
	if pret(id) then
		pisteKill = jouerFichier(id, (VOL_KILL[math.min(n, 5)] or 1.4) * (volume or 0.8), vitesseSerie(n), 3)
	else
		pisteKill = jouerFichier(PSE.CARILLON, 0.5 * (volume or 0.8), 1 + 0.08 * math.min(n, 6), 1.6)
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

local BLANC = Color3.new(1, 1, 1)
local OR = Color3.fromRGB(255, 200, 80)
local GIVRE = Color3.fromRGB(232, 244, 255)
local ETEINTE = Color3.fromRGB(26, 24, 30)

-- piquants : angle « dressé » par défaut (degrés) si le modèle n'en donne pas (attributs AngleEpines_i de l'outil,
-- copiés des repères Marqueur_AxeEpines_i) ; SIGNE : l'angle du modèle est donné autour de +X de Blender, qui est le
-- -X de l'outil (blender/hollyquill/sheriff/fiche.json)
local DRESSE_DEFAUT, MAX_DEFAUT, SIGNE = 38, 48, -1

-- moments (s depuis le début du geste ; recharge : part de la recharge de 2 s)
local SORTIE = { ampoule1 = 0.44, pasAmpoule = 0.04, herisse = 0.42, etincelles = 0.66 }
local RECH = {
	ouvre = { 0.02, 0.11 }, ejection = 0.18, cache = 0.38, chargement = 0.40, pas = 0.05, glisse = 0.03,
	ferme = 0.68, ebroue = { 0.75, 0.85 }, neige = 0.76, chien = 0.86, pret = 0.90,
}
local INSP = { herisse = { 0.45, 0.95 }, scintille = { 0.45, 0.95 }, secoue = 2.35, neige = 2.36, pret = 3.28 }
local ATT_EBROUE = { frisson = { 0.10, 0.60 }, neige = 0.70 }
local ATT_BARILLET = { arret = 1.05 }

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

local function preparerCartouches(info, h, vue, C)
	local liste = {}
	for nom, piece in pairs(info.pieces) do
		if string.match(nom, "^Barillet_Cartouche_%d$") and piece.p and piece.o then table.insert(liste, piece) end
	end
	if #liste ~= 6 then return false end
	local canon = info.pieces.Corps_Canon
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
	vue.cartouchesModele = true -- (ClientJeu : pas de douilles « génériques » en plus des vraies balles qui tombent)
	return { chambres = chambres, arriere = arriere }
end

local function preparer(info, vue)
	local h = {
		epines = {}, nbEpines = 0, ampoules = {}, pistes = {}, faits = {},
		angleBarillet = 0, angleBarilletPrec = 0, dernierTirIndex = -99, killT = -99, killRang = 0,
	}
	local attr = vue.attributs or {}
	local plusGros, volMax = nil, 0
	for nom, piece in pairs(info.pieces) do
		local i = tonumber(string.match(nom, "^Epines_(%d+)$"))
		if i and piece.p and piece.o then
			local axe = attr["AxeEpines_" .. i]
			if typeof(axe) ~= "Vector3" then axe = piece.o.Position end
			h.epines[i] = {
				nom = nom, axe = axe,
				dresse = math.rad(tonumber(attr["AngleEpines_" .. i]) or DRESSE_DEFAUT),
				max = math.rad(tonumber(attr["AngleMaxEpines_" .. i]) or MAX_DEFAUT),
			}
			h.nbEpines = math.max(h.nbEpines, i)
		end
		local k = tonumber(string.match(nom, "^Ampoule_(%d)$"))
		if k and piece.p then
			h.ampoules[k] = { p = piece.p, couleur = piece.p.Color, etat = nil }
		end
		if piece.p and string.sub(nom, 1, 6) == "Corps_" and piece.p.Size.X * piece.p.Size.Y * piece.p.Size.Z > volMax then
			plusGros, volMax = piece.p, piece.p.Size.X * piece.p.Size.Y * piece.p.Size.Z
		end
	end
	-- dans l'ordre (une crête manquante ne casse pas la vague)
	local liste = {}
	for i = 1, h.nbEpines do if h.epines[i] then table.insert(liste, h.epines[i]) end end
	h.listeEpines = liste
	-- neige qui tombe de l'arme (pièces de la vue FPS : réduites par ECHELLE_VUE, d'où les toutes petites tailles)
	if plusGros then
		local a = Instance.new("Attachment")
		a.Name = "HollyNeige"
		a.Parent = plusGros
		h.neige = emetteur(a, {
			Texture = "rbxasset://textures/particles/sparkles_main.dds",
			Color = ColorSequence.new(GIVRE), LightEmission = 0.4,
			Lifetime = NumberRange.new(0.45, 0.85), Speed = NumberRange.new(0.3, 1.1), SpreadAngle = Vector2.new(180, 180),
			Acceleration = Vector3.new(0, -2.2, 0), Drag = 1.5, Rotation = NumberRange.new(0, 360), RotSpeed = NumberRange.new(-120, 120),
			Size = NumberSequence.new({ NumberSequenceKeypoint.new(0, 0.035), NumberSequenceKeypoint.new(1, 0.02) }),
			Transparency = NumberSequence.new({ NumberSequenceKeypoint.new(0, 0.05), NumberSequenceKeypoint.new(0.7, 0.2), NumberSequenceKeypoint.new(1, 1) }),
		})
	end
	local etoile = info.pieces.Corps_Etoile
	if etoile and etoile.p then
		local a = Instance.new("Attachment")
		a.Name = "HollyEtoile"
		a.Parent = etoile.p
		h.etincelles = emetteur(a, {
			Texture = "rbxasset://textures/particles/sparkles_main.dds",
			Color = ColorSequence.new(OR, Color3.fromRGB(255, 240, 190)), LightEmission = 1,
			Lifetime = NumberRange.new(0.25, 0.5), Speed = NumberRange.new(0.2, 0.8), SpreadAngle = Vector2.new(180, 180),
			Drag = 3, Rotation = NumberRange.new(0, 360),
			Size = NumberSequence.new({ NumberSequenceKeypoint.new(0, 0.03), NumberSequenceKeypoint.new(1, 0) }),
			Transparency = NumberSequence.new({ NumberSequenceKeypoint.new(0, 0), NumberSequenceKeypoint.new(1, 1) }),
		})
	end
	info.holly = h
	return h
end

function M.nettoyer(info)
	local h = info and info.holly
	if not h then return end
	arreterAnim(h, "recharge")
	arreterAnim(h, "inspect")
end

-- KILL (appelé par AnimsSkins.killHolly) : farandole des ampoules + piquants hérissés
function M.kill(info, rang)
	local h = info and info.holly
	if not h then return end
	h.killT = os.clock()
	h.killRang = math.max(1, math.floor(tonumber(rang) or 1))
end

---------------------------------------------------------------------------
-- PIQUANTS : combien chaque crête est dressée (0 = couchée, 1 = « dressée » du modèle)
---------------------------------------------------------------------------
local function facteurEpines(h, etat, t, u, i)
	local d = 0.035 * (i - 1) -- la vague part de l'arrière
	-- série de kills de la partie : le hérisson s'énerve (jusqu'à 22 % à 5 kills)
	local f = 0.044 * math.min(tonumber(etat.serie) or 0, 5)
	local vib = 0
	-- tir : petit sursaut
	local dt = t - (etat.tir or -99)
	if dt >= 0 and dt < 0.6 then f = math.max(f, 0.32 * pic(dt - d * 0.6, 0.05, 0.24)) end
	-- kill : hérissés d'un coup, frisson, puis ils se recouchent
	local dk = t - h.killT
	if dk >= 0 and dk < 1.2 then
		local a = (h.killRang >= 5) and 1.12 or (0.8 + 0.04 * h.killRang)
		local x = dk - d
		local v = 0
		if x > 0 then
			v = (x < 0.12) and outBack(x / 0.12, 1.6) or (x < 0.5 and 1 or 1 - doux(seg(x, 0.5, 0.9)))
		end
		f = math.max(f, a * v)
		vib += 0.07 * v * math.sin(dk * 46 + i * 1.7)
	end
	-- sortie : ils se hérissent quand l'arme se cale (0,42 s) puis se recouchent
	local s = t - (etat.sortie or -99)
	if s >= 0 and s < 1.2 then
		local x = s - SORTIE.herisse - d
		f = math.max(f, 0.85 * pic(x, 0.1, 0.32))
	end
	-- inspection : la vague (0,45 -> 0,95 s), puis la secousse (2,35 s)
	if etat.inspect then
		local ti = t - etat.inspect
		local x = ti - INSP.herisse[1] - d * 2.2
		local v = (x > 0) and ((x < 0.17) and outBack(x / 0.17, 1.3) or (1 - doux(seg(ti, INSP.herisse[2], INSP.herisse[2] + 0.3)))) or 0
		f = math.max(f, v)
		local sx = ti - INSP.secoue
		if sx > -0.1 and sx < 0.5 then
			local e = cloche(sx, -0.1, 0.5)
			f = math.max(f, 0.6 * e)
			vib += 0.16 * e * math.sin(sx * 52 + i * 2.1)
		end
	end
	-- recharge : on s'ébroue (0,75 -> 0,85)
	if etat.recharge then
		local p = (t - etat.recharge) / (etat.rechargeDuree or 2)
		local e = cloche(p, RECH.ebroue[1] - 0.02, RECH.ebroue[2] + 0.02)
		if e > 0 then
			f = math.max(f, 0.7 * e)
			vib += 0.18 * e * math.sin(t * 58 + i * 1.9)
		end
	end
	-- attente « on s'ébroue »
	if etat.geste == "attenteHollyEbroue" and etat.gesteDebut then
		local g = t - etat.gesteDebut
		local e = cloche(g, ATT_EBROUE.frisson[1], ATT_EBROUE.frisson[2])
		if e > 0 then
			f = math.max(f, 0.75 * e)
			vib += 0.2 * e * math.sin(g * 60 + i * 1.3)
		end
	end
	return f + vib
end

---------------------------------------------------------------------------
-- AMPOULES : combien sont allumées (depuis l'arrière)
---------------------------------------------------------------------------
local function nbAmpoules(etat, t)
	local n = math.clamp(math.floor(tonumber(etat.balles) or 6), 0, 6)
	if etat.recharge then
		local p = (t - etat.recharge) / (etat.rechargeDuree or 2)
		if p >= RECH.ejection then
			-- éteintes à l'éjection, rallumées une par une, chacune quand SA balle se cale dans le barillet
			n = (p < RECH.chargement) and 0 or math.clamp(math.floor((p - RECH.chargement) / RECH.pas + 1e-6) + 1, 0, 6)
		end
	end
	local s = t - (etat.sortie or -99)
	local finSortie = SORTIE.ampoule1 + 6 * SORTIE.pasAmpoule
	if s < finSortie then
		local nS = (s < SORTIE.ampoule1) and 0 or (math.floor((s - SORTIE.ampoule1) / SORTIE.pasAmpoule) + 1)
		n = math.min(n, nS)
	end
	return n
end

local function majAmpoules(h, etat, t)
	local n = nbAmpoules(etat, t)
	local dk = t - h.killT
	local farandole = dk >= 0 and dk < ((h.killRang >= 5) and 1.1 or 0.7)
	local dI = etat.inspect and (t - etat.inspect) or -1
	local scintille = dI >= INSP.scintille[1] and dI < INSP.scintille[2]
	for k = 1, 6 do
		local a = h.ampoules[k]
		if a then
			local allumee = k <= n
			local couleur
			if allumee then
				local lum = 0.12 + 0.1 * math.sin(t * 2.1 + k * 1.37) -- scintillement doux au repos
				if farandole then
					lum = ((math.floor(dk * 16) + k) % 3 == 0) and 0.7 or 0.05
				elseif scintille then
					-- arpège de l'inspection : une ampoule après l'autre
					local q = (dI - INSP.scintille[1]) / (INSP.scintille[2] - INSP.scintille[1]) * 6
					lum = math.max(lum, 0.75 * math.max(0, 1 - math.abs(q - (k - 0.5)) * 1.6))
				end
				couleur = a.couleur:Lerp(BLANC, math.clamp(lum, 0, 0.8))
			end
			if allumee then
				if a.etat ~= "on" then a.p.Material = Enum.Material.Neon; a.etat = "on" end
				a.p.Color = couleur
			elseif a.etat ~= "off" then
				a.p.Material = Enum.Material.SmoothPlastic
				a.p.Color = a.couleur:Lerp(ETEINTE, 0.75)
				a.etat = "off"
			end
		end
	end
end

---------------------------------------------------------------------------
-- BALLES (une par chambre) : même logique que les skins de base (AnimsSkins : cartouchesBasique)
---------------------------------------------------------------------------
local function cartouches(h, etat, t, cfBar, ex)
	local K, R = h.cartouches, RECH
	local n = math.floor(h.angleBarillet / math.rad(60) + 0.5)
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
local function unique(h, cle, valeur)
	if valeur == nil or h.faits[cle] == valeur then return false end
	h.faits[cle] = valeur
	return true
end

function M.offsets(info, vue, etat, t)
	local h = info.holly or preparer(info, vue)
	local C = etat.centre
	local vol = etat.volume or 0.8

	-- 1) barillet indexé de 60° à chaque tir (petit dépassement puis calage)
	if etat.tir and etat.tir > 0 and etat.tir ~= h.dernierTirIndex then
		h.dernierTirIndex = etat.tir
		h.angleBarilletPrec = h.angleBarillet
		h.angleBarillet += math.rad(60)
		h.tirIndexDebut = etat.tir
	end
	local tour = h.angleBarillet
	if h.tirIndexDebut then
		local d = t - h.tirIndexDebut
		if d >= 0 and d < 0.16 then
			tour = h.angleBarilletPrec + (h.angleBarillet - h.angleBarilletPrec) * outBack(seg(d, 0.015, 0.135), 1.15)
		end
	end

	-- 2) sortie : son calé sur vue.debut (geste sortieSheriffHolly de ClientJeu), étincelles quand l'arme est prête
	local s = etat.sortie and (t - etat.sortie) or 99
	if s >= 0 and s < 0.7 and unique(h, "sortie", etat.sortie) then jouerAnim(h, "sortie", vol, 1, 1.6) end
	if s >= SORTIE.etincelles and s < SORTIE.etincelles + 0.3 and unique(h, "etincellesSortie", etat.sortie) and h.etincelles then
		h.etincelles:Emit(7)
	end

	-- 3) tir : détonation + couche d'hiver + mécanique ; détente tirée puis relâchée
	local detente = 0
	local dtTir = t - (etat.tir or -99)
	if dtTir >= 0 and dtTir < 0.34 then
		if unique(h, "tir", etat.tir) then
			if not Tirs.jouer("Hollyquill", vol) then -- son tir à lui ; sinon (pas encore chargé) l'ancien
				if pret(SON.tir) then
					jouerFichier(SON.tir, VOL.tir * vol, 0.98 + math.random() * 0.04, 2)
				else
					for _, x in ipairs(SECOURS.tir) do jouerFichier(x[2], x[3] * vol, x[4], x[5] + 0.3) end
				end
				if pret(SON.tirCouche) then jouerFichier(SON.tirCouche, VOL.tirCouche * vol, 1, 1.5) end
			end
			if pret(SON.tirMeca) then jouerFichier(SON.tirMeca, VOL.tirMeca * vol, 1, 1) end
		end
		local ft = dtTir * 60
		detente = 26 * seg(ft, 0, 1.2) * (1 - out3(seg(ft, 2.8, 10)))
	end

	-- 4) recharge : son calé sur sa durée, neige quand on s'ébroue, étincelles « prête »
	if etat.recharge then
		local duree = etat.rechargeDuree or 2
		local p = (t - etat.recharge) / duree
		if p >= 0 and p < 1 and unique(h, "recharge", etat.recharge) then jouerAnim(h, "recharge", vol, 2 / duree, duree + 0.8) end
		if p >= RECH.neige and p < RECH.neige + 0.1 and unique(h, "neigeRecharge", etat.recharge) and h.neige then h.neige:Emit(16) end
		if p >= RECH.pret and p < RECH.pret + 0.08 and unique(h, "pretRecharge", etat.recharge) and h.etincelles then h.etincelles:Emit(6) end
	elseif h.pistes.recharge and h.faits.recharge then
		-- recharge interrompue (on range l'arme) : le son s'arrête avec elle
		local fini = os.clock() - h.faits.recharge
		if fini < 2 then arreterAnim(h, "recharge") end
		h.faits.recharge = nil
	end

	-- 5) inspection : son calé sur sa durée, coupé si l'inspection s'arrête (tir, recharge, rangement)
	if etat.inspect and etat.inspectDuree then
		local ti = t - etat.inspect
		if ti >= 0 and unique(h, "inspect", etat.inspect) then jouerAnim(h, "inspect", vol, 3.6 / etat.inspectDuree, etat.inspectDuree + 0.8) end
		if ti >= INSP.neige and ti < INSP.neige + 0.2 and unique(h, "neigeInspect", etat.inspect) and h.neige then h.neige:Emit(20) end
		if ti >= INSP.pret and ti < INSP.pret + 0.2 and unique(h, "pretInspect", etat.inspect) and h.etincelles then h.etincelles:Emit(5) end
	elseif h.faits.inspect then
		h.faits.inspect = nil
		arreterAnim(h, "inspect")
	end

	-- 6) attentes (gestes de ClientJeu) : neige quand on s'ébroue, étincelle quand le barillet s'arrête
	if etat.geste and etat.gesteDebut then
		local g = t - etat.gesteDebut
		if etat.geste == "attenteHollyEbroue" and g >= ATT_EBROUE.neige and g < ATT_EBROUE.neige + 0.2
			and unique(h, "neigeAttente", etat.gesteDebut) and h.neige then
			h.neige:Emit(14)
		elseif etat.geste == "attenteHollyBarillet" and g >= ATT_BARILLET.arret and g < ATT_BARILLET.arret + 0.2
			and unique(h, "arretBarillet", etat.gesteDebut) and h.etincelles then
			h.etincelles:Emit(4)
		end
	end

	-- 7) kill (crescendo 1 -> 5+) : pluie d'étincelles à l'étoile (et neige à partir du 4e kill)
	if h.killT > 0 and unique(h, "killEtoile", h.killT) and h.etincelles then
		h.etincelles:Emit((h.killRang >= 5) and 16 or (2 + h.killRang * 2))
		if h.killRang >= 4 and h.neige then h.neige:Emit((h.killRang >= 5) and 10 or 4) end
	end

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
		if h.cartouches == nil then h.cartouches = preparerCartouches(info, h, vue, C) end
		if h.cartouches then cartouches(h, etat, t, cfBar, ex) end
	end

	-- piquants
	local liste = h.listeEpines
	local n = #liste
	for idx, e in ipairs(liste) do
		local u = (n > 1) and (idx - 1) / (n - 1) or 0
		local f = math.clamp(facteurEpines(h, etat, t, u, idx), -0.05, e.max / math.max(e.dresse, 1e-3))
		if math.abs(f) > 1e-4 then
			ex[e.nom] = autour(e.axe, CFrame.Angles(SIGNE * e.dresse * f, 0, 0))
		end
	end
	majAmpoules(h, etat, t)
	return ex
end

---------------------------------------------------------------------------
-- RECHARGE (2 s) : geste de toute l'arme (repère de la main), bascule du barillet (0..1 de 80°) et tours du barillet
-- (rad). Moments = RECH (et HQ_Recharge) :
--   0,00-0,11  on BASCULE l'arme vers la gauche, coup de poignet : le barillet s'ouvre (latch 0,10 s)
--   0,12-0,30  canon vers le ciel, petit coup sec à 0,18 : les douilles tombent (0,36 s)
--   0,33-0,66  l'arme redescend, barillet face à soi, plus près : les 6 balles rentrent une par une (0,80 ... 1,30 s),
--              un petit à-coup de la main à chacune
--   0,68-0,75  coup de poignet SEC à droite : le barillet se referme et tourne (clac 1,36 s)
--   0,75-0,85  on s'ÉBROUE : l'arme frissonne, les piquants se hérissent, la neige tombe
--   0,86       le pouce arme le chien ; 0,90 : étincelles « prête » ; retour en main
---------------------------------------------------------------------------
function M.recharge(p)
	local ouvre = outBack(seg(p, 0.00, 0.10), 1.3) * (1 - doux(seg(p, 0.68, 0.76)))
	local leve = doux(seg(p, 0.12, 0.19)) * (1 - doux(seg(p, 0.27, 0.37)))
	local tape = cloche(p, 0.176, 0.215)
	local charge = doux(seg(p, 0.33, 0.41)) * (1 - doux(seg(p, 0.64, 0.70)))
	local bal = 0
	for j = 0, 5 do
		local c = RECH.chargement + j * RECH.pas
		bal += cloche(p, c - 0.012, c + 0.022)
	end
	local ferme = cloche(p, 0.675, 0.745)
	local rebond = cloche(p, 0.745, 0.80)
	local ebroue = cloche(p, RECH.ebroue[1], RECH.ebroue[2])
	local fr = ebroue * math.sin(p * 2 * math.pi * 2 * 11) -- frisson à ~11 Hz
	local chien = cloche(p, 0.845, 0.885)
	local x = -0.26 * ouvre + 0.04 * leve - 0.04 * charge + 0.16 * ferme - 0.04 * rebond + 0.008 * fr
	local y = 0.08 * ouvre + 0.20 * leve - 0.035 * tape - 0.06 * charge - 0.012 * bal + 0.04 * ferme + 0.015 * ebroue
	local z = 0.10 * ouvre + 0.04 * leve + 0.16 * charge
	local rx = 0.18 * ouvre + 0.95 * leve + 0.10 * tape - 0.30 * charge - 0.04 * bal + 0.06 * ferme - 0.05 * chien + 0.04 * ebroue
	local ry = 0.20 * ouvre + 0.10 * leve - 0.10 * ferme
	local rz = 1.10 * ouvre + 0.04 * bal - 0.55 * ferme + 0.12 * rebond + 0.05 * fr
	local geste = CFrame.new(x, y, z) * CFrame.Angles(rx, ry, rz)
	local bascule = outBack(seg(p, RECH.ouvre[1] + 0.02, RECH.ouvre[2]), 1.6) * (1 - seg(p, RECH.ferme, RECH.ferme + 0.045))
	local tours = (1 - (1 - seg(p, RECH.ferme + 0.01, 0.88)) ^ 2) * math.pi * 2 * 2
	return geste, bascule, tours
end

---------------------------------------------------------------------------
-- EFFET DE TIR : neige poudreuse + paillettes d'or au bout du canon (léger : 2 émetteurs, ~0,5 s)
---------------------------------------------------------------------------
function M.tir(position, direction, echelle, parent)
	local k = echelle or 1
	parent = parent or workspace
	local dir = (typeof(direction) == "Vector3" and direction.Magnitude > 1e-3) and direction.Unit or Vector3.zAxis
	local p = Instance.new("Part")
	p.Name = "HollyTir"
	p.Anchored = true
	p.CanCollide = false
	p.CanQuery = false
	p.CanTouch = false
	p.Transparency = 1
	p.Size = Vector3.one * 0.05
	p.CFrame = CFrame.lookAt(position, position + dir)
	p.Parent = parent
	-- (l'émetteur part vers sa face « Front » = le LookVector : le sens du tir)
	local neige = emetteur(p, {
		Texture = "rbxasset://textures/particles/smoke_main.dds", EmissionDirection = Enum.NormalId.Front,
		Color = ColorSequence.new(Color3.fromRGB(246, 250, 255), Color3.fromRGB(200, 226, 255)), LightEmission = 0.35,
		Lifetime = NumberRange.new(0.25, 0.45), Speed = NumberRange.new(6 * k, 14 * k), SpreadAngle = Vector2.new(22, 22),
		Drag = 6, Acceleration = Vector3.new(0, -1.5 * k, 0), Rotation = NumberRange.new(0, 360),
		Size = NumberSequence.new({ NumberSequenceKeypoint.new(0, 0.25 * k), NumberSequenceKeypoint.new(1, 1.1 * k) }),
		Transparency = NumberSequence.new({ NumberSequenceKeypoint.new(0, 0.35), NumberSequenceKeypoint.new(1, 1) }),
	})
	local flocons = emetteur(p, {
		Texture = "rbxasset://textures/particles/sparkles_main.dds", EmissionDirection = Enum.NormalId.Front,
		Color = ColorSequence.new(GIVRE), LightEmission = 0.6,
		Lifetime = NumberRange.new(0.3, 0.6), Speed = NumberRange.new(5 * k, 12 * k), SpreadAngle = Vector2.new(30, 30),
		Drag = 4, Acceleration = Vector3.new(0, -3 * k, 0), Rotation = NumberRange.new(0, 360),
		Size = NumberSequence.new({ NumberSequenceKeypoint.new(0, 0.14 * k), NumberSequenceKeypoint.new(1, 0.06 * k) }),
		Transparency = NumberSequence.new({ NumberSequenceKeypoint.new(0, 0), NumberSequenceKeypoint.new(1, 1) }),
	})
	local paillettes = emetteur(p, {
		Texture = "rbxasset://textures/particles/sparkles_main.dds", EmissionDirection = Enum.NormalId.Front,
		Color = ColorSequence.new(OR, Color3.fromRGB(255, 236, 170)), LightEmission = 1,
		Lifetime = NumberRange.new(0.2, 0.42), Speed = NumberRange.new(7 * k, 16 * k), SpreadAngle = Vector2.new(36, 36),
		Drag = 3, Acceleration = Vector3.new(0, -6 * k, 0),
		Size = NumberSequence.new({ NumberSequenceKeypoint.new(0, 0.12 * k), NumberSequenceKeypoint.new(1, 0) }),
		Transparency = NumberSequence.new({ NumberSequenceKeypoint.new(0, 0), NumberSequenceKeypoint.new(1, 1) }),
	})
	neige:Emit(5)
	flocons:Emit(8)
	paillettes:Emit(7)
	Debris:AddItem(p, 0.8)
end

-- tir d'un AUTRE joueur au Hollyquill : sa couche d'hiver en 3D au bout du canon (la détonation reste celle des
-- adversaires, jouée par ClientJeu)
function M.tirDistant(position, volume, parent)
	if not pret(SON.tirCouche) then return false end
	local a = Instance.new("Attachment")
	a.WorldPosition = position
	a.Parent = workspace.Terrain
	local son = modeleSon(SON.tirCouche):Clone()
	son.Name = "HollyquillDistant"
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

---------------------------------------------------------------------------
-- COUTEAU : le GRELOT qui se balance (pendule autour de Marqueur_AxeGrelot) + givre de la lame à l'inspection
---------------------------------------------------------------------------
local GRELOT = { raideur = 140, amorti = 5.5, gain = 0.9, max = math.rad(35) }
local INSP_COUTEAU = { givre = { 0.30, 0.75 } }

function M.offsetsCouteau(info, vue, etat, t)
	local h = info.hollyCouteau
	if not h then
		h = { theta = 0, omega = 0, faits = {} }
		local grelot = info.pieces.Grelot
		local rot = vue.rotModele or CFrame.identity
		local attr = vue.attributs or {}
		if grelot and grelot.o then
			local axe = attr.AxeGrelot
			local pa = (typeof(axe) == "Vector3") and (rot * axe) or grelot.o.Position
			h.grelot = { piece = grelot, axe = pa, dir = rot:VectorToWorldSpace(Vector3.xAxis), r0 = grelot.o.Position - pa }
		end
		local lame = info.pieces.Teinte_Lame
		if lame and lame.p then
			local a = Instance.new("Attachment")
			a.Name = "HollyGivre"
			a.Parent = lame.p
			h.givre = emetteur(a, {
				Texture = "rbxasset://textures/particles/sparkles_main.dds",
				Color = ColorSequence.new(GIVRE, Color3.fromRGB(170, 220, 255)), LightEmission = 0.9,
				Lifetime = NumberRange.new(0.2, 0.4), Speed = NumberRange.new(0.05, 0.2), SpreadAngle = Vector2.new(180, 180),
				Drag = 4, Rotation = NumberRange.new(0, 360), Rate = 0,
				Size = NumberSequence.new({ NumberSequenceKeypoint.new(0, 0.028), NumberSequenceKeypoint.new(1, 0) }),
				Transparency = NumberSequence.new({ NumberSequenceKeypoint.new(0, 0), NumberSequenceKeypoint.new(1, 1) }),
			})
			h.givre.Shape = Enum.ParticleEmitterShape.Box
			h.givre.ShapeStyle = Enum.ParticleEmitterShapeStyle.Volume
		end
		info.hollyCouteau = h
	end
	local dt = math.clamp(t - (h.tPrec or t), 0, 1 / 20)
	h.tPrec = t

	-- givre qui scintille le long de la lame pendant l'inspection
	if h.givre then
		local g = (etat.geste == "inspectionCouteauHolly" and etat.gesteDebut) and (t - etat.gesteDebut) or -1
		local actif = g >= INSP_COUTEAU.givre[1] and g < INSP_COUTEAU.givre[2]
		h.givre.Rate = actif and 45 or 0
		h.givre.Enabled = actif
	end

	local ex = {}
	local G = h.grelot
	if G and vue.dernierW and dt > 0 then
		-- accélération du grelot dans le repère de l'arme (vitesses lissées) : elle pousse le pendule
		local pos = vue.dernierW * G.axe
		local v = h.posPrec and (pos - h.posPrec) / dt or Vector3.zero
		h.posPrec = pos
		local a = h.vPrec and (v - h.vPrec) / dt or Vector3.zero
		h.vPrec = v
		local aLoc = vue.dernierW.Rotation:Inverse() * a
		local r = G.r0.Magnitude > 1e-4 and G.r0.Unit or Vector3.new(0, -1, 0)
		local couple = (r:Cross(-aLoc)):Dot(G.dir)
		couple = math.clamp(couple * GRELOT.gain, -60, 60)
		-- coup au départ d'une attente « grelot » (0,85 s) : petit coup de poignet qui le fait sonner
		if etat.geste == "attenteCouteauHolly" and etat.gesteDebut and t - etat.gesteDebut >= 0.85
			and h.faits.coup ~= etat.gesteDebut then
			h.faits.coup = etat.gesteDebut
			h.omega += 9
		end
		h.omega += (couple - GRELOT.raideur * h.theta - GRELOT.amorti * h.omega) * dt
		h.theta = math.clamp(h.theta + h.omega * dt, -GRELOT.max, GRELOT.max)
		if math.abs(h.theta) >= GRELOT.max then h.omega *= -0.3 end
		ex.Grelot = autour(G.axe, CFrame.fromAxisAngle(G.dir, h.theta))
	end
	return ex
end

return M
