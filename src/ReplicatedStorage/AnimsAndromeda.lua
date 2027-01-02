--[[
	SIX SHOTS — LES GESTES ET L'ÉTAT VIVANT D'« ANDROMEDA » (karambit MYTHIC, id K_Andromeda, 2027-01-02). ModuleScript « AnimsAndromeda » dans
	ReplicatedStorage, lu par Couteaux (fiche M.FICHES.Andromeda). Mode d'emploi : docs/couteaux/AJOUTER_UN_COUTEAU.md.

	FICHIER ÉCRIT PAR UN SCRIPT : blender/skins_v2/andromeda/gestes/gestes.py (les figures : choregraphie.py ; cette tête, l'état vivant compris :
	entete.lua). Pour changer un geste : modifier choregraphie.py, relancer gestes.py, regarder avec apercu.py. Ne pas retoucher les nombres ici.

	LES GESTES : la sortie, l'inspection et les deux coups sont RELEVÉS image par image sur la référence du user (place de l'anneau, axes du couteau),
	puis portés à notre main. Six articulations font bouger tout le couteau autour du centre de l'ANNEAU : trois glissières (AnneauX, Y, Z), puis
	Couche, Penche et Tour (le tour autour du doigt). 0 partout = la tenue du modèle. Dans les coups 1 et 2, le couteau est vissé à la main : tout est
	dans la piste de la main, et leur départ est une COUPE FRANCHE (coup 1, coupe) comme dans la référence.

	L'ÉTAT VIVANT (M.offsets, à chaque image ; M.kill) : le ciel s'allume avec la série de kills de la partie (0 à 5).
	  1 : le noyau ; 2 et 3 : les bras de la galaxie ; 4 : la constellation du manche ; 5 : tout tourne (la galaxie lentement, la planète file).
	  LA PLANÈTE et LE SECOND ANNEAU tournent toujours : leur angle s'accumule et ne revient jamais à zéro (les pistes `Planete` s'y ajoutent).
	  LA GALAXIE ne tourne qu'à 5 kills : au repos, sa peinture se raccorde exactement à celle de la lame ; quand la série retombe, elle finit son tour.
	  LES ÉTOILES : pendant les tours, la pointe sème une traînée. Vingt-six petites pièces, fabriquées avec la vue et toujours réutilisées ; hors d'un
	    tour, rien n'est calculé. Jamais à moins de 110 px du réticule (à 1080p).
]]
local M = {}

local RS = game:GetService("ReplicatedStorage")
local Color3 = require(RS:WaitForChild("CouleursSkins")).pour(script) -- (couleurs à 10 Robux : voir CouleursSkins)

M.SORTIE = "sortieAndromeda"
M.INSPECTIONS = { "inspectionAndromeda" }
M.ATTENTES = { "attenteAndromedaA", "attenteAndromedaB" }
M.COUPS = { "coupAndromeda1", "coupAndromeda2", "coupeAndromeda" }
M.SWISH = { "andromedaSwish1", "andromedaSwish2" }

-- SONS (audio/skins_v2/andromeda/, volumes : SONS.md) : l'id est celui du fichier nommé à droite (gestes.py reprend les ids déjà posés dans src). Un son
-- par geste, contacts compris, aux instants de contacts.json
M.SONS = {
	andromedaSortie = { id = "rbxassetid://120699093302789", volume = 0.60, fondu = 0 }, -- KA_Sortie.wav
	andromedaInspect = { id = "rbxassetid://95563819328269", volume = 0.62, fondu = 0 }, -- KA_Inspect.wav
	andromedaAttenteA = { id = "rbxassetid://72282907384296", volume = 0.11, fondu = 0 }, -- KA_Attente_A.wav
	andromedaAttenteB = { id = "rbxassetid://71895194108204", volume = 0.17, fondu = 0 }, -- KA_Attente_B.wav
	andromedaSwish1 = { id = "rbxassetid://96020625689611", volume = 0.76, fondu = 0 }, -- KA_Swish_1.wav
	andromedaSwish2 = { id = "rbxassetid://112411897904113", volume = 0.81, fondu = 0 }, -- KA_Swish_2.wav
	andromedaTour = { id = "rbxassetid://97965109940461", volume = 0.43, fondu = 0 }, -- KA_Tour.wav
	andromedaKill1 = { id = "rbxassetid://74539435488781", volume = 0.85, fondu = 0 }, -- KA_Kill_1.wav
	andromedaKill2 = { id = "rbxassetid://80354942245067", volume = 0.85, fondu = 0 }, -- KA_Kill_2.wav
	andromedaKill3 = { id = "rbxassetid://92445292822346", volume = 0.85, fondu = 0 }, -- KA_Kill_3.wav
	andromedaKill4 = { id = "rbxassetid://93026974604640", volume = 0.85, fondu = 0 }, -- KA_Kill_4.wav
	andromedaKill5 = { id = "rbxassetid://138861139083056", volume = 0.85, fondu = 0 }, -- KA_Kill_5.wav
}
-- signature par-dessus le son de kill commun des couteaux : une note de plus à chaque kill de la série
function M.sonKill(rang)
	return "andromedaKill" .. math.clamp(math.floor(tonumber(rang) or 1), 1, 5), 1, 1
end

-- parents d'abord. Axes = attributs de l'outil (Marqueur_AxeAnneau, AxeGalaxie, AxeOrbite, AxePlanete)
M.ARTICULATIONS = {
	{ nom = "AnneauX", type = "glisse", direction = Vector3.xAxis, pieces = {} },
	{ nom = "AnneauY", parent = "AnneauX", type = "glisse", direction = Vector3.yAxis, pieces = {} },
	{ nom = "AnneauZ", parent = "AnneauY", type = "glisse", direction = Vector3.zAxis, pieces = {} },
	{ nom = "Couche", parent = "AnneauZ", type = "pivot", axe = "Anneau", direction = Vector3.new(0.17734, 0.81711, -0.54853), pieces = {} },
	{ nom = "Penche", parent = "Couche", type = "pivot", axe = "Anneau", direction = Vector3.new(-0.36604, 0.57214, 0.73394), pieces = {} },
	{ nom = "Tour", parent = "Penche", type = "pivot", axe = "Anneau", direction = Vector3.new(0.91355, 0.07063, 0.40056), pieces = { "Handle", "Teinte_Lame", "Corps_Manche", "Corps_Anneau", "Corps_Collier", "Corps_Constellation" } },
	{ nom = "Galaxie", parent = "Tour", type = "pivot", direction = Vector3.new(0.91355, 0.07063, 0.40056), pieces = { "Galaxie" } },
	{ nom = "Orbite", parent = "Tour", type = "pivot", direction = Vector3.new(0.89336, 0.37454, -0.24824), pieces = { "Anneau_Orbite" } },
	{ nom = "Planete", parent = "Tour", type = "pivot", direction = Vector3.new(0.89336, 0.37454, -0.24824), pieces = { "Planete" } },
}

---------------------------------------------------------------------------
-- L'ÉTAT VIVANT
---------------------------------------------------------------------------
-- série :           0  1     2     3     4     5 et plus
local PLANETE = { [0] = 26, 44, 62, 84, 110, 300 } -- degrés par seconde
local ORBITE = { [0] = -9, -12, -15, -18, -22, -60 } -- le second anneau tourne dans l'autre sens
local GALAXIE = 16 -- à 5 kills ; RETOUR : pour finir son tour quand la série retombe
local RETOUR = 110
-- force des cartes émissives (EmissiveStrength), pièce par pièce
local LUEURS = {
	Galaxie = { [0] = 0.10, 0.55, 0.85, 1.10, 1.15, 1.30 }, -- le noyau, puis les bras
	Teinte_Lame = { [0] = 0.05, 0.12, 0.45, 0.80, 0.85, 1.00 }, -- le reste de la voie lactée, dans la fenêtre
	Corps_Constellation = { [0] = 0, 0, 0, 0.10, 0.90, 1.10 }, -- les étoiles du manche
	Corps_Anneau = { [0] = 0, 0, 0, 0, 0.25, 0.80 }, -- le sillon de l'anneau
	Anneau_Orbite = { [0] = 0, 0, 0, 0, 0.20, 0.60 },
	Planete = { [0] = 0.15, 0.25, 0.35, 0.45, 0.60, 0.90 },
}
local ECLAT, ECLAT_T = 0.9, 0.35 -- au kill : toutes les lueurs montent d'autant, et le temps (s) pour retomber
local FOUET, TENUE = 900, 0.40 -- au kill : la planète file (degrés par seconde), et pendant combien de temps (s)
local FRAPPE = { 0.45, 0.45, 0.34 } -- (s depuis le début du coup 1, du coup 2, de la coupe) avant, le couteau frappe : aucune étoile

-- LES ÉTOILES. Longueurs en studs du couteau (anneau -> pointe = 3), réduites par l'échelle de la vue au moment de les poser
local ETOILES = 26
local VIE, VIE_POINT = 0.24, 0.40 -- (s) une étoile de la traînée, une étoile qui scintille sur le couteau
local ECART = { [0] = 0.42, 0.38, 0.34, 0.30, 0.26, 0.20 } -- une étoile tous les... sur le chemin de la pointe (plus espacées quand elle va vite : aucune n'est reprise avant de s'éteindre)
local TAILLE = { 0.115, 0.070, 0.090, 0.055 } -- trois tailles d'étoiles et une poussière, à tour de rôle
local TEINTES = { Color3.fromRGB(255, 226, 178), Color3.fromRGB(96, 168, 226), Color3.fromRGB(232, 118, 150), Color3.fromRGB(176, 206, 235) } -- noyau, bras, nébuleuse, étoile lointaine
local RETICULE = 110 -- px à 1080p : rien plus près
local POINTE = Vector3.new(-0.51821, -1.26305, 2.08339) -- le bout de la lame, repère de l'outil
local POINTS = { Vector3.new(0.83575, -0.43636, -0.83586), Vector3.new(0.62955, -0.68396, -0.36176), Vector3.new(-0.04065, 0.00894, 1.23924), Vector3.new(-0.32235, -0.43836, 1.79094) } -- deux étoiles sur l'anneau, une sur le collier, une sur la lame

local function courbe(nom, u) -- (= Couteaux.courbe)
	if nom == "lin" then return u end
	if nom == "vif" then return 1 - (1 - u) * (1 - u) end
	if nom == "lent" then return u * u end
	return u * u * (3 - 2 * u)
end
local function valeur(cles, p) -- (= Couteaux.valeur)
	if p <= cles[1][1] then return cles[1][2] end
	for i = 1, #cles - 1 do
		local a, b = cles[i], cles[i + 1]
		if p <= b[1] then return a[2] + (b[2] - a[2]) * courbe(a[3], (p - a[1]) / math.max(1e-4, b[1] - a[1])) end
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

local LOIN = CFrame.new(0, -500, 0)
local TOURNEE = CFrame.Angles(0.6, 0, math.rad(45)) -- (un petit cube posé sur la pointe : une étoile à quatre branches)
local function fabriquerEtoiles(e, vue)
	e.ech = e.poignee.p.Size.X / 0.25 -- (la poignée de l'outil fait 0,25 stud : l'échelle de la vue)
	e.etoiles, e.tour, e.vivantes = {}, 0, 0
	for i = 1, ETOILES do
		local p = Instance.new("Part")
		p.Name = "KA_Etoile"
		p.Material = Enum.Material.Neon
		p.Size = Vector3.new(0.05, 0.05, 0.05)
		p.Transparency = 1
		p.Anchored = true
		p.CanCollide = false
		p.CanQuery = false
		p.CanTouch = false
		p.CastShadow = false
		p.CFrame = LOIN
		p.Parent = vue.modele -- (part avec la vue)
		e.etoiles[i] = { p = p, ne = -9, vit = false }
	end
