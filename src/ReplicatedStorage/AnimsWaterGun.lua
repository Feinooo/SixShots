--[[
	SIX SHOTS — « WATER GUN » (Sheriff pistolet à eau) : tout ce qui bouge et tout ce qui sonne sur l'arme en vue FPS.
	ModuleScript « AnimsWaterGun » dans ReplicatedStorage, chargé par AnimsSkins, qui lui passe la main dès que
	l'arme a une pièce « Reservoir_Verre_G ». Modèle : blender/build_watergun.py -> ReplicatedStorage.SheriffMesh_WaterGun.

	REWORK du 2026-12-09 (demande du user : « c'est un pistolet à eau, toute son identité doit tourner autour de l'eau ») :
	  - UNE SEULE zone d'eau : la boule (réservoir de verre à fond clair). Les points blancs (bulles) sont supprimés.
	    Le niveau d'eau = les balles restantes ; même plein il reste de l'air en haut (la ligne d'eau se voit toujours).
	  - la cage arrière contient la MÉCANIQUE, sans eau : un piston blanc sur tige chromée, poussé par un ressort.
	    Ressort comprimé = arme sous pression ; chaque tir le détend d'un cran ; la recharge le recomprime à la pompe.
	  - CIRCULATION visible : à chaque tir, l'anneau de la boule s'allume puis une impulsion de lumière court le long
	    du canal de la culasse (Flux_1 côté boule ... Flux_6 côté buse) jusqu'à la giclée au bout du canon.
	  - RECHARGE (2 s) : on bascule l'arme vers soi -> la valve s'ouvre (la pression s'échappe, le piston avance) ->
	    l'eau remonte en tourbillon dans la boule -> la valve se ferme -> 2 coups de pompe (le piston recule, le
	    témoin de pression s'allume) -> verrou, petit pschit à la buse, le canal se recharge jusqu'au bout.
	  - SONS : un fichier par animation, fabriqué pour elle (audio/watergun_sons.py) : chaque bruit tombe pile sur
	    son geste. Les moments ci-dessous (RECH, INSP) sont les mêmes que dans ce générateur : changer les deux ensemble.

	L'EAU : le volume d'eau est une calotte de sphère qu'on fait TOURNER autour du centre de la boule pour que sa
	surface reste à l'horizontale du MONDE quand l'arme penche ; un ressort peu amorti la fait clapoter (départ,
	arrêt, tir, secousse) ; 7 calottes par réservoir (Eau_G_0 ... Eau_G_6), une seule visible.
]]
local M = {}
local Color3 = require(game:GetService("ReplicatedStorage"):WaitForChild("CouleursSkins")).pour(script) -- (2026-12-23) couleurs à 10 Robux : voir CouleursSkins

local SoundService = game:GetService("SoundService")
local TweenService = game:GetService("TweenService")
local Debris = game:GetService("Debris")
local ContentProvider = game:GetService("ContentProvider")

-- mesures du modèle (mètres, repère Blender : X = flanc gauche vu par le joueur, -Y = canon, Z = haut) ; voir
-- blender/watergun/fiche_jeu.json
local G = {
	prise = Vector3.new(0, 0.066, 0),
	centre = Vector3.new(0, 0.0379, 0.0455),  -- axe de la cage (= Marqueur_Centre)
	detente = Vector3.new(0, 0.0179, 0.0143), -- axe de la détente
	rayonEau = 0.0160,
	vide = 0.10,       -- part du diamètre remplie à 0 balle
	parBalle = 0.105,  -- part du diamètre en plus par balle (plein = 73 % : il reste de l'air en haut)
	pompe = 0.016,     -- course de la pompe
	pistonPlein = 0.0400, pistonVide = 0.0240, -- centre du piston (Y) ressort comprimé / détendu
}
local AQUA = Color3.fromRGB(24, 196, 255)
local CLAIR = Color3.fromRGB(190, 244, 255)
local CORAIL = Color3.fromRGB(255, 104, 64)
local BLANC = Color3.new(1, 1, 1)
local ETEINT = Color3.fromRGB(14, 40, 66)

-- RECHARGE : moments en part de la recharge (2 s) — mêmes moments que RECH dans audio/watergun_sons.py (x 2 s)
local RECH = {
	ouvre = 0.10,                   -- la valve s'ouvre (tchk + pschhh), le piston part en avant
	remplit = { 0.23, 0.51 },       -- l'eau remonte en tourbillon
	ferme = 0.52,                   -- la valve se ferme
	pompes = { 0.58, 0.72 },        -- 2 coups de pompe (aller 0,055, retour 0,05 de la recharge)
	verrou = 0.85,                  -- clac + pschit à la buse + note « prêt »
}
-- INSPECTION (3,4 s, GESTES.inspectionSheriffEau) : secousses à 0,18 / 0,25 ; flanc droit : coup de pompe du pouce à 0,70
local INSP = { secousses = { 0.18, 0.25 }, pompe = 0.70 }

local function seg(x, a, b)
	if x <= a then return 0 elseif x >= b then return 1 end
	return (x - a) / (b - a)
end
local function out3(x) return 1 - (1 - x) ^ 3 end
local function io3(x) return x < 0.5 and 4 * x ^ 3 or 1 - (-2 * x + 2) ^ 3 / 2 end
local function outBack(x, s) s = s or 1.7 return 1 + (s + 1) * (x - 1) ^ 3 + s * (x - 1) ^ 2 end
local function doux(x) return x * x * (3 - 2 * x) end
local function cloche(x, a, b) return math.sin(math.pi * seg(x, a, b)) end
local function versOutil(v, k)
	local d = v - G.prise
	return Vector3.new(-d.X, d.Z, d.Y) * k
end
local function autour(p, rot)
	return CFrame.new(p) * rot * CFrame.new(-p)
end
-- rotation qui amène l'axe Y (le dessus de l'eau dans le modèle) sur n
local function rotVers(n)
	local d = n.Y
	if d > 0.9999 then return CFrame.new() end
	if d < -0.9999 then return CFrame.Angles(math.pi, 0, 0) end
	return CFrame.fromAxisAngle(Vector3.yAxis:Cross(n).Unit, math.acos(d))
end

---------------------------------------------------------------------------
-- SONS : fichiers faits pour cette arme (compte du créateur, audio/watergun_sons.py) ; secours : Pro Sound Effects
---------------------------------------------------------------------------
local SON = {
	tir = "rbxassetid://100652121888386",       -- WG_Tir : clac de valve + PSCHHT sous pression + coup sourd + gouttelettes
	vide = "rbxassetid://110980222723312",      -- WG_Vide
	recharge = "rbxassetid://106522457323484",  -- WG_Recharge (2 s, calé sur RECH)
	sortie = "rbxassetid://79681108457855",     -- WG_Sortie (0,9 s : clapotis, armement, mise sous tension à 0,30 s)
	inspect = "rbxassetid://97770963953223",    -- WG_Inspect (3,4 s, calé sur INSP)
	kills = {
		"rbxassetid://118830698657684",         -- 1 : bloup + petite gerbe + 2 notes
		"rbxassetid://102652954170159",         -- 2 : 2 bloups, accord plus haut
		"rbxassetid://97344205672165",          -- 3 : 3 bloups, accord de 3 notes, corps grave
		"rbxassetid://90400560813679",          -- 4 : montée + accord plus haut + grave
		"rbxassetid://113054769065304",         -- 5 : LA GRANDE VAGUE (gerbe, boum, cascade de gouttes)
	},
	serie = "rbxassetid://126588166140913",     -- 6+ : série spéciale (rejouée un cran plus haut à chaque kill)
}
-- volume de chaque son (x réglage « effets » du joueur) ; réglés pour passer au-dessus du tir des autres Sheriff
-- (mesuré en jeu le 2026-12-09, PlaybackLoudness : RGX tir 566, WG tir 476 -> 1.15 ; sortie 181 -> 1.0)
local VOL = { tir = 1.15, vide = 0.7, recharge = 0.95, sortie = 1.0, inspect = 0.8 }
-- kills : le 5e et la série doivent sonner les plus forts (le 5e est plus long et plus dense, sa crête était plus basse)
local VOL_KILL = { 0.95, 1.0, 1.05, 1.12, 1.3 }
local VOL_SERIE = 1.25

-- secours (si un fichier n'est pas encore chargé / pas encore validé par Roblox) : sons Pro Sound Effects superposés
local PSE = {
	SPRAY = "rbxassetid://9113044832", SPLASH = "rbxassetid://9125703168", BULLES = "rbxassetid://9120310416",
	BIDON = "rbxassetid://9120502487", POUF = "rbxassetid://9117018139", CLAC = "rbxassetid://9125626478",
}
local SECOURS = {
	tir = { { 0, PSE.SPRAY, 1.0, 1.2, 0.3 }, { 0, PSE.SPLASH, 0.6, 1.5, 0.35 }, { 0, PSE.CLAC, 0.5, 2.2, 0.2 } },
	recharge = { { 0.20, PSE.CLAC, 0.6, 1.8, 0.3 }, { 0.46, PSE.BIDON, 0.7, 1.1, 0.6 }, { 1.04, PSE.CLAC, 0.5, 2.1, 0.3 },
		{ 1.16, PSE.POUF, 0.7, 1.5, 0.3 }, { 1.44, PSE.POUF, 0.7, 1.7, 0.3 }, { 1.70, PSE.CLAC, 0.9, 1.4, 0.4 } },
	sortie = { { 0.05, PSE.BIDON, 0.6, 1.25, 0.5 }, { 0.30, PSE.CLAC, 0.5, 1.9, 0.3 } },
	inspect = { { 0.58, PSE.BIDON, 0.6, 1.0, 0.6 }, { 0.82, PSE.BIDON, 0.6, 1.2, 0.6 }, { 2.38, PSE.POUF, 0.6, 1.5, 0.3 },
		{ 3.06, PSE.CLAC, 0.5, 1.6, 0.3 } },
}

local dossierSons = SoundService:FindFirstChild("AnimsWaterGunCache")
if not dossierSons then
	dossierSons = Instance.new("Folder")
	dossierSons.Name = "AnimsWaterGunCache"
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
	for _, id in pairs(SON) do
		if type(id) == "table" then
			for _, x in ipairs(id) do table.insert(liste, modeleSon(x)) end
		else
			table.insert(liste, modeleSon(id))
		end
	end
	for _, id in pairs(PSE) do table.insert(liste, modeleSon(id)) end
	pcall(function() ContentProvider:PreloadAsync(liste) end)
end)
local function pret(id)
	local m = modeleSon(id)
	return m.IsLoaded and m.TimeLength > 0
end

-- joue un fichier ; renvoie le Sound (pour pouvoir le couper si l'animation est interrompue)
local function jouerFichier(id, volume, vitesse, vie)
	local son = modeleSon(id):Clone()
	son.Name = "WaterGun"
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
local function jouerAnim(e, cle, volume, vitesse, vie)
	if e.pistes[cle] then
		for _, s in ipairs(e.pistes[cle]) do couper(s, 0.05) end
	end
	local pistes = {}
	e.pistes[cle] = pistes
	if pret(SON[cle]) then
		table.insert(pistes, jouerFichier(SON[cle], VOL[cle] * volume, vitesse, vie))
		return
	end
	for _, s in ipairs(SECOURS[cle] or {}) do
		task.delay(s[1] / (vitesse or 1), function()
			if e.pistes[cle] ~= pistes then return end -- animation coupée entre-temps
			local son = jouerFichier(s[2], s[3] * volume, s[4] * (0.97 + math.random() * 0.06), s[5] + 0.3)
			task.delay(s[5], couper, son, 0.12)
			table.insert(pistes, son)
		end)
	end
end
local function arreterAnim(e, cle)
	if e.pistes[cle] then
		for _, s in ipairs(e.pistes[cle]) do couper(s, 0.1) end
		e.pistes[cle] = nil
	end
end

---------------------------------------------------------------------------
-- SONS DE KILL (série de la partie, comme le RGX : 1 -> 5, puis la série spéciale qui monte d'un cran)
---------------------------------------------------------------------------
local pisteKill
local function vitesseSerie(n)
	if n <= 5 then return 1 end
	if n % 5 == 0 then return 1 end           -- 10, 15, 20... : nouveau palier, retour à la hauteur d'origine
	return 1 + 0.03 * (n % 5)                 -- 6, 7, 8, 9 : un cran plus haut à chaque kill
end
function M.sonKill(rang, volume)
	local n = math.max(1, math.floor(tonumber(rang) or 1))
	local id = (n <= 5) and SON.kills[n] or SON.serie
	if pisteKill then couper(pisteKill, 0.05) end -- jamais deux sons de kill l'un sur l'autre
	if pret(id) then
		pisteKill = jouerFichier(id, (VOL_KILL[n] or VOL_SERIE) * (volume or 0.8), vitesseSerie(n), 3)
	else
		pisteKill = jouerFichier(PSE.SPLASH, 0.9 * (volume or 0.8), 1 + 0.06 * math.min(n, 6), 1.5)
	end
	return true
end
M.SONS = SON

---------------------------------------------------------------------------
-- ÉTAT D'UNE VUE
---------------------------------------------------------------------------
local function axeLongueur(piece)
	-- quel axe de la pièce suit l'axe du canon (Z de l'outil) : c'est celui qu'on étire pour le ressort
	local o = piece.o
	local d = { math.abs(o.RightVector.Z), math.abs(o.UpVector.Z), math.abs(o.LookVector.Z) }
	if d[1] >= d[2] and d[1] >= d[3] then return 1 end
	return d[2] >= d[3] and 2 or 3
end

local function preparer(info)
	local P = info.pieces
	if not (P.Reservoir_Verre_G and P.Corps_Haut) then return nil end
	local e = {
		eaux = { G = {}, D = {} }, centres = {}, flux = {}, pistes = {},
		up = Vector3.yAxis, vUp = Vector3.zero, acc = Vector3.zero,
		agit = 1, coups = 0, pression = nil, vPression = 0,
	}
	for nom, piece in pairs(P) do
		local c, n = string.match(nom, "^Eau_([GD])_(%d)$")
		if c then e.eaux[c][tonumber(n)] = piece end
		n = string.match(nom, "^Flux_(%d)$")
		if n then e.flux[tonumber(n)] = piece end
	end
	e.centres.G = P.Reservoir_Verre_G.o.Position
	e.centres.D = P.Reservoir_Verre_D and P.Reservoir_Verre_D.o.Position or e.centres.G * Vector3.new(-1, 1, 1)
	if P.Ressort and P.Ressort.p then
		e.ressortTaille = P.Ressort.p.Size
		e.ressortAxe = axeLongueur(P.Ressort)
	end
	info.eauEtat = e
	return e
end

function M.nettoyer(info)
	local e = info and info.eauEtat
	if not e then return end
	for cle in pairs(e.pistes) do arreterAnim(e, cle) end
	if e.ressortTaille and info.pieces.Ressort and info.pieces.Ressort.p then
		info.pieces.Ressort.p.Size = e.ressortTaille
	end
end

-- petit bouillonnement dans la boule + flash du canal lumineux à chaque élimination
function M.kill(info)
	local e = info and info.eauEtat
	if not e then return end
	e.agit = 1
	e.flashKill = os.clock()
end

-- GESTE de toute l'arme pendant la recharge (2 s) : on bascule l'arme vers soi pour montrer la boule, petit coup de
-- poignet à l'ouverture de la valve, léger bercement pendant que l'eau remonte, petit coup à la fermeture, 2 coups
-- de pompe (l'arme recule à chaque coup), verrou d'un coup de poignet, retour en joue.
function M.recharge(p)
	local a = outBack(seg(p, 0, 0.11), 1.4) * (1 - doux(seg(p, 0.87, 1)))
	local valve = cloche(p, RECH.ouvre, RECH.ouvre + 0.06) - 0.7 * cloche(p, RECH.ferme, RECH.ferme + 0.05)
	local berce = math.sin(math.pi * 2 * seg(p, RECH.remplit[1], RECH.remplit[2]) * 1.5) * cloche(p, RECH.remplit[1], RECH.remplit[2])
	local pompe = 0
	for _, t0 in ipairs(RECH.pompes) do pompe += cloche(p, t0, t0 + 0.11) end
	local clac = cloche(p, RECH.verrou - 0.02, RECH.verrou + 0.05)
	local x = -0.18 * a + 0.05 * clac
	local y = 0.12 * a + 0.02 * valve - 0.04 * pompe + 0.05 * clac
	local z = 0.06 * a + 0.10 * pompe - 0.04 * clac
	local rx = 0.16 * a + 0.05 * valve + 0.08 * pompe - 0.10 * clac
	local ry = 0.40 * a - 0.10 * clac
	local rz = -0.50 * a - 0.09 * valve + 0.04 * berce + 0.30 * clac
	return CFrame.new(x, y, z) * CFrame.Angles(rx, ry, rz)
end

---------------------------------------------------------------------------
-- OFFSETS DES PIÈCES (appelé chaque image)
---------------------------------------------------------------------------
function M.offsets(info, vue, etat, t)
	local e = info.eauEtat or preparer(info)
	if not e then return nil end
	local P = info.pieces
	local k = etat.centre.Y / (G.centre.Z - G.prise.Z) -- studs par mètre
	local dt = math.clamp(t - (e.t or t), 0, 0.05)
	e.t = t
	local balles = math.clamp(tonumber(etat.balles) or 6, 0, 6)
	local vol = etat.volume or 0.8
	local ex = {}

	-- repère de l'arme dans le monde (lu sur une pièce fixe, telle que posée à l'image d'avant)
	local ref = P.Corps_Haut
	local rot = ref.p.CFrame.Rotation * ref.o.Rotation:Inverse()
	local impulsion = Vector3.zero -- coup donné à l'eau cette image (monde)

	-- 1. ÉVÉNEMENTS -----------------------------------------------------------
	local s = etat.sortie and (t - etat.sortie) or 99
	if etat.sortie ~= e.sortieVue then
		e.sortieVue = etat.sortie
		e.agit = 1
		impulsion += rot:VectorToWorldSpace(Vector3.new(2.2, 0, 1.2))
		if etat.sortie and t - etat.sortie < 0.2 then jouerAnim(e, "sortie", vol, 1, 1.5) end
	end
	if etat.tir and etat.tir ~= e.tirVu then
		local premier = e.tirVu == nil
		e.tirVu = etat.tir
		if not premier or t - etat.tir < 0.1 then
			e.tirT = etat.tir
			-- vrai tir (une balle est partie) ou clic à vide
			e.tirReel = e.balles ~= nil and balles < e.balles
			if e.tirReel then
				e.agit = 1
				impulsion += rot:VectorToWorldSpace(Vector3.new(0, 0, 3))
				e.vPression -= 1.6 -- le piston donne un coup en avant
				jouerAnim(e, "tir", vol, 0.98 + math.random() * 0.04, 1.2)
			elseif not premier then
				jouerAnim(e, "vide", vol, 1, 0.8)
			end
		end
	end
	local tt = e.tirT and (t - e.tirT) or 99
	local ft = tt * 60
	local pr -- avancement de la recharge (0..1)
	if etat.recharge then
		local duree = etat.rechargeDuree or 2
		if etat.recharge ~= e.rechVue then
			e.rechVue = etat.recharge
			e.b0 = balles
			e.etapes = {}
			if t - etat.recharge < 0.25 then jouerAnim(e, "recharge", vol, 2 / duree, duree + 0.6) end
		end
		pr = math.clamp((t - etat.recharge) / duree, 0, 1)
		-- chaque étape secoue l'eau une fois
		local function etape(nom, moment, coup)
			if pr >= moment and not e.etapes[nom] then
				e.etapes[nom] = true
				e.agit = 1
				impulsion += rot:VectorToWorldSpace(coup)
			end
		end
		etape("ouvre", RECH.ouvre, Vector3.new(0, 0, -2.2))
		etape("pompe1", RECH.pompes[1] + 0.05, Vector3.new(0, 0, 2.4))
		etape("pompe2", RECH.pompes[2] + 0.05, Vector3.new(0, 0, -2.4))
		etape("verrou", RECH.verrou, Vector3.new(1.4, 0, 1.6))
		if pr >= RECH.verrou + 0.01 and not e.etapes.purge then
			-- le verrou claque : un petit « pschit » d'eau part de la buse
			e.etapes.purge = true
			if vue.bout then pcall(M.tir, vue.bout.WorldPosition, rot:VectorToWorldSpace(Vector3.new(0, 0, -1)), 0.15) end
		end
		if pr > 0.9 then e.plein = t + 0.6 end
	elseif e.rechVue then
		e.rechVue = nil
		if not e.etapes or not e.etapes.verrou then arreterAnim(e, "recharge") end -- recharge interrompue : on coupe le son
	end
	local pi -- avancement de l'inspection (0..1)
	if etat.inspect and etat.inspectDuree then
		pi = math.clamp((t - etat.inspect) / etat.inspectDuree, 0, 1)
		if etat.inspect ~= e.inspVue then
			e.inspVue = etat.inspect
			e.secousses = 0
			if t - etat.inspect < 0.25 then jouerAnim(e, "inspect", vol, 3.4 / etat.inspectDuree, etat.inspectDuree + 0.6) end
		end
		-- les deux coups de poignet font clapoter l'eau (aller, puis retour)
		local ns = (pi >= INSP.secousses[2] and 2) or (pi >= INSP.secousses[1] and 1) or 0
		if ns > e.secousses then
			e.secousses = ns
			e.agit = 1
			impulsion += rot:VectorToWorldSpace(Vector3.new(0, 0, ns == 1 and 3.4 or -3.4))
		end
	elseif e.inspVue then
		e.inspVue = nil
		arreterAnim(e, "inspect")
	end
	if (etat.atterrissage or 0) > 0.5 and not e.pose then
		impulsion += Vector3.new(math.random() - 0.5, 0, math.random() - 0.5) * 4
		e.agit = math.max(e.agit, 0.8)
	end
	e.pose = (etat.atterrissage or 0) > 0.5

	-- 2. L'EAU : surface à l'horizontale du monde + clapotis ---------------------
	local pos = P.Reservoir_Verre_G.p.Position
	if e.pos and dt > 0 and (pos - e.pos).Magnitude < 25 then
		local v = (pos - e.pos) / dt
		if e.vel then
			local a = (v - e.vel) / dt
			a = Vector3.new(a.X, 0, a.Z)
			if a.Magnitude > 240 then a = a.Unit * 240 end
			e.acc = e.acc:Lerp(a, math.min(1, dt * 12))
			if e.acc.Magnitude > 70 then e.agit = math.max(e.agit, math.min(1, e.acc.Magnitude / 220)) end
		end
		e.vel = v
	else
		e.vel = nil
		e.acc = Vector3.zero
	end
	e.pos = pos
	-- la surface se couche du côté opposé à l'accélération, + une petite houle permanente (jamais figée)
	local cible = Vector3.new(e.acc.X * 0.55, workspace.Gravity, e.acc.Z * 0.55).Unit
	cible = (cible + Vector3.new(math.sin(t * 2.3) * 0.018, 0, math.cos(t * 1.7) * 0.018)).Unit
	if pr and pr > RECH.remplit[1] and pr < RECH.remplit[2] + 0.04 then
		-- remplissage : l'eau tourne en TOURBILLON (la surface penche et tourne autour de la verticale)
		local w = cloche(pr, RECH.remplit[1], RECH.remplit[2] + 0.04)
		local a = t * 13
		cible = (cible + rot:VectorToWorldSpace(Vector3.new(math.cos(a), 0, math.sin(a))) * 0.32 * w).Unit
		e.agit = math.max(e.agit, 0.6 * w)
	end
	e.vUp += impulsion
	e.vUp += ((cible - e.up) * 225 - e.vUp * 6) * dt -- ressort : 15 rad/s, amortissement 0,2
	local up = e.up + e.vUp * dt
	if up.Y < 0.45 then up = Vector3.new(up.X, 0.45, up.Z) end
	e.up = up.Unit
	local n = rot:VectorToObjectSpace(e.up) -- la verticale de l'eau, vue depuis l'arme

	-- niveau : une balle = un cran ; pendant la recharge, l'eau remonte d'un coup (tourbillon) quand la valve est ouverte
	local cibleNiv = balles
	if pr then
		local b0 = e.b0 or balles
		cibleNiv = b0 + (6 - b0) * io3(seg(pr, RECH.remplit[1], RECH.remplit[2]))
	elseif e.plein and t < e.plein and balles == e.b0 then
		cibleNiv = 6 -- la recharge vient de finir, le serveur n'a pas encore rendu les balles
	end
	e.niv = e.niv and (e.niv + (cibleNiv - e.niv) * math.min(1, dt * 11)) or cibleNiv
	-- on montre la calotte du niveau le plus proche, décalée d'un demi-cran au plus : elle reste toujours sous le verre
	local L = math.clamp(math.floor(e.niv + 0.5), 0, 6)
	local decale = (e.niv - L) * G.parBalle * 2 * G.rayonEau * k
	if L ~= e.nivAff then
		e.nivAff = L
		for _, liste in pairs(e.eaux) do
			for i, piece in pairs(liste) do piece.p.Transparency = (i == L) and 0 or 1 end
		end
	end
	local rEau = rotVers(n)
	for c, liste in pairs(e.eaux) do
		local piece = liste[L]
		if piece then ex[piece.nom] = CFrame.new(n * decale) * autour(e.centres[c], rEau) end
	end
	e.agit = math.max(0, e.agit - dt / 1.3)

	-- 3. PISTON + RESSORT (la pression) --------------------------------------------
	-- pression cible : les balles restantes ; recharge : la valve vide tout, puis chaque coup de pompe remonte de moitié
	local cibleP = balles / 6
	if pr then
		local b0 = (e.b0 or balles) / 6
		if pr < RECH.ouvre then
			cibleP = b0
		elseif pr < RECH.pompes[1] then
			cibleP = 0
		else
			cibleP = 0.5 * out3(seg(pr, RECH.pompes[1], RECH.pompes[1] + 0.055)) + 0.5 * out3(seg(pr, RECH.pompes[2], RECH.pompes[2] + 0.055))
		end
	elseif e.plein and t < e.plein and balles == e.b0 then
		cibleP = 1
	end
	if pi then cibleP -= 0.35 * cloche(pi, INSP.pompe, INSP.pompe + 0.07) end -- le pouce arme la pompe : le piston fait un aller-retour
	e.pression = e.pression or cibleP
	e.vPression += ((cibleP - e.pression) * 420 - e.vPression * 26) * dt -- ressort vif, petit rebond
	e.pression = math.clamp(e.pression + e.vPression * dt, -0.12, 1.08)
	local yP = G.pistonVide + (G.pistonPlein - G.pistonVide) * e.pression
	local dz = (yP - G.pistonPlein) * k
	ex.Piston = CFrame.new(0, 0, dz)
	ex.Lueur_Piston = ex.Piston
	if e.ressortTaille and P.Ressort and P.Ressort.p then
		-- le ressort reste accroché au fond : il s'étire quand le piston avance
		local L0 = 0.0551 - (G.pistonPlein + 0.0035)
		local L1 = 0.0551 - (yP + 0.0035)
		local f = math.max(0.25, L1 / L0)
		local tl = e.ressortTaille
		P.Ressort.p.Size = (e.ressortAxe == 1 and Vector3.new(tl.X * f, tl.Y, tl.Z))
			or (e.ressortAxe == 2 and Vector3.new(tl.X, tl.Y * f, tl.Z)) or Vector3.new(tl.X, tl.Y, tl.Z * f)
		ex.Ressort = CFrame.new(0, 0, dz / 2)
	end

	-- 4. POMPE, DÉTENTE ------------------------------------------------------------
	local recul = 0
	if e.tirReel and ft < 14 then recul += out3(seg(ft, 0, 2)) * (1 - io3(seg(ft, 3, 11))) end
	if s >= 0 and s < 0.5 then recul += 0.6 * cloche(s, 0.24, 0.36) end
	if pr then
		for _, t0 in ipairs(RECH.pompes) do recul += cloche(pr, t0, t0 + 0.105) end
	end
	if pi then recul += 0.9 * cloche(pi, INSP.pompe, INSP.pompe + 0.07) end
	ex.Pompe = CFrame.new(0, 0, recul * G.pompe * k)
	if ft < 12 then
		local det = 16 * seg(ft, 0, 1) * (1 - out3(seg(ft, 3, 9)))
		ex.Trigger = autour(versOutil(G.detente, k), CFrame.Angles(-math.rad(det), 0, 0))
	end

	-- 5. LUMIÈRES : anneau de la boule, canal (impulsion du tir), témoin de pression ---------------
	local base = AQUA
	if balles == 0 and not pr then base = AQUA:Lerp(CORAIL, 0.5 + 0.5 * math.sin(t * 7)) end -- réservoir vide
	local respire = 0.84 + 0.16 * math.sin(t * 2.2)
	local function teinte(lum)
		if lum <= 1 then return ETEINT:Lerp(base, math.clamp(lum, 0, 1)) end
		return base:Lerp(CLAIR, math.clamp((lum - 1) * 0.9, 0, 0.9))
	end
	local function poser(piece, lum, cle)
		if not (piece and piece.p) then return end
		local eteint = lum <= 0.02
		if eteint ~= e[cle] then
			e[cle] = eteint
			piece.p.Material = eteint and Enum.Material.SmoothPlastic or Enum.Material.Neon
		end
		piece.p.Color = teinte(lum)
	end
	-- allumage à la sortie : l'anneau d'abord, puis le canal de l'arrière vers l'avant
	local allume = (s >= 0 and s < 0.6) and seg(s, 0.22, 0.32) or 1
	local lumAnneau = respire * allume
	if s >= 0.30 and s < 0.6 then lumAnneau += 1 - seg(s, 0.30, 0.48) end
	if e.tirReel and tt < 0.2 then lumAnneau += 1.4 * (1 - seg(tt, 0, 0.16)) end -- le tir part de la boule
	if pr then
		lumAnneau += 0.8 * cloche(pr, RECH.remplit[1], RECH.remplit[2])     -- la boule brille pendant qu'elle se remplit
		lumAnneau += 1.3 * (1 - seg(pr, RECH.verrou, RECH.verrou + 0.08)) * (pr >= RECH.verrou and 1 or 0)
	end
	if e.flashKill then lumAnneau += 1.3 * (1 - seg(t - e.flashKill, 0, 0.35)) end
	poser(P.Lueur_Corps, lumAnneau, "eteintAnneau")
	local nf = #e.flux
	for i = 1, nf do
		local lum = respire * ((s >= 0 and s < 0.6) and seg(s, 0.30 + 0.025 * i, 0.36 + 0.025 * i) or 1)
		if e.tirReel then
			-- l'impulsion : chaque segment s'allume 12 ms après le précédent, de la boule vers la buse
			local ti = tt - 0.012 * i
			if ti >= -0.01 and ti < 0.2 then lum += 1.5 * seg(ti, -0.01, 0.0) * (1 - seg(ti, 0.0, 0.12)) end
		end
		if pr then
			-- valve ouverte : le canal s'éteint ; au verrou il se recharge de l'arrière vers l'avant
			lum *= 1 - 0.85 * seg(pr, RECH.ouvre, RECH.ouvre + 0.04) * (1 - seg(pr, RECH.verrou + 0.01 * i, RECH.verrou + 0.03 + 0.01 * i))
			local ti = pr - (RECH.verrou + 0.012 * i)
			if ti >= 0 and ti < 0.08 then lum += 1.3 * (1 - ti / 0.08) end
		end
		if e.flashKill then lum += 1.0 * (1 - seg(t - e.flashKill - 0.02 * i, 0, 0.3)) end
		poser(e.flux[i], lum, "eteintFlux" .. i)
	end
	local lumPiston = 0.15 + 0.85 * math.clamp(e.pression, 0, 1)
	if pr then
		for _, t0 in ipairs(RECH.pompes) do lumPiston += 0.9 * cloche(pr, t0 + 0.04, t0 + 0.12) end
	end
	if e.tirReel and tt < 0.15 then lumPiston += 0.8 * (1 - tt / 0.15) end
	poser(P.Lueur_Piston, lumPiston, "eteintPiston")

	e.balles = balles
	return ex
end

---------------------------------------------------------------------------
-- EFFET DE TIR : giclée d'eau sous pression au bout du canon (léger : 10 pièces, 0,2 s)
---------------------------------------------------------------------------
local function goutte(taille, cf, couleur, parent, matiere)
	local p = Instance.new("Part")
	p.Anchored = true
	p.CanCollide = false
	p.CanQuery = false
	p.CanTouch = false
	p.CastShadow = false
	p.Material = matiere or Enum.Material.Neon
	p.Color = couleur
	p.Size = taille
	p.CFrame = cf
	local m = Instance.new("SpecialMesh")
	m.MeshType = Enum.MeshType.Sphere
	m.Parent = p
	p.Parent = parent
	return p
end

function M.tir(position, direction, echelle, parent)
	local k = echelle or 1
	parent = parent or workspace.CurrentCamera
	local ral = tonumber(script:GetAttribute("TestRalenti")) or 1 -- (tests) 20 = effet 20 fois plus lent, pour les captures
	local dir = direction.Unit
	local cf = CFrame.lookAt(position, position + dir)
	local clair = Color3.fromRGB(210, 246, 255)
	local rapide = TweenInfo.new(0.07 * ral, Enum.EasingStyle.Quad, Enum.EasingDirection.Out)
	-- cœur de pression
	local coeur = goutte(Vector3.one * (0.16 * k), cf, clair, parent)
	TweenService:Create(coeur, rapide, { Transparency = 1, Size = Vector3.one * (0.46 * k) }):Play()
	Debris:AddItem(coeur, 0.09 * ral)
	-- jet d'eau qui part dans l'axe du canon (un peu plus long et plus épais : on le voit partir)
	local dard = goutte(Vector3.new(0.08 * k, 0.08 * k, 0.6 * k), cf * CFrame.new(0, 0, -0.35 * k), clair, parent)
	TweenService:Create(dard, TweenInfo.new(0.1 * ral, Enum.EasingStyle.Quad, Enum.EasingDirection.Out), {
		Transparency = 1, Size = Vector3.new(0.025 * k, 0.025 * k, 2.6 * k), CFrame = cf * CFrame.new(0, 0, -1.8 * k),
	}):Play()
	Debris:AddItem(dard, 0.12 * ral)
	-- anneau de pression
	local anneau = Instance.new("Part")
	anneau.Shape = Enum.PartType.Cylinder
	anneau.Anchored = true
	anneau.CanCollide = false
	anneau.CanQuery = false
	anneau.CanTouch = false
	anneau.CastShadow = false
	anneau.Material = Enum.Material.Neon
	anneau.Color = AQUA
	anneau.Transparency = 0.25
	anneau.Size = Vector3.new(0.02 * k, 0.2 * k, 0.2 * k)
	anneau.CFrame = cf * CFrame.new(0, 0, -0.06 * k) * CFrame.Angles(0, math.pi / 2, 0)
	anneau.Parent = parent
	TweenService:Create(anneau, TweenInfo.new(0.1 * ral, Enum.EasingStyle.Quad, Enum.EasingDirection.Out), {
		Transparency = 1, Size = Vector3.new(0.01 * k, 0.7 * k, 0.7 * k),
	}):Play()
	Debris:AddItem(anneau, 0.12 * ral)
	-- gouttelettes en cône
	for i = 1, 6 do
		local a = (i + math.random()) / 6 * math.pi * 2
		local ecart = 0.16 + 0.2 * math.random()
		local v = (cf * CFrame.Angles(0, 0, a) * CFrame.Angles(ecart, 0, 0)).LookVector
		local long = (0.7 + 0.9 * math.random()) * k
		local t0 = 0.06 * k * (0.7 + 0.6 * math.random())
		local g = goutte(Vector3.new(t0, t0, t0 * 2.4), CFrame.lookAt(position, position + v), (i % 2 == 0) and clair or AQUA, parent)
		TweenService:Create(g, TweenInfo.new((0.16 + 0.06 * math.random()) * ral, Enum.EasingStyle.Quad, Enum.EasingDirection.Out), {
			Transparency = 1, Size = Vector3.new(t0 * 0.3, t0 * 0.3, t0),
			CFrame = CFrame.lookAt(position + v * long + Vector3.new(0, -0.12 * k, 0), position + v * (long + 1)),
		}):Play()
		Debris:AddItem(g, 0.25 * ral)
	end
end

-- tir d'un AUTRE joueur au Water Gun : le même son de pression d'eau, en 3D à la buse (plus doux de loin)
function M.tirDistant(position, volume, parent)
	local id = pret(SON.tir) and SON.tir or PSE.SPRAY
	local a = Instance.new("Attachment")
	a.WorldPosition = position
	a.Parent = workspace.Terrain
	local son = modeleSon(id):Clone()
	son.Name = "WaterGunDistant"
	son.Volume = 0.75 * (volume or 0.8)
	son.PlaybackSpeed = 0.97 + math.random() * 0.06
	son.RollOffMode = Enum.RollOffMode.InverseTapered
	son.RollOffMinDistance = 20
	son.RollOffMaxDistance = 400
	son.Parent = a
	son:Play()
	Debris:AddItem(a, 1.5)
end

return M
