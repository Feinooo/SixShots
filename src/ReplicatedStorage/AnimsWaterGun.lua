--[[
	SIX SHOTS — « WATER GUN » (Sheriff pistolet à eau) : tout ce qui bouge sur l'arme en vue première personne.
	ModuleScript « AnimsWaterGun » dans ReplicatedStorage, chargé par AnimsSkins, qui lui passe la main dès que
	l'arme a une pièce « Reservoir_Verre_G ». Modèle : blender/build_watergun.py -> ReplicatedStorage.SheriffMesh_WaterGun.

	L'EAU DES DEUX RÉSERVOIRS (les boules de verre) :
	  - le volume d'eau est une calotte de sphère : on la fait TOURNER autour du centre de la boule pour que sa
	    surface reste à l'horizontale du MONDE quand l'arme penche (c'est ce qui donne l'impression de liquide) ;
	  - un ressort peu amorti la fait clapoter : elle part en retard quand on démarre, s'arrête, tourne vite, tire ;
	  - 7 calottes par réservoir (Eau_G_0 ... Eau_G_6), une par balle restante : on n'en montre qu'une, et on la
	    descend un peu entre deux niveaux -> le niveau baisse (tir) et remonte (recharge) en douceur ;
	  - les bulles montent le long du verre (posées entre l'eau et le verre : l'eau est opaque dans Roblox).
	LE RESTE : tambour à 6 capsules qui avance de 60° par tir (les capsules vides s'éteignent), pompe qui recule
	au tir et pompe 3 fois à la recharge, détente, crête d'eau qui tremble comme de la gelée, canal lumineux qui
	flashe au tir et clignote corail quand le réservoir est vide.
	Sons : uniquement la bibliothèque sous licence « Pro Sound Effects » du Creator Store.
]]
local M = {}

local SoundService = game:GetService("SoundService")
local TweenService = game:GetService("TweenService")
local Debris = game:GetService("Debris")
local ContentProvider = game:GetService("ContentProvider")

-- mesures du modèle (mètres, repère Blender : X = flanc gauche vu par le joueur, -Y = canon, Z = haut)
local G = {
	prise = Vector3.new(0, 0.066, 0),
	centre = Vector3.new(0, 0.0379, 0.0455),  -- axe du tambour (= Marqueur_Centre)
	detente = Vector3.new(0, 0.0179, 0.0143), -- axe de la détente
	crete = Vector3.new(0, 0.058, 0.034),     -- pied de la crête d'eau
	rayonEau = 0.0160,
	bulleD = 0.0164,   -- distance centre du réservoir -> bulles (à fleur d'eau, sous le verre)
	bulleR = 0.0013,
	fond = 0.0045,     -- une bulle plus près que ça du fond du réservoir est cachée
	vide = 0.14,       -- part du diamètre remplie à 0 balle
	parBalle = 0.115,  -- part du diamètre en plus par balle
	pompe = 0.016,     -- course de la pompe
}
local AQUA = Color3.fromRGB(24, 196, 255)
local CAPSULE = Color3.fromRGB(0, 138, 232) -- (bleu profond : un cyan plus clair « brûle » en blanc à l'écran)
local CORAIL = Color3.fromRGB(255, 104, 64)
local BLANC = Color3.new(1, 1, 1)
local ETEINT = Color3.fromRGB(14, 40, 66)
local COUPS_POMPE = { 0.20, 0.36, 0.52 } -- recharge : début de chaque coup de pompe (part de la recharge), durée 0,12

local function seg(x, a, b)
	if x <= a then return 0 elseif x >= b then return 1 end
	return (x - a) / (b - a)
end
local function out3(x) return 1 - (1 - x) ^ 3 end
local function io3(x) return x < 0.5 and 4 * x ^ 3 or 1 - (-2 * x + 2) ^ 3 / 2 end
local function outBack(x, s) s = s or 1.7 return 1 + (s + 1) * (x - 1) ^ 3 + s * (x - 1) ^ 2 end
local function doux(x) return x * x * (3 - 2 * x) end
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
-- SONS (Pro Sound Effects, Creator Store)
---------------------------------------------------------------------------
local ID = {
	SPRAY = "rbxassetid://9113044832",   -- Aerosol Spray 12 : coup de pression très court
	SPRAY2 = "rbxassetid://9113044657",  -- Aerosol Spray 9
	SPLASH = "rbxassetid://9125703168",  -- Mud Puddle Splash 18 : petite gerbe d'eau
	BULLES = "rbxassetid://9120310416",  -- Underwater Bubbles 6 : salve de bulles
	BULLES2 = "rbxassetid://9120310477", -- Underwater Bubbles 7
	BIDON = "rbxassetid://9120502487",   -- Water Bottle 15 : bidon d'eau qu'on remue (clapotis)
	POUF = "rbxassetid://9117018139",    -- Mouth Poof 12 : bouffée d'air (coup de pompe)
	CLAC = "rbxassetid://9125626478",    -- Lever Mechanism Clunk : verrouillage du tambour
}
-- moment = secondes depuis le début (tir, sortie) ou part du geste (recharge, inspection)
local SONS_TIR = {
	{ moment = 0.00, id = ID.SPRAY, volume = 0.60, vitesse = 1.2, duree = 0.3 },
	{ moment = 0.00, id = ID.SPLASH, volume = 0.30, vitesse = 1.6, duree = 0.35 },
	{ moment = 0.12, id = ID.BULLES, volume = 0.14, vitesse = 1.35, duree = 0.4 },
}
local SONS_SORTIE = {
	{ moment = 0.04, id = ID.BIDON, volume = 0.20, vitesse = 1.25, duree = 0.5 },
	{ moment = 0.30, id = ID.SPRAY2, volume = 0.20, vitesse = 0.85, duree = 0.3 },
}
local SONS_RECHARGE = {
	{ moment = 0.02, id = ID.BIDON, volume = 0.20, vitesse = 1.1, duree = 0.6 },
	{ moment = 0.20, id = ID.POUF, volume = 0.30, vitesse = 1.50, duree = 0.3 },
	{ moment = 0.25, id = ID.BULLES, volume = 0.30, vitesse = 1.00, duree = 0.45 },
	{ moment = 0.36, id = ID.POUF, volume = 0.30, vitesse = 1.65, duree = 0.3 },
	{ moment = 0.41, id = ID.BULLES2, volume = 0.30, vitesse = 1.15, duree = 0.45 },
	{ moment = 0.52, id = ID.POUF, volume = 0.32, vitesse = 1.80, duree = 0.3 },
	{ moment = 0.57, id = ID.BULLES, volume = 0.32, vitesse = 1.30, duree = 0.45 },
	{ moment = 0.69, id = ID.CLAC, volume = 0.24, vitesse = 1.7, duree = 0.5 },
	{ moment = 0.70, id = ID.SPRAY2, volume = 0.18, vitesse = 1.4, duree = 0.3 },
}
local SONS_INSPECT = {
	{ moment = 0.15, id = ID.BIDON, volume = 0.22, vitesse = 1.0, duree = 1.0 },
	{ moment = 0.48, id = ID.BIDON, volume = 0.18, vitesse = 1.2, duree = 0.7 },
	{ moment = 0.86, id = ID.SPRAY2, volume = 0.14, vitesse = 1.2, duree = 0.3 },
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
	for _, id in pairs(ID) do table.insert(liste, modeleSon(id)) end
	pcall(function() ContentProvider:PreloadAsync(liste) end)
end)

local function jouer(e, s, volume)
	local son = modeleSon(s.id):Clone()
	son.Name = "WaterGun"
	son.Volume = s.volume * (volume or 0.8)
	son.PlaybackSpeed = (s.vitesse or 1) * (0.97 + math.random() * 0.06)
	son.Parent = SoundService
	son:Play()
	local duree = s.duree or 1
	task.delay(duree, function()
		if son.Parent then TweenService:Create(son, TweenInfo.new(0.15), { Volume = 0 }):Play() end
	end)
	Debris:AddItem(son, duree + 0.25)
	if e then
		if #e.sonsActifs > 12 then table.remove(e.sonsActifs, 1) end
		table.insert(e.sonsActifs, son)
	end
end

local function sequence(e, cle, debut, avance, liste, marge, volume)
	local st = e.sons[cle]
	if not st or st.debut ~= debut then
		st = { debut = debut, n = 0 }
		e.sons[cle] = st
	end
	while st.n < #liste and avance >= liste[st.n + 1].moment do
		st.n += 1
		if avance < liste[st.n].moment + marge then jouer(e, liste[st.n], volume) end
	end
end

---------------------------------------------------------------------------
-- ÉTAT D'UNE VUE
---------------------------------------------------------------------------
local function preparer(info)
	local P = info.pieces
	if not (P.Reservoir_Verre_G and P.Corps_Haut) then return nil end
	local e = {
		eaux = { G = {}, D = {} }, bulles = { G = {}, D = {} }, capsules = {}, centres = {},
		sons = {}, sonsActifs = {},
		up = Vector3.yAxis, vUp = Vector3.zero, acc = Vector3.zero,
		agit = 1, angle = 0, angleCible = 0, coups = 0,
	}
	for nom, piece in pairs(P) do
		local c, n = string.match(nom, "^Eau_([GD])_(%d)$")
		if c then e.eaux[c][tonumber(n)] = piece end
		c, n = string.match(nom, "^Bulle_([GD])_(%d)$")
		if c then
			e.bulles[c][tonumber(n)] = {
				piece = piece, phase = math.random(), vit = 0.5 + 0.35 * math.random(),
				az = math.rad(-42 + 84 * math.random()), actif = tonumber(n) <= 2, visible = true,
			}
		end
		n = string.match(nom, "^Capsule_(%d)$")
		if n then e.capsules[tonumber(n)] = piece end
	end
	e.centres.G = P.Reservoir_Verre_G.o.Position
	e.centres.D = P.Reservoir_Verre_D and P.Reservoir_Verre_D.o.Position or e.centres.G * Vector3.new(-1, 1, 1)
	info.eauEtat = e
	return e
end

function M.nettoyer(info)
	local e = info and info.eauEtat
	if not e then return end
	for _, son in ipairs(e.sonsActifs) do
		if son.Parent then son:Destroy() end
	end
	table.clear(e.sonsActifs)
end

-- petit bouillonnement dans les réservoirs + flash du canal lumineux à chaque élimination
function M.kill(info)
	local e = info and info.eauEtat
	if not e then return end
	e.agit = 1
	e.flashKill = os.clock()
end

-- GESTE de toute l'arme pendant la recharge (2 s) : on penche l'arme pour montrer le réservoir gauche, la pompe
-- donne 3 coups (l'eau monte d'un cran à chaque coup), le tambour tourne et se verrouille d'un coup de poignet
function M.recharge(p)
	local a = outBack(seg(p, 0, 0.12), 1.4) * (1 - doux(seg(p, 0.80, 1)))
	local c1 = math.sin(math.pi * seg(p, COUPS_POMPE[1], COUPS_POMPE[1] + 0.12))
	local c2 = math.sin(math.pi * seg(p, COUPS_POMPE[2], COUPS_POMPE[2] + 0.12))
	local c3 = math.sin(math.pi * seg(p, COUPS_POMPE[3], COUPS_POMPE[3] + 0.12))
	local coups = c1 + c2 + c3
	local clac = math.sin(math.pi * seg(p, 0.68, 0.76))
	local x = -0.18 * a + 0.05 * clac
	local y = 0.12 * a - 0.05 * coups + 0.05 * clac
	local z = 0.06 * a + 0.11 * coups - 0.04 * clac
	local rx = 0.16 * a + 0.09 * coups - 0.10 * clac
	local ry = 0.40 * a - 0.10 * clac
	local rz = -0.50 * a + 0.05 * (c1 - c2 + c3) + 0.30 * clac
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
	local ads = etat.ads or 0
	local balles = math.clamp(tonumber(etat.balles) or 6, 0, 6)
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
	end
	if etat.tir and etat.tir ~= e.tirVu then
		local premier = e.tirVu == nil
		e.tirVu = etat.tir
		if not premier or t - etat.tir < 0.1 then
			e.tirT = etat.tir
			-- vrai tir (une balle est partie) ou clic à vide
			e.tirReel = e.balles ~= nil and balles < e.balles
			if e.tirReel then
				e.angleCible += math.pi / 3
				e.agit = 1
				impulsion += rot:VectorToWorldSpace(Vector3.new(0, 0, 3))
			end
		end
	end
	local ft = e.tirT and (t - e.tirT) * 60 or 999
	local pr -- avancement de la recharge (0..1)
	if etat.recharge then
		if etat.recharge ~= e.rechVue then
			e.rechVue = etat.recharge
			e.b0 = balles
			e.coups = 0
			e.verrou = false
			e.purge = false
		end
		pr = math.clamp((t - etat.recharge) / (etat.rechargeDuree or 2), 0, 1)
		local n = 0
		for _, a in ipairs(COUPS_POMPE) do
			if pr >= a + 0.06 then n += 1 end
		end
		if n > e.coups then
			e.coups = n
			e.agit = 1
			impulsion += rot:VectorToWorldSpace(Vector3.new(0, 0, (n % 2 == 0) and -2 or 2))
		end
		if pr >= 0.66 and not e.verrou then
			-- le tambour fait un tour complet et se cale sur un cran
			e.verrou = true
			e.angleCible = math.ceil((e.angle + 2 * math.pi) / (math.pi / 3) - 0.001) * (math.pi / 3)
		end
		if pr >= 0.70 and not e.purge then
			-- le tambour se verrouille : un petit « pschit » d'eau part du canon
			e.purge = true
			if vue.bout then pcall(M.tir, vue.bout.WorldPosition, rot:VectorToWorldSpace(Vector3.new(0, 0, -1)), 0.15) end
		end
		if pr > 0.85 then e.plein = t + 0.6 end
	end
	local pi -- avancement de l'inspection (0..1)
	if etat.inspect and etat.inspectDuree then
		pi = math.clamp((t - etat.inspect) / etat.inspectDuree, 0, 1)
		-- les deux coups de poignet de l'inspection font clapoter l'eau le long du canon (aller, puis retour)
		if etat.inspect ~= e.inspVue then
			e.inspVue = etat.inspect
			e.secousses = 0
		end
		local ns = (pi >= 0.23 and 2) or (pi >= 0.16 and 1) or 0
		if ns > e.secousses then
			e.secousses = ns
			e.agit = 1
			impulsion += rot:VectorToWorldSpace(Vector3.new(0, 0, ns == 1 and 3.4 or -3.4))
		end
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
	e.vUp += impulsion
	e.vUp += ((cible - e.up) * 225 - e.vUp * 6) * dt -- ressort : 15 rad/s, amortissement 0,2
	local up = e.up + e.vUp * dt
	if up.Y < 0.45 then up = Vector3.new(up.X, 0.45, up.Z) end
	e.up = up.Unit
	local n = rot:VectorToObjectSpace(e.up) -- la verticale de l'eau, vue depuis l'arme

	-- niveau : une balle = un cran ; pendant la recharge il monte à chaque coup de pompe
	local cibleNiv = balles
	if pr then
		local b0 = e.b0 or balles
		local plein = 0
		for _, a in ipairs(COUPS_POMPE) do plein += io3(seg(pr, a + 0.04, a + 0.13)) / #COUPS_POMPE end
		cibleNiv = b0 + (6 - b0) * plein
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

	-- 3. BULLES : elles montent le long du verre, plus vite et plus nombreuses quand l'eau est agitée ------
	e.agit = math.max(0, e.agit - dt / 1.3)
	local hSurf = (2 * (G.vide + G.parBalle * e.niv) - 1) * G.rayonEau * k
	local d = G.bulleD * k
	local zBas = -0.88 * d
	local haut = hSurf - G.bulleR * k - zBas
	for c, liste in pairs(e.bulles) do
		local centre = e.centres[c]
		local dehors = Vector3.new(centre.X < 0 and -1 or 1, 0, 0)
		local oh = dehors - n * dehors:Dot(n)
		local cote = oh.Magnitude > 0.25
		local tg = Vector3.zero
		if cote then
			oh = oh.Unit
			tg = n:Cross(oh)
		end
		for i, b in ipairs(liste) do
			b.phase += dt * b.vit * (0.3 + 1.5 * e.agit)
			if b.phase >= 1 then
				b.phase %= 1
				b.az = math.rad(-42 + 84 * math.random())
				b.actif = i <= 2 or e.agit > 0.12
			elseif not b.actif and e.agit > 0.35 then
				b.actif = true
				b.phase = math.random() * 0.4
			end
			local visible = false
			if b.actif and cote and haut > 0.004 * k and b.phase < 0.96 then
				local z = zBas + haut * b.phase
				local rr = math.sqrt(math.max(0, d * d - z * z))
				local az = b.az + 0.1 * math.sin(t * 3.1 + i * 1.7)
				local rel = n * z + (oh * math.cos(az) + tg * math.sin(az)) * rr
				if rel:Dot(dehors) > G.fond * k then
					visible = true
					ex[b.piece.nom] = CFrame.new(centre + rel - b.piece.o.Position)
				end
			end
			if visible ~= b.visible then
				b.visible = visible
				b.piece.p.Transparency = visible and 0 or 1
			end
		end
	end

	-- 4. TAMBOUR + CAPSULES ------------------------------------------------------
	e.angle += (e.angleCible - e.angle) * math.min(1, dt * 20)
	local tour = e.angle
	if s >= 0 and s < 0.55 then tour -= 2 * math.pi * (1 - out3(seg(s, 0.06, 0.5))) end
	if pi then tour += 4 * math.pi * io3(seg(pi, 0.12, 0.80)) end
	local rTambour = autour(etat.centre, CFrame.Angles(0, 0, tour))
	ex.Tambour = rTambour
	local pleines = L
	for i, piece in pairs(e.capsules) do
		ex[piece.nom] = rTambour
		if pleines ~= e.pleines then
			local plein = i <= pleines
			piece.p.Material = plein and Enum.Material.Neon or Enum.Material.Glass
			piece.p.Color = plein and CAPSULE or ETEINT
			piece.p.Transparency = plein and 0 or 0.35
		end
	end
	e.pleines = pleines

	-- 5. POMPE, DÉTENTE, CRÊTE ---------------------------------------------------
	local recul = 0
	if e.tirReel and ft < 14 then recul += out3(seg(ft, 0, 2)) * (1 - io3(seg(ft, 3, 11))) end
	if s >= 0 and s < 0.5 then recul += 0.6 * math.sin(math.pi * seg(s, 0.26, 0.40)) end
	if pr then
		for _, a in ipairs(COUPS_POMPE) do recul += math.sin(math.pi * seg(pr, a, a + 0.12)) end
	end
	if pi then recul += 0.8 * math.sin(math.pi * seg(pi, 0.62, 0.70)) end
	ex.Pompe = CFrame.new(0, 0, recul * G.pompe * k)
	if ft < 12 then
		local det = 16 * seg(ft, 0, 1) * (1 - out3(seg(ft, 3, 9)))
		ex.Trigger = autour(versOutil(G.detente, k), CFrame.Angles(-math.rad(det), 0, 0))
	end
	if e.tirReel and ft < 32 then
		local gel = math.rad(5) * math.sin(ft * 0.9) * math.exp(-ft / 6) * (1 - 0.85 * ads)
		ex.Crete_Splash = autour(versOutil(G.crete, k), CFrame.Angles(gel, 0, 0))
	end

	-- 6. CANAL LUMINEUX ----------------------------------------------------------
	local lueur = P.Lueur_Corps
	if lueur then
		local lum = 0.84 + 0.16 * math.sin(t * 2.2)
		if s >= 0 and s < 0.5 then
			lum *= seg(s, 0.16, 0.30) -- l'arme s'allume en arrivant dans la main
			if s >= 0.30 then lum += 1 - seg(s, 0.30, 0.48) end
		end
		if e.tirReel and ft < 10 then lum += 1.2 * (1 - seg(ft, 0, 9)) end
		if pr then
			for _, a in ipairs(COUPS_POMPE) do lum += 0.5 * math.sin(math.pi * seg(pr, a, a + 0.12)) end
			if pr >= 0.69 then lum += 1.2 * (1 - seg(pr, 0.69, 0.80)) end
		end
		if e.flashKill then lum += 1.3 * (1 - seg(t - e.flashKill, 0, 0.35)) end
		local base = AQUA
		if balles == 0 and not pr then base = AQUA:Lerp(CORAIL, 0.5 + 0.5 * math.sin(t * 7)) end -- réservoir vide
		local eteint = lum <= 0.02
		if eteint ~= e.eteint then
			e.eteint = eteint
			lueur.p.Material = eteint and Enum.Material.SmoothPlastic or Enum.Material.Neon
		end
		lueur.p.Color = (lum <= 1) and ETEINT:Lerp(base, math.clamp(lum, 0, 1)) or base:Lerp(BLANC, math.clamp((lum - 1) * 0.7, 0, 0.8))
	end

	-- 7. SONS --------------------------------------------------------------------
	if s >= 0 and s < 0.6 then sequence(e, "sortie", etat.sortie, s, SONS_SORTIE, 0.15, etat.volume) end
	if e.tirReel and ft < 30 then sequence(e, "tir", e.tirT, ft / 60, SONS_TIR, 0.1, etat.volume) end
	if pr then sequence(e, "recharge", etat.recharge, pr, SONS_RECHARGE, 0.06, etat.volume) end
	if pi then sequence(e, "inspect", etat.inspect, pi, SONS_INSPECT, 0.06, etat.volume) end

	e.balles = balles
	return ex
end

---------------------------------------------------------------------------
-- EFFET DE TIR : giclée d'eau sous pression au bout du canon (léger : 9 pièces, 0,2 s)
---------------------------------------------------------------------------
local function goutte(taille, cf, couleur, parent)
	local p = Instance.new("Part")
	p.Anchored = true
	p.CanCollide = false
	p.CanQuery = false
	p.CanTouch = false
	p.CastShadow = false
	p.Material = Enum.Material.Neon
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
	-- dard d'eau qui part dans l'axe du canon
	local dard = goutte(Vector3.new(0.07 * k, 0.07 * k, 0.5 * k), cf * CFrame.new(0, 0, -0.3 * k), clair, parent)
	TweenService:Create(dard, TweenInfo.new(0.09 * ral, Enum.EasingStyle.Quad, Enum.EasingDirection.Out), {
		Transparency = 1, Size = Vector3.new(0.02 * k, 0.02 * k, 2.2 * k), CFrame = cf * CFrame.new(0, 0, -1.5 * k),
	}):Play()
	Debris:AddItem(dard, 0.11 * ral)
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

return M