end
-- l'état d'une vue : fait une fois, à sa première image (jamais pendant un kill)
local TOUT -- (l'articulation qui porte tout le couteau)
local connues = {}
for _, a in ipairs(M.ARTICULATIONS) do
	if a.nom == "Tour" then TOUT = a end
	for _, n in ipairs(a.pieces) do connues[n] = true end
end
local function preparer(info, vue, etat, t)
	local n = niveau(etat)
	local e = { t = t, serie = tonumber(etat.serie) or 0, n = n, planete = 0, orbite = 0, galaxie = 0, vp = PLANETE[n], vo = ORBITE[n], vg = 0, eclat = 0,
		cartes = {}, poignee = info.pieces.Handle }
	info.ciel = e
	for nom, piece in pairs(info.pieces) do -- (une pièce que ce module ne connaîtrait pas suit le couteau au lieu de rester en l'air)
		if piece.role == "arme" and not connues[nom] then
			connues[nom] = true
			table.insert(TOUT.pieces, nom)
		end
	end
	for nom, forces in pairs(LUEURS) do
		local piece = info.pieces[nom]
		pcall(function()
			local a = piece.p:FindFirstChildOfClass("SurfaceAppearance")
			a.EmissiveStrength = forces[n] -- (en erreur : pas de carte, ou propriété refusée ; la pièce reste comme elle est)
			table.insert(e.cartes, { a = a, forces = forces, lue = forces[n], v = forces[n] })
		end)
	end
	if e.poignee and vue.modele then fabriquerEtoiles(e, vue) end
	return e
end

-- une étoile de plus : posée en c (repère caméra, avant l'échelle de la vue), ou accrochée au couteau en `point` (repère de l'outil)
local function semer(e, t, c, point, camera)
	if c.Z > -1 then return end
	local k = 540 / math.tan(math.rad(camera.FieldOfView / 2)) / -c.Z
	if math.sqrt(c.X * c.X + c.Y * c.Y) * k < RETICULE then return end
	e.tour = e.tour % ETOILES + 1
	local s = e.etoiles[e.tour]
	if not s.vit then e.vivantes = e.vivantes + 1 end
	s.ne, s.c, s.point, s.vit = t, c, point, true
	s.taille = (point and 0.10 or TAILLE[e.tour % 4 + 1]) * e.ech
	s.p.Color = TEINTES[(e.tour * 3) % 4 + 1]
end
local function eteindre(e)
	if not e.etoiles or e.vivantes == 0 then return end
	for _, s in ipairs(e.etoiles) do
		if s.vit then
			s.vit = false
			s.p.Transparency = 1
			s.p.CFrame = LOIN
		end
	end
	e.vivantes = 0
end

-- RELANCE (V, V, V...) : Couteaux ramène les pièces à leur nouvelle place en 0,08 s, trop court pour un couteau retourné. Quand une inspection
-- coupe un geste, les six articulations prennent 0,16 s si l'une part de loin. Les coups gardent leur coupe franche ou 0,08 s
local RELANCE = 0.16
local SIX = { "AnneauX", "AnneauY", "AnneauZ", "Couche", "Penche", "Tour" }
local estInspection = {}
for _, nom in ipairs(M.INSPECTIONS) do estInspection[nom] = true end

function M.offsets(info, vue, etat, t, valeurs)
	local e = info.ciel or preparer(info, vue, etat, t)
	local dt = math.clamp(t - e.t, 0, 0.1)
	e.t = t
	-- ce qui joue : un coup, un geste, ou rien (le même choix que Couteaux.offsets)
	local g, source, def, p, tau = etat.gesteRef, nil, nil, 0, 0
	local num = etat.coupNum or 1
	if etat.coupRef then
		source, def, tau = etat.coupRef, M.GESTES[M.COUPS[num]], etat.coupTemps or 0
		p = tau
	elseif g and not g.annuleA then
		source, def = g, g.def
		p = math.clamp((t - g.debut) / def.duree, 0, 1)
		tau = p * def.duree
	end
	local pistes = def and def.pieces
	if source ~= e.source then
		e.source, e.relance = source, nil
		e.lu = pistes and pistes.Planete and pistes.Planete[1][2] or 0
		e.pointe, e.chemin, e.scintille = nil, 0, 0
		if source and source == g and estInspection[g.nom] and info.depart
			and (math.abs(info.depart.Tour or 0) > 15 or math.abs(info.depart.Couche or 0) > 15) then
			e.relance = t
		end
		-- COUPE FRANCHE : au coup 1 et à la coupe, la main passe d'un coup hors de l'écran ; le couteau part avec elle
		if etat.coupRef and num ~= 2 then
			info.fondu = nil
			for _, nom in ipairs(SIX) do valeurs[nom] = pistes and pistes[nom] and valeur(pistes[nom], p) or 0 end
		end
	end
	if e.relance then
		local u = (t - e.relance) / RELANCE
		if u >= 1 then
			e.relance = nil
		else
			u = u * u * (3 - 2 * u)
			for _, nom in ipairs(SIX) do
				local depart = info.depart[nom] or 0
				valeurs[nom] = depart + ((pistes[nom] and valeur(pistes[nom], p) or 0) - depart) * u
			end
		end
	end

	-- LA SÉRIE
	local n = niveau(etat)
	local rang = tonumber(etat.serie) or 0
	if info.killRang or (rang > e.serie and t - (e.fouet or -9) > 1.5) then -- (la série monte un instant après M.kill : le même kill ne compte qu'une fois)
		e.fouet, e.eclat = t, 1
		info.killRang = nil
	end
	e.serie = rang

	-- CE QUI TOURNE
	local vif = e.fouet and t - e.fouet < TENUE
	e.vp = rejoint(e.vp, vif and FOUET or PLANETE[n], vif and 0.05 or 0.30, 60, dt)
	e.vo = rejoint(e.vo, ORBITE[n], 0.30, 20, dt)
	local avance = e.vp * dt
	if pistes and pistes.Planete then -- (le geste qui lui fait faire son tour : il s'ajoute, et un geste coupé la laisse où elle est)
		local lu = valeur(pistes.Planete, p)
		avance = avance + lu - e.lu
		e.lu = lu
	end
	e.planete = (e.planete + avance) % 360
	e.orbite = (e.orbite + e.vo * dt) % 360
	if n >= 5 then
		e.vg = rejoint(e.vg, GALAXIE, 0.5, 4, dt)
		e.galaxie = (e.galaxie + e.vg * dt) % 360
	elseif e.galaxie ~= 0 then
		e.vg = rejoint(e.vg, RETOUR, 0.4, 20, dt)
		e.galaxie = e.galaxie + math.min(e.vg, 12 + (360 - e.galaxie) * 3) * dt
		if e.galaxie >= 359.7 then e.galaxie, e.vg = 0, 0 end
	end
	valeurs.Planete, valeurs.Orbite, valeurs.Galaxie = e.planete, e.orbite, e.galaxie

	-- LES LUEURS (par pas de 0,05 : on n'y touche presque jamais)
	e.n = rejoint(e.n, n, n > e.n and 0.12 or 0.40, 0.5, dt)
	e.eclat = e.eclat > 0.01 and e.eclat * math.exp(-dt / ECLAT_T) or 0
	local i = math.min(4, math.floor(e.n))
	for _, c in ipairs(e.cartes) do
		local f = c.forces[i] + (c.forces[i + 1] - c.forces[i]) * (e.n - i)
		f = math.floor((f + ECLAT * e.eclat * math.min(1, f * 2)) * 20 + 0.5) / 20
		if f ~= c.lue then
			c.lue = f
			c.a.EmissiveStrength = f
		end
	end

	-- LES ÉTOILES
	if not e.etoiles then return nil end
	local place = e.poignee.dernier -- (celle de l'image d'avant : repère caméra, avant l'échelle de la vue)
	if etat.coupRef and tau < (FRAPPE[num] or 0.45) then
		eteindre(e)
		e.pointe = nil
		return nil
	end
	local camera
	if def and place then
		local dans = false
		for _, f in ipairs(def.etoiles or {}) do
			if tau >= f[1] and tau <= f[2] then dans = true break end
		end
		if dans then
			camera = workspace.CurrentCamera
			local c = place * POINTE
			if e.pointe then
				local d = c - e.pointe
				local long = d.Magnitude
				local ecart = math.max(ECART[n], long / math.max(dt, 0.004) * VIE / (ETOILES - 2))
				local x = ecart - e.chemin
				if long < 2.5 then
					while x <= long do
						semer(e, t, e.pointe + d * (x / long), nil, camera)
						x = x + ecart
					end
					e.chemin = math.max(0, ecart - (x - long))
				end
			end
			e.pointe = c
		else
			e.pointe, e.chemin = nil, 0
		end
		local s = def.scintille and def.scintille[e.scintille + 1] -- { seconde, numéro du point dans POINTS }
		if s and tau >= s[1] then
			e.scintille = e.scintille + 1
			camera = camera or workspace.CurrentCamera
			semer(e, t, place * POINTS[s[2]], POINTS[s[2]], camera)
		end
	end
	if e.vivantes > 0 then
		camera = camera or workspace.CurrentCamera
		for _, s in ipairs(e.etoiles) do
			if s.vit then
				local u = (t - s.ne) / (s.point and VIE_POINT or VIE)
				if u >= 1 then
					s.vit = false
					e.vivantes = e.vivantes - 1
					s.p.Transparency = 1
					s.p.CFrame = LOIN
				else
					local c = s.point and place and place * s.point or s.c
					local k = s.point and math.sin(u * math.pi) or (1 - u * u)
					local d = math.max(0.004, s.taille * k)
					s.p.Size = Vector3.new(d, d, d)
					s.p.Transparency = s.point and 0.1 or 0.1 + 0.6 * u
					s.p.CFrame = camera.CFrame * CFrame.new(c * e.ech) * TOURNEE
				end
			end
		end
	end
	return nil
end
function M.kill(info, rang) info.killRang = tonumber(rang) or 1 end
-- la vue s'en va (mort, rangement, autre arme) : plus une étoile ; les pièces partent avec elle
function M.nettoyer(info)
	if info.ciel then eteindre(info.ciel) end
end

-- GESTES : moments de 0 à 1 (coups, `etoiles` et `scintille` : secondes) ; AnneauX, Y, Z : studs ; Couche, Penche, Tour, Planete : degrés
-- piste d'un coup : { seconde, x, y, z, qx, qy, qz, qw } = la main depuis le repos (comme les pistes du Classic dans ArenaJeu)
local function piste(brut)
	local r = {}
	for _, l in ipairs(brut) do
		local cf = CFrame.new(l[2], l[3], l[4], l[5] or 0, l[6] or 0, l[7] or 0, l[8] or 1)
		table.insert(r, { t = l[1], arme = cf, main = cf })
	end
	return r
end

M.GESTES = {
	-- SORTIE (0,85 s, on frappe dès 0,16 s) : la main monte du bas à droite, le karambit pend à l'index ; il part derrière, passe par-dessus, retombe vers
	-- l'oeil (un tour complet autour du doigt), se couche derrière le poignet et se cale (0,52). Main au repos à 0,60 s.
	sortieAndromeda = {
		duree = 0.85,
		sons = { { 0, "andromedaSortie" } },
		etoiles = { { 0.1, 0.48 } },
		pieces = {
			AnneauX = { { 0, -0.54, "lin" }, { 0.0392, -0.644, "lin" }, { 0.049, -0.65, "lin" }, { 0.0686, -0.637, "lin" }, { 0.1078, -0.682, "lin" }, { 0.1569, -0.778, "lin" }, { 0.1961, -0.872, "lin" }, { 0.2157, -0.904, "lin" }, { 0.2353, -0.898, "lin" }, { 0.2549, -0.883, "lin" }, { 0.2843, -0.793, "lin" }, { 0.3039, -0.761, "lin" }, { 0.3235, -0.769, "lin" }, { 0.3431, -0.818, "lin" }, { 0.3529, -0.859, "lin" }, { 0.3627, -0.915, "lin" }, { 0.3824, -1.063, "lin" }, { 0.3922, -1.141, "lin" }, { 0.4118, -1.258, "lin" }, { 0.4216, -1.299, "lin" }, { 0.451, -1.395, "lin" }, { 0.4608, -1.407, "lin" }, { 0.4706, -1.379, "lin" }, { 0.4804, -1.316, "lin" }, { 0.4902, -1.221, "lin" }, { 0.5, -1.102, "lin" }, { 0.5098, -0.951, "lin" }, { 0.5294, -0.59, "lin" }, { 0.549, -0.286, "lin" }, { 0.5588, -0.153, "lin" }, { 0.5686, -0.045, "lin" }, { 0.5784, 0.027, "lin" }, { 0.5882, 0.068, "lin" }, { 0.598, 0.079, "lin" }, { 0.6275, 0.057, "lin" }, { 0.6569, 0.003, "lin" }, { 0.6765, -0.004, "lin" }, { 1, 0 } },
			AnneauY = { { 0, -0.43, "lin" }, { 0.0098, -0.47, "lin" }, { 0.0196, -0.448, "lin" }, { 0.0392, -0.381, "lin" }, { 0.049, -0.365, "lin" }, { 0.0588, -0.385, "lin" }, { 0.0882, -0.386, "lin" }, { 0.1275, -0.328, "lin" }, { 0.1471, -0.299, "lin" }, { 0.1569, -0.296, "lin" }, { 0.1765, -0.261, "lin" }, { 0.2157, -0.236, "lin" }, { 0.2451, -0.241, "lin" }, { 0.2549, -0.232, "lin" }, { 0.2745, -0.273, "lin" }, { 0.2941, -0.323, "lin" }, { 0.3235, -0.361, "lin" }, { 0.3431, -0.369, "lin" }, { 0.3529, -0.363, "lin" }, { 0.3627, -0.345, "lin" }, { 0.3824, -0.282, "lin" }, { 0.3922, -0.269, "lin" }, { 0.402, -0.289, "lin" }, { 0.4118, -0.328, "lin" }, { 0.4216, -0.396, "lin" }, { 0.4314, -0.499, "lin" }, { 0.451, -0.767, "lin" }, { 0.4804, -1.173, "lin" }, { 0.4902, -1.29, "lin" }, { 0.5, -1.359, "lin" }, { 0.5098, -1.375, "lin" }, { 0.5196, -1.349, "lin" }, { 0.5294, -1.275, "lin" }, { 0.5392, -1.144, "lin" }, { 0.549, -0.93, "lin" }, { 0.5588, -0.68, "lin" }, { 0.5686, -0.456, "lin" }, { 0.5784, -0.299, "lin" }, { 0.5882, -0.176, "lin" }, { 0.598, -0.074, "lin" }, { 0.6078, 0.007, "lin" }, { 0.6176, 0.044, "lin" }, { 0.6373, 0.037, "lin" }, { 0.6569, 0.039, "lin" }, { 0.6863, 0.001, "lin" }, { 1, 0 } },
			AnneauZ = { { 0, 0.206, "lin" }, { 0.0294, 0.074, "lin" }, { 0.0392, 0.059, "lin" }, { 0.0588, 0.062, "lin" }, { 0.0784, 0.035, "lin" }, { 0.1275, -0.087, "lin" }, { 0.1569, -0.228, "lin" }, { 0.1765, -0.267, "lin" }, { 0.1863, -0.278, "lin" }, { 0.2059, -0.249, "lin" }, { 0.2549, -0.083, "lin" }, { 0.2941, -0.049, "lin" }, { 0.3137, -0.04, "lin" }, { 0.3431, -0.055, "lin" }, { 0.3529, -0.043, "lin" }, { 0.402, 0.093, "lin" }, { 0.4314, 0.119, "lin" }, { 0.4608, 0.19, "lin" }, { 0.4706, 0.207, "lin" }, { 0.4902, 0.275, "lin" }, { 0.5, 0.28, "lin" }, { 0.5294, 0.191, "lin" }, { 0.5784, 0.127, "lin" }, { 0.5882, 0.119, "lin" }, { 0.598, 0.095, "lin" }, { 0.6078, 0.057, "lin" }, { 0.6176, 0.037, "lin" }, { 0.6373, 0.023, "lin" }, { 0.6569, -0.013, "lin" }, { 0.6863, -0.006, "lin" }, { 0.7059, -0.009, "lin" }, { 0.7255, 0.007, "lin" }, { 1, 0 } },
			Couche = { { 0, -81.9, "lin" }, { 0.0392, -69.3, "lin" }, { 0.0588, -62.7, "lin" }, { 0.0784, -54.4, "lin" }, { 0.098, -45.7, "lin" }, { 0.1176, -40.3, "lin" }, { 0.1275, -38.2, "lin" }, { 0.1569, -28.5, "lin" }, { 0.1863, -21.4, "lin" }, { 0.2157, -16.3, "lin" }, { 0.2353, -14.9, "lin" }, { 0.2549, -16, "lin" }, { 0.2843, -19, "lin" }, { 0.3137, -19.8, "lin" }, { 0.3333, -21.3, "lin" }, { 0.3431, -21.3, "lin" }, { 0.3529, -20.5, "lin" }, { 0.3627, -21.7, "lin" }, { 0.3725, -16.7, "lin" }, { 0.3824, -13.7, "lin" }, { 0.3922, -9.7, "lin" }, { 0.402, -6.6, "lin" }, { 0.4118, -5.1, "lin" }, { 0.4216, -5.3, "lin" }, { 0.451, -9.7, "lin" }, { 0.4706, -10.9, "lin" }, { 0.4902, -9.8, "lin" }, { 0.5294, -3.9, "lin" }, { 0.5686, -0.9, "lin" }, { 0.598, -0.3, "lin" }, { 0.6373, -0.9, "lin" }, { 0.6765, 0.2, "lin" }, { 1, 0 } },
			Penche = { { 0, 38.1, "lin" }, { 0.0294, 22.1, "lin" }, { 0.0784, -0.7, "lin" }, { 0.0882, -4.4, "lin" }, { 0.098, -7.2, "lin" }, { 0.1471, -16.7, "lin" }, { 0.1569, -17.8, "lin" }, { 0.1765, -17.5, "lin" }, { 0.2059, -13.8, "lin" }, { 0.2549, -4.5, "lin" }, { 0.2843, -2, "lin" }, { 0.3137, -0.5, "lin" }, { 0.3431, -1.5, "lin" }, { 0.3529, -2.4, "lin" }, { 0.3627, -5.2, "lin" }, { 0.3725, -4.4, "lin" }, { 0.3922, -5.3, "lin" }, { 0.402, -4.6, "lin" }, { 0.4314, 0.8, "lin" }, { 0.4412, 1.8, "lin" }, { 0.451, 1.6, "lin" }, { 0.4608, 0.1, "lin" }, { 0.5098, -11.2, "lin" }, { 0.5294, -13.5, "lin" }, { 0.5784, -14.3, "lin" }, { 0.598, -13.5, "lin" }, { 0.6176, -10.2, "lin" }, { 0.6471, -2.8, "lin" }, { 0.6569, -1, "lin" }, { 0.6667, -0.1, "lin" }, { 1, 0 } },
			Tour = { { 0, -497.3, "lin" }, { 0.0098, -495.7, "lin" }, { 0.049, -483.3, "lin" }, { 0.0588, -479.2, "lin" }, { 0.0686, -473.7, "lin" }, { 0.0784, -466.6, "lin" }, { 0.098, -450.5, "lin" }, { 0.1275, -430.6, "lin" }, { 0.1569, -407, "lin" }, { 0.1667, -398, "lin" }, { 0.1765, -388.3, "lin" }, { 0.1863, -377.8, "lin" }, { 0.1961, -366, "lin" }, { 0.2059, -353.5, "lin" }, { 0.2157, -340.2, "lin" }, { 0.2353, -311.1, "lin" }, { 0.2549, -282.1, "lin" }, { 0.2647, -269.2, "lin" }, { 0.2745, -257.5, "lin" }, { 0.2843, -246.9, "lin" }, { 0.3333, -203.8, "lin" }, { 0.3529, -188, "lin" }, { 0.3725, -173.5, "lin" }, { 0.3922, -160.6, "lin" }, { 0.402, -152.9, "lin" }, { 0.4314, -127, "lin" }, { 0.4412, -120.2, "lin" }, { 0.4608, -107.6, "lin" }, { 0.4706, -100.1, "lin" }, { 0.4804, -91.2, "lin" }, { 0.4902, -80.8, "lin" }, { 0.5196, -46.8, "lin" }, { 0.5294, -36.4, "lin" }, { 0.5392, -28, "lin" }, { 0.549, -21.3, "lin" }, { 0.5686, -10.6, "lin" }, { 0.5882, -2, "lin" }, { 0.598, 0.9, "lin" }, { 0.6078, 2.8, "lin" }, { 0.6176, 3.8, "lin" }, { 0.6275, 4.2, "lin" }, { 0.6471, 2.5, "lin" }, { 0.6667, 0.6, "lin" }, { 0.7451, 0, "lin" }, { 1, 0 } },
		},
		droite = {
			{ 0, 2.627, -1.248, 0.377, 0.563, 0.056, -0.287 },
			{ 0.0357, 2.772, -0.471, 0.349, 0.417, 0.185, -0.325 },
			{ 0.0714, 2.639, 0.352, 0.229, 0.249, 0.25, -0.281 },
			{ 0.1071, 2.431, 1.105, 0.168, 0.104, 0.247, -0.202 },
			{ 0.1429, 2.103, 1.647, 0.173, 0.017, 0.23, -0.15 },
			{ 0.1786, 1.758, 1.899, 0.264, -0.03, 0.184, -0.101 },
			{ 0.2143, 1.598, 1.799, 0.368, -0.02, 0.132, -0.074 },
			{ 0.25, 1.564, 1.445, 0.424, 0.021, 0.099, -0.07 },
			{ 0.2857, 1.534, 1.155, 0.503, 0.056, 0.102, -0.086 },
			{ 0.3214, 1.564, 0.986, 0.666, 0.07, 0.104, -0.093 },
			{ 0.3571, 1.765, 0.965, 0.876, 0.052, 0.11, -0.089 },
			{ 0.3929, 1.973, 1.179, 1.151, 0, 0.069, -0.043 },
			{ 0.4286, 1.957, 1.33, 1.467, 0.023, 0.032, -0.028 },
			{ 0.4643, 1.809, 1.162, 1.812, 0.032, 0.057, -0.047 },
			{ 0.5, 1.55, 0.751, 1.831, -0.03, 0.079, -0.038 },
			{ 0.5357, 1.392, 0.546, 1.29, -0.077, 0.07, -0.017 },
			{ 0.5714, 1.161, 0.76, 0.443, -0.089, 0.059, -0.006 },
			{ 0.6071, 0.885, 0.758, 0.071, -0.076, 0.049, -0.005 },
			{ 0.6429, 0.406, 0.322, -0.012, -0.023, 0.018, -0.004 },
			{ 0.6786, 0.084, 0.045, -0.004, 0, -0.001, 0.001 },
			{ 0.7143, 0, 0, 0, 0, 0, 0 },
			{ 0.75, 0, 0, 0, 0, 0, 0 },
			{ 0.7857, 0, 0, 0, 0, 0, 0 },
			{ 0.8214, 0, 0, 0, 0, 0, 0 },
			{ 0.8571, 0, 0, 0, 0, 0, 0 },
			{ 0.8929, 0, 0, 0, 0, 0, 0 },
			{ 0.9286, 0, 0, 0, 0, 0, 0 },
			{ 0.9643, 0, 0, 0, 0, 0, 0 },
			{ 1, 0, 0, 0, 0, 0, 0 },
		},
		gauche = {
			{ 0, 0, -2.35, 0, 0, 0, 0 },
			{ 0.1765, 0, -2.35, 0, 0, 0, 0 },
			{ 0.3294, 0, -2.35, 0, 0, 0, 0 },
			{ 0.4235, 0, -1.7, 0, 0, 0, 0 },
			{ 0.5176, 0, -0.85, 0, 0, 0, 0 },
			{ 0.6118, 0, -0.3, 0, 0, 0, 0 },
			{ 0.7059, 0, 0, 0, 0, 0, 0 },
			{ 0.8471, 0, 0, 0, 0, 0, 0 },
			{ 1, 0, 0, 0, 0, 0, 0 },
		},
	},
	-- INSPECTION (6,45 s) : la main plonge et s'ouvre, paume en l'air ; le karambit fait un tour autour du doigt (1,0 à 1,9) et se couche dans la paume ; elle
	-- le montre (2,4 à 3,8) ; la main se retourne, second tour (4,5 à 5,5), il se cale (5,9).
	inspectionAndromeda = {
		duree = 6.45,
		sons = { { 0, "andromedaInspect" } },
		etoiles = { { 0.95, 1.9 }, { 4.45, 5.5 } },
		scintille = { { 2.55, 1 }, { 2.85, 2 }, { 3.15, 3 }, { 3.45, 4 } },
		pieces = {
			AnneauX = { { 0, 0, "lin" }, { 0.0065, 0.01, "lin" }, { 0.0116, -0.001, "lin" }, { 0.0129, -0.022, "lin" }, { 0.0142, -0.065, "lin" }, { 0.0155, -0.142, "lin" }, { 0.0194, -0.46, "lin" }, { 0.0207, -0.539, "lin" }, { 0.022, -0.579, "lin" }, { 0.0233, -0.589, "lin" }, { 0.0271, -0.564, "lin" }, { 0.0297, -0.6, "lin" }, { 0.0336, -0.701, "lin" }, { 0.0362, -0.783, "lin" }, { 0.0401, -0.938, "lin" }, { 0.0413, -0.981, "lin" }, { 0.0439, -1.031, "lin" }, { 0.0478, -1.058, "lin" }, { 0.0517, -1.058, "lin" }, { 0.0594, -1.022, "lin" }, { 0.0659, -0.994, "lin" }, { 0.0724, -0.934, "lin" }, { 0.0775, -0.88, "lin" }, { 0.0853, -0.868, "lin" }, { 0.0995, -0.861, "lin" }, { 0.1124, -0.81, "lin" }, { 0.1382, -0.693, "lin" }, { 0.1537, -0.643, "lin" }, { 0.1718, -0.626, "lin" }, { 0.1809, -0.636, "lin" }, { 0.2016, -0.599, "lin" }, { 0.2377, -0.64, "lin" }, { 0.2661, -0.629, "lin" }, { 0.2804, -0.623, "lin" }, { 0.3023, -0.612, "lin" }, { 0.3488, -0.49, "lin" }, { 0.3605, -0.431, "lin" }, { 0.3721, -0.318, "lin" }, { 0.3902, -0.118, "lin" }, { 0.407, 0.013, "lin" }, { 0.4199, 0.08, "lin" }, { 0.4354, 0.107, "lin" }, { 0.4806, 0.06, "lin" }, { 0.4948, -0.006, "lin" }, { 0.5103, -0.115, "lin" }, { 0.5233, -0.217, "lin" }, { 0.5349, -0.259, "lin" }, { 0.5413, -0.249, "lin" }, { 0.5452, -0.217, "lin" }, { 0.5594, -0.022, "lin" }, { 0.5646, 0.003, "lin" }, { 0.5698, -0.012, "lin" }, { 0.5775, -0.077, "lin" }, { 0.5853, -0.184, "lin" }, { 0.5995, -0.418, "lin" }, { 0.6059, -0.495, "lin" }, { 0.6124, -0.547, "lin" }, { 0.6202, -0.577, "lin" }, { 0.6253, -0.58, "lin" }, { 0.6357, -0.555, "lin" }, { 0.6421, -0.533, "lin" }, { 0.6473, -0.534, "lin" }, { 0.6525, -0.561, "lin" }, { 0.6589, -0.628, "lin" }, { 0.6822, -0.932, "lin" }, { 0.6912, -1.025, "lin" }, { 0.699, -1.061, "lin" }, { 0.7106, -1.075, "lin" }, { 0.7235, -1.051, "lin" }, { 0.7442, -0.96, "lin" }, { 0.7674, -0.899, "lin" }, { 0.7933, -0.851, "lin" }, { 0.801, -0.86, "lin" }, { 0.8075, -0.91, "lin" }, { 0.814, -1.005, "lin" }, { 0.823, -1.155, "lin" }, { 0.8295, -1.209, "lin" }, { 0.8333, -1.209, "lin" }, { 0.8398, -1.153, "lin" }, { 0.8463, -1.06, "lin" }, { 0.8618, -0.971, "lin" }, { 0.8669, -0.961, "lin" }, { 0.8786, -1.003, "lin" }, { 0.8824, -0.991, "lin" }, { 0.8876, -0.931, "lin" }, { 0.8953, -0.781, "lin" }, { 0.9018, -0.706, "lin" }, { 0.9057, -0.633, "lin" }, { 0.9083, -0.561, "lin" }, { 0.9096, -0.51, "lin" }, { 0.9121, -0.36, "lin" }, { 0.9147, -0.201, "lin" }, { 0.916, -0.136, "lin" }, { 0.9186, -0.045, "lin" }, { 0.9212, 0.021, "lin" }, { 0.9238, 0.063, "lin" }, { 0.9276, 0.075, "lin" }, { 0.9444, 0.083, "lin" }, { 0.9755, 0.003, "lin" }, { 1, 0 } },
			AnneauY = { { 0, 0, "lin" }, { 0.0078, -0.041, "lin" }, { 0.0116, -0.096, "lin" }, { 0.0129, -0.106, "lin" }, { 0.0142, -0.104, "lin" }, { 0.0168, -0.054, "lin" }, { 0.0194, 0.006, "lin" }, { 0.0207, 0.021, "lin" }, { 0.0233, 0.009, "lin" }, { 0.0284, -0.083, "lin" }, { 0.0349, -0.259, "lin" }, { 0.0388, -0.326, "lin" }, { 0.0439, -0.384, "lin" }, { 0.0478, -0.403, "lin" }, { 0.0517, -0.388, "lin" }, { 0.0556, -0.343, "lin" }, { 0.0607, -0.245, "lin" }, { 0.0698, -0.031, "lin" }, { 0.0736, 0.021, "lin" }, { 0.0788, 0.08, "lin" }, { 0.084, 0.141, "lin" }, { 0.0879, 0.156, "lin" }, { 0.0917, 0.15, "lin" }, { 0.0982, 0.088, "lin" }, { 0.1047, -0.005, "lin" }, { 0.1098, -0.095, "lin" }, { 0.1176, -0.234, "lin" }, { 0.1214, -0.282, "lin" }, { 0.124, -0.322, "lin" }, { 0.1292, -0.37, "lin" }, { 0.137, -0.381, "lin" }, { 0.1486, -0.385, "lin" }, { 0.1641, -0.468, "lin" }, { 0.1693, -0.488, "lin" }, { 0.1705, -0.501, "lin" }, { 0.1809, -0.483, "lin" }, { 0.1938, -0.484, "lin" }, { 0.2209, -0.419, "lin" }, { 0.2558, -0.395, "lin" }, { 0.2791, -0.393, "lin" }, { 0.2829, -0.379, "lin" }, { 0.3178, -0.388, "lin" }, { 0.3282, -0.424, "lin" }, { 0.3527, -0.528, "lin" }, { 0.3656, -0.549, "lin" }, { 0.3889, -0.537, "lin" }, { 0.4005, -0.575, "lin" }, { 0.416, -0.676, "lin" }, { 0.4264, -0.74, "lin" }, { 0.4354, -0.751, "lin" }, { 0.4522, -0.699, "lin" }, { 0.4755, -0.741, "lin" }, { 0.4858, -0.803, "lin" }, { 0.5013, -0.847, "lin" }, { 0.5078, -0.802, "lin" }, { 0.5103, -0.808, "lin" }, { 0.5155, -0.84, "lin" }, { 0.5207, -0.834, "lin" }, { 0.5271, -0.806, "lin" }, { 0.5336, -0.821, "lin" }, { 0.5426, -0.859, "lin" }, { 0.5491, -0.848, "lin" }, { 0.5556, -0.912, "lin" }, { 0.5607, -0.916, "lin" }, { 0.5646, -0.887, "lin" }, { 0.5762, -0.759, "lin" }, { 0.5891, -0.678, "lin" }, { 0.6021, -0.592, "lin" }, { 0.6189, -0.459, "lin" }, { 0.6292, -0.414, "lin" }, { 0.6447, -0.403, "lin" }, { 0.6654, -0.437, "lin" }, { 0.6796, -0.405, "lin" }, { 0.6886, -0.386, "lin" }, { 0.6925, -0.387, "lin" }, { 0.7054, -0.429, "lin" }, { 0.7132, -0.446, "lin" }, { 0.7248, -0.445, "lin" }, { 0.7429, -0.401, "lin" }, { 0.7623, -0.324, "lin" }, { 0.7713, -0.334, "lin" }, { 0.7817, -0.379, "lin" }, { 0.7894, -0.397, "lin" }, { 0.8023, -0.388, "lin" }, { 0.8114, -0.356, "lin" }, { 0.8191, -0.313, "lin" }, { 0.823, -0.299, "lin" }, { 0.8282, -0.317, "lin" }, { 0.845, -0.472, "lin" }, { 0.8501, -0.565, "lin" }, { 0.854, -0.635, "lin" }, { 0.8592, -0.692, "lin" }, { 0.8669, -0.841, "lin" }, { 0.8734, -0.914, "lin" }, { 0.8811, -0.972, "lin" }, { 0.8889, -0.971, "lin" }, { 0.8941, -0.949, "lin" }, { 0.8966, -0.914, "lin" }, { 0.9005, -0.829, "lin" }, { 0.9018, -0.813, "lin" }, { 0.9031, -0.81, "lin" }, { 0.907, -0.852, "lin" }, { 0.9083, -0.855, "lin" }, { 0.9109, -0.824, "lin" }, { 0.9134, -0.758, "lin" }, { 0.9147, -0.709, "lin" }, { 0.916, -0.646, "lin" }, { 0.9173, -0.557, "lin" }, { 0.9212, -0.198, "lin" }, { 0.9225, -0.101, "lin" }, { 0.9238, -0.041, "lin" }, { 0.9251, -0.012, "lin" }, { 0.9276, -0.003, "lin" }, { 0.9302, 0.002, "lin" }, { 0.938, 0.052, "lin" }, { 0.9457, 0.066, "lin" }, { 0.9587, 0.068, "lin" }, { 0.9664, 0.08, "lin" }, { 0.9742, 0.045, "lin" }, { 0.9845, -0.026, "lin" }, { 0.9897, -0.033, "lin" }, { 1, 0 } },
			AnneauZ = { { 0, 0, "lin" }, { 0.0078, 0.018, "lin" }, { 0.0116, 0.045, "lin" }, { 0.0129, 0.03, "lin" }, { 0.0142, -0.015, "lin" }, { 0.0155, -0.102, "lin" }, { 0.0194, -0.468, "lin" }, { 0.0207, -0.553, "lin" }, { 0.022, -0.592, "lin" }, { 0.0233, -0.599, "lin" }, { 0.0258, -0.562, "lin" }, { 0.0388, -0.344, "lin" }, { 0.0478, -0.206, "lin" }, { 0.0504, -0.139, "lin" }, { 0.0543, -0.005, "lin" }, { 0.0556, 0.03, "lin" }, { 0.0581, 0.063, "lin" }, { 0.0685, 0.083, "lin" }, { 0.0711, 0.06, "lin" }, { 0.0788, -0.095, "lin" }, { 0.084, -0.169, "lin" }, { 0.0891, -0.2, "lin" }, { 0.0943, -0.203, "lin" }, { 0.1085, -0.17, "lin" }, { 0.1305, -0.055, "lin" }, { 0.1525, -0.035, "lin" }, { 0.1667, 0.028, "lin" }, { 0.1718, 0.048, "lin" }, { 0.1809, 0.034, "lin" }, { 0.1848, 0.047, "lin" }, { 0.1899, 0.047, "lin" }, { 0.1964, 0.042, "lin" }, { 0.2054, 0.051, "lin" }, { 0.2261, 0.121, "lin" }, { 0.239, 0.121, "lin" }, { 0.2558, 0.106, "lin" }, { 0.2752, 0.114, "lin" }, { 0.2894, 0.086, "lin" }, { 0.301, 0.094, "lin" }, { 0.3217, 0.158, "lin" }, { 0.3411, 0.178, "lin" }, { 0.3514, 0.152, "lin" }, { 0.376, 0.026, "lin" }, { 0.3915, -0.014, "lin" }, { 0.4044, -0.007, "lin" }, { 0.416, 0.037, "lin" }, { 0.4328, 0.134, "lin" }, { 0.4419, 0.155, "lin" }, { 0.4664, 0.151, "lin" }, { 0.4755, 0.146, "lin" }, { 0.4961, 0.184, "lin" }, { 0.5013, 0.209, "lin" }, { 0.5078, 0.184, "lin" }, { 0.5142, 0.227, "lin" }, { 0.5245, 0.228, "lin" }, { 0.5401, 0.231, "lin" }, { 0.5439, 0.231, "lin" }, { 0.5491, 0.201, "lin" }, { 0.5543, 0.228, "lin" }, { 0.5646, 0.193, "lin" }, { 0.5827, 0.063, "lin" }, { 0.593, 0.04, "lin" }, { 0.6124, 0.025, "lin" }, { 0.6266, 0.02, "lin" }, { 0.6499, 0.044, "lin" }, { 0.668, 0.08, "lin" }, { 0.6822, 0.084, "lin" }, { 0.7093, 0.053, "lin" }, { 0.7235, 0.028, "lin" }, { 0.7494, -0.091, "lin" }, { 0.7584, -0.095, "lin" }, { 0.7739, -0.049, "lin" }, { 0.7868, -0.057, "lin" }, { 0.8023, -0.033, "lin" }, { 0.8217, 0.008, "lin" }, { 0.8295, 0.053, "lin" }, { 0.832, 0.084, "lin" }, { 0.8359, 0.167, "lin" }, { 0.8424, 0.347, "lin" }, { 0.8463, 0.456, "lin" }, { 0.8501, 0.538, "lin" }, { 0.854, 0.583, "lin" }, { 0.8579, 0.577, "lin" }, { 0.8618, 0.545, "lin" }, { 0.8656, 0.49, "lin" }, { 0.8708, 0.37, "lin" }, { 0.8747, 0.248, "lin" }, { 0.8811, -0.011, "lin" }, { 0.8863, -0.176, "lin" }, { 0.8928, -0.343, "lin" }, { 0.8966, -0.406, "lin" }, { 0.9005, -0.432, "lin" }, { 0.9044, -0.411, "lin" }, { 0.907, -0.371, "lin" }, { 0.9096, -0.302, "lin" }, { 0.9121, -0.183, "lin" }, { 0.9147, -0.056, "lin" }, { 0.916, -0.009, "lin" }, { 0.9186, 0.04, "lin" }, { 0.9238, 0.069, "lin" }, { 0.9535, 0.034, "lin" }, { 0.9716, -0.01, "lin" }, { 0.991, 0.016, "lin" }, { 1, 0 } },
			Couche = { { 0, 0, "lin" }, { 0.0207, -0.3, "lin" }, { 0.0375, 1.6, "lin" }, { 0.0439, 0.8, "lin" }, { 0.0504, -2.2, "lin" }, { 0.0568, -7.7, "lin" }, { 0.0749, -27.8, "lin" }, { 0.084, -35.6, "lin" }, { 0.093, -40.8, "lin" }, { 0.1072, -46.1, "lin" }, { 0.1279, -52.5, "lin" }, { 0.1434, -58.9, "lin" }, { 0.155, -60, "lin" }, { 0.1667, -61, "lin" }, { 0.1835, -65, "lin" }, { 0.1951, -69.5, "lin" }, { 0.2003, -69.9, "lin" }, { 0.2067, -68.3, "lin" }, { 0.2274, -59.3, "lin" }, { 0.239, -57, "lin" }, { 0.261, -54.1, "lin" }, { 0.2739, -56, "lin" }, { 0.292, -60, "lin" }, { 0.3152, -70.1, "lin" }, { 0.332, -75.1, "lin" }, { 0.3411, -80.2, "lin" }, { 0.3618, -95.4, "lin" }, { 0.3695, -99.5, "lin" }, { 0.3786, -101.7, "lin" }, { 0.3889, -101.6, "lin" }, { 0.4083, -99.3, "lin" }, { 0.4238, -100, "lin" }, { 0.4548, -105.1, "lin" }, { 0.4871, -104.9, "lin" }, { 0.5181, -102.6, "lin" }, { 0.5388, -101.3, "lin" }, { 0.553, -98.3, "lin" }, { 0.5736, -90.9, "lin" }, { 0.5995, -83.8, "lin" }, { 0.6395, -67.7, "lin" }, { 0.6473, -62.9, "lin" }, { 0.655, -56.3, "lin" }, { 0.6693, -41.8, "lin" }, { 0.6796, -33.5, "lin" }, { 0.6873, -29.2, "lin" }, { 0.6925, -27.6, "lin" }, { 0.7016, -27, "lin" }, { 0.7235, -27.7, "lin" }, { 0.7403, -29.2, "lin" }, { 0.7506, -27.7, "lin" }, { 0.7597, -24.1, "lin" }, { 0.77, -18.6, "lin" }, { 0.7778, -17.4, "lin" }, { 0.792, -18.5, "lin" }, { 0.8023, -19.7, "lin" }, { 0.8075, -18.9, "lin" }, { 0.8152, -15.5, "lin" }, { 0.823, -11.7, "lin" }, { 0.8295, -11.1, "lin" }, { 0.8424, -14, "lin" }, { 0.8553, -16.8, "lin" }, { 0.8643, -16.5, "lin" }, { 0.8747, -13.3, "lin" }, { 0.8966, -2.7, "lin" }, { 0.9083, 0.6, "lin" }, { 0.9199, 1.3, "lin" }, { 0.9315, -0.4, "lin" }, { 0.9432, -3.2, "lin" }, { 0.9496, -3.2, "lin" }, { 0.9612, -2.2, "lin" }, { 0.9716, -0.7, "lin" }, { 0.9806, 0.7, "lin" }, { 1, 0 } },
			Penche = { { 0, 0, "lin" }, { 0.0078, -1.4, "lin" }, { 0.0168, -5.4, "lin" }, { 0.0297, -14, "lin" }, { 0.0504, -31.4, "lin" }, { 0.0568, -35.1, "lin" }, { 0.0633, -36.7, "lin" }, { 0.0736, -36.1, "lin" }, { 0.0827, -33.6, "lin" }, { 0.0904, -29.6, "lin" }, { 0.1008, -21.3, "lin" }, { 0.1098, -11.9, "lin" }, { 0.1227, 2.7, "lin" }, { 0.1292, 7.1, "lin" }, { 0.1344, 7.6, "lin" }, { 0.1421, 3.4, "lin" }, { 0.146, 1.3, "lin" }, { 0.1499, 0.1, "lin" }, { 0.1563, 1.4, "lin" }, { 0.1757, 10.4, "lin" }, { 0.1848, 11.9, "lin" }, { 0.1938, 11, "lin" }, { 0.2054, 8.5, "lin" }, { 0.2145, 9.3, "lin" }, { 0.2274, 11.7, "lin" }, { 0.2339, 11, "lin" }, { 0.2506, 4.9, "lin" }, { 0.2571, 4.3, "lin" }, { 0.2713, 6.5, "lin" }, { 0.2855, 8.1, "lin" }, { 0.3023, 7.4, "lin" }, { 0.3359, 2.3, "lin" }, { 0.3463, -1.3, "lin" }, { 0.3553, -6.7, "lin" }, { 0.3773, -24.9, "lin" }, { 0.3863, -30.2, "lin" }, { 0.3966, -33.4, "lin" }, { 0.4199, -36.4, "lin" }, { 0.4703, -40.7, "lin" }, { 0.4845, -40, "lin" }, { 0.4961, -36.8, "lin" }, { 0.5207, -26.7, "lin" }, { 0.5323, -24.2, "lin" }, { 0.5413, -24.7, "lin" }, { 0.5491, -27.7, "lin" }, { 0.5594, -33.2, "lin" }, { 0.5659, -34.1, "lin" }, { 0.5736, -32.3, "lin" }, { 0.5827, -27.9, "lin" }, { 0.6034, -13.2, "lin" }, { 0.6124, -9.2, "lin" }, { 0.6214, -7.9, "lin" }, { 0.6305, -8.8, "lin" }, { 0.6408, -11.3, "lin" }, { 0.646, -11, "lin" }, { 0.6537, -6.3, "lin" }, { 0.6615, -1.4, "lin" }, { 0.668, 0.3, "lin" }, { 0.6783, 0.3, "lin" }, { 0.7003, -1.4, "lin" }, { 0.7209, -2.3, "lin" }, { 0.7429, -6.3, "lin" }, { 0.7597, -9.4, "lin" }, { 0.7674, -8.5, "lin" }, { 0.7881, -2.4, "lin" }, { 0.7959, -1.7, "lin" }, { 0.814, -4.1, "lin" }, { 0.8217, -4.7, "lin" }, { 0.8307, -2, "lin" }, { 0.8424, 1.4, "lin" }, { 0.8501, 1.9, "lin" }, { 0.8566, 0.4, "lin" }, { 0.8656, -3.8, "lin" }, { 0.8824, -13.5, "lin" }, { 0.8928, -17.1, "lin" }, { 0.9031, -18.1, "lin" }, { 0.9173, -17.1, "lin" }, { 0.9289, -13.9, "lin" }, { 0.947, -5.6, "lin" }, { 0.9587, -2.6, "lin" }, { 0.9677, 0.2, "lin" }, { 0.9716, 0.6, "lin" }, { 0.9767, -0.5, "lin" }, { 0.9858, -3.6, "lin" }, { 0.991, -3.3, "lin" }, { 1, 0 } },
			Tour = { { 0, -720, "lin" }, { 0.0065, -721.5, "lin" }, { 0.0116, -724.5, "lin" }, { 0.0168, -729.3, "lin" }, { 0.022, -736, "lin" }, { 0.0284, -746.8, "lin" }, { 0.0375, -764.5, "lin" }, { 0.0594, -811.4, "lin" }, { 0.0659, -822.9, "lin" }, { 0.0711, -830.2, "lin" }, { 0.0762, -835.4, "lin" }, { 0.0814, -838.4, "lin" }, { 0.0866, -838.8, "lin" }, { 0.0917, -837, "lin" }, { 0.0995, -831.3, "lin" }, { 0.115, -816.7, "lin" }, { 0.1227, -808.4, "lin" }, { 0.1292, -800.1, "lin" }, { 0.1344, -791.6, "lin" }, { 0.1421, -774.7, "lin" }, { 0.1512, -754.4, "lin" }, { 0.1693, -717.7, "lin" }, { 0.1731, -708.5, "lin" }, { 0.1822, -684.4, "lin" }, { 0.2028, -634.3, "lin" }, { 0.2106, -617.6, "lin" }, { 0.2183, -603.7, "lin" }, { 0.2248, -594, "lin" }, { 0.2326, -584.3, "lin" }, { 0.2506, -566.3, "lin" }, { 0.261, -557.3, "lin" }, { 0.27, -552, "lin" }, { 0.2778, -547.8, "lin" }, { 0.2817, -544.8, "lin" }, { 0.2881, -536, "lin" }, { 0.2984, -519.6, "lin" }, { 0.3062, -509.3, "lin" }, { 0.314, -501.3, "lin" }, { 0.3243, -494.5, "lin" }, { 0.3773, -464.4, "lin" }, { 0.3902, -459.5, "lin" }, { 0.4057, -456.4, "lin" }, { 0.4276, -455, "lin" }, { 0.4884, -455.3, "lin" }, { 0.5039, -457.5, "lin" }, { 0.5284, -464.7, "lin" }, { 0.5375, -465, "lin" }, { 0.5439, -463.1, "lin" }, { 0.5504, -458.7, "lin" }, { 0.5607, -449.9, "lin" }, { 0.5659, -447.5, "lin" }, { 0.5711, -447.1, "lin" }, { 0.5788, -449.1, "lin" }, { 0.5866, -453.7, "lin" }, { 0.6034, -467.8, "lin" }, { 0.6098, -471.3, "lin" }, { 0.6163, -472.5, "lin" }, { 0.6214, -471.8, "lin" }, { 0.6253, -470.2, "lin" }, { 0.6305, -466.3, "lin" }, { 0.6408, -454.9, "lin" }, { 0.646, -451.4, "lin" }, { 0.6512, -452.7, "lin" }, { 0.6615, -462, "lin" }, { 0.6667, -464, "lin" }, { 0.6718, -462.6, "lin" }, { 0.677, -458.8, "lin" }, { 0.6822, -452.5, "lin" }, { 0.6886, -443, "lin" }, { 0.6912, -439.7, "lin" }, { 0.699, -435.1, "lin" }, { 0.7028, -432.6, "lin" }, { 0.708, -427.3, "lin" }, { 0.7171, -414.8, "lin" }, { 0.7235, -403.7, "lin" }, { 0.73, -390.6, "lin" }, { 0.7429, -360.7, "lin" }, { 0.7494, -344.6, "lin" }, { 0.7545, -330.3, "lin" }, { 0.7597, -314.3, "lin" }, { 0.7674, -287.1, "lin" }, { 0.7713, -273.7, "lin" }, { 0.7752, -261.3, "lin" }, { 0.7817, -244.8, "lin" }, { 0.792, -220.1, "lin" }, { 0.801, -198.3, "lin" }, { 0.8075, -184.7, "lin" }, { 0.814, -173.4, "lin" }, { 0.8256, -154.9, "lin" }, { 0.8411, -127.7, "lin" }, { 0.8514, -112.2, "lin" }, { 0.8618, -96.4, "lin" }, { 0.8747, -73.4, "lin" }, { 0.8953, -34, "lin" }, { 0.9031, -21, "lin" }, { 0.9083, -13.9, "lin" }, { 0.9134, -8.2, "lin" }, { 0.9199, -2.9, "lin" }, { 0.9289, 2, "lin" }, { 0.9367, 4.1, "lin" }, { 0.947, 4, "lin" }, { 0.9574, 3.7, "lin" }, { 0.9664, 4.5, "lin" }, { 0.9729, 3.1, "lin" }, { 0.9845, -1.1, "lin" }, { 0.9922, -1.3, "lin" }, { 1, 0 } },
		},
		droite = {
			{ 0, 0, 0, 0, 0, 0, 0 },
			{ 0.007, -0.02, -0.051, -0.004, -0.007, 0.006, -0.002 },
			{ 0.014, -0.022, -0.096, 0.073, -0.024, 0.018, -0.003 },
			{ 0.021, 0.423, 0.382, 0.386, -0.05, 0.032, -0.004 },
			{ 0.028, 0.388, 0.313, 0.432, -0.083, 0.046, 0 },
			{ 0.035, 0.286, 0.264, 0.659, -0.122, 0.062, 0.003 },
			{ 0.042, 0.193, 0.328, 0.888, -0.16, 0.088, 0.003 },
			{ 0.049, 0.119, 0.284, 0.924, -0.19, 0.124, -0.005 },
			{ 0.0559, -0.047, 0.187, 0.837, -0.201, 0.167, -0.023 },
			{ 0.0629, -0.03, 0.142, 0.682, -0.191, 0.211, -0.048 },
			{ 0.0699, 0.013, 0.07, 0.486, -0.166, 0.25, -0.078 },
			{ 0.0769, 0.191, -0.088, 0.294, -0.136, 0.281, -0.107 },
			{ 0.0839, 0.348, -0.177, 0.147, -0.101, 0.303, -0.135 },
			{ 0.0909, 0.473, -0.242, 0.08, -0.057, 0.311, -0.161 },
			{ 0.0979, 0.595, -0.285, 0.06, -0.004, 0.307, -0.185 },
			{ 0.1049, 0.747, -0.301, 0.039, 0.055, 0.293, -0.206 },
			{ 0.1119, 0.915, -0.281, 0.006, 0.119, 0.27, -0.225 },
			{ 0.1189, 1.083, -0.207, -0.046, 0.185, 0.239, -0.238 },
			{ 0.1259, 1.254, -0.041, -0.121, 0.238, 0.214, -0.249 },
			{ 0.1329, 1.447, 0.141, -0.209, 0.268, 0.211, -0.262 },
			{ 0.1399, 1.68, 0.338, -0.317, 0.266, 0.238, -0.281 },
			{ 0.1469, 1.926, 0.529, -0.445, 0.249, 0.267, -0.293 },
			{ 0.1538, 2.145, 0.688, -0.569, 0.248, 0.271, -0.296 },
			{ 0.1608, 2.331, 0.83, -0.696, 0.268, 0.256, -0.296 },
			{ 0.1678, 2.438, 0.928, -0.84, 0.297, 0.238, -0.299 },
			{ 0.1748, 2.432, 0.911, -0.99, 0.324, 0.224, -0.303 },
			{ 0.1818, 2.418, 0.855, -1.13, 0.342, 0.22, -0.31 },
			{ 0.1888, 2.469, 0.863, -1.247, 0.358, 0.227, -0.325 },
			{ 0.1958, 2.467, 0.879, -1.308, 0.363, 0.243, -0.342 },
			{ 0.2028, 2.433, 0.878, -1.306, 0.351, 0.254, -0.343 },
			{ 0.2098, 2.399, 0.871, -1.283, 0.336, 0.247, -0.329 },
			{ 0.2168, 2.351, 0.858, -1.263, 0.327, 0.229, -0.309 },
			{ 0.2238, 2.303, 0.823, -1.251, 0.32, 0.211, -0.29 },
			{ 0.2308, 2.264, 0.758, -1.236, 0.31, 0.202, -0.278 },
			{ 0.2378, 2.226, 0.667, -1.212, 0.294, 0.207, -0.273 },
			{ 0.2448, 2.182, 0.557, -1.172, 0.271, 0.221, -0.272 },
			{ 0.2517, 2.125, 0.431, -1.114, 0.252, 0.229, -0.267 },
			{ 0.2587, 2.03, 0.289, -1.052, 0.245, 0.228, -0.262 },
			{ 0.2657, 1.88, 0.128, -1.006, 0.253, 0.223, -0.263 },
			{ 0.2727, 1.722, -0.032, -0.98, 0.268, 0.22, -0.269 },
			{ 0.2797, 1.615, -0.154, -0.962, 0.281, 0.219, -0.276 },
			{ 0.2867, 1.599, -0.144, -0.945, 0.291, 0.222, -0.283 },
			{ 0.2937, 1.636, 0.001, -0.926, 0.301, 0.23, -0.295 },
			{ 0.3007, 1.656, 0.197, -0.907, 0.313, 0.243, -0.312 },
			{ 0.3077, 1.635, 0.389, -0.889, 0.325, 0.261, -0.333 },
			{ 0.3147, 1.576, 0.534, -0.87, 0.332, 0.277, -0.35 },
			{ 0.3217, 1.485, 0.606, -0.849, 0.336, 0.289, -0.362 },
			{ 0.3287, 1.402, 0.684, -0.833, 0.34, 0.302, -0.374 },
			{ 0.3357, 1.323, 0.788, -0.826, 0.347, 0.32, -0.393 },
			{ 0.3427, 1.249, 0.918, -0.825, 0.355, 0.35, -0.422 },
			{ 0.3497, 1.193, 1.066, -0.829, 0.358, 0.391, -0.456 },
			{ 0.3566, 1.157, 1.222, -0.841, 0.346, 0.445, -0.488 },
			{ 0.3636, 1.136, 1.374, -0.848, 0.309, 0.506, -0.507 },
			{ 0.3706, 1.121, 1.505, -0.832, 0.248, 0.563, -0.502 },
			{ 0.3776, 1.109, 1.601, -0.784, 0.177, 0.604, -0.478 },
			{ 0.3846, 1.093, 1.658, -0.702, 0.115, 0.625, -0.447 },
			{ 0.3916, 1.071, 1.676, -0.587, 0.071, 0.631, -0.42 },
			{ 0.3986, 1.046, 1.664, -0.461, 0.045, 0.63, -0.401 },
			{ 0.4056, 1.02, 1.636, -0.349, 0.028, 0.628, -0.389 },
			{ 0.4126, 0.99, 1.597, -0.246, 0.016, 0.628, -0.381 },
			{ 0.4196, 0.941, 1.551, -0.121, 0.006, 0.631, -0.376 },
			{ 0.4266, 0.865, 1.508, 0.038, -0.004, 0.637, -0.372 },
			{ 0.4336, 0.767, 1.475, 0.221, -0.015, 0.644, -0.369 },
			{ 0.4406, 0.657, 1.449, 0.414, -0.027, 0.652, -0.365 },
			{ 0.4476, 0.564, 1.431, 0.57, -0.039, 0.659, -0.361 },
			{ 0.4545, 0.526, 1.431, 0.626, -0.051, 0.664, -0.355 },
			{ 0.4615, 0.539, 1.442, 0.597, -0.061, 0.665, -0.349 },
			{ 0.4685, 0.554, 1.451, 0.572, -0.068, 0.665, -0.344 },
			{ 0.4755, 0.575, 1.457, 0.552, -0.069, 0.665, -0.344 },
			{ 0.4825, 0.629, 1.475, 0.483, -0.062, 0.664, -0.348 },
			{ 0.4895, 0.664, 1.513, 0.439, -0.039, 0.662, -0.362 },
			{ 0.4965, 0.662, 1.541, 0.451, -0.001, 0.656, -0.385 },
			{ 0.5035, 0.61, 1.552, 0.534, 0.047, 0.647, -0.412 },
			{ 0.5105, 0.553, 1.567, 0.607, 0.097, 0.634, -0.44 },
			{ 0.5175, 0.601, 1.614, 0.496, 0.14, 0.622, -0.463 },
			{ 0.5245, 0.596, 1.646, 0.46, 0.172, 0.611, -0.479 },
			{ 0.5315, 0.587, 1.639, 0.464, 0.19, 0.602, -0.486 },
			{ 0.5385, 0.584, 1.606, 0.497, 0.189, 0.598, -0.482 },
			{ 0.5455, 0.541, 1.567, 0.607, 0.162, 0.601, -0.465 },
			{ 0.5524, 0.557, 1.553, 0.621, 0.105, 0.607, -0.429 },
			{ 0.5594, 0.637, 1.568, 0.508, 0.051, 0.606, -0.391 },
			{ 0.5664, 0.649, 1.578, 0.453, 0.036, 0.593, -0.374 },
			{ 0.5734, 0.625, 1.565, 0.443, 0.055, 0.577, -0.377 },
			{ 0.5804, 0.61, 1.53, 0.434, 0.093, 0.557, -0.39 },
			{ 0.5874, 0.606, 1.492, 0.389, 0.143, 0.529, -0.406 },
			{ 0.5944, 0.61, 1.455, 0.292, 0.197, 0.492, -0.419 },
			{ 0.6014, 0.644, 1.422, 0.133, 0.238, 0.453, -0.42 },
			{ 0.6084, 0.729, 1.397, -0.07, 0.26, 0.419, -0.411 },
			{ 0.6154, 0.869, 1.381, -0.28, 0.266, 0.394, -0.396 },
			{ 0.6224, 1.061, 1.374, -0.454, 0.258, 0.379, -0.38 },
			{ 0.6294, 1.304, 1.392, -0.559, 0.239, 0.372, -0.363 },
			{ 0.6364, 1.606, 1.446, -0.579, 0.211, 0.369, -0.344 },
			{ 0.6434, 1.941, 1.514, -0.517, 0.187, 0.358, -0.322 },
			{ 0.6503, 2.248, 1.539, -0.381, 0.184, 0.323, -0.297 },
			{ 0.6573, 2.499, 1.532, -0.196, 0.189, 0.271, -0.263 },
			{ 0.6643, 2.702, 1.574, -0.014, 0.178, 0.222, -0.223 },
			{ 0.6713, 2.867, 1.689, 0.113, 0.156, 0.188, -0.188 },
			{ 0.6783, 2.997, 1.818, 0.175, 0.131, 0.165, -0.16 },
			{ 0.6853, 3.056, 1.93, 0.207, 0.108, 0.149, -0.139 },
			{ 0.6923, 3.019, 2.039, 0.236, 0.094, 0.14, -0.127 },
			{ 0.6993, 2.907, 2.151, 0.273, 0.089, 0.138, -0.124 },
			{ 0.7063, 2.747, 2.239, 0.318, 0.089, 0.139, -0.124 },
			{ 0.7133, 2.574, 2.272, 0.359, 0.088, 0.14, -0.124 },
			{ 0.7203, 2.418, 2.248, 0.374, 0.086, 0.144, -0.126 },
			{ 0.7273, 2.29, 2.2, 0.351, 0.083, 0.152, -0.129 },
			{ 0.7343, 2.195, 2.159, 0.289, 0.078, 0.161, -0.133 },
			{ 0.7413, 2.128, 2.135, 0.2, 0.069, 0.168, -0.134 },
			{ 0.7483, 2.083, 2.098, 0.101, 0.055, 0.171, -0.13 },
			{ 0.7552, 2.048, 2.04, 0.004, 0.038, 0.166, -0.119 },
			{ 0.7622, 2.018, 1.942, -0.065, 0.021, 0.15, -0.102 },
			{ 0.7692, 2.008, 1.787, -0.081, 0.017, 0.127, -0.086 },
			{ 0.7762, 2.003, 1.595, -0.054, 0.026, 0.11, -0.079 },
			{ 0.7832, 1.974, 1.384, 0.005, 0.04, 0.102, -0.079 },
			{ 0.7902, 1.96, 1.174, 0.084, 0.052, 0.099, -0.082 },
			{ 0.7972, 1.978, 1.053, 0.164, 0.058, 0.104, -0.088 },
			{ 0.8042, 2.054, 1.052, 0.262, 0.053, 0.107, -0.088 },
			{ 0.8112, 2.179, 1.134, 0.392, 0.04, 0.102, -0.079 },
			{ 0.8182, 2.286, 1.285, 0.539, 0.019, 0.089, -0.063 },
			{ 0.8252, 2.327, 1.443, 0.673, 0.015, 0.073, -0.051 },
			{ 0.8322, 2.286, 1.543, 0.765, 0.03, 0.064, -0.051 },
			{ 0.8392, 2.117, 1.562, 0.778, 0.05, 0.063, -0.058 },
			{ 0.8462, 1.901, 1.54, 0.745, 0.064, 0.068, -0.066 },
			{ 0.8531, 1.754, 1.495, 0.788, 0.067, 0.077, -0.073 },
			{ 0.8601, 1.708, 1.478, 0.809, 0.054, 0.088, -0.076 },
			{ 0.8671, 1.724, 1.384, 0.885, 0.026, 0.099, -0.072 },
			{ 0.8741, 1.797, 1.324, 0.975, -0.01, 0.103, -0.061 },
			{ 0.8811, 1.942, 1.264, 1.035, -0.047, 0.102, -0.046 },
			{ 0.8881, 2.019, 1.19, 1.01, -0.078, 0.095, -0.03 },
			{ 0.8951, 2.045, 1.114, 0.922, -0.101, 0.085, -0.017 },
			{ 0.9021, 1.948, 1.147, 0.826, -0.113, 0.074, -0.006 },
			{ 0.9091, 1.745, 0.945, 0.771, -0.117, 0.066, 0 },
			{ 0.9161, 1.33, 0.709, 0.382, -0.115, 0.06, 0.002 },
			{ 0.9231, 1.051, 0.898, -0.102, -0.105, 0.056, 0.001 },
			{ 0.9301, 0.903, 0.808, -0.146, -0.086, 0.053, -0.003 },
			{ 0.9371, 0.742, 0.699, -0.179, -0.059, 0.049, -0.01 },
			{ 0.9441, 0.604, 0.582, -0.184, -0.032, 0.043, -0.016 },
			{ 0.951, 0.504, 0.46, -0.154, -0.019, 0.034, -0.015 },
			{ 0.958, 0.411, 0.367, -0.126, -0.01, 0.022, -0.011 },
			{ 0.965, 0.316, 0.313, -0.109, 0.005, 0.011, -0.009 },
			{ 0.972, 0.249, 0.242, -0.065, 0.005, 0.001, -0.003 },
			{ 0.979, 0.185, 0.125, -0.018, -0.011, 0.003, 0.002 },
			{ 0.986, 0.109, 0.017, 0.007, -0.025, 0.011, 0.001 },
			{ 0.993, 0.045, -0.016, 0.009, -0.017, 0.008, 0 },
			{ 1, 0, 0, 0, 0, 0, 0 },
		},
		gauche = {
			{ 0, 0, 0, 0, 0, 0, 0 },
			{ 0.0202, 0, -0.35, 0, 0, 0, 0 },
			{ 0.0403, 0, -1.2, 0, 0, 0, 0 },
			{ 0.0605, 0, -2.1, 0, 0, 0, 0 },
			{ 0.0806, 0, -2.35, 0, 0, 0, 0 },
			{ 0.1008, 0, -2.35, 0, 0, 0, 0 },
			{ 0.2326, 0, -2.35, 0, 0, 0, 0 },
			{ 0.3876, 0, -2.35, 0, 0, 0, 0 },
			{ 0.5426, 0, -2.35, 0, 0, 0, 0 },
			{ 0.6977, 0, -2.35, 0, 0, 0, 0 },
			{ 0.8372, 0, -2.35, 0, 0, 0, 0 },
			{ 0.8574, 0, -2.1, 0, 0, 0, 0 },
			{ 0.8775, 0, -1.45, 0, 0, 0, 0 },
			{ 0.8977, 0, -0.9, 0, 0, 0, 0 },
			{ 0.9178, 0, -0.5, 0, 0, 0, 0 },
			{ 0.938, 0, -0.22, 0, 0, 0, 0 },
			{ 0.9581, 0, -0.07, 0, 0, 0, 0 },
			{ 0.9783, 0, 0, 0, 0, 0, 0 },
			{ 1, 0, 0, 0, 0, 0, 0 },
		},
	},
	-- ATTENTE A (2,3 s) : la main incline le couteau, l'anneau se présente ; la planète en fait deux fois le tour et se pose.
	attenteAndromedaA = {
		duree = 2.3,
		sons = { { 0, "andromedaAttenteA" } },
		pieces = {
			Planete = { { 0.1087, 0, "lent" }, { 0.2609, 120, "lin" }, { 0.5435, 585, "vif" }, { 0.8043, 720 } },
		},
		droite = {
			{ 0, 0, 0, 0, 0, 0, 0 },
			{ 0.0196, 0.003, 0.007, 0.008, 0.002, -0.006, 0.005 },
			{ 0.0392, 0.013, 0.028, 0.028, 0.009, -0.022, 0.019 },
			{ 0.0588, 0.025, 0.058, 0.059, 0.018, -0.045, 0.039 },
			{ 0.0784, 0.04, 0.095, 0.097, 0.031, -0.073, 0.065 },
			{ 0.098, 0.055, 0.136, 0.14, 0.045, -0.103, 0.094 },
			{ 0.1176, 0.069, 0.178, 0.182, 0.06, -0.131, 0.123 },
			{ 0.1373, 0.081, 0.218, 0.221, 0.075, -0.156, 0.151 },
			{ 0.1569, 0.09, 0.252, 0.253, 0.088, -0.176, 0.175 },
			{ 0.1765, 0.096, 0.277, 0.274, 0.097, -0.187, 0.193 },
			{ 0.1961, 0.099, 0.29, 0.28, 0.1, -0.188, 0.202 },
			{ 0.2157, 0.1, 0.295, 0.277, 0.1, -0.185, 0.206 },
			{ 0.2353, 0.101, 0.299, 0.275, 0.1, -0.182, 0.208 },
			{ 0.2549, 0.101, 0.301, 0.274, 0.1, -0.181, 0.21 },
			{ 0.2745, 0.101, 0.301, 0.274, 0.1, -0.181, 0.209 },
			{ 0.2941, 0.101, 0.299, 0.275, 0.1, -0.182, 0.208 },
			{ 0.3137, 0.1, 0.296, 0.277, 0.1, -0.184, 0.206 },
			{ 0.3333, 0.099, 0.292, 0.279, 0.1, -0.187, 0.204 },
			{ 0.3529, 0.099, 0.287, 0.281, 0.1, -0.191, 0.2 },
			{ 0.3725, 0.098, 0.281, 0.284, 0.1, -0.195, 0.197 },
			{ 0.3922, 0.096, 0.275, 0.287, 0.1, -0.199, 0.193 },
			{ 0.4118, 0.095, 0.269, 0.29, 0.1, -0.204, 0.189 },
			{ 0.4314, 0.094, 0.263, 0.293, 0.1, -0.208, 0.185 },
			{ 0.451, 0.093, 0.257, 0.296, 0.1, -0.213, 0.181 },
			{ 0.4706, 0.092, 0.251, 0.299, 0.1, -0.217, 0.177 },
			{ 0.4902, 0.091, 0.246, 0.301, 0.1, -0.22, 0.174 },
			{ 0.5098, 0.09, 0.242, 0.304, 0.1, -0.223, 0.171 },
			{ 0.5294, 0.089, 0.239, 0.305, 0.1, -0.226, 0.169 },
			{ 0.549, 0.089, 0.237, 0.306, 0.1, -0.227, 0.168 },
			{ 0.5686, 0.089, 0.237, 0.306, 0.1, -0.227, 0.167 },
			{ 0.5882, 0.089, 0.236, 0.306, 0.1, -0.228, 0.167 },
			{ 0.6078, 0.089, 0.236, 0.307, 0.1, -0.228, 0.167 },
			{ 0.6275, 0.089, 0.236, 0.307, 0.1, -0.228, 0.167 },
			{ 0.6471, 0.088, 0.235, 0.307, 0.1, -0.229, 0.166 },
			{ 0.6667, 0.088, 0.234, 0.308, 0.1, -0.229, 0.166 },
			{ 0.6863, 0.088, 0.233, 0.308, 0.1, -0.23, 0.165 },
			{ 0.7059, 0.088, 0.233, 0.308, 0.1, -0.23, 0.165 },
			{ 0.7255, 0.087, 0.231, 0.307, 0.099, -0.23, 0.163 },
			{ 0.7451, 0.085, 0.221, 0.294, 0.094, -0.221, 0.156 },
			{ 0.7647, 0.08, 0.202, 0.27, 0.085, -0.205, 0.142 },
			{ 0.7843, 0.073, 0.178, 0.237, 0.073, -0.181, 0.123 },
			{ 0.8039, 0.063, 0.149, 0.198, 0.06, -0.153, 0.103 },
			{ 0.8235, 0.052, 0.118, 0.156, 0.046, -0.122, 0.081 },
			{ 0.8431, 0.04, 0.087, 0.114, 0.033, -0.091, 0.059 },
			{ 0.8627, 0.028, 0.058, 0.076, 0.022, -0.061, 0.039 },
			{ 0.8824, 0.016, 0.033, 0.043, 0.012, -0.035, 0.022 },
			{ 0.902, 0.007, 0.014, 0.018, 0.005, -0.015, 0.009 },
			{ 0.9216, 0.001, 0.002, 0.003, 0.001, -0.003, 0.002 },
			{ 0.9412, 0, 0, 0, 0, 0, 0 },
			{ 0.9608, 0, 0, 0, 0, 0, 0 },
			{ 0.9804, 0, 0, 0, 0, 0, 0 },
			{ 1, 0, 0, 0, 0, 0, 0 },
		},
	},
	-- ATTENTE B (3 s) : la main plonge et s'ouvre, le karambit fait un tour tranquille autour du doigt et se recouche ; quatre étoiles scintillent
	-- l'une après l'autre, de l'anneau à la lame.
	attenteAndromedaB = {
		duree = 3,
		sons = { { 0, "andromedaAttenteB" } },
		etoiles = { { 1.05, 2 } },
		scintille = { { 2.42, 1 }, { 2.53, 2 }, { 2.64, 3 }, { 2.75, 4 } },
		pieces = {
			AnneauX = { { 0, 0, "lin" }, { 0.0222, 0.01, "lin" }, { 0.025, 0.004, "lin" }, { 0.0278, -0.018, "lin" }, { 0.0306, -0.064, "lin" }, { 0.0333, -0.145, "lin" }, { 0.0417, -0.47, "lin" }, { 0.0444, -0.546, "lin" }, { 0.0472, -0.582, "lin" }, { 0.05, -0.589, "lin" }, { 0.0583, -0.563, "lin" }, { 0.0639, -0.601, "lin" }, { 0.0722, -0.7, "lin" }, { 0.0778, -0.784, "lin" }, { 0.0861, -0.939, "lin" }, { 0.0889, -0.98, "lin" }, { 0.0944, -1.029, "lin" }, { 0.1028, -1.061, "lin" }, { 0.1111, -1.059, "lin" }, { 0.125, -1.025, "lin" }, { 0.1444, -0.987, "lin" }, { 0.1556, -0.933, "lin" }, { 0.1639, -0.888, "lin" }, { 0.1806, -0.867, "lin" }, { 0.2028, -0.866, "lin" }, { 0.2194, -0.828, "lin" }, { 0.2444, -0.739, "lin" }, { 0.2556, -0.724, "lin" }, { 0.2722, -0.744, "lin" }, { 0.2917, -0.828, "lin" }, { 0.3222, -1.016, "lin" }, { 0.3361, -1.059, "lin" }, { 0.3639, -1.075, "lin" }, { 0.3917, -1.052, "lin" }, { 0.4361, -0.961, "lin" }, { 0.4861, -0.9, "lin" }, { 0.5417, -0.851, "lin" }, { 0.5583, -0.859, "lin" }, { 0.5722, -0.908, "lin" }, { 0.5889, -1.024, "lin" }, { 0.6056, -1.153, "lin" }, { 0.6167, -1.202, "lin" }, { 0.6278, -1.21, "lin" }, { 0.6444, -1.14, "lin" }, { 0.6556, -1.073, "lin" }, { 0.6639, -1.06, "lin" }, { 0.6722, -1.053, "lin" }, { 0.6861, -0.985, "lin" }, { 0.6972, -0.979, "lin" }, { 0.7194, -0.997, "lin" }, { 0.7389, -0.967, "lin" }, { 0.7472, -0.931, "lin" }, { 0.7639, -0.785, "lin" }, { 0.7722, -0.737, "lin" }, { 0.775, -0.708, "lin" }, { 0.7806, -0.616, "lin" }, { 0.7972, -0.236, "lin" }, { 0.8028, -0.111, "lin" }, { 0.8056, -0.061, "lin" }, { 0.8111, 0.002, "lin" }, { 0.8222, 0.059, "lin" }, { 0.8444, 0.08, "lin" }, { 0.8722, 0.079, "lin" }, { 0.9333, 0.003, "lin" }, { 1, 0 } },
			AnneauY = { { 0, 0, "lin" }, { 0.0139, -0.03, "lin" }, { 0.0278, -0.106, "lin" }, { 0.0306, -0.103, "lin" }, { 0.0361, -0.051, "lin" }, { 0.0417, 0.009, "lin" }, { 0.0444, 0.022, "lin" }, { 0.05, 0.009, "lin" }, { 0.0611, -0.083, "lin" }, { 0.075, -0.258, "lin" }, { 0.0833, -0.325, "lin" }, { 0.0944, -0.384, "lin" }, { 0.1028, -0.403, "lin" }, { 0.1111, -0.387, "lin" }, { 0.1194, -0.343, "lin" }, { 0.1306, -0.248, "lin" }, { 0.1417, -0.121, "lin" }, { 0.15, -0.029, "lin" }, { 0.1694, 0.08, "lin" }, { 0.1806, 0.14, "lin" }, { 0.1889, 0.153, "lin" }, { 0.1972, 0.154, "lin" }, { 0.2083, 0.096, "lin" }, { 0.2222, -0.017, "lin" }, { 0.25, -0.286, "lin" }, { 0.2667, -0.383, "lin" }, { 0.2778, -0.407, "lin" }, { 0.3083, -0.387, "lin" }, { 0.325, -0.386, "lin" }, { 0.3694, -0.448, "lin" }, { 0.4028, -0.44, "lin" }, { 0.4361, -0.396, "lin" }, { 0.475, -0.325, "lin" }, { 0.4944, -0.334, "lin" }, { 0.5194, -0.383, "lin" }, { 0.5417, -0.397, "lin" }, { 0.5694, -0.379, "lin" }, { 0.6, -0.309, "lin" }, { 0.6083, -0.303, "lin" }, { 0.6194, -0.328, "lin" }, { 0.6417, -0.418, "lin" }, { 0.6583, -0.451, "lin" }, { 0.6694, -0.497, "lin" }, { 0.6806, -0.597, "lin" }, { 0.6917, -0.706, "lin" }, { 0.7056, -0.828, "lin" }, { 0.7139, -0.914, "lin" }, { 0.7222, -0.953, "lin" }, { 0.7389, -0.96, "lin" }, { 0.7556, -0.926, "lin" }, { 0.7722, -0.9, "lin" }, { 0.7778, -0.911, "lin" }, { 0.7861, -0.982, "lin" }, { 0.7889, -0.983, "lin" }, { 0.7917, -0.953, "lin" }, { 0.7944, -0.89, "lin" }, { 0.7972, -0.801, "lin" }, { 0.8028, -0.594, "lin" }, { 0.8139, -0.239, "lin" }, { 0.8167, -0.161, "lin" }, { 0.8194, -0.097, "lin" }, { 0.8222, -0.051, "lin" }, { 0.825, -0.025, "lin" }, { 0.8417, 0.021, "lin" }, { 0.8583, 0.06, "lin" }, { 0.9, 0.071, "lin" }, { 0.9139, 0.08, "lin" }, { 0.9306, 0.046, "lin" }, { 0.9528, -0.026, "lin" }, { 0.9667, -0.031, "lin" }, { 0.9917, -0.002, "lin" }, { 1, 0 } },
			AnneauZ = { { 0, 0, "lin" }, { 0.0167, 0.019, "lin" }, { 0.0222, 0.045, "lin" }, { 0.025, 0.049, "lin" }, { 0.0278, 0.032, "lin" }, { 0.0306, -0.015, "lin" }, { 0.0333, -0.107, "lin" }, { 0.0389, -0.36, "lin" }, { 0.0417, -0.477, "lin" }, { 0.0444, -0.559, "lin" }, { 0.0472, -0.594, "lin" }, { 0.05, -0.599, "lin" }, { 0.0556, -0.56, "lin" }, { 0.0833, -0.344, "lin" }, { 0.1028, -0.206, "lin" }, { 0.1083, -0.134, "lin" }, { 0.1167, -0.002, "lin" }, { 0.1194, 0.03, "lin" }, { 0.125, 0.058, "lin" }, { 0.1444, 0.088, "lin" }, { 0.15, 0.077, "lin" }, { 0.1583, 0.006, "lin" }, { 0.1722, -0.117, "lin" }, { 0.1833, -0.18, "lin" }, { 0.1972, -0.21, "lin" }, { 0.2222, -0.162, "lin" }, { 0.2528, -0.052, "lin" }, { 0.2778, 0.031, "lin" }, { 0.3, 0.073, "lin" }, { 0.325, 0.072, "lin" }, { 0.3528, 0.056, "lin" }, { 0.3861, 0.037, "lin" }, { 0.4194, -0.032, "lin" }, { 0.4472, -0.091, "lin" }, { 0.4667, -0.096, "lin" }, { 0.5028, -0.047, "lin" }, { 0.5278, -0.057, "lin" }, { 0.5639, -0.029, "lin" }, { 0.6028, 0.007, "lin" }, { 0.6139, 0.033, "lin" }, { 0.625, 0.083, "lin" }, { 0.6333, 0.161, "lin" }, { 0.6472, 0.346, "lin" }, { 0.6556, 0.468, "lin" }, { 0.6639, 0.562, "lin" }, { 0.6722, 0.617, "lin" }, { 0.6778, 0.618, "lin" }, { 0.6889, 0.573, "lin" }, { 0.7, 0.496, "lin" }, { 0.7111, 0.382, "lin" }, { 0.7167, 0.302, "lin" }, { 0.7222, 0.191, "lin" }, { 0.7306, 0.007, "lin" }, { 0.7417, -0.174, "lin" }, { 0.7556, -0.349, "lin" }, { 0.7611, -0.387, "lin" }, { 0.7667, -0.385, "lin" }, { 0.775, -0.33, "lin" }, { 0.7806, -0.265, "lin" }, { 0.7972, -0.017, "lin" }, { 0.8028, 0.051, "lin" }, { 0.8083, 0.087, "lin" }, { 0.8306, 0.063, "lin" }, { 0.8833, 0.037, "lin" }, { 0.925, -0.01, "lin" }, { 0.9667, 0.016, "lin" }, { 0.9917, -0.001, "lin" }, { 1, 0 } },
			Couche = { { 0, 0, "lin" }, { 0.0444, -0.3, "lin" }, { 0.0806, 1.6, "lin" }, { 0.0944, 0.8, "lin" }, { 0.1083, -2.2, "lin" }, { 0.1222, -7.8, "lin" }, { 0.1611, -27.8, "lin" }, { 0.1806, -35.6, "lin" }, { 0.2222, -46.7, "lin" }, { 0.2389, -49.9, "lin" }, { 0.2528, -50.4, "lin" }, { 0.2667, -48.2, "lin" }, { 0.2861, -41.7, "lin" }, { 0.3139, -30.8, "lin" }, { 0.325, -27.9, "lin" }, { 0.3389, -27, "lin" }, { 0.3917, -27.7, "lin" }, { 0.4278, -29.2, "lin" }, { 0.45, -27.8, "lin" }, { 0.4694, -24.2, "lin" }, { 0.4917, -18.7, "lin" }, { 0.5083, -17.4, "lin" }, { 0.5389, -18.5, "lin" }, { 0.5611, -19.7, "lin" }, { 0.575, -18.5, "lin" }, { 0.6056, -11.8, "lin" }, { 0.6194, -11.1, "lin" }, { 0.6472, -14, "lin" }, { 0.675, -16.8, "lin" }, { 0.6944, -16.5, "lin" }, { 0.7167, -13.3, "lin" }, { 0.7639, -2.8, "lin" }, { 0.7889, 0.6, "lin" }, { 0.8139, 1.3, "lin" }, { 0.8389, -0.3, "lin" }, { 0.8667, -3.3, "lin" }, { 0.8833, -2.9, "lin" }, { 0.9194, -1.3, "lin" }, { 0.9417, 0.5, "lin" }, { 1, 0 } },
			Penche = { { 0, 0, "lin" }, { 0.0167, -1.4, "lin" }, { 0.0361, -5.4, "lin" }, { 0.0639, -14, "lin" }, { 0.1083, -31.4, "lin" }, { 0.1222, -35.1, "lin" }, { 0.1361, -36.7, "lin" }, { 0.1583, -36.1, "lin" }, { 0.1778, -33.6, "lin" }, { 0.1944, -29.6, "lin" }, { 0.2111, -23, "lin" }, { 0.2556, -1.8, "lin" }, { 0.2667, 1.9, "lin" }, { 0.2778, 3.7, "lin" }, { 0.2917, 3.2, "lin" }, { 0.325, -0.9, "lin" }, { 0.3889, -2.5, "lin" }, { 0.4417, -7.1, "lin" }, { 0.4694, -9.4, "lin" }, { 0.4861, -8.5, "lin" }, { 0.5306, -2.4, "lin" }, { 0.55, -1.8, "lin" }, { 0.6, -4.6, "lin" }, { 0.6111, -3.8, "lin" }, { 0.6444, 1.1, "lin" }, { 0.6639, 1.9, "lin" }, { 0.6778, 0.4, "lin" }, { 0.6972, -3.7, "lin" }, { 0.7333, -13.4, "lin" }, { 0.7556, -17.1, "lin" }, { 0.7778, -18.1, "lin" }, { 0.8083, -17.1, "lin" }, { 0.8333, -14, "lin" }, { 0.8722, -5.6, "lin" }, { 0.8972, -2.6, "lin" }, { 0.9167, 0.2, "lin" }, { 0.925, 0.6, "lin" }, { 0.9361, -0.4, "lin" }, { 0.9556, -3.6, "lin" }, { 0.9667, -3.3, "lin" }, { 0.9861, 0, "lin" }, { 1, 0 } },
			Tour = { { 0, -360, "lin" }, { 0.0139, -361.5, "lin" }, { 0.025, -364.5, "lin" }, { 0.0361, -369.3, "lin" }, { 0.0472, -376, "lin" }, { 0.0611, -386.8, "lin" }, { 0.0806, -404.5, "lin" }, { 0.1278, -451.4, "lin" }, { 0.1417, -462.9, "lin" }, { 0.1528, -470.2, "lin" }, { 0.1639, -475.4, "lin" }, { 0.175, -478.4, "lin" }, { 0.1861, -478.8, "lin" }, { 0.1972, -477, "lin" }, { 0.2111, -472, "lin" }, { 0.2361, -460, "lin" }, { 0.2472, -456.9, "lin" }, { 0.2639, -455.7, "lin" }, { 0.2806, -454.8, "lin" }, { 0.2917, -452.7, "lin" }, { 0.3028, -448.5, "lin" }, { 0.3222, -439.1, "lin" }, { 0.3444, -433.9, "lin" }, { 0.3556, -429.2, "lin" }, { 0.375, -416.9, "lin" }, { 0.3917, -404.1, "lin" }, { 0.4056, -391, "lin" }, { 0.4333, -361.1, "lin" }, { 0.45, -341.5, "lin" }, { 0.4611, -326.9, "lin" }, { 0.4694, -314.8, "lin" }, { 0.4861, -287.7, "lin" }, { 0.4972, -270, "lin" }, { 0.5028, -261.8, "lin" }, { 0.5167, -245.1, "lin" }, { 0.5389, -220.5, "lin" }, { 0.5583, -198.7, "lin" }, { 0.5722, -185, "lin" }, { 0.5861, -173.6, "lin" }, { 0.6111, -155.2, "lin" }, { 0.6444, -128, "lin" }, { 0.6667, -112.5, "lin" }, { 0.6889, -96.7, "lin" }, { 0.7167, -73.7, "lin" }, { 0.7611, -34.3, "lin" }, { 0.7778, -21.3, "lin" }, { 0.7889, -14.1, "lin" }, { 0.8028, -7.2, "lin" }, { 0.8194, -1.3, "lin" }, { 0.8389, 2.9, "lin" }, { 0.8556, 4.2, "lin" }, { 0.8944, 3.7, "lin" }, { 0.9139, 4.5, "lin" }, { 0.9306, 2.7, "lin" }, { 0.9556, -1.3, "lin" }, { 0.9722, -1.2, "lin" }, { 0.9917, 0, "lin" }, { 1, 0 } },
		},
		droite = {
			{ 0, 0, 0, 0, 0, 0, 0 },
			{ 0.0149, -0.02, -0.05, -0.004, -0.007, 0.006, -0.002 },
			{ 0.0299, -0.025, -0.1, 0.068, -0.023, 0.018, -0.003 },
			{ 0.0448, 0.422, 0.383, 0.387, -0.049, 0.032, -0.004 },
			{ 0.0597, 0.39, 0.316, 0.428, -0.082, 0.045, -0.001 },
			{ 0.0746, 0.29, 0.264, 0.649, -0.12, 0.062, 0.003 },
			{ 0.0896, 0.196, 0.326, 0.881, -0.159, 0.087, 0.003 },
			{ 0.1045, 0.123, 0.29, 0.928, -0.189, 0.122, -0.005 },
			{ 0.1194, -0.041, 0.191, 0.844, -0.201, 0.164, -0.021 },
			{ 0.1343, -0.03, 0.142, 0.695, -0.192, 0.208, -0.046 },
			{ 0.1493, 0.003, 0.08, 0.5, -0.169, 0.247, -0.076 },
			{ 0.1642, 0.177, -0.079, 0.308, -0.139, 0.279, -0.105 },
			{ 0.1791, 0.335, -0.17, 0.158, -0.104, 0.301, -0.133 },
			{ 0.194, 0.462, -0.236, 0.083, -0.062, 0.311, -0.158 },
			{ 0.209, 0.609, -0.237, 0.046, -0.005, 0.31, -0.186 },
			{ 0.2239, 0.87, -0.104, -0.015, 0.062, 0.302, -0.216 },
			{ 0.2388, 1.225, 0.136, -0.069, 0.128, 0.282, -0.238 },
			{ 0.2537, 1.633, 0.451, -0.079, 0.181, 0.248, -0.243 },
			{ 0.2687, 2.056, 0.84, -0.036, 0.2, 0.214, -0.229 },
			{ 0.2836, 2.461, 1.242, 0.035, 0.184, 0.191, -0.204 },
			{ 0.2985, 2.799, 1.6, 0.106, 0.147, 0.173, -0.173 },
			{ 0.3134, 2.989, 1.873, 0.177, 0.111, 0.153, -0.143 },
			{ 0.3284, 2.995, 2.059, 0.24, 0.093, 0.14, -0.126 },
			{ 0.3433, 2.875, 2.173, 0.282, 0.089, 0.138, -0.124 },
			{ 0.3582, 2.71, 2.251, 0.328, 0.089, 0.139, -0.124 },
			{ 0.3731, 2.539, 2.27, 0.365, 0.088, 0.141, -0.124 },
			{ 0.3881, 2.39, 2.24, 0.373, 0.085, 0.145, -0.126 },
			{ 0.403, 2.27, 2.19, 0.342, 0.082, 0.153, -0.13 },
			{ 0.4179, 2.18, 2.154, 0.274, 0.076, 0.163, -0.134 },
			{ 0.4328, 2.118, 2.13, 0.183, 0.067, 0.169, -0.134 },
			{ 0.4478, 2.077, 2.09, 0.084, 0.052, 0.17, -0.128 },
			{ 0.4627, 2.043, 2.027, -0.01, 0.035, 0.164, -0.117 },
			{ 0.4776, 2.015, 1.922, -0.072, 0.019, 0.147, -0.099 },
			{ 0.4925, 2.008, 1.76, -0.079, 0.017, 0.123, -0.084 },
			{ 0.5075, 1.999, 1.567, -0.048, 0.028, 0.109, -0.079 },
			{ 0.5224, 1.97, 1.354, 0.015, 0.042, 0.101, -0.079 },
			{ 0.5373, 1.961, 1.152, 0.094, 0.053, 0.099, -0.083 },
			{ 0.5522, 1.984, 1.048, 0.174, 0.058, 0.105, -0.088 },
			{ 0.5672, 2.067, 1.058, 0.275, 0.053, 0.107, -0.088 },
			{ 0.5821, 2.192, 1.147, 0.407, 0.038, 0.101, -0.078 },
			{ 0.597, 2.293, 1.301, 0.552, 0.018, 0.087, -0.061 },
			{ 0.6119, 2.328, 1.455, 0.683, 0.016, 0.072, -0.051 },
			{ 0.6269, 2.276, 1.547, 0.769, 0.032, 0.063, -0.052 },
			{ 0.6418, 2.101, 1.562, 0.776, 0.052, 0.063, -0.059 },
			{ 0.6567, 1.865, 1.584, 0.732, 0.065, 0.068, -0.067 },
			{ 0.6716, 1.697, 1.607, 0.767, 0.067, 0.077, -0.074 },
			{ 0.6866, 1.674, 1.52, 0.793, 0.053, 0.089, -0.076 },
			{ 0.7015, 1.687, 1.439, 0.876, 0.024, 0.099, -0.071 },
			{ 0.7164, 1.755, 1.309, 0.99, -0.011, 0.103, -0.06 },
			{ 0.7313, 1.934, 1.259, 1.017, -0.048, 0.102, -0.045 },
			{ 0.7463, 2.02, 1.216, 1.008, -0.079, 0.095, -0.03 },
			{ 0.7612, 2.039, 1.145, 0.922, -0.101, 0.085, -0.016 },
			{ 0.7761, 1.856, 1.05, 0.886, -0.113, 0.074, -0.006 },
			{ 0.791, 1.571, 0.722, 0.739, -0.117, 0.066, 0 },
			{ 0.806, 1.228, 0.758, 0.225, -0.115, 0.06, 0.002 },
			{ 0.8209, 1.052, 0.898, -0.101, -0.105, 0.056, 0.001 },
			{ 0.8358, 0.906, 0.81, -0.146, -0.087, 0.053, -0.003 },
			{ 0.8507, 0.746, 0.702, -0.178, -0.06, 0.049, -0.01 },
			{ 0.8657, 0.608, 0.587, -0.184, -0.033, 0.043, -0.016 },
			{ 0.8806, 0.507, 0.465, -0.156, -0.019, 0.034, -0.015 },
			{ 0.8955, 0.416, 0.37, -0.127, -0.011, 0.023, -0.011 },
			{ 0.9104, 0.321, 0.316, -0.11, 0.004, 0.012, -0.009 },
			{ 0.9254, 0.253, 0.248, -0.068, 0.006, 0.002, -0.003 },
			{ 0.9403, 0.19, 0.135, -0.021, -0.009, 0.002, 0.002 },
			{ 0.9552, 0.115, 0.023, 0.006, -0.025, 0.01, 0.001 },
			{ 0.9701, 0.049, -0.016, 0.009, -0.019, 0.009, 0 },
			{ 0.9851, 0.006, -0.003, 0.001, -0.002, 0.001, 0 },
			{ 1, 0, 0, 0, 0, 0, 0 },
		},
	},
	-- COUP 1 : le troisième geste. Coupe franche : la main est déjà en bas à gauche, paume en l'air, lame devant ; elle traverse l'écran (la lame au centre
	-- à 0,12 s), sort à droite, et revient par le bas.
	coupAndromeda1 = {
		fondu = 0.001,
		brasFin = { 0.56, 0.76 }, brasStable = true,
		epaule = { -3.5, -5, -1.2, 0.2, 0.26 }, -- (x, y, z, puis de t1 à t2 elle rejoint l'épaule de tous les coups : lu par ArenaJeu si la retouche de NOTES.md est faite, sinon ignoré)
		sons = { { 0.08, "andromedaSwish1", 1, 1 } },
		pieces = {},
		piste = piste({
			{ 0, -5, -1.928, 1.383, 0.2428, -0.767, 0.5906, 0.0623 },
			{ 0.0083, -4.803, -1.653, 1.372, 0.2174, -0.7566, 0.6149, 0.0466 },
			{ 0.0166, -4.594, -1.235, 1.361, 0.191, -0.7542, 0.6273, 0.0334 },
			{ 0.0249, -4.337, -0.734, 1.356, 0.1673, -0.7576, 0.6306, 0.0218 },
			{ 0.0332, -4.07, -0.258, 1.349, 0.1423, -0.7623, 0.6313, 0.0094 },
			{ 0.0415, -3.775, 0.128, 1.342, -0.1243, 0.7629, -0.6345, 0.0052 },
			{ 0.0498, -3.475, 0.369, 1.329, -0.0994, 0.7517, -0.6515, 0.0232 },
			{ 0.0581, -3.163, 0.593, 1.311, -0.0737, 0.7396, -0.6676, 0.0426 },
			{ 0.0664, -2.849, 0.786, 1.285, -0.044, 0.7286, -0.6804, 0.0653 },
			{ 0.0747, -2.532, 0.946, 1.249, -0.0105, 0.7174, -0.6906, 0.0907 },
			{ 0.083, -2.201, 1.078, 1.201, 0.029, 0.7105, -0.6925, 0.1214 },
			{ 0.0913, -1.857, 1.192, 1.144, 0.0721, 0.7059, -0.6874, 0.1551 },
			{ 0.1079, -1.105, 1.369, 1.01, 0.1622, 0.6956, -0.6617, 0.2281 },
			{ 0.1245, -0.317, 1.427, 0.892, 0.2358, 0.6797, -0.6293, 0.2939 },
			{ 0.1411, 0.513, 1.354, 0.794, 0.293, 0.6635, -0.5936, 0.3488 },
			{ 0.1494, 0.982, 1.273, 0.738, 0.3194, 0.6556, -0.5701, 0.3783 },
			{ 0.1577, 1.487, 1.176, 0.678, 0.3441, 0.6472, -0.5425, 0.4104 },
			{ 0.166, 2.172, 1.04, 0.595, 0.3688, 0.6359, -0.5034, 0.4542 },
			{ 0.1743, 3.005, 0.882, 0.511, 0.3882, 0.6241, -0.4572, 0.5008 },
			{ 0.1826, 3.935, 0.689, 0.432, 0.4014, 0.6114, -0.4073, 0.547 },
			{ 0.1909, 4.898, 0.481, 0.361, 0.4081, 0.5994, -0.3562, 0.5893 },
			{ 0.1991, 5.806, 0.283, 0.3, 0.4112, 0.5871, -0.3065, 0.6263 },
			{ 0.2074, 6.531, 0.112, 0.251, 0.4103, 0.5753, -0.2645, 0.6563 },
			{ 0.2157, 6.867, -0.005, 0.216, 0.4038, 0.5665, -0.2413, 0.6766 },
			{ 0.224, 7.07, -0.092, 0.188, 0.3947, 0.5588, -0.2277, 0.6929 },
			{ 0.2323, 7.227, -0.149, 0.165, 0.3834, 0.5518, -0.2226, 0.7064 },
			{ 0.2489, 7.638, -0.26, 0.12, 0.36, 0.5355, -0.2127, 0.7337 },
			{ 0.2572, 7.811, -0.316, 0.099, 0.3476, 0.5269, -0.2083, 0.747 },
			{ 0.2655, 7.897, -0.375, 0.079, 0.3345, 0.5186, -0.205, 0.7597 },
			{ 0.2738, 7.867, -0.436, 0.062, 0.3206, 0.5107, -0.2032, 0.7715 },
			{ 0.2904, 7.76, -0.601, 0.029, 0.2907, 0.4935, -0.202, 0.7945 },
			{ 0.3153, 7.598, -0.931, -0.013, 0.2415, 0.4638, -0.2033, 0.8278 },
			{ 0.3568, 7.313, -1.535, -0.062, 0.1517, 0.4071, -0.2064, 0.8768 },
			{ 0.3734, 7.191, -1.732, -0.076, 0.1153, 0.3824, -0.2049, 0.8936 },
			{ 0.3817, 7.125, -1.811, -0.081, 0.0973, 0.3697, -0.2033, 0.9014 },
			{ 0.39, 6.959, -1.925, -0.083, 0.0772, 0.3582, -0.2048, 0.9076 },
			{ 0.3983, 6.672, -2.089, -0.079, 0.0541, 0.3487, -0.2102, 0.9118 },
			{ 0.4066, 6.3, -2.287, -0.071, 0.0283, 0.3412, -0.2185, 0.9138 },
			{ 0.4232, 5.446, -2.719, -0.044, -0.0281, 0.3312, -0.2386, 0.9125 },
			{ 0.4315, 5.043, -2.919, -0.029, -0.0567, 0.3275, -0.2473, 0.9101 },
			{ 0.4398, 4.712, -3.084, -0.014, -0.0835, 0.3227, -0.2531, 0.9082 },
			{ 0.4481, 4.496, -3.198, -0.003, -0.1069, 0.3149, -0.2544, 0.9081 },
			{ 0.4564, 4.345, -3.249, 0.004, -0.1268, 0.305, -0.2517, 0.9097 },
			{ 0.4647, 4.087, -3.252, 0.011, -0.1465, 0.2982, -0.2491, 0.9097 },
			{ 0.473, 3.77, -3.218, 0.021, -0.1658, 0.2905, -0.2466, 0.9096 },
			{ 0.4813, 3.452, -3.155, 0.038, -0.1843, 0.2759, -0.2442, 0.9112 },
			{ 0.4896, 3.191, -3.07, 0.066, -0.2013, 0.2478, -0.2417, 0.9163 },
			{ 0.4979, 3.028, -2.995, 0.106, -0.217, 0.2085, -0.2388, 0.9232 },
			{ 0.5062, 2.943, -2.932, 0.152, -0.2313, 0.1648, -0.2349, 0.9296 },
			{ 0.5145, 2.83, -2.813, 0.196, -0.2426, 0.1218, -0.2291, 0.9348 },
			{ 0.5228, 2.69, -2.648, 0.239, -0.251, 0.0798, -0.2221, 0.9388 },
			{ 0.5311, 2.527, -2.452, 0.276, -0.2554, 0.0398, -0.2148, 0.9418 },
			{ 0.5477, 2.171, -2.024, 0.329, -0.2509, -0.0311, -0.1994, 0.9467 },
			{ 0.556, 1.995, -1.817, 0.343, -0.2431, -0.0611, -0.1907, 0.9491 },
			{ 0.5643, 1.834, -1.631, 0.351, -0.233, -0.0873, -0.1808, 0.9515 },
			{ 0.5726, 1.697, -1.476, 0.352, -0.2214, -0.1086, -0.1689, 0.9543 },
			{ 0.5809, 1.589, -1.37, 0.353, -0.2121, -0.1274, -0.1566, 0.9562 },
			{ 0.6057, 1.312, -1.139, 0.357, -0.1965, -0.1686, -0.1234, 0.958 },
			{ 0.6306, 1.044, -0.937, 0.345, -0.1964, -0.1815, -0.1039, 0.958 },
			{ 0.6472, 0.877, -0.787, 0.308, -0.1895, -0.1673, -0.096, 0.9627 },
			{ 0.6638, 0.724, -0.638, 0.249, -0.1676, -0.1406, -0.0924, 0.9714 },
			{ 0.6804, 0.593, -0.498, 0.178, -0.1288, -0.1079, -0.0893, 0.9817 },
			{ 0.697, 0.489, -0.36, 0.101, -0.0806, -0.0729, -0.0739, 0.9913 },
			{ 0.7136, 0.404, -0.221, 0.036, -0.0366, -0.0399, -0.0414, 0.9977 },
			{ 0.7219, 0.357, -0.169, 0.022, -0.024, -0.0295, -0.0289, 0.9989 },
			{ 0.7302, 0.303, -0.135, 0.021, -0.0184, -0.0242, -0.0231, 0.9993 },
			{ 0.7468, 0.186, -0.1, 0.04, -0.0202, -0.0234, -0.0251, 0.9992 },
			{ 0.7717, 0.038, -0.023, 0.012, -0.0052, -0.0057, -0.0063, 0.9999 },
			{ 0.78, 0, 0, 0 },
		}),
		pisteG = piste({
			{ 0, 0, 0, 0 },
			{ 0.03, 0, -2.35, 0 },
			{ 0.46, 0, -2.35, 0 },
			{ 0.52, 0, -1.3, 0 },
			{ 0.58, 0, -0.55, 0 },
			{ 0.64, 0, -0.15, 0 },
			{ 0.7, 0, 0, 0 },
			{ 0.78, 0, 0, 0 },
		}),
	},
	-- COUP 2 : le quatrième geste. La main plonge, puis monte d'un trait, poing fermé, la lame dessous ; elle traverse le centre à 0,13 s, reste en haut,
	-- redescend et se recouche.
	coupAndromeda2 = {
		fondu = 0.05,
		brasFin = { 0.56, 0.76 }, brasStable = true,
		sons = { { 0.095, "andromedaSwish2", 1, 1 } },
		pieces = {},
		piste = piste({
			{ 0, 0, 0, 0 },
			{ 0.0083, 0.186, -0.183, -0.007, -0.0102, 0.0043, -0.0389, 0.9992 },
			{ 0.0166, 0.436, -0.492, -0.042, -0.0222, 0.0352, -0.0959, 0.9945 },
			{ 0.0249, 0.605, -0.812, -0.087, -0.0369, 0.0886, -0.1515, 0.9838 },
			{ 0.0332, 0.683, -1.078, -0.109, -0.0597, 0.1483, -0.1915, 0.9684 },
			{ 0.0415, 0.718, -1.257, -0.089, -0.093, 0.1999, -0.2113, 0.9522 },
			{ 0.0498, 0.744, -1.316, -0.025, -0.1363, 0.2339, -0.2152, 0.9383 },
			{ 0.0581, 0.705, -1.232, 0.08, -0.1876, 0.2532, -0.2118, 0.9251 },
			{ 0.0664, 0.56, -1.004, 0.215, -0.2427, 0.2681, -0.2092, 0.9085 },
			{ 0.0747, 0.34, -0.659, 0.364, -0.291, 0.2885, -0.2191, 0.8855 },
			{ 0.083, 0.074, -0.26, 0.507, -0.3223, 0.3247, -0.2498, 0.8534 },
			{ 0.0913, -0.196, 0.109, 0.651, -0.3441, 0.3729, -0.2921, 0.8107 },
			{ 0.0996, -0.438, 0.521, 0.749, -0.3441, 0.4312, -0.3207, 0.7699 },
			{ 0.1079, -0.616, 0.969, 0.769, -0.3207, 0.4936, -0.3172, 0.7435 },
			{ 0.1162, -0.688, 1.414, 0.73, -0.2855, 0.5489, -0.2851, 0.7321 },
			{ 0.1245, -0.68, 1.825, 0.669, -0.2595, 0.5944, -0.2332, 0.7246 },
			{ 0.1411, -0.574, 2.597, 0.534, -0.2292, 0.6679, -0.1084, 0.6997 },
			{ 0.1494, -0.492, 2.973, 0.447, -0.2121, 0.6996, -0.0375, 0.6813 },
			{ 0.1577, -0.391, 3.315, 0.365, -0.1901, 0.7235, 0.0222, 0.6633 },
			{ 0.166, -0.239, 3.619, 0.286, -0.1609, 0.74, 0.069, 0.6494 },
			{ 0.1743, -0.029, 3.851, 0.219, -0.1286, 0.7464, 0.0931, 0.6463 },
			{ 0.1826, 0.229, 4.037, 0.158, -0.094, 0.7464, 0.1023, 0.6508 },
			{ 0.1909, 0.538, 4.164, 0.093, -0.0547, 0.7385, 0.0986, 0.6647 },
			{ 0.1991, 0.878, 4.272, 0.027, -0.0126, 0.7265, 0.0904, 0.681 },
			{ 0.2157, 1.55, 4.403, -0.103, 0.068, 0.7019, 0.0644, 0.7061 },
			{ 0.224, 1.814, 4.443, -0.154, 0.097, 0.6991, 0.0485, 0.7067 },
			{ 0.2323, 2.017, 4.478, -0.198, 0.1202, 0.7018, 0.0325, 0.7014 },
			{ 0.2406, 2.142, 4.506, -0.233, 0.1366, 0.7112, 0.0163, 0.6894 },
			{ 0.2572, 2.271, 4.559, -0.282, 0.1551, 0.7347, -0.0136, 0.6603 },
			{ 0.2821, 2.38, 4.651, -0.343, 0.1675, 0.7543, -0.0432, 0.6333 },
			{ 0.2987, 2.413, 4.708, -0.381, 0.1681, 0.7549, -0.0524, 0.6317 },
			{ 0.3236, 2.416, 4.759, -0.429, 0.1547, 0.7406, -0.0554, 0.6515 },
			{ 0.3485, 2.387, 4.755, -0.454, 0.1254, 0.7124, -0.0497, 0.6887 },
			{ 0.3817, 2.324, 4.713, -0.449, 0.086, 0.6731, -0.0309, 0.7339 },
			{ 0.4066, 2.256, 4.682, -0.428, 0.0651, 0.65, -0.0073, 0.7571 },
			{ 0.4315, 2.159, 4.656, -0.401, 0.0566, 0.6375, 0.0271, 0.7679 },
			{ 0.4564, 2.044, 4.618, -0.363, 0.0588, 0.6365, 0.0644, 0.7663 },
			{ 0.473, 1.99, 4.552, -0.322, 0.0616, 0.6429, 0.0727, 0.76 },
			{ 0.4813, 1.975, 4.499, -0.294, 0.0618, 0.6475, 0.0684, 0.7565 },
			{ 0.4896, 1.971, 4.422, -0.258, 0.0602, 0.6529, 0.0551, 0.7531 },
			{ 0.4979, 1.971, 4.318, -0.213, 0.0567, 0.6574, 0.0334, 0.7506 },
			{ 0.5062, 1.959, 4.187, -0.162, 0.0515, 0.6585, 0.0089, 0.7507 },
			{ 0.5145, 1.921, 4.033, -0.107, 0.0454, 0.6541, -0.0136, 0.7549 },
			{ 0.5228, 1.861, 3.85, -0.045, 0.0393, 0.6437, -0.0344, 0.7635 },
			{ 0.5311, 1.783, 3.634, 0.033, 0.0347, 0.6276, -0.0577, 0.7756 },
			{ 0.5394, 1.693, 3.406, 0.131, 0.0328, 0.6092, -0.0889, 0.7873 },
			{ 0.5477, 1.582, 3.197, 0.252, 0.033, 0.5886, -0.1341, 0.7965 },
			{ 0.556, 1.428, 3.038, 0.389, 0.0271, 0.5578, -0.1947, 0.8063 },
			{ 0.5643, 1.243, 2.914, 0.526, 0.0135, 0.5136, -0.2636, 0.8165 },
			{ 0.5726, 1.085, 2.74, 0.618, 0.0027, 0.4659, -0.3226, 0.8239 },
			{ 0.5809, 0.982, 2.494, 0.656, -0.0046, 0.4229, -0.3641, 0.8298 },
			{ 0.5891, 0.908, 2.227, 0.666, -0.0194, 0.3828, -0.3929, 0.8359 },
			{ 0.6057, 0.75, 1.758, 0.698, -0.0856, 0.2972, -0.4373, 0.8445 },
			{ 0.614, 0.646, 1.505, 0.711, -0.1152, 0.2443, -0.4679, 0.8415 },
			{ 0.6223, 0.548, 1.241, 0.681, -0.1288, 0.1936, -0.485, 0.843 },
			{ 0.6306, 0.502, 1.024, 0.556, -0.1176, 0.1676, -0.4492, 0.8696 },
			{ 0.6389, 0.472, 0.843, 0.394, -0.0992, 0.1598, -0.3883, 0.9021 },
			{ 0.6472, 0.412, 0.66, 0.258, -0.0938, 0.1584, -0.3387, 0.9227 },
			{ 0.6555, 0.312, 0.46, 0.177, -0.1044, 0.1504, -0.3114, 0.9325 },
			{ 0.6638, 0.184, 0.258, 0.195, -0.1399, 0.1189, -0.3064, 0.934 },
			{ 0.6721, 0.055, 0.085, 0.285, -0.19, 0.0676, -0.3081, 0.9297 },
			{ 0.6804, -0.049, -0.032, 0.412, -0.2422, 0.0087, -0.3017, 0.9221 },
			{ 0.6887, -0.11, -0.101, 0.489, -0.274, -0.0237, -0.2764, 0.9208 },
			{ 0.697, -0.115, -0.148, 0.473, -0.2707, -0.0165, -0.2369, 0.9329 },
			{ 0.7053, -0.11, -0.193, 0.402, -0.2338, -0.0049, -0.1997, 0.9515 },
			{ 0.7136, -0.138, -0.223, 0.296, -0.1642, -0.0048, -0.1633, 0.9728 },
			{ 0.7219, -0.153, -0.221, 0.195, -0.0897, -0.012, -0.1263, 0.9879 },
			{ 0.7302, -0.121, -0.178, 0.119, -0.033, -0.017, -0.0883, 0.9954 },
			{ 0.7385, -0.071, -0.12, 0.07, -0.0055, -0.0127, -0.0536, 0.9985 },
			{ 0.7468, -0.032, -0.075, 0.04, -0.0087, 0.0033, -0.0255, 0.9996 },
			{ 0.7551, -0.017, -0.05, 0.015, -0.0237, 0.0248, -0.0089, 0.9994 },
			{ 0.7634, -0.014, -0.035, 0, -0.0307, 0.0342, -0.0028, 0.9989 },
			{ 0.7717, -0.009, -0.019, -0.004, -0.0204, 0.023, -0.0015, 0.9995 },
			{ 0.78, 0, 0, 0 },
		}),
		pisteG = piste({
			{ 0, 0, 0, 0 },
			{ 0.03, 0, -2.35, 0 },
			{ 0.46, 0, -2.35, 0 },
			{ 0.5, 0, -1.9, 0 },
			{ 0.54, 0, -1.2, 0 },
			{ 0.58, 0, -0.45, 0 },
			{ 0.62, 0, -0.05, 0 },
			{ 0.66, 0, 0, 0 },
			{ 0.78, 0, 0, 0 },
		}),
	},
	-- COUPE (après un kill) : le même balayage de gauche à droite (la lame au centre vers 0,18 s), puis le karambit revient en finissant un tour autour du doigt.
	coupeAndromeda = {
		fondu = 0.09,
		brasFin = { 0.56, 0.76 }, brasStable = true,
		epaule = { -3.5, -5, -1.2, 0.24, 0.3 }, -- (x, y, z, puis de t1 à t2 elle rejoint l'épaule de tous les coups : lu par ArenaJeu si la retouche de NOTES.md est faite, sinon ignoré)
		entreeBas = { seuilX = -4, y = -4.2, t1 = 0.045, t2 = 0.075, fin = 0.14 },
		sons = { { 0.165, "andromedaSwish1", 1, 1 }, { 0.38, "andromedaTour", 1, 1 } },
		etoiles = { { 0.43, 0.72 } },
		pieces = {
			AnneauX = { { 0, 0, "lin" }, { 0.0417, 0.003, "lin" }, { 0.1333, 0, "lin" }, { 0.1417, -0.007, "lin" }, { 0.1833, 0, "lin" }, { 0.225, -0.007, "lin" }, { 0.275, 0, "lin" }, { 0.2917, 0, "lin" }, { 0.3083, 0.05, "lin" }, { 0.325, 0.065, "lin" }, { 0.3417, -0.027, "lin" }, { 0.3583, -0.243, "lin" }, { 0.375, -0.424, "lin" }, { 0.3917, -0.546, "lin" }, { 0.4083, -0.635, "lin" }, { 0.4167, -0.706, "lin" }, { 0.425, -0.766, "lin" }, { 0.4333, -0.791, "lin" }, { 0.4417, -0.802, "lin" }, { 0.475, -0.798, "lin" }, { 0.4833, -0.809, "lin" }, { 0.4917, -0.831, "lin" }, { 0.5, -0.868, "lin" }, { 0.5083, -0.919, "lin" }, { 0.525, -1.063, "lin" }, { 0.5333, -1.141, "lin" }, { 0.5417, -1.245, "lin" }, { 0.5583, -1.404, "lin" }, { 0.5667, -1.452, "lin" }, { 0.575, -1.517, "lin" }, { 0.5833, -1.555, "lin" }, { 0.5917, -1.531, "lin" }, { 0.6, -1.487, "lin" }, { 0.6167, -1.318, "lin" }, { 0.6333, -1.021, "lin" }, { 0.6417, -0.84, "lin" }, { 0.6583, -0.537, "lin" }, { 0.6833, -0.122, "lin" }, { 0.7, 0.016, "lin" }, { 0.7167, 0.063, "lin" }, { 0.7333, 0.048, "lin" }, { 0.7583, -0.001, "lin" }, { 0.775, -0.007, "lin" }, { 0.8, 0 } },
			AnneauY = { { 0, 0, "lin" }, { 0.0417, 0.002, "lin" }, { 0.2167, 0, "lin" }, { 0.2917, 0, "lin" }, { 0.3, -0.09, "lin" }, { 0.3083, -0.161, "lin" }, { 0.3167, -0.248, "lin" }, { 0.3333, -0.407, "lin" }, { 0.3417, -0.505, "lin" }, { 0.35, -0.485, "lin" }, { 0.3667, -0.492, "lin" }, { 0.3917, -0.528, "lin" }, { 0.4083, -0.522, "lin" }, { 0.425, -0.383, "lin" }, { 0.4417, -0.334, "lin" }, { 0.4583, -0.34, "lin" }, { 0.4833, -0.38, "lin" }, { 0.5, -0.381, "lin" }, { 0.5167, -0.353, "lin" }, { 0.5333, -0.296, "lin" }, { 0.5417, -0.304, "lin" }, { 0.55, -0.333, "lin" }, { 0.5583, -0.409, "lin" }, { 0.5667, -0.498, "lin" }, { 0.5833, -0.737, "lin" }, { 0.6, -0.937, "lin" }, { 0.6167, -1.166, "lin" }, { 0.625, -1.254, "lin" }, { 0.6333, -1.314, "lin" }, { 0.6417, -1.31, "lin" }, { 0.65, -1.269, "lin" }, { 0.6667, -1.072, "lin" }, { 0.6833, -0.632, "lin" }, { 0.7, -0.256, "lin" }, { 0.7083, -0.136, "lin" }, { 0.7167, -0.031, "lin" }, { 0.725, 0.005, "lin" }, { 0.7333, 0.022, "lin" }, { 0.75, 0.019, "lin" }, { 0.7667, 0.002, "lin" }, { 0.8, 0 } },
			AnneauZ = { { 0, 0, "lin" }, { 0.05, 0.004, "lin" }, { 0.125, -0.006, "lin" }, { 0.225, 0.004, "lin" }, { 0.2917, 0, "lin" }, { 0.3, 0.035, "lin" }, { 0.3083, 0.094, "lin" }, { 0.3167, 0.192, "lin" }, { 0.325, 0.307, "lin" }, { 0.3417, 0.489, "lin" }, { 0.35, 0.491, "lin" }, { 0.3583, 0.462, "lin" }, { 0.3667, 0.415, "lin" }, { 0.3833, 0.272, "lin" }, { 0.4, 0.12, "lin" }, { 0.4083, 0.053, "lin" }, { 0.4167, 0.005, "lin" }, { 0.425, -0.03, "lin" }, { 0.4417, -0.055, "lin" }, { 0.4917, -0.056, "lin" }, { 0.5167, -0.031, "lin" }, { 0.5417, 0.06, "lin" }, { 0.5667, 0.154, "lin" }, { 0.575, 0.221, "lin" }, { 0.5833, 0.316, "lin" }, { 0.6, 0.581, "lin" }, { 0.6083, 0.706, "lin" }, { 0.6167, 0.785, "lin" }, { 0.625, 0.82, "lin" }, { 0.6333, 0.794, "lin" }, { 0.6667, 0.471, "lin" }, { 0.6833, 0.287, "lin" }, { 0.7, 0.143, "lin" }, { 0.7167, 0.062, "lin" }, { 0.75, -0.001, "lin" }, { 0.8, 0 } },
			Couche = { { 0, 0, "lin" }, { 0.3083, -0.3, "lin" }, { 0.3667, -7.3, "lin" }, { 0.4167, -13.8, "lin" }, { 0.4417, -17.6, "lin" }, { 0.475, -19.4, "lin" }, { 0.4917, -20.4, "lin" }, { 0.5, -20, "lin" }, { 0.5167, -17.1, "lin" }, { 0.5417, -7.9, "lin" }, { 0.55, -5.6, "lin" }, { 0.5583, -4.7, "lin" }, { 0.5667, -5.2, "lin" }, { 0.5917, -9.2, "lin" }, { 0.6083, -10, "lin" }, { 0.625, -8.6, "lin" }, { 0.6583, -3.5, "lin" }, { 0.7, -0.5, "lin" }, { 0.7417, -0.6, "lin" }, { 0.7667, 0.3, "lin" }, { 0.8, 0 } },
			Penche = { { 0, 0, "lin" }, { 0.3, 0, "lin" }, { 0.3167, -1.5, "lin" }, { 0.35, -8.1, "lin" }, { 0.3667, -9.6, "lin" }, { 0.3833, -9, "lin" }, { 0.4083, -6.7, "lin" }, { 0.425, -3.1, "lin" }, { 0.4417, -1.3, "lin" }, { 0.475, 0.5, "lin" }, { 0.5, -1, "lin" }, { 0.5333, -4.4, "lin" }, { 0.5417, -4.3, "lin" }, { 0.55, -3.3, "lin" }, { 0.5667, 0.4, "lin" }, { 0.575, 1.7, "lin" }, { 0.5833, 2, "lin" }, { 0.5917, 1.4, "lin" }, { 0.6083, -2.4, "lin" }, { 0.6333, -9.3, "lin" }, { 0.65, -12.2, "lin" }, { 0.675, -14, "lin" }, { 0.6917, -14.3, "lin" }, { 0.7083, -12.8, "lin" }, { 0.725, -9, "lin" }, { 0.75, -1.4, "lin" }, { 0.7583, -0.2, "lin" }, { 0.8, 0 } },
			Tour = { { 0, -360, "lin" }, { 0.3, -360, "lin" }, { 0.3083, -359.4, "lin" }, { 0.3167, -357.8, "lin" }, { 0.325, -355.2, "lin" }, { 0.3333, -351.7, "lin" }, { 0.35, -342.2, "lin" }, { 0.3833, -319.5, "lin" }, { 0.4, -310.3, "lin" }, { 0.4083, -306.9, "lin" }, { 0.4167, -293.2, "lin" }, { 0.425, -277.9, "lin" }, { 0.4333, -264.7, "lin" }, { 0.4417, -253.5, "lin" }, { 0.45, -244, "lin" }, { 0.4917, -200.9, "lin" }, { 0.5167, -178.1, "lin" }, { 0.5417, -158.1, "lin" }, { 0.55, -150.2, "lin" }, { 0.5667, -132.6, "lin" }, { 0.575, -125.1, "lin" }, { 0.5917, -112.3, "lin" }, { 0.6, -105.3, "lin" }, { 0.6083, -97.3, "lin" }, { 0.6167, -87.9, "lin" }, { 0.6417, -55.3, "lin" }, { 0.65, -45.3, "lin" }, { 0.6583, -36.3, "lin" }, { 0.6667, -28.5, "lin" }, { 0.675, -22.2, "lin" }, { 0.7, -6.6, "lin" }, { 0.7083, -2.2, "lin" }, { 0.7167, 0.9, "lin" }, { 0.725, 2.6, "lin" }, { 0.7333, 3.2, "lin" }, { 0.7583, 0.6, "lin" }, { 0.8, 0 } },
		},
		piste = piste({
			{ 0, -5.24, -2.157, 1.39, 0.2794, -0.7863, 0.5442, 0.0868 },
			{ 0.0083, -5.206, -2.095, 1.39, 0.2741, -0.7852, 0.5489, 0.0838 },
			{ 0.0167, -5.173, -1.985, 1.389, 0.2687, -0.7869, 0.5495, 0.0819 },
			{ 0.025, -5.142, -1.837, 1.387, 0.2632, -0.7906, 0.547, 0.0806 },
			{ 0.0583, -5.008, -1.112, 1.378, 0.2367, -0.8141, 0.5247, 0.0768 },
			{ 0.0667, -4.961, -0.948, 1.375, 0.2285, -0.8182, 0.5223, 0.0743 },
			{ 0.075, -4.894, -0.802, 1.374, 0.219, -0.8195, 0.525, 0.0701 },
			{ 0.0833, -4.817, -0.695, 1.372, 0.2088, -0.8173, 0.5332, 0.0644 },
			{ 0.0917, -4.715, -0.604, 1.369, 0.1961, -0.8111, 0.5482, 0.0561 },
			{ 0.1, -4.556, -0.47, 1.365, 0.1789, -0.8016, 0.5688, 0.044 },
			{ 0.1083, -4.327, -0.286, 1.36, 0.1605, -0.7899, 0.5912, 0.0289 },
			{ 0.1167, -4.067, -0.079, 1.351, 0.1396, -0.7767, 0.6141, 0.0121 },
			{ 0.1333, -3.487, 0.36, 1.329, -0.1003, 0.7522, -0.6508, 0.0225 },
			{ 0.15, -2.91, 0.756, 1.29, -0.0501, 0.7307, -0.6782, 0.0605 },
			{ 0.1667, -2.323, 1.037, 1.221, 0.0136, 0.7118, -0.6937, 0.1091 },
			{ 0.1833, -1.688, 1.241, 1.115, 0.0929, 0.7035, -0.6834, 0.1714 },
			{ 0.2, -0.981, 1.39, 0.99, 0.1754, 0.6934, -0.6567, 0.239 },
			{ 0.2167, -0.241, 1.425, 0.882, 0.2418, 0.6782, -0.6261, 0.2994 },
			{ 0.2333, 0.56, 1.345, 0.788, 0.2957, 0.6628, -0.5913, 0.3518 },
			{ 0.2417, 1.02, 1.265, 0.733, 0.3212, 0.6551, -0.5681, 0.3807 },
			{ 0.25, 1.513, 1.168, 0.674, 0.3452, 0.647, -0.5405, 0.4125 },
			{ 0.2583, 2.072, 1.03, 0.601, 0.3662, 0.6381, -0.5042, 0.4522 },
			{ 0.2667, 2.672, 0.867, 0.528, 0.3821, 0.6295, -0.4627, 0.4937 },
			{ 0.275, 3.316, 0.666, 0.455, 0.3926, 0.6199, -0.417, 0.5363 },
			{ 0.2833, 3.982, 0.447, 0.384, 0.3985, 0.6097, -0.369, 0.5773 },
			{ 0.2917, 4.619, 0.239, 0.32, 0.4012, 0.5983, -0.3216, 0.6145 },
			{ 0.3, 5.062, -0.013, 0.267, 0.3995, 0.5868, -0.2821, 0.6453 },
			{ 0.3083, 5.15, -0.183, 0.233, 0.3872, 0.574, -0.2615, 0.6725 },
			{ 0.3167, 4.997, -0.332, 0.213, 0.3645, 0.5537, -0.2475, 0.7066 },
			{ 0.325, 4.68, -0.43, 0.203, 0.3338, 0.526, -0.2365, 0.7457 },
			{ 0.3333, 4.347, -0.513, 0.2, 0.2978, 0.4903, -0.2229, 0.7882 },
			{ 0.3417, 3.98, -0.566, 0.204, 0.2585, 0.4477, -0.2061, 0.8308 },
			{ 0.35, 3.686, -0.458, 0.212, 0.2175, 0.3995, -0.1868, 0.8708 },
			{ 0.3583, 3.389, -0.327, 0.226, 0.1767, 0.3478, -0.1655, 0.9058 },
			{ 0.3667, 3.085, -0.14, 0.244, 0.138, 0.2946, -0.1432, 0.9347 },
			{ 0.375, 2.803, 0.06, 0.265, 0.1028, 0.2423, -0.1207, 0.9571 },
			{ 0.3833, 2.52, 0.285, 0.289, 0.0725, 0.193, -0.0992, 0.9735 },
			{ 0.3917, 2.277, 0.509, 0.314, 0.0477, 0.1487, -0.0793, 0.9845 },
			{ 0.4, 2.062, 0.729, 0.338, 0.029, 0.111, -0.0621, 0.9915 },
			{ 0.4083, 1.897, 0.93, 0.36, 0.0161, 0.0812, -0.0481, 0.9954 },
			{ 0.4167, 1.789, 1.087, 0.393, 0.0135, 0.059, -0.0388, 0.9974 },
			{ 0.425, 1.735, 1.173, 0.431, 0.0164, 0.0475, -0.0351, 0.9981 },
			{ 0.4417, 1.726, 1.159, 0.504, 0.0251, 0.0476, -0.0383, 0.9978 },
			{ 0.4583, 1.729, 1.096, 0.595, 0.0301, 0.0473, -0.0397, 0.9976 },
			{ 0.475, 1.75, 1.007, 0.691, 0.0337, 0.0486, -0.0417, 0.9974 },
			{ 0.4833, 1.776, 0.974, 0.739, 0.0343, 0.0505, -0.0431, 0.9972 },
			{ 0.4917, 1.819, 0.955, 0.791, 0.0333, 0.0524, -0.044, 0.9971 },
			{ 0.5, 1.879, 0.955, 0.851, 0.03, 0.053, -0.0433, 0.9972 },
			{ 0.5083, 1.952, 0.975, 0.919, 0.0251, 0.052, -0.0411, 0.9975 },
			{ 0.5167, 2.027, 1.015, 0.993, 0.019, 0.0493, -0.0375, 0.9979 },
			{ 0.525, 2.092, 1.075, 1.071, 0.0116, 0.0441, -0.0317, 0.9985 },
			{ 0.5333, 2.134, 1.148, 1.149, 0.0043, 0.0367, -0.0247, 0.999 },
			{ 0.5417, 2.159, 1.224, 1.263, -0.0004, 0.0284, -0.0179, 0.9994 },
			{ 0.55, 2.153, 1.289, 1.367, -0.0011, 0.0206, -0.0127, 0.9997 },
			{ 0.5583, 2.129, 1.331, 1.494, 0.0031, 0.0148, -0.0104, 0.9998 },
			{ 0.5667, 2.079, 1.344, 1.595, 0.0101, 0.0126, -0.0112, 0.9998 },
			{ 0.575, 1.999, 1.331, 1.722, 0.0162, 0.0134, -0.0137, 0.9997 },
			{ 0.5833, 1.891, 1.294, 1.821, 0.0197, 0.0164, -0.0167, 0.9995 },
			{ 0.5917, 1.734, 1.234, 1.854, 0.0196, 0.0208, -0.0196, 0.9994 },
			{ 0.6, 1.575, 1.153, 1.879, 0.0158, 0.0257, -0.0214, 0.9993 },
			{ 0.6083, 1.414, 1.037, 1.884, 0.0089, 0.0301, -0.022, 0.9993 },
			{ 0.6167, 1.292, 0.909, 1.887, 0.0003, 0.0335, -0.0214, 0.9992 },
			{ 0.625, 1.2, 0.768, 1.828, -0.009, 0.0355, -0.0197, 0.9991 },
			{ 0.6333, 1.149, 0.657, 1.762, -0.018, 0.0362, -0.0172, 0.999 },
			{ 0.6417, 1.14, 0.578, 1.628, -0.0257, 0.0358, -0.0145, 0.9989 },
			{ 0.65, 1.138, 0.536, 1.49, -0.0317, 0.0349, -0.012, 0.9988 },
			{ 0.6667, 1.146, 0.527, 1.152, -0.0393, 0.0329, -0.0083, 0.9986 },
			{ 0.6833, 1.147, 0.679, 0.668, -0.0431, 0.0309, -0.0058, 0.9986 },
			{ 0.6917, 1.126, 0.751, 0.493, -0.0441, 0.0298, -0.0048, 0.9986 },
			{ 0.7, 1.066, 0.791, 0.314, -0.0433, 0.0279, -0.0038, 0.9987 },
			{ 0.7083, 0.957, 0.759, 0.199, -0.0403, 0.0253, -0.0031, 0.9989 },
			{ 0.7167, 0.821, 0.69, 0.094, -0.0352, 0.0222, -0.0028, 0.9991 },
			{ 0.725, 0.659, 0.562, 0.044, -0.0282, 0.0185, -0.0027, 0.9994 },
			{ 0.7333, 0.501, 0.421, 0.011, -0.0199, 0.014, -0.0025, 0.9997 },
			{ 0.7417, 0.358, 0.285, -0.004, -0.0112, 0.0085, -0.0018, 0.9999 },
			{ 0.75, 0.241, 0.169, -0.008, -0.0044, 0.0031, -0.0005, 1 },
			{ 0.7583, 0.149, 0.085, -0.006, -0.0008, -0.0003, 0.0004, 1 },
			{ 0.7667, 0.081, 0.033, -0.002, -0.0001, -0.0011, 0.0007, 1 },
			{ 0.775, 0.033, 0.008, 0, -0.0003, -0.0009, 0.0007, 1 },
			{ 0.7833, 0.007, 0.001, 0, -0.0001, -0.0003, 0.0002, 1 },
			{ 0.8, 0, 0, 0 },
		}),
	},
}

return M
