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
	lastTrainSortie = { id = "rbxassetid://0", volume = 0.59, fondu = 0 }, -- LT_Sortie.wav
	lastTrainInspect = { id = "rbxassetid://0", volume = 0.51, fondu = 0 }, -- LT_Inspect.wav
	lastTrainSwish1 = { id = "rbxassetid://0", volume = 0.70, fondu = 0 }, -- LT_Swish_1.wav
	lastTrainSwish2 = { id = "rbxassetid://0", volume = 0.59, fondu = 0 }, -- LT_Swish_2.wav
	lastTrainTchouf = { volume = 0.28, fondu = 0, hasard = true, ids = { -- une bouffée au hasard (retour du coup 2, attente B)
		"rbxassetid://0", -- LT_Tchouf_1.wav
		"rbxassetid://0", -- LT_Tchouf_2.wav
		"rbxassetid://0", -- LT_Tchouf_3.wav
	} },
	lastTrainKill1 = { id = "rbxassetid://0", volume = 0.85, fondu = 0 }, -- LT_Kill_1.wav
	lastTrainKill2 = { id = "rbxassetid://0", volume = 0.85, fondu = 0 }, -- LT_Kill_2.wav
	lastTrainKill3 = { id = "rbxassetid://0", volume = 0.85, fondu = 0 }, -- LT_Kill_3.wav
	lastTrainKill4 = { id = "rbxassetid://0", volume = 0.85, fondu = 0 }, -- LT_Kill_4.wav
	lastTrainKill5 = { id = "rbxassetid://0", volume = 0.85, fondu = 0 }, -- LT_Kill_5.wav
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
