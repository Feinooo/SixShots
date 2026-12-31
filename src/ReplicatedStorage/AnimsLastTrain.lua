--[[
	SIX SHOTS — LES GESTES ET L'ÉTAT VIVANT DU « LAST TRAIN » (Bowie MYTHIC, id LastTrain, 2026-12-31). ModuleScript « AnimsLastTrain » dans
	ReplicatedStorage, lu par Couteaux (fiche M.FICHES.LastTrain). Mode d'emploi : docs/couteaux/AJOUTER_UN_COUTEAU.md.

	FICHIER ÉCRIT PAR UN SCRIPT : blender/couteaux/lasttrain/gestes/gestes.py (les figures : choregraphie.py ; cette tête, l'état vivant compris :
	entete.lua). Pour changer un geste : modifier choregraphie.py, relancer gestes.py, regarder avec simuler.py. Ne pas retoucher les nombres ici.

	LES GESTES : trois kilos d'acier. Ce qui tombe accélère et tape ; la main s'enfonce ; un seul rebond. Deux articulations ne portent pas une pièce mais
	tout le couteau : Paume (il pivote dans la main ; + : la pointe descend) et Roulis (il tourne sur sa longueur ; + : le dos vient vers l'œil).

	L'ÉTAT VIVANT (M.offsets, à chaque image ; M.kill) : le couteau monte en pression avec la série de kills de la partie (0 à 5).
	  LES ROUES tournent à la vitesse de la série. Leur angle s'ACCUMULE et ne revient jamais à zéro : les pistes `RoueA` des gestes s'y AJOUTENT, et un
	    geste coupé leur laisse son élan, qui s'éteint tout seul. Elles ne sautent donc jamais. Au kill : coup de fouet, tenu tant que le couteau est
	    hors de l'écran (sinon personne ne le verrait), puis elles se posent sur leur nouvelle vitesse.
	  LA BIELLE = moins l'angle de RoueA : elle reste horizontale et fait un petit cercle.
	  LE FOYER (`Corps_Foyer`, Neon) change de couleur ; à 5 kills il respire à chaque tour de roue ; chaque bouffée l'attise un instant.
	  LA VAPEUR : des bouffées courtes au bout de la cheminée (attribut AxeCheminee, sinon CHEMINEE). Quatre émetteurs, fabriqués avec la vue, tenus dans le repère de la
	    caméra (la bouffée se détache du couteau en 0,2 s et reste en l'air pendant qu'il bouge). Jamais à moins de 150 px du réticule (à 1080p, vérifié avant chaque
	    bouffée), jamais pendant une frappe, rien de continu.
]]
local M = {}

local RS = game:GetService("ReplicatedStorage")
local Color3 = require(RS:WaitForChild("CouleursSkins")).pour(script) -- (couleurs à 10 Robux : voir CouleursSkins)

M.SORTIE = "sortieLastTrain"
M.INSPECTIONS = { "inspectionLastTrain" }
M.ATTENTES = { "attenteLastTrainA", "attenteLastTrainB" }
M.COUPS = { "coupLastTrain1", "coupLastTrain2", "coupeLastTrain" }
M.SWISH = { "lastTrainSwish1", "lastTrainSwish2" }

-- SONS (audio/couteaux/lasttrain/, volumes : SONS.md) : l'id est celui du fichier nommé à droite (gestes.py reprend les ids déjà posés dans src). Un son
-- par geste, contacts compris, aux instants de contacts.json. Rien ne sonne avec l'état : les roues et la vapeur au repos sont muettes
M.SONS = {
	lastTrainSortie = { id = "rbxassetid://92508056490659", volume = 0.59, fondu = 0 }, -- LT_Sortie.wav
	lastTrainInspect = { id = "rbxassetid://135947966583255", volume = 0.51, fondu = 0 }, -- LT_Inspect.wav
	lastTrainSwish1 = { id = "rbxassetid://138361387878068", volume = 0.70, fondu = 0 }, -- LT_Swish_1.wav
	lastTrainSwish2 = { id = "rbxassetid://112766382128693", volume = 0.59, fondu = 0 }, -- LT_Swish_2.wav
	lastTrainTchouf = { volume = 0.28, fondu = 0, hasard = true, ids = { -- une bouffée au hasard (retour du coup 2, attente B)
		"rbxassetid://111558821940926", -- LT_Tchouf_1.wav
		"rbxassetid://113349052759648", -- LT_Tchouf_2.wav
		"rbxassetid://123464938309016", -- LT_Tchouf_3.wav
	} },
	lastTrainKill1 = { id = "rbxassetid://88924030758085", volume = 0.85, fondu = 0 }, -- LT_Kill_1.wav
	lastTrainKill2 = { id = "rbxassetid://101761681462160", volume = 0.85, fondu = 0 }, -- LT_Kill_2.wav
	lastTrainKill3 = { id = "rbxassetid://131932531908945", volume = 0.85, fondu = 0 }, -- LT_Kill_3.wav
	lastTrainKill4 = { id = "rbxassetid://71890241861306", volume = 0.85, fondu = 0 }, -- LT_Kill_4.wav
	lastTrainKill5 = { id = "rbxassetid://73882154351011", volume = 0.85, fondu = 0 }, -- LT_Kill_5.wav
}
-- signature par-dessus le son de kill commun des couteaux : un à quatre « tchouf » ; 5 et plus : les mêmes et le sifflet
function M.sonKill(rang)
	return "lastTrainKill" .. math.clamp(math.floor(tonumber(rang) or 1), 1, 5), 1, 1
end

-- parents d'abord. Axes = attributs de l'outil (Marqueur_AxeRoueA, AxeRoueB, AxeBielle) ; Paume et Roulis tournent autour de la prise (0, 0, 0)
local ROULIS = { nom = "Roulis", parent = "Paume", type = "pivot", direction = Vector3.zAxis, pieces = { "Handle", "Teinte_Lame",
	"Corps_Chassis", "Corps_Foyer", "Corps_Cheminee", "Corps_Laiton", "Corps_Manche", "Corps_Pommeau" } } -- (+ une pièce que ce module ne connaîtrait
-- pas, ajoutée par `preparer` : elle suit le couteau au lieu de rester en l'air)
M.ARTICULATIONS = {
	{ nom = "Paume", type = "pivot", direction = Vector3.xAxis, pieces = {} },
	ROULIS,
	{ nom = "RoueA", parent = "Roulis", type = "pivot", direction = Vector3.xAxis, pieces = { "Corps_RoueA" } },
	{ nom = "RoueB", parent = "Roulis", type = "pivot", direction = Vector3.xAxis, pieces = { "Corps_RoueB" } },
	{ nom = "Bielle", parent = "RoueA", type = "pivot", direction = Vector3.xAxis, pieces = { "Corps_Bielle" } },
}

---------------------------------------------------------------------------
-- L'ÉTAT VIVANT
---------------------------------------------------------------------------
-- série :         0  1    2    3    4    5 et plus
local TOURS = { [0] = 0, 0.3, 0.6, 1.0, 1.5, 2.2 } -- tours par seconde, au repos
local FEU = { [0] = Color3.fromRGB(70, 16, 6), Color3.fromRGB(124, 30, 10), Color3.fromRGB(168, 46, 12), Color3.fromRGB(204, 70, 16),
	Color3.fromRGB(224, 98, 22), Color3.fromRGB(235, 128, 34) }
local REFLET = { [0] = 0, 0.10, 0.20, 0.32, 0.42, 0.55 } -- lueur du feu sur les barreaux et le charbon (carte émissive du châssis, s'il en a une)
local LUEUR_CHASSIS = true -- (false : ne jamais toucher à la SurfaceAppearance du châssis)
local BOUFFEES = { 1, 1, 2, 2, 3 } -- au kill
local FOUET, TENUE = 3 * 360, 0.4 -- coup de fouet du kill (degrés par seconde) et sa durée (s)
local VITESSE_MAX = 1900 -- (degrés par seconde : au-delà, à 60 images/s, les cinq rayons ont l'air de tourner à l'envers)
local FRAPPE = { 0.55, 0.55, 0.64 } -- (s depuis le début du coup 1, du coup 2, de la coupe) avant, le couteau frappe ou il est caché : aucune vapeur
local PETITE = 2.5 -- (s) à 5 kills, au repos : une toute petite bouffée de temps en temps

-- bout de la cheminée dans le repère de l'outil : l'attribut AxeCheminee si le modèle le donne (repère « Marqueur_AxeCheminee »), sinon la cote du modèle
local CHEMINEE = Vector3.new(0, -0.5, -0.62)
-- LA VAPEUR. Longueurs en studs du couteau (prise -> pointe = 2,3), réduites par l'échelle de la vue au moment de fabriquer les émetteurs
local FUMEE = "rbxassetid://75562094751698" -- (celle du Pirate, déjà en ligne : blender/pirate/textures/PI_Fumee.png)
local RETICULE = 150 -- px à 1080p : rien plus près
local PORTEE = 0.33 -- elle s'arrête là
local PORTEE_T = 0.22 -- (s) le temps qu'elle met à se détacher du couteau
local TAILLES = { { 0.10, 0.20, 1, 0.66 }, { 0.13, 0.29, 2, 0.78 }, { 0.15, 0.35, 3, 0.86 } } -- { diamètre au départ, à la fin, volutes, transparence }
local VERS = { Vector3.new(0.64, 0.77, 0), Vector3.new(0.90, 0.44, 0), Vector3.new(1, 0, 0) } -- vers le haut à droite ; plus à droite si le réticule est près

local COURBE = { lin = function(u) return u end, vif = function(u) return 1 - (1 - u) * (1 - u) end, lent = function(u) return u * u end,
	doux = function(u) return u * u * (3 - 2 * u) end }
local function valeur(cles, p) -- (= Couteaux.valeur)
	if p <= cles[1][1] then return cles[1][2] end
	for i = 1, #cles - 1 do
		local a, b = cles[i], cles[i + 1]
		if p <= b[1] then return a[2] + (b[2] - a[2]) * COURBE[a[3] or "doux"]((p - a[1]) / math.max(1e-4, b[1] - a[1])) end
	end
	return cles[#cles][2]
end
-- v rejoint la cible en douceur (tau) et y arrive pour de bon (au moins `pas` par seconde)
local function rejoint(v, cible, tau, pas, dt)
	local d = (cible - v) * (1 - math.exp(-dt / tau))
	if math.abs(d) < pas * dt then d = math.sign(cible - v) * math.min(pas * dt, math.abs(cible - v)) end
	return v + d
end
local function niveau(etat) return math.clamp(math.floor(tonumber(etat.serie) or 0), 0, 5) end

local suite = function(a, b) return NumberSequence.new({ NumberSequenceKeypoint.new(0, a), NumberSequenceKeypoint.new(1, b) }) end
local function fabriquerVapeur(e, vue)
	local ech = e.poignee.p.Size.X / 0.25 -- (la poignée de l'outil fait 0,25 stud : l'échelle de la vue)
	e.ech, e.hotes, e.tour = ech, {}, 0
	e.tailles, e.voiles = {}, {}
	for i, x in ipairs(TAILLES) do
		e.tailles[i] = suite(x[1] * ech, x[2] * ech)
		e.voiles[i] = NumberSequence.new({ NumberSequenceKeypoint.new(0, 0.5 + x[4] / 2), NumberSequenceKeypoint.new(0.12, x[4]),
			NumberSequenceKeypoint.new(0.45, x[4]), NumberSequenceKeypoint.new(1, 1) })
	end
	for i = 1, 4 do
		local p = Instance.new("Part")
		p.Name = "LT_Vapeur"
		p.Size = Vector3.new(0.05, 0.05, 0.05)
		p.Transparency = 1
		p.Anchored = true
		p.CanCollide = false
		p.CanQuery = false
		p.CanTouch = false
		p.CastShadow = false
		p.CFrame = CFrame.new(0, -500, 0)
		local v = Instance.new("ParticleEmitter")
		v.Enabled = false
		v.Texture = FUMEE
		v.Color = ColorSequence.new(Color3.fromRGB(246, 249, 255))
		v.LightInfluence = 0.7
		v.LightEmission = 0
		v.LockedToPart = true
		v.EmissionDirection = Enum.NormalId.Top
		v.SpreadAngle = Vector2.new(16, 16)
		v.Lifetime = NumberRange.new(0.45, 0.60)
		v.Speed = NumberRange.new(0.75 * ech, 1.20 * ech)
		v.Drag = 5
		v.Rotation = NumberRange.new(0, 360)
		v.RotSpeed = NumberRange.new(-40, 40)
		v.Size = e.tailles[2]
		v.Transparency = e.voiles[2]
		v.Parent = p
		p.Parent = vue.modele -- (part avec la vue)
		e.hotes[i] = { p = p, v = v, fin = 0 }
	end
end
-- l'état d'une vue : fait une fois, à sa première image (jamais pendant un kill)
local connues, precharge = {}, false
for _, a in ipairs(M.ARTICULATIONS) do for _, n in ipairs(a.pieces) do connues[n] = true end end
local function preparer(info, vue, etat, t)
	local n = niveau(etat)
	local e = { t = t, serie = tonumber(etat.serie) or 0, angle = 0, vitesse = TOURS[n] * 360, libre = 0, elan = 0, du = 0, derniere = -9, feu = n, souffle = 0, reste = 0, petite = t + PETITE,
		cheminee = vue.attributs and vue.attributs.AxeCheminee, poignee = info.pieces.Handle, foyer = info.pieces.Corps_Foyer and info.pieces.Corps_Foyer.p }
	info.train = e
	for nom, piece in pairs(info.pieces) do
		if piece.role == "arme" and not connues[nom] then
			connues[nom] = true
			table.insert(ROULIS.pieces, nom)
		end
	end
	if typeof(e.cheminee) ~= "Vector3" then e.cheminee = CHEMINEE end
	local chassis = info.pieces.Corps_Chassis
	if LUEUR_CHASSIS then pcall(function()
		local a = chassis.p:FindFirstChildOfClass("SurfaceAppearance")
		a.EmissiveStrength = REFLET[n] -- (en erreur : pas de carte, ou propriété refusée ; le châssis reste comme il est)
		e.chassis, e.reflet = a, REFLET[n]
	end) end
	if e.poignee and vue.modele then
		fabriquerVapeur(e, vue)
		if not precharge then
			precharge = true
			task.spawn(function() pcall(function() game:GetService("ContentProvider"):PreloadAsync({ e.hotes[1].v }) end) end)
		end
	end
	return e
end

-- une bouffée posée en c (repère caméra, avant l'échelle de la vue) et qui part vers `vers` reste-t-elle assez loin du réticule, du début à la fin ?
local function libre(c, vers, x, k)
	if c.Z > -0.6 then return false end
	for i = 0, 2 do
		local d = PORTEE * i / 2
		local dx, dy = c.X + vers.X * d, c.Y + vers.Y * d
		if (math.sqrt(dx * dx + dy * dy) - (x[1] + (x[2] - x[1]) * i / 2) / 2) * k / -c.Z < RETICULE then return false end
	end
	return true
end
local function focale(camera) return 540 / math.tan(math.rad(camera.FieldOfView / 2)) end
-- une bouffée (taille 1 à 3) au bout de la cheminée, si elle reste assez loin du réticule ; vrai si elle est partie
local function bouffee(e, taille, t)
	e.souffle = 1 -- le tirage attise le feu, même si on ne voit pas la vapeur
	local place, camera = e.hotes and e.poignee.dernier, workspace.CurrentCamera
	if not (place and camera) or t - e.derniere < 0.12 then return false end -- (une bouffée vient de partir : elle suffit)
	local c = place * e.cheminee -- (repère caméra, avant l'échelle de la vue ; celle de l'image d'avant)
	local k, x = focale(camera), TAILLES[taille]
	for _, vers in ipairs(VERS) do
		if libre(c, vers, x, k) then
			e.tour = e.tour % #e.hotes + 1
			local h = e.hotes[e.tour]
			if t < h.fin then h.v:Clear() end
			h.sens = CFrame.fromMatrix(Vector3.zero, Vector3.new(vers.Y, -vers.X, 0), vers)
			h.pos, h.vers, h.x, h.ne, h.fin = c, vers, x, t, t + 0.62
			h.p.CFrame = camera.CFrame * (h.sens + c * e.ech)
			h.v.Size, h.v.Transparency = e.tailles[taille], e.voiles[taille]
			h.v:Emit(t - e.derniere < 0.3 and math.max(1, x[3] - 1) or x[3]) -- (la précédente est encore là : un voile de moins)
			e.derniere = t
			return true
		end
	end
	return false
end
local function effacer(e)
	for _, h in ipairs(e.hotes or {}) do
		h.v:Clear()
		h.fin = 0
	end
end

-- RELANCE EN RAFALE (V, V, V...) : Couteaux ramène les pièces à leur nouvelle place en 0,08 s, trop court pour un couteau retourné. Quand une
-- inspection coupe un geste, Paume et Roulis prennent 0,18 s s'ils partent de loin. Les coups gardent 0,08 s
local RELANCE = 0.18
local LOIN = { Paume = 12, Roulis = 20 }
local estInspection = {}
for _, nom in ipairs(M.INSPECTIONS) do estInspection[nom] = true end
local function relancer(info, g, t, p, valeurs)
	if g ~= info.gesteVu then
		info.gesteVu = g
		info.relance = g and info.depart and estInspection[g.nom] and t or nil
	end
	if not info.relance then return end
	local u = (t - info.relance) / RELANCE
	if u >= 1 then
		info.relance = nil
		return
	end
	u = u * u * (3 - 2 * u)
	for nom, seuil in pairs(LOIN) do
		local depart, cles = info.depart[nom] or 0, g.def.pieces[nom]
		if math.abs(depart) > seuil then valeurs[nom] = depart + ((cles and valeur(cles, p) or 0) - depart) * u end
	end
end

function M.offsets(info, vue, etat, t, valeurs)
	local e = info.train or preparer(info, vue, etat, t)
	local dt = math.clamp(t - e.t, 0, 0.1)
	e.t = t
	-- ce qui joue : un coup, un geste, ou rien (le même choix que Couteaux.offsets)
	local g, source, def, p, tau = etat.gesteRef, nil, nil, 0, 0
	if etat.coupRef then
		source, def, tau = etat.coupRef, M.GESTES[M.COUPS[etat.coupNum or 1]], etat.coupTemps or 0
		p = tau
	elseif g and not g.annuleA then
		source, def = g, g.def
		p = math.clamp((t - g.debut) / def.duree, 0, 1)
		tau = p * def.duree
	end
	relancer(info, source == g and g or nil, t, p, valeurs)
	local frappe = etat.coupRef ~= nil and tau < (FRAPPE[etat.coupNum or 1] or 0.55)

	-- LA SÉRIE
	local n = niveau(etat)
	local rang = tonumber(etat.serie) or 0
	if info.killRang or (rang > e.serie and t - (e.fouet or -9) > 1.5) then -- (la série monte un instant après M.kill : le même kill ne compte qu'une fois)
		e.fouet = t
		e.reste, e.sortira = BOUFFEES[math.clamp(info.killRang or rang, 1, 5)], t + 0.35
		info.killRang = nil
	end
	e.serie = rang

	-- LES ROUES
	local cible, frein = TOURS[n] * 360, 0.35
	if e.fouet then
		local depuis = t - e.fouet
		if depuis < TENUE or (frappe and depuis < 1.2) then
			cible, frein = FOUET, 0.05
		else
			frein = 0.28
			if depuis > 2.5 then e.fouet = nil end
		end
	end
	e.vitesse = rejoint(e.vitesse, cible, cible > e.vitesse and math.min(frein, 0.12) or frein, 90, dt)
	local cles = def and def.pieces and def.pieces.RoueA
	if source ~= e.source then -- un geste commence, finit ou est coupé : celui d'avant laisse son élan aux roues
		e.source, e.lu = source, cles and cles[1][2] or 0
		e.libre = e.libre + e.elan
		e.elan = 0
	end
	local avance = (e.vitesse + e.libre) * dt
	e.libre = e.libre * math.exp(-dt / 0.15)
	if cles then
		local lu = valeur(cles, p)
		avance = avance + lu - e.lu
		if dt > 0 then e.elan = (lu - e.lu) / dt end
		e.lu = lu
	end
	avance = avance + e.du -- (ce que le plafond a retenu est rendu aux images suivantes : le compte de tours d'un geste reste juste)
	local fait = math.clamp(avance, -VITESSE_MAX * dt, VITESSE_MAX * dt)
	e.du = math.clamp(avance - fait, -120, 120)
	e.angle = (e.angle + fait) % 360
	valeurs.RoueA, valeurs.RoueB, valeurs.Bielle = e.angle, e.angle, -e.angle

	-- LA VAPEUR
	if frappe then
		if not e.frappe then effacer(e) end
	else
		if e.reste > 0 and t >= e.sortira and t - e.derniere >= 0.24 then
			e.reste, e.sortira = e.reste - 1, t + 0.24
			bouffee(e, 3, t)
			if t - (e.fouet or t) > 2.2 then e.reste = 0 end
		end
		if n < 5 or source or e.fouet then
			e.petite = t + PETITE
		elseif t >= e.petite then
			e.petite = t + PETITE
			bouffee(e, 1, t)
		end
		local liste = def and def.vapeur
		if liste then
			if e.vapeurDe ~= source then e.vapeurDe, e.vapeurN = source, 0 end
			local suivante = liste[e.vapeurN + 1]
			if suivante and tau >= suivante[1] then
				e.vapeurN = e.vapeurN + 1
				bouffee(e, suivante[2], t)
			end
		end
	end
	e.frappe = frappe
	if e.hotes and e.poignee.dernier then
		-- la bouffée quitte la cheminée peu à peu : d'abord portée par le couteau, puis laissée sur place
		local ici, camera = e.poignee.dernier * e.cheminee, nil
		local pas = ici - (e.ici or ici)
		for _, h in ipairs(e.hotes) do
			if t < h.fin then
				camera = camera or workspace.CurrentCamera
				local part = 1 - (t - h.ne) / PORTEE_T
				if part > 0 then
					local suite = h.pos + pas * part
					if libre(suite, h.vers, h.x, focale(camera)) then h.pos = suite end -- (sinon elle reste où elle est)
				end
				h.p.CFrame = camera.CFrame * (h.sens + h.pos * e.ech)
			end
		end
		e.ici = ici
	end

	-- LE FOYER
	e.feu = rejoint(e.feu, n, n > e.feu and 0.08 or 0.35, 0.6, dt)
	e.souffle = e.souffle * math.exp(-dt / 0.12)
	if e.foyer then
		local f = math.min(5, e.feu + 0.9 * e.souffle)
		local i = math.min(4, math.floor(f))
		local c = FEU[i]:Lerp(FEU[i + 1], f - i)
		-- à pleine puissance il respire, une fois par tour de roue : 20 % en dessous de sa couleur au plus, jamais au-dessus (elle blanchirait)
		local k = 1 - math.clamp(e.feu - 4, 0, 1) * (1 - 0.6 * e.souffle) * 0.10 * (1 - math.cos(math.rad(e.angle)))
		local r, v, b = math.floor(c.R * k * 255 + 0.5), math.floor(c.G * k * 255 + 0.5), math.floor(c.B * k * 255 + 0.5)
		if r ~= e.r or v ~= e.v or b ~= e.b then
			e.r, e.v, e.b = r, v, b
			if e.chassis then -- (par pas de 0,05 : on n'y touche presque jamais)
				local x = math.floor((REFLET[i] + (REFLET[i + 1] - REFLET[i]) * (f - i)) * 20 + 0.5) / 20
				if x ~= e.reflet then
					e.reflet = x
					e.chassis.EmissiveStrength = x
				end
			end
			e.foyer.Color = Color3.new(r / 255, v / 255, b / 255) -- (new, pas fromRGB : la teinte est déjà celle de la couleur du skin)
		end
	end
	return nil
end
function M.kill(info, rang) info.killRang = tonumber(rang) or 1 end
-- la vue s'en va (mort, rangement, autre arme) : plus une bouffée ; les pièces partent avec elle
function M.nettoyer(info)
	if info.train then
		effacer(info.train)
		info.train.reste = 0
	end
end

-- GESTES : moments de 0 à 1 (coups et `vapeur` : secondes) ; pièces : degrés

M.GESTES = {
	-- SORTIE (0,85 s, on frappe dès 0,16 s), « le levier d'aiguillage » : la main monte, pointe en l'air ; la lame bascule de tout son poids et tape
	-- (0,36), la main s'enfonce, un rebond ; les roues font un tour et s'arrêtent (0,62).
	sortieLastTrain = {
		duree = 0.85,
		sons = { { 0, "lastTrainSortie" } },
		vapeur = { { 0.38, 2 } }, -- (secondes, taille)
		pieces = {
			Paume = { { 0, -40, "doux" }, { 0.1529, -52, "lent" }, { 0.4235, 7, "vif" }, { 0.5224, -4, "doux" }, { 0.6588, 0 } },
			RoueA = { { 0, 0, "lin" }, { 0.1882, 0, "vif" }, { 0.7294, 360 } },
		},
		droite = {
			{ 0, 0.6, -1.85, 0.2, 0.1, 0, 0 },
			{ 0.0294, 0.597, -1.797, 0.198, 0.097, 0, 0.003 },
			{ 0.0588, 0.589, -1.644, 0.189, 0.091, 0, 0.005 },
			{ 0.0882, 0.58, -1.404, 0.173, 0.081, 0, 0.001 },
			{ 0.1176, 0.572, -1.113, 0.149, 0.07, 0, -0.012 },
			{ 0.1471, 0.565, -0.822, 0.122, 0.059, 0, -0.03 },
			{ 0.1765, 0.555, -0.594, 0.097, 0.05, 0, -0.047 },
			{ 0.2059, 0.537, -0.462, 0.075, 0.042, 0, -0.059 },
			{ 0.2353, 0.512, -0.404, 0.057, 0.034, 0, -0.064 },
			{ 0.2647, 0.474, -0.386, 0.041, 0.027, 0, -0.062 },
			{ 0.2941, 0.421, -0.366, 0.027, 0.02, 0, -0.054 },
			{ 0.3235, 0.341, -0.303, 0.014, 0.014, 0, -0.041 },
			{ 0.3529, 0.233, -0.195, 0.001, 0.008, 0, -0.024 },
			{ 0.3824, 0.115, -0.072, -0.01, 0.003, 0, -0.011 },
			{ 0.4118, 0.01, 0.025, -0.017, 0, 0, -0.006 },
			{ 0.4412, -0.042, 0.001, 0.014, 0, 0, 0.003 },
			{ 0.4706, -0.054, -0.096, 0.048, 0, 0, 0.009 },
			{ 0.5, -0.05, -0.134, 0.052, 0, 0, 0.014 },
			{ 0.5294, -0.037, -0.126, 0.038, 0, 0, 0.014 },
			{ 0.5588, -0.022, -0.097, 0.019, 0, 0, 0.011 },
			{ 0.5882, -0.009, -0.06, 0.003, 0, 0, 0.007 },
			{ 0.6176, 0, -0.025, -0.005, 0, 0, 0.002 },
			{ 0.6471, 0.002, -0.003, -0.004, 0, 0, 0 },
			{ 0.6765, 0.001, 0.001, -0.001, 0, 0, 0 },
			{ 0.7059, 0, 0, 0, 0, 0, 0 },
			{ 0.7353, 0, 0, 0, 0, 0, 0 },
			{ 0.7647, 0, 0, 0, 0, 0, 0 },
			{ 0.7941, 0, 0, 0, 0, 0, 0 },
			{ 0.8235, 0, 0, 0, 0, 0, 0 },
			{ 0.8529, 0, 0, 0, 0, 0, 0 },
			{ 0.8824, 0, 0, 0, 0, 0, 0 },
			{ 0.9118, 0, 0, 0, 0, 0, 0 },
			{ 0.9412, 0, 0, 0, 0, 0, 0 },
			{ 0.9706, 0, 0, 0, 0, 0, 0 },
			{ 1, 0, 0, 0, 0, 0, 0 },
		},
	},
	-- INSPECTION (2,60 s), « LE DÉPART » : on approche trois kilos d'acier de l'œil, la lame se couche et montre son rail ; quatre bouffées de plus en
	-- plus serrées, un demi-tour de roue à chaque fois (0,50 0,78 1,00 1,16), et chaque bouffée tire le couteau vers sa pointe ; le frein (1,30),
	-- tout part en avant ; la lame se retourne, monte, retombe de tout son poids et tape (2,05) ; les roues finissent sur leur élan.
	inspectionLastTrain = {
		duree = 2.6,
		sons = { { 0, "lastTrainInspect" } },
		vapeur = { { 0.5, 2 }, { 0.78, 2 }, { 1, 2 }, { 1.16, 2 }, { 1.3, 3 } }, -- (secondes, taille)
		pieces = {
			Paume = { { 0, 0, "lent" }, { 0.0308, 2, "vif" }, { 0.0615, 4, "lent" }, { 0.1135, -2, "vif" }, { 0.1654, -8, "lin" }, { 0.1923, -8, "lent" }, { 0.1983, -8.8, "vif" }, { 0.2223, -12, "lent" }, { 0.2643, -9.82, "lin" }, { 0.2713, -9.09, "vif" }, { 0.2923, -8, "lin" }, { 0.3, -8, "lent" }, { 0.3046, -8.9, "vif" }, { 0.3231, -12.5, "lent" }, { 0.3554, -10.05, "lin" }, { 0.3608, -9.23, "vif" }, { 0.3769, -8, "lin" }, { 0.3846, -8, "lent" }, { 0.3881, -9, "vif" }, { 0.4019, -13, "lent" }, { 0.4262, -10.27, "lin" }, { 0.4302, -9.36, "vif" }, { 0.4423, -8, "lin" }, { 0.4462, -8, "lent" }, { 0.4494, -9.2, "vif" }, { 0.4623, -14, "lin" }, { 0.4635, -14, "lent" }, { 0.489, -7, "lin" }, { 0.5, -1, "vif" }, { 0.5242, -12, "doux" }, { 0.5577, -7, "lin" }, { 0.5615, -7, "lent" }, { 0.5808, -5, "vif" }, { 0.6, -3, "lent" }, { 0.6462, -11.8, "vif" }, { 0.7154, -25, "lent" }, { 0.7885, 7, "vif" }, { 0.8272, -4, "doux" }, { 0.8808, 0 } },
			Roulis = { { 0, 0, "lin" }, { 0.5769, 0, "lent" }, { 0.6254, 81, "vif" }, { 0.6846, 180, "lin" }, { 0.7, 180, "lent" }, { 0.7565, 294.55, "lin" }, { 0.7646, 327.27, "vif" }, { 0.7808, 360 } },
			RoueA = { { 0, 0, "lin" }, { 0.1923, 0, "vif" }, { 0.2923, 180, "lin" }, { 0.3, 180, "vif" }, { 0.3769, 360, "lin" }, { 0.3846, 360, "vif" }, { 0.4423, 540, "lin" }, { 0.4462, 540, "lin" }, { 0.5, 720, "lin" }, { 0.7885, 720, "vif" }, { 0.9308, 810 } },
		},
		droite = {
			{ 0, 0, 0, 0, 0, 0, 0 },
			{ 0.0096, 0, -0.007, 0, 0, 0, -0.001 },
			{ 0.0192, 0.002, -0.024, 0.001, 0.001, 0, -0.003 },
			{ 0.0288, 0.006, -0.049, 0.007, 0.004, 0, -0.004 },
			{ 0.0385, 0.012, -0.075, 0.02, 0.009, 0, -0.003 },
			{ 0.0481, 0.023, -0.096, 0.045, 0.018, 0, -0.001 },
			{ 0.0577, 0.04, -0.102, 0.087, 0.036, 0.003, 0.002 },
			{ 0.0673, 0.065, -0.086, 0.156, 0.071, 0.016, 0.005 },
			{ 0.0769, 0.098, -0.05, 0.251, 0.121, 0.035, 0.007 },
			{ 0.0865, 0.136, 0.004, 0.367, 0.181, 0.06, 0.008 },
			{ 0.0962, 0.179, 0.071, 0.499, 0.247, 0.089, 0.007 },
			{ 0.1058, 0.225, 0.145, 0.637, 0.317, 0.12, 0.005 },
			{ 0.1154, 0.27, 0.22, 0.775, 0.385, 0.151, 0.003 },
			{ 0.125, 0.313, 0.294, 0.905, 0.449, 0.18, 0.001 },
			{ 0.1346, 0.352, 0.36, 1.017, 0.504, 0.205, -0.002 },
			{ 0.1442, 0.386, 0.412, 1.107, 0.546, 0.224, -0.004 },
			{ 0.1538, 0.413, 0.445, 1.166, 0.573, 0.237, -0.006 },
			{ 0.1635, 0.43, 0.456, 1.188, 0.58, 0.24, -0.007 },
			{ 0.1731, 0.44, 0.454, 1.188, 0.58, 0.24, -0.006 },
			{ 0.1827, 0.446, 0.447, 1.178, 0.58, 0.24, -0.005 },
			{ 0.1923, 0.447, 0.439, 1.165, 0.58, 0.24, -0.002 },
			{ 0.2019, 0.42, 0.429, 1.157, 0.58, 0.24, 0.003 },
			{ 0.2115, 0.36, 0.433, 1.157, 0.58, 0.24, 0.006 },
			{ 0.2212, 0.303, 0.447, 1.16, 0.58, 0.24, 0.004 },
			{ 0.2308, 0.281, 0.458, 1.162, 0.58, 0.24, 0.001 },
			{ 0.2404, 0.28, 0.464, 1.164, 0.58, 0.24, -0.002 },
			{ 0.25, 0.297, 0.466, 1.164, 0.58, 0.24, -0.004 },
			{ 0.2596, 0.327, 0.463, 1.163, 0.58, 0.24, -0.004 },
			{ 0.2692, 0.363, 0.458, 1.16, 0.58, 0.24, -0.004 },
			{ 0.2788, 0.4, 0.45, 1.156, 0.58, 0.24, -0.002 },
			{ 0.2885, 0.43, 0.442, 1.153, 0.58, 0.24, 0 },
			{ 0.2981, 0.449, 0.435, 1.15, 0.58, 0.24, 0.002 },
			{ 0.3077, 0.424, 0.428, 1.152, 0.58, 0.24, 0.006 },
			{ 0.3173, 0.337, 0.439, 1.161, 0.58, 0.24, 0.009 },
			{ 0.3269, 0.278, 0.459, 1.167, 0.58, 0.24, 0.004 },
			{ 0.3365, 0.265, 0.472, 1.168, 0.58, 0.24, -0.001 },
			{ 0.3462, 0.278, 0.479, 1.167, 0.58, 0.24, -0.004 },
			{ 0.3558, 0.314, 0.479, 1.163, 0.58, 0.24, -0.006 },
			{ 0.3654, 0.361, 0.473, 1.158, 0.58, 0.24, -0.006 },
			{ 0.375, 0.408, 0.46, 1.153, 0.58, 0.24, -0.003 },
			{ 0.3846, 0.439, 0.448, 1.15, 0.58, 0.24, 0.001 },
			{ 0.3942, 0.366, 0.438, 1.156, 0.58, 0.24, 0.009 },
			{ 0.4038, 0.266, 0.456, 1.165, 0.58, 0.24, 0.009 },
			{ 0.4135, 0.256, 0.472, 1.166, 0.58, 0.24, 0.003 },
			{ 0.4231, 0.287, 0.484, 1.163, 0.58, 0.24, -0.003 },
			{ 0.4327, 0.343, 0.487, 1.158, 0.58, 0.24, -0.006 },
			{ 0.4423, 0.399, 0.477, 1.154, 0.58, 0.24, -0.005 },
			{ 0.4519, 0.388, 0.457, 1.155, 0.58, 0.24, 0.004 },
			{ 0.4615, 0.248, 0.462, 1.165, 0.58, 0.24, 0.01 },
			{ 0.4712, 0.148, 0.48, 1.168, 0.577, 0.24, 0.007 },
			{ 0.4808, 0.07, 0.499, 1.17, 0.568, 0.24, 0.006 },
			{ 0.4904, 0.016, 0.512, 1.172, 0.556, 0.24, 0.006 },
			{ 0.5, -0.012, 0.507, 1.171, 0.544, 0.24, 0.009 },
			{ 0.5096, -0.002, 0.449, 1.171, 0.535, 0.24, 0.023 },
			{ 0.5192, 0.047, 0.428, 1.17, 0.531, 0.24, 0.024 },
			{ 0.5288, 0.131, 0.435, 1.168, 0.527, 0.24, 0.016 },
			{ 0.5385, 0.235, 0.45, 1.165, 0.521, 0.24, 0.006 },
			{ 0.5481, 0.34, 0.456, 1.161, 0.511, 0.24, -0.002 },
			{ 0.5577, 0.426, 0.448, 1.154, 0.491, 0.24, -0.004 },
			{ 0.5673, 0.473, 0.431, 1.146, 0.459, 0.235, -0.002 },
			{ 0.5769, 0.497, 0.411, 1.135, 0.411, 0.207, 0 },
			{ 0.5865, 0.502, 0.392, 1.118, 0.356, 0.167, 0 },
			{ 0.5962, 0.497, 0.373, 1.098, 0.3, 0.126, 0.001 },
			{ 0.6058, 0.487, 0.361, 1.075, 0.251, 0.095, 0.003 },
			{ 0.6154, 0.477, 0.355, 1.054, 0.206, 0.073, 0.004 },
			{ 0.625, 0.469, 0.353, 1.038, 0.162, 0.054, 0.005 },
			{ 0.6346, 0.464, 0.354, 1.027, 0.119, 0.038, 0.004 },
			{ 0.6442, 0.462, 0.356, 1.019, 0.079, 0.025, 0.004 },
			{ 0.6538, 0.461, 0.36, 1.011, 0.042, 0.016, 0.003 },
			{ 0.6635, 0.461, 0.367, 1, 0.009, 0.008, 0.001 },
			{ 0.6731, 0.461, 0.374, 0.986, -0.02, 0.004, -0.001 },
			{ 0.6827, 0.461, 0.379, 0.969, -0.043, 0.001, -0.003 },
			{ 0.6923, 0.461, 0.382, 0.948, -0.06, 0, -0.003 },
			{ 0.7019, 0.46, 0.385, 0.928, -0.071, 0, -0.003 },
			{ 0.7115, 0.458, 0.391, 0.91, -0.078, 0, -0.002 },
			{ 0.7212, 0.45, 0.396, 0.878, -0.08, 0, -0.002 },
			{ 0.7308, 0.427, 0.393, 0.814, -0.077, 0, -0.003 },
			{ 0.7404, 0.38, 0.372, 0.703, -0.066, 0, -0.006 },
			{ 0.75, 0.311, 0.333, 0.556, -0.05, 0, -0.009 },
			{ 0.7596, 0.229, 0.278, 0.391, -0.033, 0, -0.01 },
			{ 0.7692, 0.142, 0.21, 0.227, -0.017, 0, -0.01 },
			{ 0.7788, 0.061, 0.134, 0.088, -0.005, 0, -0.009 },
			{ 0.7885, 0, 0.053, 0.003, 0, 0, -0.007 },
			{ 0.7981, -0.026, -0.081, -0.003, 0, 0, 0.009 },
			{ 0.8077, -0.04, -0.182, 0.001, 0, 0, 0.022 },
			{ 0.8173, -0.04, -0.207, 0.002, 0, 0, 0.028 },
			{ 0.8269, -0.034, -0.192, 0.001, 0, 0, 0.026 },
			{ 0.8365, -0.026, -0.156, 0, 0, 0, 0.019 },
			{ 0.8462, -0.017, -0.113, -0.002, 0, 0, 0.012 },
			{ 0.8558, -0.01, -0.071, -0.002, 0, 0, 0.006 },
			{ 0.8654, -0.004, -0.036, -0.001, 0, 0, 0.001 },
			{ 0.875, 0, -0.011, 0.001, 0, 0, -0.002 },
			{ 0.8846, 0.003, 0.004, 0.003, 0, 0, -0.002 },
			{ 0.8942, 0.003, 0.01, 0.004, 0, 0, -0.003 },
			{ 0.9038, 0.003, 0.008, 0.003, 0, 0, -0.002 },
			{ 0.9135, 0.001, 0.005, 0.002, 0, 0, -0.001 },
			{ 0.9231, 0, 0.002, 0.001, 0, 0, -0.001 },
			{ 0.9327, 0, 0, 0, 0, 0, 0 },
			{ 0.9423, -0.001, -0.001, 0, 0, 0, 0 },
			{ 0.9519, 0, -0.001, 0, 0, 0, 0 },
			{ 0.9615, 0, -0.001, 0, 0, 0, 0 },
			{ 0.9712, 0, 0, 0, 0, 0, 0 },
			{ 0.9808, 0, 0, 0, 0, 0, 0 },
			{ 0.9904, 0, 0, 0, 0, 0, 0 },
			{ 1, 0, 0, 0, 0, 0, 0 },
		},
	},
	-- ATTENTE A (1,40 s) : la main soupèse le couteau ; les roues reculent d'un quart de tour, puis reviennent.
	attenteLastTrainA = {
		duree = 1.4,
		pieces = {
			Paume = { { 0, 0, "lent" }, { 0.1429, 3, "vif" }, { 0.2857, 6, "lent" }, { 0.4214, 0.5, "vif" }, { 0.5571, -5, "lent" }, { 0.66, -1.1, "vif" }, { 0.7286, 1.5, "lent" }, { 0.8071, 0.75, "vif" }, { 0.8857, 0 } },
			RoueA = { { 0.0429, 0, "lent" }, { 0.1857, -45, "vif" }, { 0.3286, -90, "lin" }, { 0.3571, -90, "lent" }, { 0.5171, -54, "vif" }, { 0.7571, 0 } },
		},
		droite = {
			{ 0, 0, 0, 0, 0, 0, 0 },
			{ 0.0179, 0, -0.001, 0, 0, 0, 0 },
			{ 0.0357, 0.001, -0.003, 0, 0, 0, -0.001 },
			{ 0.0536, 0.002, -0.008, 0.001, 0, 0, -0.001 },
			{ 0.0714, 0.003, -0.015, 0.001, 0, 0, -0.001 },
			{ 0.0893, 0.005, -0.023, 0.003, 0, 0, -0.001 },
			{ 0.1071, 0.006, -0.033, 0.004, 0, 0, -0.001 },
			{ 0.125, 0.009, -0.043, 0.006, 0, 0, -0.001 },
			{ 0.1429, 0.011, -0.054, 0.008, 0, 0, -0.001 },
			{ 0.1607, 0.013, -0.066, 0.01, 0, 0, -0.001 },
			{ 0.1786, 0.015, -0.077, 0.013, 0, 0, 0 },
			{ 0.1964, 0.017, -0.087, 0.015, 0, 0, 0 },
			{ 0.2143, 0.019, -0.096, 0.018, 0, 0, 0.001 },
			{ 0.2321, 0.02, -0.102, 0.02, 0, 0, 0.001 },
			{ 0.25, 0.021, -0.105, 0.022, 0, 0, 0.002 },
			{ 0.2679, 0.021, -0.106, 0.023, 0, 0, 0.002 },
			{ 0.2857, 0.021, -0.102, 0.024, 0.002, 0, 0.002 },
			{ 0.3036, 0.021, -0.093, 0.025, 0.004, 0, 0.002 },
			{ 0.3214, 0.02, -0.082, 0.026, 0.007, 0, 0.003 },
			{ 0.3393, 0.02, -0.067, 0.027, 0.011, 0, 0.003 },
			{ 0.3571, 0.019, -0.05, 0.028, 0.015, 0, 0.002 },
			{ 0.375, 0.018, -0.032, 0.029, 0.02, 0, 0.002 },
			{ 0.3929, 0.017, -0.012, 0.03, 0.025, 0, 0.002 },
			{ 0.4107, 0.016, 0.008, 0.03, 0.03, 0, 0.002 },
			{ 0.4286, 0.015, 0.027, 0.031, 0.035, 0, 0.001 },
			{ 0.4464, 0.014, 0.046, 0.03, 0.039, 0, 0.001 },
			{ 0.4643, 0.013, 0.064, 0.029, 0.043, 0, 0 },
			{ 0.4821, 0.011, 0.08, 0.028, 0.046, 0, -0.001 },
			{ 0.5, 0.01, 0.092, 0.027, 0.048, 0, -0.002 },
			{ 0.5179, 0.009, 0.099, 0.027, 0.05, 0, -0.003 },
			{ 0.5357, 0.009, 0.101, 0.026, 0.05, 0, -0.003 },
			{ 0.5536, 0.008, 0.098, 0.025, 0.048, 0, -0.004 },
			{ 0.5714, 0.007, 0.09, 0.024, 0.044, 0, -0.004 },
			{ 0.5893, 0.006, 0.078, 0.021, 0.039, 0, -0.004 },
			{ 0.6071, 0.005, 0.063, 0.018, 0.033, 0, -0.003 },
			{ 0.625, 0.004, 0.046, 0.014, 0.026, 0, -0.003 },
			{ 0.6429, 0.003, 0.028, 0.01, 0.02, 0, -0.002 },
			{ 0.6607, 0.001, 0.012, 0.005, 0.013, 0, -0.002 },
			{ 0.6786, 0, -0.004, 0.002, 0.008, 0, -0.001 },
			{ 0.6964, 0, -0.019, 0.001, 0.003, 0, 0.001 },
			{ 0.7143, 0, -0.031, 0.001, 0.001, 0, 0.002 },
			{ 0.7321, 0, -0.037, 0.002, 0, 0, 0.003 },
			{ 0.75, 0.001, -0.038, 0.003, 0, 0, 0.004 },
			{ 0.7679, 0.001, -0.035, 0.004, 0, 0, 0.004 },
			{ 0.7857, 0.001, -0.03, 0.003, 0, 0, 0.003 },
			{ 0.8036, 0.001, -0.023, 0.003, 0, 0, 0.002 },
			{ 0.8214, 0.001, -0.016, 0.002, 0, 0, 0.001 },
			{ 0.8393, 0, -0.009, 0.001, 0, 0, 0 },
			{ 0.8571, 0, -0.003, 0, 0, 0, 0 },
			{ 0.875, 0, 0.002, -0.001, 0, 0, -0.001 },
			{ 0.8929, 0, 0.005, -0.002, 0, 0, -0.001 },
			{ 0.9107, 0, 0.005, -0.002, 0, 0, -0.001 },
			{ 0.9286, 0, 0.003, -0.001, 0, 0, -0.001 },
			{ 0.9464, 0, 0.002, -0.001, 0, 0, 0 },
			{ 0.9643, 0, 0, 0, 0, 0, 0 },
			{ 0.9821, 0, 0, 0, 0, 0, 0 },
			{ 1, 0, 0, 0, 0, 0, 0 },
		},
	},
	-- ATTENTE B (1,20 s) : la pression s'échappe, une petite bouffée (0,40) ; la lame tremble.
	attenteLastTrainB = {
		duree = 1.2,
		sons = { { 0.4, "lastTrainTchouf", 0.6 } },
		vapeur = { { 0.4, 1 } }, -- (secondes, taille)
		pieces = {
			Paume = { { 0, 0, "lin" }, { 0.3333, 0, "vif" }, { 0.3458, 1.5, "doux" }, { 0.3742, -1.03, "doux" }, { 0.4025, 1.07, "doux" }, { 0.4308, -0.69, "doux" }, { 0.4592, 0.64, "doux" }, { 0.4875, -0.34, "doux" }, { 0.55, 0 } },
		},
		droite = {
			{ 0, 0, 0, 0, 0, 0, 0 },
			{ 0.0208, 0, 0, 0, 0, 0, 0 },
			{ 0.0417, 0, -0.002, 0, 0, 0, 0 },
			{ 0.0625, 0, -0.004, 0, 0, 0, 0 },
			{ 0.0833, 0, -0.007, 0, 0, 0, 0 },
			{ 0.1042, 0, -0.011, 0, 0, 0, 0 },
			{ 0.125, 0, -0.015, 0, 0, 0, 0 },
			{ 0.1458, 0, -0.019, 0, 0, 0, 0 },
			{ 0.1667, 0, -0.022, 0, 0, 0, 0 },
			{ 0.1875, 0, -0.026, 0, 0, 0, 0 },
			{ 0.2083, 0, -0.028, 0, 0, 0, 0 },
			{ 0.2292, 0, -0.03, 0, 0, 0, 0 },
			{ 0.25, 0, -0.031, 0, 0, 0, 0 },
			{ 0.2708, 0.001, -0.027, 0.001, 0.002, 0, 0 },
			{ 0.2917, 0.002, -0.016, 0.003, 0.006, 0, 0.001 },
			{ 0.3125, 0.005, 0, 0.005, 0.011, 0, 0.001 },
			{ 0.3333, 0.008, 0.017, 0.007, 0.016, 0, 0 },
			{ 0.3542, 0.01, 0.03, 0.009, 0.019, 0, -0.001 },
			{ 0.375, 0.012, 0.027, 0.014, 0.02, 0, 0.001 },
			{ 0.3958, 0.01, 0.037, 0.008, 0.019, 0, -0.002 },
			{ 0.4167, 0.01, 0.03, 0.01, 0.019, 0, -0.001 },
			{ 0.4375, 0.009, 0.025, 0.01, 0.017, 0, 0 },
			{ 0.4583, 0.007, 0.026, 0.006, 0.016, 0, -0.001 },
			{ 0.4792, 0.007, 0.019, 0.008, 0.014, 0, 0.001 },
			{ 0.5, 0.006, 0.016, 0.006, 0.012, 0, 0 },
			{ 0.5208, 0.005, 0.015, 0.004, 0.01, 0, 0 },
			{ 0.5417, 0.004, 0.012, 0.003, 0.008, 0, 0 },
			{ 0.5625, 0.003, 0.009, 0.003, 0.006, 0, 0 },
			{ 0.5833, 0.002, 0.006, 0.002, 0.004, 0, 0 },
			{ 0.6042, 0.001, 0.003, 0.001, 0.002, 0, 0 },
			{ 0.625, 0, 0.001, 0.001, 0.001, 0, 0 },
			{ 0.6458, 0, 0, 0, 0, 0, 0 },
			{ 0.6667, 0, 0, 0, 0, 0, 0 },
			{ 0.6875, 0, 0, 0, 0, 0, 0 },
			{ 0.7083, 0, 0, 0, 0, 0, 0 },
			{ 0.7292, 0, 0, 0, 0, 0, 0 },
			{ 0.75, 0, 0, 0, 0, 0, 0 },
			{ 0.7708, 0, 0, 0, 0, 0, 0 },
			{ 0.7917, 0, 0, 0, 0, 0, 0 },
			{ 0.8125, 0, 0, 0, 0, 0, 0 },
			{ 0.8333, 0, 0, 0, 0, 0, 0 },
			{ 0.8542, 0, 0, 0, 0, 0, 0 },
			{ 0.875, 0, 0, 0, 0, 0, 0 },
			{ 0.8958, 0, 0, 0, 0, 0, 0 },
			{ 0.9167, 0, 0, 0, 0, 0, 0 },
			{ 0.9375, 0, 0, 0, 0, 0, 0 },
			{ 0.9583, 0, 0, 0, 0, 0, 0 },
			{ 0.9792, 0, 0, 0, 0, 0, 0 },
			{ 1, 0, 0, 0, 0, 0, 0 },
		},
	},
	-- COUP 1 : le demi-tour (le tranchant doit mener la coupe) se fait dans l'image du clic, celle où le couteau saute de sa place au bord de
	-- l'écran : on ne le voit jamais. Il se défait hors de l'écran. Au retour la pointe arrive haute et retombe (0,70).
	coupLastTrain1 = {
		sons = { { 0.187, "lastTrainSwish1", 1, 1 } },
		roule = { { 0, 180, "lin" }, { 0.27, 180, "doux" }, { 0.45, 0 } },
		flip = { { 0, 0, "lin" }, { 0.24, 0, "lent" }, { 0.34, -13, "vif" }, { 0.44, -26, "lin" }, { 0.55, -26, "lent" }, { 0.7, 4, "vif" }, { 0.735, -2, "doux" }, { 0.78, 0 } },
		pieces = {
		},
	},
	-- COUP 2 : le tranchant, déjà en bas, mène de lui-même. Au retour, un demi-tour de roue et une bouffée (0,56).
	coupLastTrain2 = {
		sons = { { 0.189, "lastTrainSwish2", 1, 1 }, { 0.56, "lastTrainTchouf", 1, 1 } },
		vapeur = { { 0.56, 2 } }, -- (secondes, taille)
		flip = { { 0, 0, "lin" }, { 0.5, 0, "lent" }, { 0.53, 2.5, "vif" }, { 0.56, 5, "lent" }, { 0.625, 1, "vif" }, { 0.69, -3, "lent" }, { 0.73, -1.5, "vif" }, { 0.77, 0 } },
		pieces = {
			RoueA = { { 0, 0, "lin" }, { 0.56, 0, "vif" }, { 0.76, 180 } },
		},
	},
	-- LA COUPE (0,30 s après le kill) : rien ne bouge pendant le trajet. Les roues tournent déjà (le coup de fouet du kill) et les bouffées du kill
	-- sortent au retour : tout ça est dans l'état vivant (M.offsets).
	coupeLastTrain = {
		flip = { { 0, 0, "lin" }, { 0.5, 0, "lent" }, { 0.55, -4, "vif" }, { 0.6, -8, "lent" }, { 0.696, -0.67, "lin" }, { 0.72, 3, "vif" }, { 0.76, 0 } },
		pieces = {
		},
	},
}

return M
