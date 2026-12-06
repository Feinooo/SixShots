--[[
	SIX SHOTS — animations propres aux skins 3D (ModuleScript dans ReplicatedStorage, nommé « AnimsSkins »).
	Appelé chaque image par ClientJeu (vue de l'arme) : renvoie, pour certaines pièces (par leur nom),
	une transformation à ajouter, exprimée dans le repère de l'outil (prise = origine, X droite, Y haut, Z arrière).
	ClientJeu fait :  a = W [* chien] [* barillet] * extras[nom]  puis  rel = a * piece.o

	Sheriff GAIA (pièces Wing_Left / Wing_Right, Barillet_Neon_CrystalCore / Shards, Trigger) :
	  - repos     : le cristal tourne doucement et flotte, les éclats tournent autour dans l'autre sens
	  - sortie    : les ailes s'ouvrent un instant puis claquent, le cristal fait 1/6 de tour et se verrouille
	  - tir       : détente, ailes qui vibrent sous le coup, cristal 1/6 de tour
	  - recharge  : ailes en pétales, le cristal sort à gauche et disparaît, un nouveau remonte par le bas,
	                rentre et se verrouille (sursaut), les ailes claquent avec le « clac » du jeu (68-73 %)
	  - inspection: ailes à 25°, le cristal monte et accélère, les éclats aussi, puis tout se reverrouille
	Chaque geste a ses sons (listes SONS_*_GAIA plus bas, sous licence), le kill aussi (M.kill, SONS_KILL_GAIA).
	Les cotes viennent de blender/build_sheriff_gaia.py (mètres, X gauche, -Y avant, Z haut).
]]
local M = {}

local GAIA = {
	prise = Vector3.new(0, 0.028, -0.014),
	centre = Vector3.new(0, -0.019, 0.052),
	charniere = Vector3.new(0.0165, 0, 0.0775), -- axe des ailes (parallèle au canon)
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
local function versOutil(v, k)
	local d = v - GAIA.prise
	return Vector3.new(-d.X, d.Z, d.Y) * k
end
local function autour(p, rot)
	return CFrame.new(p) * rot * CFrame.new(-p)
end

local ROUGE_GAIA = Color3.fromRGB(255, 8, 24)

local function analyser(vue)
	local info = { pieces = {} }
	for _, piece in ipairs(vue.parts) do
		info.pieces[piece.nom] = piece
	end
	info.gaia = info.pieces.Wing_Left ~= nil and info.pieces.Barillet_Neon_CrystalCore ~= nil
	-- Gaia : cristaux et veines toujours en néon rouge rubis (quel que soit le skin choisi)
	if info.gaia then
		for nom, piece in pairs(info.pieces) do
			if nom:find("Neon") and piece.p then
				piece.p.Material = Enum.Material.Neon
				piece.p.Color = ROUGE_GAIA
			end
		end
	end
	return info
end

-- SONS de la recharge Gaia (Pro Sound Effects / Roblox, sous licence ; un carillon cristal original)
-- moment = avancement de la recharge (0..1), calé sur l'animation ci-dessous
local SONS_RECHARGE_GAIA = {
	{ moment = 0.03, id = "rbxassetid://9125517884", volume = 0.45, vitesse = 1.15 },   -- les ailes s'ouvrent (whoosh électrique)
	{ moment = 0.16, id = "rbxassetid://9119467553", volume = 0.30, vitesse = 1.45 },   -- le cristal est éjecté
	{ moment = 0.40, id = "rbxassetid://97831431233822", volume = 0.55, vitesse = 0.9 }, -- le nouveau cristal apparaît
	{ moment = 0.63, id = "rbxassetid://9116785204", volume = 0.55, vitesse = 1.1 },    -- verrouillage magnétique (cliquetis)
	{ moment = 0.635, id = "rbxassetid://97831431233822", volume = 0.30, vitesse = 1.6 }, -- éclat aigu du verrouillage
	{ moment = 0.68, id = "rbxassetid://16480551554", volume = 0.8, vitesse = 0.85 },   -- les ailes claquent
	{ moment = 0.685, id = "rbxassetid://9125626478", volume = 0.35, vitesse = 1.5 },   -- coup sourd du métal
}
local WHOOSH, ESPRIT, CARILLON, CLIC, CLAC, CLUNK =
	"rbxassetid://9125517884", "rbxassetid://9119467553", "rbxassetid://97831431233822",
	"rbxassetid://9116785204", "rbxassetid://16480551554", "rbxassetid://9125626478"
-- sortie de l'arme (moment en SECONDES depuis la sortie)
local SONS_SORTIE_GAIA = {
	{ moment = 0.04, id = WHOOSH, volume = 0.30, vitesse = 1.5 },    -- les ailes s'entrouvrent
	{ moment = 0.20, id = CLAC, volume = 0.60, vitesse = 1.0 },      -- elles claquent
	{ moment = 0.22, id = CARILLON, volume = 0.35, vitesse = 1.35 }, -- le cristal se verrouille / s'illumine
}
-- TIR (secondes depuis le tir) : coup « énergie cristalline » en 4 couches
local SONS_TIR_GAIA = {
	{ moment = 0, id = CLUNK, volume = 0.9, vitesse = 2.4 },        -- impact sec et lourd
	{ moment = 0, id = CLAC, volume = 0.9, vitesse = 0.7 },         -- claquement grave du chien
	{ moment = 0, id = WHOOSH, volume = 0.55, vitesse = 2.6 },      -- décharge électrique très courte
	{ moment = 0.03, id = CARILLON, volume = 0.22, vitesse = 1.9 }, -- note du cristal qui tourne
}
-- inspection (moment = avancement 0..1 de l'inspection), calé sur l'animation
local SONS_INSPECT_GAIA = {
	{ moment = 0.14, id = WHOOSH, volume = 0.40, vitesse = 1.0 },    -- les ailes s'ouvrent à 25°
	{ moment = 0.19, id = CARILLON, volume = 0.45, vitesse = 0.8 },  -- le cristal se met à flotter
	{ moment = 0.36, id = ESPRIT, volume = 0.22, vitesse = 1.0 },    -- il accélère, les éclats tourbillonnent
	{ moment = 0.55, id = ESPRIT, volume = 0.26, vitesse = 1.25 },   -- encore plus vite
	{ moment = 0.75, id = CLIC, volume = 0.50, vitesse = 1.0 },      -- tout se reverrouille
	{ moment = 0.78, id = CLAC, volume = 0.65, vitesse = 0.95 },     -- les ailes claquent
	{ moment = 0.80, id = CARILLON, volume = 0.35, vitesse = 1.5 },  -- éclat final
}
-- KILL avec le Gaia (moment en SECONDES depuis le kill) : le VRAI son de kill du jeu reste la base (ClientJeu
-- le joue toujours, pour qu'à l'oreille ce soit clairement un kill) ; le Gaia ajoute juste une touche cristal
-- courte par-dessus : un petit coup sourd + deux notes aiguës (quinte puis octave)
local SONS_KILL_GAIA = {
	{ moment = 0, id = CLUNK, volume = 0.45, vitesse = 0.8 },          -- petit coup sourd
	{ moment = 0.03, id = CARILLON, volume = 0.48, vitesse = 1.5 },    -- note cristal (« cling », un peu plus fort le 2026-12-05)
	{ moment = 0.09, id = CARILLON, volume = 0.30, vitesse = 2.0 },    -- éclat aigu
}
-- ACE avec le Gaia (à partir du 5e kill d'une même vie, demande du user : « un son comme si j'avais fait un ACE,
-- en rapport avec le skin ») : moment en SECONDES. Plus long et plus grand qu'un kill (~1,6 s) :
--  1. IMPACT : coup sourd grave + les ailes claquent + la décharge d'énergie qui monte
--  2. le cristal « monte » : arpège rapide do-mi-sol-do (4 notes cristal)
--  3. EXPLOSION finale : accord cristal plein (3 notes ensemble, longues) + tourbillon d'éclats + 2e claquement des ailes
local SONS_ACE_GAIA = {
	{ moment = 0, id = CLUNK, volume = 0.75, vitesse = 0.6 },                     -- impact grave
	{ moment = 0, id = CLAC, volume = 0.70, vitesse = 0.8 },                      -- les ailes claquent
	{ moment = 0, id = WHOOSH, volume = 0.45, vitesse = 0.75 },                   -- la décharge monte
	{ moment = 0.08, id = CARILLON, volume = 0.40, vitesse = 1.00, duree = 0.12 }, -- do
	{ moment = 0.16, id = CARILLON, volume = 0.42, vitesse = 1.26, duree = 0.12 }, -- mi
	{ moment = 0.24, id = CARILLON, volume = 0.45, vitesse = 1.50, duree = 0.12 }, -- sol
	{ moment = 0.32, id = CARILLON, volume = 0.48, vitesse = 2.00, duree = 0.12 }, -- do aigu
	{ moment = 0.44, id = CLUNK, volume = 0.60, vitesse = 1.1 },                  -- coup final
	{ moment = 0.44, id = CLAC, volume = 0.65, vitesse = 1.05 },                  -- les ailes reclaquent
	{ moment = 0.45, id = CARILLON, volume = 0.55, vitesse = 1.00, duree = 1.1 }, -- ACCORD : do
	{ moment = 0.45, id = CARILLON, volume = 0.45, vitesse = 1.50, duree = 1.1 }, --          sol
	{ moment = 0.45, id = CARILLON, volume = 0.50, vitesse = 2.00, duree = 1.1 }, --          do aigu
	{ moment = 0.47, id = ESPRIT, volume = 0.35, vitesse = 1.3 },                 -- tourbillon d'éclats
	{ moment = 0.60, id = CARILLON, volume = 0.25, vitesse = 3.00, duree = 0.8 }, -- scintillement tout en haut
}
local SoundService = game:GetService("SoundService")
local Debris = game:GetService("Debris")
local TweenService = game:GetService("TweenService")
-- fixe = true : hauteur EXACTE à chaque fois (sons de kill / ACE : le N-ième kill sonne toujours pareil)
-- hote (optionnel) = Part ou Attachment dans le monde : le son part de là (son 3D), sinon il est joué « dans la tête »
-- regler (optionnel) = fonction appelée sur le son avant qu'il parte (atténuation avec la distance, filtre...)
local function jouer(s, volume, fixe, hote, regler)
	local son = Instance.new("Sound")
	son.SoundId = s.id
	son.Volume = s.volume * (volume or 0.8)
	son.PlaybackSpeed = s.vitesse * ((fixe or s.duree) and 1 or (0.97 + math.random() * 0.06)) -- notes (duree) : hauteur exacte, sinon l'accord sonne faux
	if regler then regler(son) end
	son.Parent = hote or SoundService
	son:Play()
	Debris:AddItem(son, 4)
	-- duree = on coupe le son après ce temps (en fondu de 0,25 s)
	if s.duree then
		task.delay(s.duree, function()
			if son.Parent then TweenService:Create(son, TweenInfo.new(0.25), { Volume = 0 }):Play() end
		end)
	end
end

-- précharge des sons (pour qu'ils partent tout de suite la première fois)
task.spawn(function()
	local liste = {}
	local vus = {}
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

-- joue chaque son d'une liste une seule fois par animation (debut = horodatage qui identifie l'animation) ;
-- marge : un son en retard de plus que ça n'est pas joué (ex. on rejoint une animation déjà avancée)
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

-- touche sonore du KILL propre au skin (par-dessus le son de kill normal) : renvoie true si le skin en a une
function M.kill(vue, volume)
	if not vue or vue.type ~= "Sheriff" then return false end
	vue._skin = vue._skin or analyser(vue)
	if not vue._skin.gaia then return false end
	for _, s in ipairs(SONS_KILL_GAIA) do
		if s.moment <= 0 then jouer(s, volume, true) else task.delay(s.moment, jouer, s, volume, true) end
	end
	return true
end

-- TIR D'UN AUTRE (joueur ou bot) : le même son de tir que le tien, mais qui part de son arme (son 3D).
-- ClientJeu fournit l'hôte (posé au canon du tireur) et regler (atténuation avec la distance + son étouffé de loin).
function M.tir3D(hote, volume, regler)
	for _, s in ipairs(SONS_TIR_GAIA) do
		local function partir()
			if hote.Parent then jouer(s, volume, false, hote, regler) end
		end
		if s.moment <= 0 then partir() else task.delay(s.moment, partir) end
	end
end

-- le Sheriff en main a-t-il le skin Gaia ? (ClientJeu s'en sert pour l'ACE « tammmm tammmm tammm tammmmm »)
function M.gaia(vue)
	if not vue or vue.type ~= "Sheriff" then return false end
	vue._skin = vue._skin or analyser(vue)
	return vue._skin.gaia == true
end

-- son d'ACE propre au skin (ailes, arpège, accord) : joué au 5e kill et après (jouerAceGaia de ClientJeu)
function M.ace(vue, volume)
	if not vue or vue.type ~= "Sheriff" then return false end
	vue._skin = vue._skin or analyser(vue)
	if not vue._skin.gaia then return false end
	for _, s in ipairs(SONS_ACE_GAIA) do
		if s.moment <= 0 then jouer(s, volume, true) else task.delay(s.moment, jouer, s, volume, true) end
	end
	return true
end

-- GESTE de toute l'arme pendant la recharge Gaia (remplace le coup de poignet du barillet classique) :
-- l'arme se tourne pour montrer la chambre (flanc gauche vers la caméra), puis GROS COUPS DE BRAS sur le côté
-- (demande du user 2026-12-05 : on « arrache » le cristal rouge puis on le remet) :
--   0.10-0.16 petit armé vers la droite ; 0.14-0.22 le bras part loin à GAUCHE d'un coup sec (le cristal est
--   éjecté par la gauche), tenu un instant, revient au centre ; 0.38-0.52 la main descend chercher le nouveau
--   cristal (il remonte par le bas) ; 0.55-0.65 gros coup de bras vers la DROITE qui le remet en place, verrouillé
--   avec l'à-coup « aimanté » (0.63-0.67), les ailes claquent (0.68-0.75), puis retour en main.
function M.recharge(vue, p)
	if not vue or vue.type ~= "Sheriff" then return nil end
	local info = vue._skin
	if not (info and info.gaia) then return nil end
	local a = outBack(seg(p, 0, 0.12), 1.6) * (1 - doux(seg(p, 0.80, 1)))
	local pouf = math.sin(math.pi * seg(p, 0.16, 0.25))           -- le cristal s'en va
	local aimant = math.sin(math.pi * seg(p, 0.63, 0.67))         -- verrouillage
	local clac = math.sin(math.pi * seg(p, 0.68, 0.75))           -- les ailes claquent
	local elan = math.sin(math.pi * seg(p, 0.10, 0.16))           -- petit armé à droite avant d'arracher
	local arrache = outBack(seg(p, 0.14, 0.22), 1.2) * (1 - io3(seg(p, 0.27, 0.44)))
	local cherche = io3(seg(p, 0.38, 0.50)) * (1 - io3(seg(p, 0.52, 0.60)))
	local remet = outBack(seg(p, 0.55, 0.64), 1.4) * (1 - io3(seg(p, 0.70, 0.86)))
	-- amplitudes : 1 stud ≈ 170 px de large sur un écran 1480 px (main à 2,6 studs de la caméra)
	local x = -0.15 * a + 0.15 * elan - 1.20 * arrache + 0.70 * remet
	local y = 0.10 * a + 0.03 * pouf - 0.035 * aimant + 0.26 * arrache - 0.34 * cherche + 0.08 * remet
	local z = 0.05 * a + 0.20 * arrache - 0.08 * cherche
	local rx = 0.20 * a + 0.10 * pouf - 0.05 * aimant + 0.08 * clac + 0.15 * arrache - 0.16 * cherche
	local ry = 0.25 * a + 0.35 * arrache - 0.28 * remet
	local rz = -0.55 * a + 0.14 * clac + 0.15 * elan - 0.60 * arrache + 0.50 * remet
	return CFrame.new(x, y, z) * CFrame.Angles(rx, ry, rz)
end

function M.offsets(vue, etat, t)
	if not vue or vue.type ~= "Sheriff" or not etat.centre then return nil end
	vue._skin = vue._skin or analyser(vue)
	local info = vue._skin
	if not info.gaia then return nil end

	local k = etat.centre.Y / (GAIA.centre.Z - GAIA.prise.Z)
	local C = etat.centre
	local hG = versOutil(Vector3.new(GAIA.charniere.X, GAIA.prise.Y, GAIA.charniere.Z), k)   -- aile gauche (X outil < 0)
	local hD = versOutil(Vector3.new(-GAIA.charniere.X, GAIA.prise.Y, GAIA.charniere.Z), k)
	local pD = versOutil(GAIA.detente, k)

	local aile, tour, dx, dy, orbite, detente, cache = 0, 0, 0, 0, 0, 0, false
	local ignorerBarillet = false

	-- repos : rotation lente + lévitation (± 2 mm), éclats en orbite
	tour = t * math.rad(60)
	dy = 0.002 * k * math.sin(t * math.pi)
	orbite = -t * math.rad(60)

	-- sortie de l'arme
	local s = etat.sortie and (t - etat.sortie) or 99
	if s >= 0 and s < 0.4 then
		local f = s * 60
		sequence(info, "sortie", etat.sortie, s, SONS_SORTIE_GAIA, 0.15, etat.volume)
		aile += 18 * out3(seg(f, 5, 11)) * (1 - in2(seg(f, 12, 15)))
		tour += math.rad(60) * out3(seg(f, 9, 16))
	end

	-- tir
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

	-- recharge (calée sur la durée du jeu ; claquement des ailes avec le « clac » du barillet à 68-73 %)
	if etat.recharge then
		ignorerBarillet = true
		local p = math.clamp((t - etat.recharge) / (etat.rechargeDuree or 2), 0, 1)
		sequence(info, "recharge", etat.recharge, p, SONS_RECHARGE_GAIA, 0.08, etat.volume)
		aile += 80 * outBack(seg(p, 0.05, 0.15), 1.3) * (1 - in2(seg(p, 0.68, 0.72)))
		aile += 4 * math.sin(math.pi * seg(p, 0.72, 0.78))
		if p < 0.30 then
			local so = in2(seg(p, 0.15, 0.28))
			dx = -0.062 * k * so                              -- sort par la gauche (côté caméra)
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

	-- inspection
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

	-- montrer / cacher le cristal (il disparaît pendant la recharge)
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
