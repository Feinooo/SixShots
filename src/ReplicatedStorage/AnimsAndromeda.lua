--[[
	SIX SHOTS — LES GESTES ET L'ÉTAT VIVANT D'« ANDROMEDA » (karambit MYTHIC, id K_Andromeda, v3 du 2027-01-02). ModuleScript « AnimsAndromeda » dans
	ReplicatedStorage, lu par Couteaux (fiche M.FICHES.Andromeda). Mode d'emploi : docs/couteaux/AJOUTER_UN_COUTEAU.md.

	FICHIER ÉCRIT PAR UN SCRIPT : docs/skins_v3/gestes/andromeda/couteau/gestes.py (les figures : choregraphie.py ; cette tête, l'état vivant compris :
	entete.lua). Pour changer un geste : modifier choregraphie.py, relancer gestes.py, regarder avec apercu.py. Ne pas retoucher les nombres ici.

	LES GESTES, À LA VRAIE VITESSE (demande du user : « aucun geste joué au ralenti ») : relevés image par image sur la partie ralentie de sa référence (place
	de l'anneau, axes du couteau), puis recalés image par image sur la partie à vitesse normale (le ralenti était à 35 %). Six articulations font bouger
	tout le couteau autour du centre de l'ANNEAU : trois glissières (AnneauX, Y, Z), puis Couche, Penche et Tour (le tour autour du doigt). 0 partout = la
	tenue du modèle. Dans les coups 1 et 2, le couteau est vissé à la main : tout est dans la piste de la main, et leur départ est une COUPE FRANCHE
	(coup 1, coupe) comme dans la référence.

	L'ÉTAT VIVANT (M.offsets, à chaque image ; M.kill) : le ciel s'allume avec la série de kills de la partie (0 à 5), par la seule force des cartes émissives.
	  1 : le noyau de la galaxie ; 2 et 3 : ses bras ; 4 : les étoiles de l'anneau ; 5 : toute la lame respire.
	  Au kill, un éclat part de l'anneau et court dans la lame.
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

-- SONS (préfixe KA_ ; volumes et ids repris de la v2, à remplacer par ceux des sons recalés) : l'id est celui du fichier nommé à droite (gestes.py reprend les ids déjà posés dans src). Un son
-- par geste, contacts compris, aux instants de contacts.json
M.SONS = {
	andromedaSortie = { id = "rbxassetid://85107808037896", volume = 0.66, fondu = 0 }, -- KA_Sortie.wav
	andromedaInspect = { id = "rbxassetid://135923832014138", volume = 0.55, fondu = 0 }, -- KA_Inspect.wav
	andromedaAttenteA = { id = "rbxassetid://96741381067029", volume = 0.23, fondu = 0 }, -- KA_Attente_A.wav
	andromedaAttenteB = { id = "rbxassetid://108324392205659", volume = 0.23, fondu = 0 }, -- KA_Attente_B.wav
	andromedaSwish1 = { id = "rbxassetid://109168154161573", volume = 0.75, fondu = 0 }, -- KA_Swish_1.wav
	andromedaSwish2 = { id = "rbxassetid://94115715853215", volume = 0.96, fondu = 0 }, -- KA_Swish_2.wav
	andromedaTour = { id = "rbxassetid://132796341299542", volume = 0.50, fondu = 0 }, -- KA_Tour.wav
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

-- parents d'abord. Axe = attribut de l'outil (Marqueur_AxeAnneau)
M.ARTICULATIONS = {
	{ nom = "AnneauX", type = "glisse", direction = Vector3.xAxis, pieces = {} },
	{ nom = "AnneauY", parent = "AnneauX", type = "glisse", direction = Vector3.yAxis, pieces = {} },
	{ nom = "AnneauZ", parent = "AnneauY", type = "glisse", direction = Vector3.zAxis, pieces = {} },
	{ nom = "Couche", parent = "AnneauZ", type = "pivot", axe = "Anneau", direction = Vector3.new(0.13294, 0.81797, -0.55969), pieces = {} },
	{ nom = "Penche", parent = "Couche", type = "pivot", axe = "Anneau", direction = Vector3.new(-0.27896, 0.57275, 0.7708), pieces = {} },
	{ nom = "Tour", parent = "Penche", type = "pivot", axe = "Anneau", direction = Vector3.new(0.95106, 0.05366, 0.30432), pieces = { "Handle", "Teinte_Lame", "Corps_Anneau", "Corps_Manche", "Corps_Vis" } },
}

---------------------------------------------------------------------------
-- L'ÉTAT VIVANT
---------------------------------------------------------------------------
-- force des cartes émissives (EmissiveStrength), pièce par pièce. Série : 0, puis 1 à 5 et plus. La carte a trois hauteurs (le noyau, les bras, les étoiles) :
-- plus la force monte, plus on en voit
local LUEURS = {
	Teinte_Lame = { [0] = 0.10, 0.35, 0.65, 0.95, 1.00, 1.05 }, -- le noyau (1), les bras (2, 3)
	Corps_Anneau = { [0] = 0.05, 0.05, 0.10, 0.20, 0.95, 1.05 }, -- ses étoiles (4)
	Corps_Manche = { [0] = 0, 0, 0, 0.10, 0.25, 0.40 }, -- les poussières de la platine
}
local SOUFFLE, SOUFFLE_T = 0.35, 1.5 -- à 5 kills, toute la lame respire : de combien (part de la force), et le temps (s) d'un souffle ; l'anneau répond à contretemps
local DECALAGE = { Corps_Anneau = 0.35, Corps_Manche = 0.2 } -- (part d'un souffle)
local ECLAT, ECLAT_T = 1.1, 0.28 -- au kill : la lueur monte d'autant, et le temps (s) pour retomber
local RETARD = { Corps_Manche = 0.03, Teinte_Lame = 0.06 } -- (s) l'éclat part de l'anneau et court dans la lame
local FRAPPE = { 0.36, 0.38, 0.28 } -- (s depuis le début du coup 1, du coup 2, de la coupe) avant, le couteau frappe : aucune étoile

-- LES ÉTOILES. Longueurs en studs du couteau (anneau -> pointe = 3), réduites par l'échelle de la vue au moment de les poser
local ETOILES = 26
local VIE, VIE_POINT = 0.24, 0.40 -- (s) une étoile de la traînée, une étoile qui scintille sur le couteau
local ECART = { [0] = 0.42, 0.38, 0.34, 0.30, 0.26, 0.20 } -- une étoile tous les... sur le chemin de la pointe (plus espacées quand elle va vite : aucune n'est reprise avant de s'éteindre)
local TAILLE = { 0.115, 0.070, 0.090, 0.055 } -- trois tailles d'étoiles et une poussière, à tour de rôle
local TEINTES = { Color3.fromRGB(255, 226, 178), Color3.fromRGB(96, 168, 226), Color3.fromRGB(232, 118, 150), Color3.fromRGB(176, 206, 235) } -- noyau, bras, nébuleuse, étoile lointaine
local RETICULE = 110 -- px à 1080p : rien plus près
local POINTE = Vector3.new(-0.371, -1.39416, 2.79236) -- le bout de la lame, repère de l'outil
local POINTS = { Vector3.new(0.81527, -0.36134, -0.7159), Vector3.new(0.66427, -0.57134, -0.2069), Vector3.new(0.02977, -0.02454, 1.6764), Vector3.new(-0.21503, -0.56484, 2.5329) } -- deux étoiles sur l'anneau, deux sur la lame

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
	local e = { t = t, serie = tonumber(etat.serie) or 0, n = n, cartes = {}, poignee = info.pieces.Handle }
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
			table.insert(e.cartes, { a = a, forces = forces, lue = forces[n], retard = RETARD[nom] or 0, decalage = DECALAGE[nom] or 0 })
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
		e.fouet = t
		info.killRang = nil
	end
	e.serie = rang

	-- LES LUEURS (par pas de 0,05 ; rien d'écrit tant que rien ne change)
	e.n = rejoint(e.n, n, n > e.n and 0.12 or 0.40, 0.5, dt)
	local i = math.min(4, math.floor(e.n))
	local souffle = math.max(0, e.n - 4) * SOUFFLE
	local depuis = e.fouet and t - e.fouet or 9
	for _, c in ipairs(e.cartes) do
		local f = c.forces[i] + (c.forces[i + 1] - c.forces[i]) * (e.n - i)
		if souffle > 0 then f = f * (1 + souffle * math.sin((t / SOUFFLE_T - c.decalage) * 2 * math.pi)) end
		local age = depuis - c.retard
		if age >= 0 and age < 1.5 then f = f + ECLAT * math.exp(-age / ECLAT_T) * math.min(1, f * 2) end
		f = math.floor(f * 20 + 0.5) / 20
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

-- GESTES : moments de 0 à 1 (coups, `etoiles` et `scintille` : secondes) ; AnneauX, Y, Z : studs ; Couche, Penche, Tour : degrés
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
	-- SORTIE (0,60 s, on frappe dès 0,16 s) : la main jaillit du bas à droite, le karambit pend à l'index ; il part derrière, passe par-dessus (lame en haut à 0,16),
	-- retombe vers l'oeil : un tour complet autour du doigt en 0,36 s ; il se couche derrière le poignet et se cale à 0,50.
	sortieAndromeda = {
		duree = 0.6,
		sons = { { 0, "andromedaSortie" } },
		etoiles = { { 0.048, 0.384 } },
		pieces = {
			AnneauX = { { 0, -0.658, "lin" }, { 0.0139, -0.664, "lin" }, { 0.0417, -0.635, "lin" }, { 0.0694, -0.632, "lin" }, { 0.2083, -0.845, "lin" }, { 0.2361, -0.872, "lin" }, { 0.25, -0.874, "lin" }, { 0.2778, -0.84, "lin" }, { 0.3056, -0.783, "lin" }, { 0.3194, -0.766, "lin" }, { 0.3333, -0.762, "lin" }, { 0.3472, -0.772, "lin" }, { 0.3611, -0.796, "lin" }, { 0.375, -0.837, "lin" }, { 0.4167, -1.022, "lin" }, { 0.4444, -1.092, "lin" }, { 0.4861, -1.186, "lin" }, { 0.5, -1.203, "lin" }, { 0.5139, -1.188, "lin" }, { 0.5278, -1.152, "lin" }, { 0.5417, -1.099, "lin" }, { 0.5694, -0.936, "lin" }, { 0.5833, -0.866, "lin" }, { 0.5972, -0.77, "lin" }, { 0.6111, -0.6, "lin" }, { 0.625, -0.387, "lin" }, { 0.6389, -0.218, "lin" }, { 0.6528, -0.092, "lin" }, { 0.6667, 0.005, "lin" }, { 0.6806, 0.058, "lin" }, { 0.7083, 0.067, "lin" }, { 0.7778, 0.004, "lin" }, { 0.9167, 0, "lin" }, { 1, 0 } },
			AnneauY = { { 0, -0.299, "lin" }, { 0.0278, -0.465, "lin" }, { 0.0417, -0.523, "lin" }, { 0.0556, -0.524, "lin" }, { 0.1806, -0.414, "lin" }, { 0.25, -0.398, "lin" }, { 0.2639, -0.412, "lin" }, { 0.3056, -0.502, "lin" }, { 0.3333, -0.534, "lin" }, { 0.3611, -0.525, "lin" }, { 0.3889, -0.471, "lin" }, { 0.4028, -0.436, "lin" }, { 0.4167, -0.415, "lin" }, { 0.4306, -0.424, "lin" }, { 0.4583, -0.461, "lin" }, { 0.4722, -0.464, "lin" }, { 0.5, -0.434, "lin" }, { 0.5417, -0.439, "lin" }, { 0.5556, -0.45, "lin" }, { 0.5694, -0.448, "lin" }, { 0.5972, -0.38, "lin" }, { 0.625, -0.288, "lin" }, { 0.6667, -0.125, "lin" }, { 0.6944, -0.04, "lin" }, { 0.7083, -0.006, "lin" }, { 0.7361, 0.024, "lin" }, { 0.7778, 0.015, "lin" }, { 0.8472, -0.002, "lin" }, { 1, 0 } },
			AnneauZ = { { 0, -0.112, "lin" }, { 0.0139, -0.075, "lin" }, { 0.0278, -0.062, "lin" }, { 0.0694, -0.135, "lin" }, { 0.0972, -0.223, "lin" }, { 0.1389, -0.397, "lin" }, { 0.1528, -0.433, "lin" }, { 0.1667, -0.446, "lin" }, { 0.1944, -0.437, "lin" }, { 0.2222, -0.397, "lin" }, { 0.25, -0.338, "lin" }, { 0.2639, -0.324, "lin" }, { 0.3056, -0.313, "lin" }, { 0.3472, -0.277, "lin" }, { 0.3611, -0.245, "lin" }, { 0.3889, -0.147, "lin" }, { 0.4167, -0.009, "lin" }, { 0.4306, 0.037, "lin" }, { 0.4861, 0.132, "lin" }, { 0.5139, 0.14, "lin" }, { 0.5278, 0.134, "lin" }, { 0.5417, 0.089, "lin" }, { 0.5694, -0.085, "lin" }, { 0.5833, -0.183, "lin" }, { 0.5972, -0.237, "lin" }, { 0.6111, -0.193, "lin" }, { 0.625, -0.092, "lin" }, { 0.6389, -0.016, "lin" }, { 0.6667, 0.074, "lin" }, { 0.6806, 0.099, "lin" }, { 0.7361, 0.038, "lin" }, { 0.7778, -0.001, "lin" }, { 1, 0 } },
			Couche = { { 0, -74.7, "lin" }, { 0.0278, -64.2, "lin" }, { 0.0556, -51.7, "lin" }, { 0.0694, -46.8, "lin" }, { 0.0833, -43.5, "lin" }, { 0.0972, -40.9, "lin" }, { 0.1389, -30.5, "lin" }, { 0.1667, -25.1, "lin" }, { 0.2083, -19.3, "lin" }, { 0.2361, -17.7, "lin" }, { 0.25, -17.9, "lin" }, { 0.2917, -21.7, "lin" }, { 0.3194, -22, "lin" }, { 0.3472, -23.9, "lin" }, { 0.3611, -23.5, "lin" }, { 0.375, -22, "lin" }, { 0.3889, -19.3, "lin" }, { 0.4167, -11, "lin" }, { 0.4306, -8.6, "lin" }, { 0.4444, -8.1, "lin" }, { 0.4583, -9.1, "lin" }, { 0.4861, -12.1, "lin" }, { 0.5139, -13.6, "lin" }, { 0.5417, -12.4, "lin" }, { 0.5972, -5.7, "lin" }, { 0.6528, -2.1, "lin" }, { 0.75, -1.1, "lin" }, { 0.7917, 0.2, "lin" }, { 1, 0 } },
			Penche = { { 0, 25, "lin" }, { 0.0417, 0.9, "lin" }, { 0.0556, -4.6, "lin" }, { 0.0694, -8, "lin" }, { 0.1111, -15.7, "lin" }, { 0.125, -17.4, "lin" }, { 0.1389, -18.1, "lin" }, { 0.1667, -17.4, "lin" }, { 0.1944, -14.7, "lin" }, { 0.2639, -4.6, "lin" }, { 0.3194, -1.2, "lin" }, { 0.3472, -1.6, "lin" }, { 0.4028, -6.3, "lin" }, { 0.4167, -6.5, "lin" }, { 0.4306, -5, "lin" }, { 0.4583, -0.7, "lin" }, { 0.4722, 0.3, "lin" }, { 0.4861, 0.2, "lin" }, { 0.5, -1.1, "lin" }, { 0.5556, -10.8, "lin" }, { 0.5833, -14.1, "lin" }, { 0.625, -15.3, "lin" }, { 0.6806, -14.1, "lin" }, { 0.7083, -11, "lin" }, { 0.75, -4, "lin" }, { 0.7778, -0.8, "lin" }, { 0.8056, 0.1, "lin" }, { 1, 0 } },
			Tour = { { 0, -492.6, "lin" }, { 0.0139, -488.8, "lin" }, { 0.0278, -480.7, "lin" }, { 0.0417, -470.4, "lin" }, { 0.0556, -458.8, "lin" }, { 0.0694, -448.4, "lin" }, { 0.0972, -432.3, "lin" }, { 0.1389, -404.4, "lin" }, { 0.1528, -394.4, "lin" }, { 0.1667, -383.3, "lin" }, { 0.1806, -370.9, "lin" }, { 0.1944, -357.7, "lin" }, { 0.2083, -343.5, "lin" }, { 0.2222, -327.8, "lin" }, { 0.2639, -277.6, "lin" }, { 0.2778, -262.2, "lin" }, { 0.2917, -248.9, "lin" }, { 0.3194, -226.9, "lin" }, { 0.3472, -204.4, "lin" }, { 0.375, -184.3, "lin" }, { 0.3889, -175.3, "lin" }, { 0.4167, -158.8, "lin" }, { 0.4444, -138.9, "lin" }, { 0.4583, -129.9, "lin" }, { 0.4722, -122.8, "lin" }, { 0.5, -110.1, "lin" }, { 0.5139, -102.5, "lin" }, { 0.5278, -93.3, "lin" }, { 0.5417, -82.5, "lin" }, { 0.5833, -45.7, "lin" }, { 0.5972, -34.9, "lin" }, { 0.6111, -26.1, "lin" }, { 0.625, -19.2, "lin" }, { 0.6528, -8.2, "lin" }, { 0.6667, -3.5, "lin" }, { 0.6806, 0.1, "lin" }, { 0.6944, 2.6, "lin" }, { 0.7083, 4, "lin" }, { 0.7222, 4.7, "lin" }, { 0.7361, 4.4, "lin" }, { 0.7778, 1.1, "lin" }, { 0.8333, 0.1, "lin" }, { 1, 0 } },
		},
		droite = {
			{ 0, 2.935, -0.444, 0.406, 0.481, 0.185, -0.297 },
			{ 0.0333, 2.763, 0.216, 0.301, 0.292, 0.264, -0.283 },
			{ 0.0667, 2.564, 0.87, 0.224, 0.137, 0.268, -0.22 },
			{ 0.1, 2.35, 1.326, 0.216, 0.058, 0.256, -0.182 },
			{ 0.1333, 2.107, 1.61, 0.262, -0.003, 0.229, -0.143 },
			{ 0.1667, 1.912, 1.714, 0.33, -0.025, 0.193, -0.113 },
			{ 0.2, 1.825, 1.652, 0.399, -0.019, 0.156, -0.093 },
			{ 0.2333, 1.813, 1.463, 0.466, 0.005, 0.125, -0.081 },
			{ 0.2667, 1.821, 1.202, 0.532, 0.041, 0.117, -0.085 },
			{ 0.3, 1.809, 1.001, 0.629, 0.064, 0.12, -0.094 },
			{ 0.3333, 1.818, 0.857, 0.749, 0.077, 0.123, -0.1 },
			{ 0.3667, 1.918, 0.82, 0.882, 0.062, 0.129, -0.099 },
			{ 0.4, 2.054, 0.926, 1.053, 0.017, 0.105, -0.071 },
			{ 0.4333, 2.047, 1.094, 1.212, 0, 0.061, -0.039 },
			{ 0.4667, 1.94, 1.278, 1.321, 0.034, 0.053, -0.042 },
			{ 0.5, 1.805, 1.469, 1.373, 0.039, 0.073, -0.056 },
			{ 0.5333, 1.661, 1.503, 1.323, 0.001, 0.092, -0.059 },
			{ 0.5667, 1.637, 1.439, 1.184, -0.048, 0.093, -0.047 },
			{ 0.6, 1.612, 1.392, 0.976, -0.079, 0.081, -0.033 },
			{ 0.6333, 1.303, 1.09, 0.553, -0.089, 0.07, -0.024 },
			{ 0.6667, 1.056, 0.879, 0.246, -0.09, 0.06, -0.018 },
			{ 0.7, 0.825, 0.704, 0.094, -0.074, 0.05, -0.016 },
			{ 0.7333, 0.542, 0.452, 0.018, -0.041, 0.031, -0.011 },
			{ 0.7667, 0.293, 0.207, -0.005, -0.011, 0.009, -0.003 },
			{ 0.8, 0.114, 0.06, -0.006, -0.001, -0.001, 0.001 },
			{ 0.8333, 0.013, 0.003, -0.001, 0, -0.001, 0 },
			{ 0.8667, 0, 0, 0, 0, 0, 0 },
			{ 0.9, 0, 0, 0, 0, 0, 0 },
			{ 0.9333, 0, 0, 0, 0, 0, 0 },
			{ 0.9667, 0, 0, 0, 0, 0, 0 },
			{ 1, 0, 0, 0, 0, 0, 0 },
		},
		gauche = {
			{ 0, 0, -2.35, 0, 0, 0, 0 },
			{ 0.1667, 0, -2.35, 0, 0, 0, 0 },
			{ 0.3167, 0, -2.35, 0, 0, 0, 0 },
			{ 0.4167, 0, -1.7, 0, 0, 0, 0 },
			{ 0.5167, 0, -0.85, 0, 0, 0, 0 },
			{ 0.6167, 0, -0.3, 0, 0, 0, 0 },
			{ 0.7167, 0, 0, 0, 0, 0, 0 },
			{ 0.8667, 0, 0, 0, 0, 0, 0 },
			{ 1, 0, 0, 0, 0, 0, 0 },
		},
	},
	-- INSPECTION (3,3 s, la vitesse de la référence) : la main plonge et s'ouvre, paume en l'air ; le karambit claque un tour autour du doigt (0,29 à 0,62) et tombe dans
	-- la paume ; elle le montre (0,9 à 2,2) ; la main se retourne, second tour (2,6 à 2,9), il se cale (3,06).
	inspectionAndromeda = {
		duree = 3.3,
		sons = { { 0, "andromedaInspect" } },
		etoiles = { { 0.292, 0.63 }, { 2.567, 2.94 } },
		scintille = { { 1.1, 1 }, { 1.32, 2 }, { 1.54, 3 }, { 1.76, 4 } },
		pieces = {
			AnneauX = { { 0, 0, "lin" }, { 0.0025, 0.006, "lin" }, { 0.0051, -0.01, "lin" }, { 0.0076, -0.084, "lin" }, { 0.0101, -0.207, "lin" }, { 0.0126, -0.361, "lin" }, { 0.0177, -0.772, "lin" }, { 0.0202, -0.948, "lin" }, { 0.0227, -1.103, "lin" }, { 0.0253, -1.219, "lin" }, { 0.0278, -1.296, "lin" }, { 0.0303, -1.338, "lin" }, { 0.0328, -1.339, "lin" }, { 0.0354, -1.307, "lin" }, { 0.0379, -1.256, "lin" }, { 0.048, -0.952, "lin" }, { 0.0505, -0.916, "lin" }, { 0.0556, -0.885, "lin" }, { 0.0606, -0.876, "lin" }, { 0.0682, -0.824, "lin" }, { 0.0808, -0.713, "lin" }, { 0.0909, -0.667, "lin" }, { 0.1061, -0.614, "lin" }, { 0.1162, -0.656, "lin" }, { 0.1364, -0.635, "lin" }, { 0.1616, -0.653, "lin" }, { 0.1793, -0.634, "lin" }, { 0.1869, -0.643, "lin" }, { 0.2045, -0.615, "lin" }, { 0.2273, -0.573, "lin" }, { 0.2399, -0.569, "lin" }, { 0.2475, -0.527, "lin" }, { 0.2576, -0.412, "lin" }, { 0.2702, -0.259, "lin" }, { 0.2854, -0.126, "lin" }, { 0.3056, 0.007, "lin" }, { 0.3232, 0.081, "lin" }, { 0.3384, 0.108, "lin" }, { 0.4141, 0.084, "lin" }, { 0.4495, 0.015, "lin" }, { 0.5051, -0.122, "lin" }, { 0.5429, -0.218, "lin" }, { 0.5808, -0.265, "lin" }, { 0.6035, -0.268, "lin" }, { 0.6212, -0.235, "lin" }, { 0.6364, -0.171, "lin" }, { 0.6616, -0.009, "lin" }, { 0.6717, 0.024, "lin" }, { 0.6793, 0.018, "lin" }, { 0.6869, -0.026, "lin" }, { 0.6944, -0.108, "lin" }, { 0.702, -0.227, "lin" }, { 0.7172, -0.507, "lin" }, { 0.7247, -0.604, "lin" }, { 0.7323, -0.649, "lin" }, { 0.7348, -0.654, "lin" }, { 0.7424, -0.616, "lin" }, { 0.7475, -0.561, "lin" }, { 0.7525, -0.553, "lin" }, { 0.7601, -0.63, "lin" }, { 0.7778, -0.894, "lin" }, { 0.7854, -0.953, "lin" }, { 0.8005, -0.961, "lin" }, { 0.8106, -0.92, "lin" }, { 0.8182, -0.88, "lin" }, { 0.8258, -0.874, "lin" }, { 0.8359, -0.894, "lin" }, { 0.8485, -0.842, "lin" }, { 0.8535, -0.836, "lin" }, { 0.8561, -0.843, "lin" }, { 0.8586, -0.863, "lin" }, { 0.8636, -0.941, "lin" }, { 0.8687, -1.036, "lin" }, { 0.8712, -1.072, "lin" }, { 0.8737, -1.086, "lin" }, { 0.8813, -1.047, "lin" }, { 0.8838, -1.031, "lin" }, { 0.8864, -1.049, "lin" }, { 0.8889, -1.095, "lin" }, { 0.8914, -1.159, "lin" }, { 0.8939, -1.271, "lin" }, { 0.8965, -1.352, "lin" }, { 0.899, -1.314, "lin" }, { 0.9015, -1.195, "lin" }, { 0.904, -1.058, "lin" }, { 0.9141, -0.378, "lin" }, { 0.9192, -0.082, "lin" }, { 0.9217, 0.031, "lin" }, { 0.9242, 0.098, "lin" }, { 0.9268, 0.131, "lin" }, { 0.9293, 0.131, "lin" }, { 0.9343, 0.083, "lin" }, { 0.9394, 0.064, "lin" }, { 0.952, 0.069, "lin" }, { 0.9722, 0.007, "lin" }, { 1, 0 } },
			AnneauY = { { 0, -0.023, "lin" }, { 0.0025, -0.051, "lin" }, { 0.0076, -0.136, "lin" }, { 0.0202, -0.403, "lin" }, { 0.0227, -0.445, "lin" }, { 0.0253, -0.465, "lin" }, { 0.0278, -0.455, "lin" }, { 0.0303, -0.423, "lin" }, { 0.0328, -0.365, "lin" }, { 0.0404, -0.148, "lin" }, { 0.0429, -0.087, "lin" }, { 0.0455, -0.041, "lin" }, { 0.0505, 0.019, "lin" }, { 0.053, 0.036, "lin" }, { 0.0581, 0.018, "lin" }, { 0.0606, -0.006, "lin" }, { 0.0657, -0.096, "lin" }, { 0.0732, -0.269, "lin" }, { 0.0758, -0.307, "lin" }, { 0.0783, -0.372, "lin" }, { 0.0808, -0.412, "lin" }, { 0.0934, -0.445, "lin" }, { 0.101, -0.497, "lin" }, { 0.1061, -0.558, "lin" }, { 0.1111, -0.558, "lin" }, { 0.1162, -0.523, "lin" }, { 0.1212, -0.533, "lin" }, { 0.1237, -0.544, "lin" }, { 0.1364, -0.528, "lin" }, { 0.1515, -0.551, "lin" }, { 0.1667, -0.54, "lin" }, { 0.1742, -0.544, "lin" }, { 0.1793, -0.531, "lin" }, { 0.1843, -0.487, "lin" }, { 0.1944, -0.5, "lin" }, { 0.2071, -0.541, "lin" }, { 0.2146, -0.549, "lin" }, { 0.25, -0.734, "lin" }, { 0.2753, -0.785, "lin" }, { 0.2904, -0.869, "lin" }, { 0.3106, -1.008, "lin" }, { 0.3207, -1.04, "lin" }, { 0.3308, -1.034, "lin" }, { 0.351, -0.979, "lin" }, { 0.3636, -0.983, "lin" }, { 0.3939, -1.017, "lin" }, { 0.4192, -1.083, "lin" }, { 0.4646, -1.127, "lin" }, { 0.5, -1.101, "lin" }, { 0.5253, -1.134, "lin" }, { 0.5631, -1.094, "lin" }, { 0.5884, -1.117, "lin" }, { 0.6111, -1.145, "lin" }, { 0.6338, -1.147, "lin" }, { 0.6591, -1.213, "lin" }, { 0.6692, -1.201, "lin" }, { 0.6793, -1.145, "lin" }, { 0.7121, -0.84, "lin" }, { 0.7298, -0.609, "lin" }, { 0.7348, -0.56, "lin" }, { 0.7399, -0.541, "lin" }, { 0.75, -0.556, "lin" }, { 0.7576, -0.54, "lin" }, { 0.7601, -0.527, "lin" }, { 0.7677, -0.525, "lin" }, { 0.7753, -0.501, "lin" }, { 0.7778, -0.488, "lin" }, { 0.7854, -0.502, "lin" }, { 0.7955, -0.57, "lin" }, { 0.8056, -0.565, "lin" }, { 0.8283, -0.508, "lin" }, { 0.8333, -0.511, "lin" }, { 0.8409, -0.557, "lin" }, { 0.846, -0.566, "lin" }, { 0.8586, -0.534, "lin" }, { 0.8662, -0.466, "lin" }, { 0.8712, -0.458, "lin" }, { 0.8763, -0.493, "lin" }, { 0.8813, -0.549, "lin" }, { 0.8889, -0.676, "lin" }, { 0.8914, -0.737, "lin" }, { 0.899, -0.983, "lin" }, { 0.9015, -1.055, "lin" }, { 0.9066, -1.157, "lin" }, { 0.9091, -1.176, "lin" }, { 0.9116, -1.159, "lin" }, { 0.9141, -1.115, "lin" }, { 0.9167, -1.043, "lin" }, { 0.9192, -0.95, "lin" }, { 0.9217, -0.829, "lin" }, { 0.9268, -0.479, "lin" }, { 0.9293, -0.35, "lin" }, { 0.9318, -0.25, "lin" }, { 0.9343, -0.173, "lin" }, { 0.9394, -0.084, "lin" }, { 0.9444, -0.022, "lin" }, { 0.9495, 0.019, "lin" }, { 0.9621, 0.061, "lin" }, { 0.9697, 0.046, "lin" }, { 0.9773, -0.007, "lin" }, { 0.9823, -0.025, "lin" }, { 1, 0 } },
			AnneauZ = { { 0, 0, "lin" }, { 0.0051, 0.022, "lin" }, { 0.0076, -0.023, "lin" }, { 0.0126, -0.191, "lin" }, { 0.0152, -0.305, "lin" }, { 0.0177, -0.402, "lin" }, { 0.0202, -0.442, "lin" }, { 0.0227, -0.443, "lin" }, { 0.0253, -0.426, "lin" }, { 0.0303, -0.342, "lin" }, { 0.0354, -0.318, "lin" }, { 0.0404, -0.321, "lin" }, { 0.0455, -0.318, "lin" }, { 0.0581, -0.313, "lin" }, { 0.0657, -0.285, "lin" }, { 0.0808, -0.173, "lin" }, { 0.0985, -0.096, "lin" }, { 0.1061, -0.03, "lin" }, { 0.1111, -0.041, "lin" }, { 0.1162, -0.075, "lin" }, { 0.1237, -0.036, "lin" }, { 0.1288, -0.064, "lin" }, { 0.1566, -0.06, "lin" }, { 0.1742, -0.073, "lin" }, { 0.1843, -0.111, "lin" }, { 0.1995, -0.069, "lin" }, { 0.2146, -0.011, "lin" }, { 0.2247, 0.038, "lin" }, { 0.2323, 0.043, "lin" }, { 0.2424, -0.005, "lin" }, { 0.2551, -0.094, "lin" }, { 0.2652, -0.129, "lin" }, { 0.2778, -0.129, "lin" }, { 0.3106, -0.078, "lin" }, { 0.3308, -0.086, "lin" }, { 0.3889, -0.145, "lin" }, { 0.4369, -0.138, "lin" }, { 0.4823, -0.103, "lin" }, { 0.5076, -0.081, "lin" }, { 0.5379, -0.054, "lin" }, { 0.6035, -0.058, "lin" }, { 0.6566, -0.05, "lin" }, { 0.702, -0.087, "lin" }, { 0.7172, -0.085, "lin" }, { 0.7348, -0.118, "lin" }, { 0.7424, -0.106, "lin" }, { 0.7601, -0.019, "lin" }, { 0.7778, 0.027, "lin" }, { 0.7955, 0.007, "lin" }, { 0.803, -0.031, "lin" }, { 0.8283, -0.256, "lin" }, { 0.8359, -0.275, "lin" }, { 0.8409, -0.281, "lin" }, { 0.846, -0.288, "lin" }, { 0.8561, -0.248, "lin" }, { 0.8712, -0.095, "lin" }, { 0.8763, -0.005, "lin" }, { 0.8788, 0.061, "lin" }, { 0.8813, 0.152, "lin" }, { 0.8838, 0.264, "lin" }, { 0.8864, 0.389, "lin" }, { 0.8889, 0.528, "lin" }, { 0.8914, 0.682, "lin" }, { 0.8939, 0.861, "lin" }, { 0.8965, 1.028, "lin" }, { 0.899, 1.151, "lin" }, { 0.9015, 1.241, "lin" }, { 0.904, 1.278, "lin" }, { 0.9066, 1.269, "lin" }, { 0.9091, 1.223, "lin" }, { 0.9116, 1.139, "lin" }, { 0.9192, 0.829, "lin" }, { 0.9217, 0.715, "lin" }, { 0.9268, 0.421, "lin" }, { 0.9293, 0.308, "lin" }, { 0.9318, 0.215, "lin" }, { 0.9343, 0.151, "lin" }, { 0.9394, 0.096, "lin" }, { 0.9596, 0.043, "lin" }, { 0.9672, -0.001, "lin" }, { 0.9848, 0.008, "lin" }, { 0.9975, 0, "lin" }, { 1, 0 } },
			Couche = { { 0, 0, "lin" }, { 0.0101, -0.2, "lin" }, { 0.0202, 1.3, "lin" }, { 0.0253, 0.1, "lin" }, { 0.0278, -1.7, "lin" }, { 0.0303, -4.4, "lin" }, { 0.0354, -12.3, "lin" }, { 0.0429, -26.1, "lin" }, { 0.048, -33.9, "lin" }, { 0.053, -40, "lin" }, { 0.0606, -45.5, "lin" }, { 0.0808, -54.3, "lin" }, { 0.0909, -60.9, "lin" }, { 0.096, -62.2, "lin" }, { 0.1061, -63, "lin" }, { 0.1162, -65.7, "lin" }, { 0.1263, -71.4, "lin" }, { 0.1313, -71.7, "lin" }, { 0.1389, -67.2, "lin" }, { 0.149, -60.7, "lin" }, { 0.1566, -58.7, "lin" }, { 0.1692, -56.1, "lin" }, { 0.1768, -57.2, "lin" }, { 0.1894, -61.1, "lin" }, { 0.197, -65.6, "lin" }, { 0.2045, -70.7, "lin" }, { 0.2197, -76.9, "lin" }, { 0.2273, -82.4, "lin" }, { 0.2424, -95.9, "lin" }, { 0.25, -100.9, "lin" }, { 0.2576, -103.6, "lin" }, { 0.2677, -104.4, "lin" }, { 0.2929, -102, "lin" }, { 0.3131, -103, "lin" }, { 0.3535, -107.7, "lin" }, { 0.4091, -108.1, "lin" }, { 0.5253, -105.5, "lin" }, { 0.6061, -104.1, "lin" }, { 0.649, -101.4, "lin" }, { 0.6768, -97.2, "lin" }, { 0.7071, -90.3, "lin" }, { 0.7197, -85.4, "lin" }, { 0.7424, -72.8, "lin" }, { 0.75, -66.5, "lin" }, { 0.7551, -60, "lin" }, { 0.7626, -48.5, "lin" }, { 0.7702, -39.3, "lin" }, { 0.7778, -32.5, "lin" }, { 0.7828, -30.4, "lin" }, { 0.7929, -30, "lin" }, { 0.8056, -31, "lin" }, { 0.8157, -32.2, "lin" }, { 0.8207, -31.2, "lin" }, { 0.8258, -28.6, "lin" }, { 0.8333, -22.3, "lin" }, { 0.8384, -20.3, "lin" }, { 0.846, -20.5, "lin" }, { 0.8561, -22.5, "lin" }, { 0.8586, -22.1, "lin" }, { 0.8636, -19.4, "lin" }, { 0.8687, -15.4, "lin" }, { 0.8737, -13.9, "lin" }, { 0.8813, -16.1, "lin" }, { 0.8914, -19.5, "lin" }, { 0.8965, -19.5, "lin" }, { 0.9015, -17.7, "lin" }, { 0.9116, -10.5, "lin" }, { 0.9192, -5, "lin" }, { 0.9268, -1.5, "lin" }, { 0.9343, -0.3, "lin" }, { 0.9419, -1.2, "lin" }, { 0.9545, -4.3, "lin" }, { 0.9621, -2.6, "lin" }, { 0.9672, -2, "lin" }, { 0.9722, 0, "lin" }, { 0.9823, 0.4, "lin" }, { 1, 0 } },
			Penche = { { 0, 0, "lin" }, { 0.0051, -3.1, "lin" }, { 0.0126, -10.5, "lin" }, { 0.0202, -20.3, "lin" }, { 0.0278, -30.9, "lin" }, { 0.0328, -36, "lin" }, { 0.0354, -37.4, "lin" }, { 0.0404, -37.9, "lin" }, { 0.048, -35.5, "lin" }, { 0.053, -32.4, "lin" }, { 0.0581, -27.2, "lin" }, { 0.0631, -20.6, "lin" }, { 0.0707, -8.2, "lin" }, { 0.0758, 0.9, "lin" }, { 0.0783, 4.8, "lin" }, { 0.0808, 7.8, "lin" }, { 0.0833, 8.9, "lin" }, { 0.0859, 8.7, "lin" }, { 0.0884, 6.9, "lin" }, { 0.0909, 4.4, "lin" }, { 0.0934, 2.7, "lin" }, { 0.096, 1.9, "lin" }, { 0.0985, 2.4, "lin" }, { 0.1035, 5.7, "lin" }, { 0.1111, 11.5, "lin" }, { 0.1162, 13.7, "lin" }, { 0.1212, 14.3, "lin" }, { 0.1263, 13.4, "lin" }, { 0.1338, 11, "lin" }, { 0.1389, 11.4, "lin" }, { 0.149, 13.6, "lin" }, { 0.154, 12.1, "lin" }, { 0.1616, 7.3, "lin" }, { 0.1667, 5.7, "lin" }, { 0.1742, 7.2, "lin" }, { 0.1843, 9.7, "lin" }, { 0.197, 9.7, "lin" }, { 0.2222, 5.7, "lin" }, { 0.2298, 3.1, "lin" }, { 0.2374, -1.3, "lin" }, { 0.2449, -7.8, "lin" }, { 0.2576, -19.9, "lin" }, { 0.2652, -25.5, "lin" }, { 0.2727, -29, "lin" }, { 0.2854, -31.8, "lin" }, { 0.346, -36.3, "lin" }, { 0.3864, -38.2, "lin" }, { 0.4167, -37.5, "lin" }, { 0.4571, -33.3, "lin" }, { 0.5303, -24.1, "lin" }, { 0.5707, -21.2, "lin" }, { 0.601, -21.1, "lin" }, { 0.6237, -23, "lin" }, { 0.6465, -27.5, "lin" }, { 0.6667, -31.6, "lin" }, { 0.6793, -32.1, "lin" }, { 0.6894, -30.3, "lin" }, { 0.6995, -26, "lin" }, { 0.7096, -18.7, "lin" }, { 0.7197, -10.5, "lin" }, { 0.7247, -7.5, "lin" }, { 0.7323, -5.5, "lin" }, { 0.7374, -6.1, "lin" }, { 0.7449, -9.2, "lin" }, { 0.7475, -9.6, "lin" }, { 0.75, -9.1, "lin" }, { 0.7601, -0.5, "lin" }, { 0.7652, 0.7, "lin" }, { 0.7727, 0, "lin" }, { 0.7854, -1.9, "lin" }, { 0.8005, -2.5, "lin" }, { 0.8131, -5.4, "lin" }, { 0.8258, -9.5, "lin" }, { 0.8308, -9.8, "lin" }, { 0.846, -3.3, "lin" }, { 0.851, -2.4, "lin" }, { 0.8586, -3.4, "lin" }, { 0.8662, -5.6, "lin" }, { 0.8687, -5.8, "lin" }, { 0.8737, -4, "lin" }, { 0.8813, -0.1, "lin" }, { 0.8864, 1, "lin" }, { 0.8914, -0.1, "lin" }, { 0.8965, -3.4, "lin" }, { 0.9091, -14.4, "lin" }, { 0.9141, -17.5, "lin" }, { 0.9192, -19.1, "lin" }, { 0.9293, -18.8, "lin" }, { 0.9369, -16.8, "lin" }, { 0.9444, -12.9, "lin" }, { 0.9545, -5.6, "lin" }, { 0.9621, -2.6, "lin" }, { 0.9672, 0.3, "lin" }, { 0.9697, 0.8, "lin" }, { 0.9722, 0.2, "lin" }, { 0.9773, -2.9, "lin" }, { 0.9798, -3.7, "lin" }, { 0.9823, -3.6, "lin" }, { 0.9924, -0.2, "lin" }, { 1, 0 } },
			Tour = { { 0, -720.2, "lin" }, { 0.0025, -722.1, "lin" }, { 0.0051, -724.9, "lin" }, { 0.0076, -728.5, "lin" }, { 0.0101, -733.3, "lin" }, { 0.0152, -745.7, "lin" }, { 0.0202, -760.6, "lin" }, { 0.0278, -785.4, "lin" }, { 0.0354, -811, "lin" }, { 0.0379, -818.4, "lin" }, { 0.0404, -825, "lin" }, { 0.0429, -830.7, "lin" }, { 0.0455, -835.1, "lin" }, { 0.048, -838.1, "lin" }, { 0.0505, -840, "lin" }, { 0.053, -840.7, "lin" }, { 0.0556, -839.6, "lin" }, { 0.0606, -834.9, "lin" }, { 0.0707, -821.2, "lin" }, { 0.0758, -813.7, "lin" }, { 0.0808, -804.5, "lin" }, { 0.0833, -798.8, "lin" }, { 0.0859, -792, "lin" }, { 0.096, -758.3, "lin" }, { 0.1035, -735.6, "lin" }, { 0.1086, -720.6, "lin" }, { 0.1111, -711.8, "lin" }, { 0.1162, -692.1, "lin" }, { 0.1263, -655.9, "lin" }, { 0.1338, -630.2, "lin" }, { 0.1389, -615.4, "lin" }, { 0.1414, -608.6, "lin" }, { 0.1465, -597.2, "lin" }, { 0.1515, -587.6, "lin" }, { 0.1591, -575.6, "lin" }, { 0.1692, -561.1, "lin" }, { 0.1742, -556, "lin" }, { 0.1818, -549.6, "lin" }, { 0.1843, -546.3, "lin" }, { 0.1869, -541.3, "lin" }, { 0.1944, -523.7, "lin" }, { 0.1995, -513.8, "lin" }, { 0.2045, -505.8, "lin" }, { 0.2096, -500.4, "lin" }, { 0.2298, -485.3, "lin" }, { 0.2551, -467.6, "lin" }, { 0.2652, -462.3, "lin" }, { 0.2778, -458.5, "lin" }, { 0.2955, -456.2, "lin" }, { 0.3485, -455.3, "lin" }, { 0.4192, -455.3, "lin" }, { 0.4722, -457.8, "lin" }, { 0.5657, -465.7, "lin" }, { 0.596, -466.1, "lin" }, { 0.6187, -464.3, "lin" }, { 0.6364, -460.6, "lin" }, { 0.6692, -450.1, "lin" }, { 0.6818, -448.2, "lin" }, { 0.6894, -448.7, "lin" }, { 0.697, -451, "lin" }, { 0.7045, -455.7, "lin" }, { 0.7146, -465.1, "lin" }, { 0.7222, -471.8, "lin" }, { 0.7273, -474.4, "lin" }, { 0.7323, -474.5, "lin" }, { 0.7348, -473.3, "lin" }, { 0.7374, -471, "lin" }, { 0.7399, -467.9, "lin" }, { 0.7449, -459.2, "lin" }, { 0.7475, -455.9, "lin" }, { 0.75, -454.1, "lin" }, { 0.7525, -455.1, "lin" }, { 0.7601, -464.9, "lin" }, { 0.7626, -466.2, "lin" }, { 0.7652, -466.2, "lin" }, { 0.7677, -465, "lin" }, { 0.7702, -462.6, "lin" }, { 0.7727, -458.9, "lin" }, { 0.7753, -454.2, "lin" }, { 0.7778, -448.7, "lin" }, { 0.7803, -443.9, "lin" }, { 0.7828, -440.6, "lin" }, { 0.7879, -436.7, "lin" }, { 0.7904, -433.8, "lin" }, { 0.7929, -429.9, "lin" }, { 0.798, -419.8, "lin" }, { 0.803, -407.7, "lin" }, { 0.8056, -400.5, "lin" }, { 0.8106, -384.1, "lin" }, { 0.8182, -357.2, "lin" }, { 0.8207, -347.6, "lin" }, { 0.8232, -337.4, "lin" }, { 0.8258, -326, "lin" }, { 0.8283, -313.8, "lin" }, { 0.8308, -300.8, "lin" }, { 0.8333, -287, "lin" }, { 0.8359, -274.1, "lin" }, { 0.8384, -262.2, "lin" }, { 0.8409, -252.2, "lin" }, { 0.8561, -198.4, "lin" }, { 0.8586, -190.2, "lin" }, { 0.8636, -176.2, "lin" }, { 0.8712, -157.9, "lin" }, { 0.8813, -131.2, "lin" }, { 0.8864, -119.5, "lin" }, { 0.8939, -102.6, "lin" }, { 0.9015, -82.9, "lin" }, { 0.9167, -39.4, "lin" }, { 0.9217, -26.3, "lin" }, { 0.9268, -15.4, "lin" }, { 0.9293, -11, "lin" }, { 0.9343, -4.3, "lin" }, { 0.9394, 0.2, "lin" }, { 0.9444, 3.1, "lin" }, { 0.9495, 4.1, "lin" }, { 0.9596, 3.4, "lin" }, { 0.9672, 4.3, "lin" }, { 0.9722, 2.3, "lin" }, { 0.9773, -0.4, "lin" }, { 0.9823, -1.3, "lin" }, { 0.9949, 0, "lin" }, { 1, 0 } },
		},
		droite = {
			{ 0, 0, 0, 0, 0, 0, 0 },
			{ 0.0061, -0.029, -0.11, 0.07, -0.025, 0.015, -0.004 },
			{ 0.0121, 0.106, -0.029, 0.374, -0.066, 0.034, -0.008 },
			{ 0.0182, 0.309, 0.226, 0.808, -0.118, 0.055, -0.009 },
			{ 0.0242, 0.339, 0.402, 1.101, -0.172, 0.089, -0.015 },
			{ 0.0303, 0.299, 0.461, 1.132, -0.207, 0.141, -0.033 },
			{ 0.0364, 0.355, 0.388, 0.918, -0.203, 0.202, -0.064 },
			{ 0.0424, 0.442, 0.176, 0.613, -0.169, 0.256, -0.102 },
			{ 0.0485, 0.49, -0.103, 0.356, -0.124, 0.296, -0.139 },
			{ 0.0545, 0.587, -0.265, 0.223, -0.07, 0.318, -0.172 },
			{ 0.0606, 0.729, -0.322, 0.168, -0.001, 0.319, -0.199 },
			{ 0.0667, 0.919, -0.327, 0.117, 0.081, 0.302, -0.221 },
			{ 0.0727, 1.139, -0.26, 0.04, 0.171, 0.269, -0.235 },
			{ 0.0788, 1.371, -0.077, -0.066, 0.251, 0.234, -0.241 },
			{ 0.0848, 1.627, 0.167, -0.18, 0.29, 0.231, -0.255 },
			{ 0.0909, 1.919, 0.409, -0.305, 0.281, 0.269, -0.282 },
			{ 0.097, 2.21, 0.616, -0.454, 0.272, 0.286, -0.292 },
			{ 0.103, 2.458, 0.79, -0.622, 0.295, 0.27, -0.29 },
			{ 0.1091, 2.593, 0.882, -0.807, 0.334, 0.248, -0.289 },
			{ 0.1152, 2.62, 0.855, -0.985, 0.364, 0.235, -0.29 },
			{ 0.1212, 2.667, 0.841, -1.126, 0.386, 0.238, -0.304 },
			{ 0.1273, 2.679, 0.85, -1.189, 0.394, 0.256, -0.324 },
			{ 0.1333, 2.653, 0.829, -1.186, 0.378, 0.265, -0.324 },
			{ 0.1394, 2.63, 0.786, -1.169, 0.36, 0.25, -0.302 },
			{ 0.1455, 2.598, 0.722, -1.154, 0.348, 0.227, -0.277 },
			{ 0.1515, 2.558, 0.626, -1.133, 0.332, 0.216, -0.261 },
			{ 0.1576, 2.502, 0.494, -1.09, 0.306, 0.23, -0.261 },
			{ 0.1636, 2.424, 0.33, -1.021, 0.277, 0.244, -0.26 },
			{ 0.1697, 2.294, 0.137, -0.947, 0.268, 0.242, -0.255 },
			{ 0.1758, 2.108, -0.07, -0.9, 0.283, 0.236, -0.257 },
			{ 0.1818, 1.955, -0.225, -0.877, 0.302, 0.234, -0.263 },
			{ 0.1879, 1.917, -0.2, -0.858, 0.316, 0.238, -0.272 },
			{ 0.1939, 1.943, -0.009, -0.832, 0.332, 0.248, -0.288 },
			{ 0.2, 1.944, 0.223, -0.802, 0.35, 0.266, -0.312 },
			{ 0.2061, 1.892, 0.398, -0.773, 0.363, 0.285, -0.334 },
			{ 0.2121, 1.791, 0.497, -0.746, 0.37, 0.299, -0.349 },
			{ 0.2182, 1.681, 0.595, -0.726, 0.377, 0.312, -0.364 },
			{ 0.2242, 1.581, 0.721, -0.709, 0.389, 0.333, -0.389 },
			{ 0.2303, 1.503, 0.868, -0.691, 0.401, 0.364, -0.423 },
			{ 0.2364, 1.457, 1.021, -0.675, 0.405, 0.407, -0.463 },
			{ 0.2424, 1.438, 1.167, -0.664, 0.391, 0.46, -0.5 },
			{ 0.2485, 1.432, 1.293, -0.648, 0.35, 0.519, -0.522 },
			{ 0.2545, 1.426, 1.397, -0.614, 0.287, 0.57, -0.523 },
			{ 0.2606, 1.41, 1.474, -0.555, 0.219, 0.606, -0.505 },
			{ 0.2667, 1.383, 1.522, -0.47, 0.16, 0.626, -0.482 },
			{ 0.2727, 1.347, 1.542, -0.365, 0.117, 0.633, -0.46 },
			{ 0.2788, 1.309, 1.535, -0.257, 0.091, 0.634, -0.444 },
			{ 0.2848, 1.274, 1.512, -0.16, 0.073, 0.633, -0.433 },
			{ 0.2909, 1.244, 1.477, -0.081, 0.061, 0.632, -0.425 },
			{ 0.297, 1.217, 1.433, -0.012, 0.053, 0.633, -0.421 },
			{ 0.303, 1.188, 1.382, 0.057, 0.046, 0.635, -0.418 },
			{ 0.3091, 1.151, 1.33, 0.133, 0.041, 0.638, -0.416 },
			{ 0.3152, 1.106, 1.282, 0.217, 0.035, 0.641, -0.416 },
			{ 0.3212, 1.051, 1.244, 0.308, 0.029, 0.646, -0.415 },
			{ 0.3273, 0.99, 1.218, 0.405, 0.021, 0.651, -0.413 },
			{ 0.3333, 0.925, 1.199, 0.504, 0.013, 0.656, -0.411 },
			{ 0.3394, 0.863, 1.184, 0.596, 0.005, 0.66, -0.409 },
			{ 0.3455, 0.813, 1.176, 0.666, -0.003, 0.664, -0.407 },
			{ 0.3515, 0.784, 1.175, 0.707, -0.01, 0.667, -0.404 },
			{ 0.3576, 0.775, 1.177, 0.718, -0.018, 0.669, -0.401 },
			{ 0.3636, 0.781, 1.181, 0.706, -0.024, 0.671, -0.397 },
			{ 0.3697, 0.794, 1.185, 0.686, -0.03, 0.671, -0.394 },
			{ 0.3758, 0.805, 1.188, 0.67, -0.035, 0.671, -0.392 },
			{ 0.3818, 0.812, 1.19, 0.662, -0.037, 0.671, -0.39 },
			{ 0.3879, 0.82, 1.191, 0.654, -0.038, 0.671, -0.389 },
			{ 0.3939, 0.834, 1.191, 0.639, -0.039, 0.671, -0.389 },
			{ 0.4, 0.855, 1.191, 0.613, -0.038, 0.671, -0.389 },
			{ 0.4061, 0.879, 1.193, 0.582, -0.035, 0.671, -0.391 },
			{ 0.4121, 0.901, 1.2, 0.553, -0.031, 0.67, -0.394 },
			{ 0.4182, 0.918, 1.209, 0.53, -0.024, 0.67, -0.397 },
			{ 0.4242, 0.929, 1.219, 0.515, -0.016, 0.669, -0.402 },
			{ 0.4303, 0.933, 1.23, 0.507, -0.006, 0.668, -0.407 },
			{ 0.4364, 0.933, 1.239, 0.506, 0.004, 0.666, -0.412 },
			{ 0.4424, 0.932, 1.246, 0.509, 0.016, 0.665, -0.418 },
			{ 0.4485, 0.927, 1.253, 0.516, 0.028, 0.663, -0.425 },
			{ 0.4545, 0.92, 1.26, 0.525, 0.041, 0.661, -0.431 },
			{ 0.4606, 0.909, 1.266, 0.538, 0.054, 0.658, -0.438 },
			{ 0.4667, 0.893, 1.269, 0.557, 0.068, 0.656, -0.444 },
			{ 0.4727, 0.871, 1.27, 0.584, 0.082, 0.653, -0.451 },
			{ 0.4788, 0.843, 1.27, 0.617, 0.095, 0.65, -0.458 },
			{ 0.4848, 0.816, 1.271, 0.649, 0.109, 0.646, -0.464 },
			{ 0.4909, 0.795, 1.276, 0.671, 0.122, 0.643, -0.47 },
			{ 0.497, 0.787, 1.285, 0.675, 0.135, 0.64, -0.476 },
			{ 0.503, 0.792, 1.298, 0.66, 0.147, 0.637, -0.481 },
			{ 0.5091, 0.806, 1.311, 0.631, 0.159, 0.633, -0.487 },
			{ 0.5152, 0.821, 1.323, 0.601, 0.17, 0.63, -0.491 },
			{ 0.5212, 0.832, 1.333, 0.576, 0.181, 0.627, -0.496 },
			{ 0.5273, 0.838, 1.343, 0.556, 0.191, 0.624, -0.5 },
			{ 0.5333, 0.839, 1.354, 0.543, 0.2, 0.621, -0.504 },
			{ 0.5394, 0.835, 1.364, 0.534, 0.209, 0.618, -0.507 },
			{ 0.5455, 0.831, 1.372, 0.529, 0.216, 0.615, -0.51 },
			{ 0.5515, 0.826, 1.378, 0.525, 0.223, 0.612, -0.513 },
			{ 0.5576, 0.822, 1.381, 0.524, 0.229, 0.61, -0.515 },
			{ 0.5636, 0.819, 1.38, 0.523, 0.234, 0.607, -0.516 },
			{ 0.5697, 0.816, 1.376, 0.524, 0.238, 0.605, -0.518 },
			{ 0.5758, 0.814, 1.371, 0.525, 0.241, 0.604, -0.518 },
			{ 0.5818, 0.813, 1.366, 0.529, 0.243, 0.602, -0.518 },
			{ 0.5879, 0.813, 1.358, 0.535, 0.243, 0.601, -0.518 },
			{ 0.5939, 0.811, 1.35, 0.546, 0.242, 0.601, -0.516 },
			{ 0.6, 0.805, 1.341, 0.561, 0.239, 0.601, -0.515 },
			{ 0.6061, 0.796, 1.332, 0.583, 0.234, 0.601, -0.512 },
			{ 0.6121, 0.781, 1.324, 0.612, 0.228, 0.602, -0.508 },
			{ 0.6182, 0.762, 1.316, 0.649, 0.218, 0.603, -0.503 },
			{ 0.6242, 0.741, 1.307, 0.688, 0.206, 0.606, -0.497 },
			{ 0.6303, 0.724, 1.3, 0.721, 0.191, 0.608, -0.489 },
			{ 0.6364, 0.719, 1.295, 0.736, 0.173, 0.611, -0.48 },
			{ 0.6424, 0.729, 1.293, 0.728, 0.151, 0.614, -0.469 },
			{ 0.6485, 0.751, 1.293, 0.702, 0.128, 0.616, -0.456 },
			{ 0.6545, 0.778, 1.294, 0.665, 0.106, 0.617, -0.443 },
			{ 0.6606, 0.803, 1.298, 0.629, 0.086, 0.617, -0.43 },
			{ 0.6667, 0.818, 1.304, 0.6, 0.071, 0.614, -0.42 },
			{ 0.6727, 0.819, 1.313, 0.581, 0.062, 0.61, -0.412 },
			{ 0.6788, 0.806, 1.324, 0.572, 0.062, 0.603, -0.407 },
			{ 0.6848, 0.782, 1.336, 0.576, 0.071, 0.595, -0.407 },
			{ 0.6909, 0.75, 1.345, 0.59, 0.09, 0.584, -0.411 },
			{ 0.697, 0.72, 1.348, 0.601, 0.121, 0.569, -0.419 },
			{ 0.703, 0.701, 1.347, 0.582, 0.163, 0.547, -0.429 },
			{ 0.7091, 0.699, 1.341, 0.515, 0.212, 0.517, -0.437 },
			{ 0.7152, 0.724, 1.331, 0.383, 0.259, 0.48, -0.436 },
			{ 0.7212, 0.8, 1.32, 0.184, 0.291, 0.442, -0.425 },
			{ 0.7273, 0.944, 1.311, -0.056, 0.303, 0.411, -0.407 },
			{ 0.7333, 1.171, 1.306, -0.279, 0.294, 0.392, -0.387 },
			{ 0.7394, 1.484, 1.327, -0.413, 0.266, 0.384, -0.366 },
			{ 0.7455, 1.876, 1.386, -0.412, 0.226, 0.38, -0.343 },
			{ 0.7515, 2.263, 1.43, -0.288, 0.208, 0.348, -0.309 },
			{ 0.7576, 2.567, 1.442, -0.099, 0.21, 0.284, -0.262 },
			{ 0.7636, 2.793, 1.512, 0.073, 0.188, 0.231, -0.214 },
			{ 0.7697, 2.966, 1.64, 0.173, 0.157, 0.197, -0.177 },
			{ 0.7758, 3.062, 1.766, 0.213, 0.125, 0.175, -0.15 },
			{ 0.7818, 3.028, 1.885, 0.238, 0.104, 0.163, -0.135 },
			{ 0.7879, 2.885, 2.006, 0.276, 0.098, 0.16, -0.131 },
			{ 0.7939, 2.684, 2.087, 0.332, 0.098, 0.16, -0.132 },
			{ 0.8, 2.49, 2.091, 0.374, 0.096, 0.164, -0.133 },
			{ 0.8061, 2.338, 2.041, 0.362, 0.092, 0.172, -0.138 },
			{ 0.8121, 2.235, 1.99, 0.289, 0.086, 0.183, -0.143 },
			{ 0.8182, 2.182, 1.943, 0.179, 0.071, 0.189, -0.142 },
			{ 0.8242, 2.181, 1.87, 0.075, 0.048, 0.185, -0.132 },
			{ 0.8303, 2.216, 1.748, 0.026, 0.026, 0.164, -0.112 },
			{ 0.8364, 2.249, 1.547, 0.046, 0.026, 0.136, -0.093 },
			{ 0.8424, 2.231, 1.286, 0.099, 0.042, 0.122, -0.089 },
			{ 0.8485, 2.201, 1.032, 0.174, 0.058, 0.118, -0.091 },
			{ 0.8545, 2.224, 0.918, 0.27, 0.063, 0.125, -0.097 },
			{ 0.8606, 2.32, 0.964, 0.403, 0.05, 0.124, -0.093 },
			{ 0.8667, 2.423, 1.121, 0.565, 0.023, 0.108, -0.075 },
			{ 0.8727, 2.439, 1.294, 0.704, 0.021, 0.089, -0.062 },
			{ 0.8788, 2.314, 1.389, 0.757, 0.046, 0.083, -0.064 },
			{ 0.8848, 2.041, 1.422, 0.799, 0.068, 0.088, -0.073 },
			{ 0.8909, 1.659, 1.465, 0.98, 0.07, 0.1, -0.082 },
			{ 0.897, 1.17, 1.428, 1.31, 0.044, 0.114, -0.084 },
			{ 0.903, 0.832, 1.108, 1.259, -0.001, 0.121, -0.076 },
			{ 0.9091, 0.726, 0.721, 1.04, -0.051, 0.117, -0.06 },
			{ 0.9152, 0.79, 0.476, 0.723, -0.09, 0.104, -0.043 },
			{ 0.9212, 0.87, 0.421, 0.367, -0.113, 0.088, -0.028 },
			{ 0.9273, 1.014, 0.653, 0.045, -0.12, 0.074, -0.019 },
			{ 0.9333, 1.054, 0.818, -0.051, -0.116, 0.064, -0.015 },
			{ 0.9394, 0.956, 0.806, -0.084, -0.1, 0.058, -0.015 },
			{ 0.9455, 0.781, 0.701, -0.125, -0.072, 0.053, -0.018 },
			{ 0.9515, 0.615, 0.581, -0.145, -0.037, 0.047, -0.022 },
			{ 0.9576, 0.483, 0.446, -0.127, -0.017, 0.035, -0.018 },
			{ 0.9636, 0.36, 0.334, -0.099, -0.002, 0.019, -0.011 },
			{ 0.9697, 0.253, 0.236, -0.063, 0.009, 0.003, -0.003 },
			{ 0.9758, 0.164, 0.097, -0.014, -0.015, 0.004, 0 },
			{ 0.9818, 0.08, 0, 0.009, -0.025, 0.01, -0.002 },
			{ 0.9879, 0.026, -0.013, 0.006, -0.011, 0.005, -0.001 },
			{ 0.9939, 0.004, -0.003, 0.001, -0.001, 0, 0 },
			{ 1, 0, 0, 0, 0, 0, 0 },
		},
		gauche = {
			{ 0, 0, 0, 0, 0, 0, 0 },
			{ 0.0152, 0, -0.35, 0, 0, 0, 0 },
			{ 0.0303, 0, -1.2, 0, 0, 0, 0 },
			{ 0.0455, 0, -2.1, 0, 0, 0, 0 },
			{ 0.0606, 0, -2.35, 0, 0, 0, 0 },
			{ 0.0909, 0, -2.35, 0, 0, 0, 0 },
			{ 0.303, 0, -2.35, 0, 0, 0, 0 },
			{ 0.6061, 0, -2.35, 0, 0, 0, 0 },
			{ 0.8697, 0, -2.35, 0, 0, 0, 0 },
			{ 0.8874, 0, -2.1, 0, 0, 0, 0 },
			{ 0.9051, 0, -1.35, 0, 0, 0, 0 },
			{ 0.9227, 0, -0.7, 0, 0, 0, 0 },
			{ 0.9404, 0, -0.25, 0, 0, 0, 0 },
			{ 0.9577, 0, -0.05, 0, 0, 0, 0 },
			{ 0.9725, 0, 0, 0, 0, 0, 0 },
			{ 1, 0, 0, 0, 0, 0, 0 },
		},
	},
	-- ATTENTE A (1,3 s) : la main s'ouvre d'un coup, le karambit claque un tour autour du doigt (0,28 à 0,60) et se cale (0,75) ; un reflet, c'est fini.
	attenteAndromedaA = {
		duree = 1.3,
		sons = { { 0, "andromedaAttenteA" } },
		etoiles = { { 0.272, 0.61 } },
		scintille = { { 0.98, 1 }, { 1.05, 3 } },
		pieces = {
			AnneauX = { { 0, 0, "lin" }, { 0.0064, 0.006, "lin" }, { 0.0128, -0.01, "lin" }, { 0.0192, -0.084, "lin" }, { 0.0256, -0.207, "lin" }, { 0.0321, -0.361, "lin" }, { 0.0449, -0.772, "lin" }, { 0.0513, -0.948, "lin" }, { 0.0577, -1.103, "lin" }, { 0.0641, -1.219, "lin" }, { 0.0705, -1.296, "lin" }, { 0.0769, -1.338, "lin" }, { 0.0833, -1.339, "lin" }, { 0.0897, -1.307, "lin" }, { 0.0962, -1.256, "lin" }, { 0.1218, -0.951, "lin" }, { 0.1282, -0.912, "lin" }, { 0.141, -0.89, "lin" }, { 0.1474, -0.863, "lin" }, { 0.1538, -0.824, "lin" }, { 0.1603, -0.805, "lin" }, { 0.1731, -0.818, "lin" }, { 0.1859, -0.884, "lin" }, { 0.2051, -0.966, "lin" }, { 0.2436, -0.956, "lin" }, { 0.2692, -0.91, "lin" }, { 0.2885, -0.875, "lin" }, { 0.3077, -0.876, "lin" }, { 0.3269, -0.894, "lin" }, { 0.3397, -0.88, "lin" }, { 0.359, -0.848, "lin" }, { 0.3718, -0.836, "lin" }, { 0.3846, -0.853, "lin" }, { 0.391, -0.882, "lin" }, { 0.4103, -1.021, "lin" }, { 0.4167, -1.056, "lin" }, { 0.4231, -1.079, "lin" }, { 0.4295, -1.087, "lin" }, { 0.4423, -1.053, "lin" }, { 0.4487, -1.053, "lin" }, { 0.4551, -1.075, "lin" }, { 0.4615, -1.117, "lin" }, { 0.4744, -1.285, "lin" }, { 0.4808, -1.303, "lin" }, { 0.4872, -1.269, "lin" }, { 0.4936, -1.188, "lin" }, { 0.5, -1.047, "lin" }, { 0.5192, -0.562, "lin" }, { 0.5321, -0.279, "lin" }, { 0.5385, -0.159, "lin" }, { 0.5449, -0.054, "lin" }, { 0.5513, 0.029, "lin" }, { 0.5577, 0.077, "lin" }, { 0.5641, 0.088, "lin" }, { 0.5705, 0.087, "lin" }, { 0.5833, 0.058, "lin" }, { 0.6218, 0.07, "lin" }, { 0.6731, 0.01, "lin" }, { 0.8654, 0, "lin" }, { 1, 0 } },
			AnneauY = { { 0, -0.023, "lin" }, { 0.0064, -0.051, "lin" }, { 0.0192, -0.136, "lin" }, { 0.0513, -0.403, "lin" }, { 0.0577, -0.445, "lin" }, { 0.0641, -0.465, "lin" }, { 0.0705, -0.455, "lin" }, { 0.0769, -0.423, "lin" }, { 0.0833, -0.365, "lin" }, { 0.1026, -0.148, "lin" }, { 0.109, -0.087, "lin" }, { 0.1218, -0.009, "lin" }, { 0.1346, 0.036, "lin" }, { 0.141, 0.031, "lin" }, { 0.1474, -0.021, "lin" }, { 0.1731, -0.38, "lin" }, { 0.1859, -0.469, "lin" }, { 0.1923, -0.504, "lin" }, { 0.2051, -0.5, "lin" }, { 0.2244, -0.564, "lin" }, { 0.25, -0.566, "lin" }, { 0.2949, -0.521, "lin" }, { 0.3077, -0.507, "lin" }, { 0.3269, -0.517, "lin" }, { 0.3462, -0.561, "lin" }, { 0.3526, -0.565, "lin" }, { 0.3846, -0.539, "lin" }, { 0.4103, -0.459, "lin" }, { 0.4231, -0.465, "lin" }, { 0.4423, -0.54, "lin" }, { 0.4487, -0.583, "lin" }, { 0.4551, -0.639, "lin" }, { 0.4615, -0.708, "lin" }, { 0.4808, -0.977, "lin" }, { 0.4872, -1.059, "lin" }, { 0.5, -1.18, "lin" }, { 0.5064, -1.209, "lin" }, { 0.5128, -1.2, "lin" }, { 0.5192, -1.162, "lin" }, { 0.5256, -1.094, "lin" }, { 0.5321, -1.001, "lin" }, { 0.5385, -0.888, "lin" }, { 0.5513, -0.598, "lin" }, { 0.5641, -0.345, "lin" }, { 0.5705, -0.247, "lin" }, { 0.5769, -0.183, "lin" }, { 0.5897, -0.096, "lin" }, { 0.609, -0.007, "lin" }, { 0.6218, 0.024, "lin" }, { 0.6538, 0.061, "lin" }, { 0.6667, 0.047, "lin" }, { 0.6923, -0.017, "lin" }, { 0.7115, -0.021, "lin" }, { 0.7436, 0, "lin" }, { 1, 0 } },
			AnneauZ = { { 0, 0, "lin" }, { 0.0128, 0.022, "lin" }, { 0.0192, -0.023, "lin" }, { 0.0321, -0.191, "lin" }, { 0.0385, -0.305, "lin" }, { 0.0449, -0.402, "lin" }, { 0.0513, -0.442, "lin" }, { 0.0577, -0.443, "lin" }, { 0.0641, -0.426, "lin" }, { 0.0769, -0.342, "lin" }, { 0.0897, -0.318, "lin" }, { 0.1026, -0.321, "lin" }, { 0.109, -0.324, "lin" }, { 0.1282, -0.311, "lin" }, { 0.141, -0.331, "lin" }, { 0.1474, -0.306, "lin" }, { 0.1603, -0.192, "lin" }, { 0.1667, -0.146, "lin" }, { 0.1731, -0.073, "lin" }, { 0.1923, 0.043, "lin" }, { 0.1987, 0.035, "lin" }, { 0.2051, 0, "lin" }, { 0.2115, 0.013, "lin" }, { 0.2308, 0.002, "lin" }, { 0.25, -0.043, "lin" }, { 0.3077, -0.247, "lin" }, { 0.3205, -0.272, "lin" }, { 0.3397, -0.281, "lin" }, { 0.359, -0.286, "lin" }, { 0.3782, -0.254, "lin" }, { 0.4167, -0.105, "lin" }, { 0.4295, -0.027, "lin" }, { 0.4359, 0.036, "lin" }, { 0.4423, 0.121, "lin" }, { 0.4487, 0.225, "lin" }, { 0.4551, 0.349, "lin" }, { 0.4615, 0.494, "lin" }, { 0.4744, 0.85, "lin" }, { 0.4872, 1.171, "lin" }, { 0.4936, 1.281, "lin" }, { 0.5, 1.343, "lin" }, { 0.5064, 1.356, "lin" }, { 0.5128, 1.307, "lin" }, { 0.5321, 1.003, "lin" }, { 0.5385, 0.888, "lin" }, { 0.5577, 0.481, "lin" }, { 0.5641, 0.338, "lin" }, { 0.5705, 0.227, "lin" }, { 0.5769, 0.156, "lin" }, { 0.5833, 0.112, "lin" }, { 0.5897, 0.092, "lin" }, { 0.641, 0.047, "lin" }, { 0.6667, -0.003, "lin" }, { 0.7051, 0.009, "lin" }, { 0.7436, 0, "lin" }, { 1, 0 } },
			Couche = { { 0, 0, "lin" }, { 0.0256, -0.2, "lin" }, { 0.0513, 1.3, "lin" }, { 0.0641, 0.1, "lin" }, { 0.0705, -1.7, "lin" }, { 0.0769, -4.4, "lin" }, { 0.0897, -12.3, "lin" }, { 0.109, -26.1, "lin" }, { 0.1218, -33.9, "lin" }, { 0.1346, -40, "lin" }, { 0.141, -42.4, "lin" }, { 0.1474, -44.2, "lin" }, { 0.1538, -44.9, "lin" }, { 0.1603, -44.6, "lin" }, { 0.1667, -42.9, "lin" }, { 0.1923, -31.4, "lin" }, { 0.1987, -30.1, "lin" }, { 0.2436, -30.4, "lin" }, { 0.2756, -32.2, "lin" }, { 0.2949, -30.6, "lin" }, { 0.3077, -27.4, "lin" }, { 0.3269, -21.5, "lin" }, { 0.3397, -20.2, "lin" }, { 0.359, -20.7, "lin" }, { 0.3782, -22.3, "lin" }, { 0.391, -21.4, "lin" }, { 0.4038, -18.1, "lin" }, { 0.4167, -14.7, "lin" }, { 0.4231, -14, "lin" }, { 0.4359, -14.8, "lin" }, { 0.4679, -19.3, "lin" }, { 0.4808, -19.6, "lin" }, { 0.4936, -18.2, "lin" }, { 0.5128, -13.3, "lin" }, { 0.5385, -5.7, "lin" }, { 0.5577, -1.9, "lin" }, { 0.5769, -0.4, "lin" }, { 0.5962, -0.9, "lin" }, { 0.6282, -4.1, "lin" }, { 0.6667, -1.4, "lin" }, { 0.6795, 0.3, "lin" }, { 1, 0 } },
			Penche = { { 0, 0, "lin" }, { 0.0128, -3.1, "lin" }, { 0.0321, -10.5, "lin" }, { 0.0513, -20.3, "lin" }, { 0.0705, -30.9, "lin" }, { 0.0833, -36, "lin" }, { 0.0897, -37.4, "lin" }, { 0.1026, -37.9, "lin" }, { 0.1218, -35.5, "lin" }, { 0.1346, -32.4, "lin" }, { 0.141, -29.2, "lin" }, { 0.1474, -24.5, "lin" }, { 0.1603, -13.4, "lin" }, { 0.1667, -8.6, "lin" }, { 0.1731, -5, "lin" }, { 0.1795, -2.7, "lin" }, { 0.1859, -1.8, "lin" }, { 0.2372, -2.4, "lin" }, { 0.2692, -5.1, "lin" }, { 0.3077, -9.8, "lin" }, { 0.3141, -10, "lin" }, { 0.3269, -8.3, "lin" }, { 0.359, -2.8, "lin" }, { 0.3718, -2.5, "lin" }, { 0.3974, -4.6, "lin" }, { 0.4103, -5.8, "lin" }, { 0.4231, -4.5, "lin" }, { 0.4423, -0.5, "lin" }, { 0.4551, 0.9, "lin" }, { 0.4679, 0.3, "lin" }, { 0.4808, -2.6, "lin" }, { 0.5128, -13.7, "lin" }, { 0.5256, -17, "lin" }, { 0.5385, -18.8, "lin" }, { 0.5577, -19.2, "lin" }, { 0.5833, -17.1, "lin" }, { 0.6026, -13.5, "lin" }, { 0.6282, -6.3, "lin" }, { 0.6538, -1.7, "lin" }, { 0.6667, 0.8, "lin" }, { 0.6731, 0.5, "lin" }, { 0.6923, -3.3, "lin" }, { 0.6987, -3.7, "lin" }, { 0.7308, 0, "lin" }, { 1, 0 } },
			Tour = { { 0, -360.2, "lin" }, { 0.0064, -362.1, "lin" }, { 0.0128, -364.9, "lin" }, { 0.0192, -368.5, "lin" }, { 0.0256, -373.3, "lin" }, { 0.0385, -385.7, "lin" }, { 0.0513, -400.6, "lin" }, { 0.0705, -425.4, "lin" }, { 0.0897, -451, "lin" }, { 0.0962, -458.4, "lin" }, { 0.1026, -465, "lin" }, { 0.109, -470.7, "lin" }, { 0.1154, -475.1, "lin" }, { 0.1218, -478.1, "lin" }, { 0.1282, -480, "lin" }, { 0.1346, -480.7, "lin" }, { 0.141, -479.3, "lin" }, { 0.1474, -476.5, "lin" }, { 0.1603, -468.5, "lin" }, { 0.1731, -458.8, "lin" }, { 0.1859, -447.1, "lin" }, { 0.1923, -442.4, "lin" }, { 0.1987, -439.3, "lin" }, { 0.2115, -435, "lin" }, { 0.2179, -431.5, "lin" }, { 0.2244, -427.1, "lin" }, { 0.2372, -416.4, "lin" }, { 0.2436, -410.2, "lin" }, { 0.25, -403.4, "lin" }, { 0.2628, -387.5, "lin" }, { 0.2821, -360.9, "lin" }, { 0.2949, -341.5, "lin" }, { 0.3013, -330.5, "lin" }, { 0.3077, -318.7, "lin" }, { 0.3141, -306, "lin" }, { 0.3269, -279.2, "lin" }, { 0.3333, -266.9, "lin" }, { 0.3397, -256.2, "lin" }, { 0.3782, -201.9, "lin" }, { 0.3846, -193.4, "lin" }, { 0.391, -185.8, "lin" }, { 0.4038, -172.5, "lin" }, { 0.4231, -154, "lin" }, { 0.4423, -133.7, "lin" }, { 0.4551, -121.7, "lin" }, { 0.4744, -105, "lin" }, { 0.4936, -85.6, "lin" }, { 0.5385, -35.3, "lin" }, { 0.5513, -22.8, "lin" }, { 0.5577, -17.4, "lin" }, { 0.5641, -12.8, "lin" }, { 0.5769, -5.5, "lin" }, { 0.5897, -0.5, "lin" }, { 0.6026, 2.6, "lin" }, { 0.6154, 4, "lin" }, { 0.6474, 3.6, "lin" }, { 0.6603, 4.3, "lin" }, { 0.6667, 3.9, "lin" }, { 0.6923, -0.8, "lin" }, { 0.7051, -1.2, "lin" }, { 0.7372, 0, "lin" }, { 1, 0 } },
		},
		droite = {
			{ 0, 0, 0, 0, 0, 0, 0 },
			{ 0.0154, -0.029, -0.11, 0.07, -0.025, 0.015, -0.004 },
			{ 0.0308, 0.106, -0.029, 0.374, -0.066, 0.034, -0.008 },
			{ 0.0462, 0.309, 0.226, 0.808, -0.118, 0.055, -0.009 },
			{ 0.0615, 0.339, 0.402, 1.101, -0.172, 0.089, -0.015 },
			{ 0.0769, 0.299, 0.461, 1.132, -0.207, 0.141, -0.033 },
			{ 0.0923, 0.355, 0.388, 0.918, -0.203, 0.202, -0.064 },
			{ 0.1077, 0.442, 0.176, 0.613, -0.169, 0.256, -0.102 },
			{ 0.1231, 0.49, -0.103, 0.356, -0.124, 0.296, -0.139 },
			{ 0.1385, 0.621, -0.237, 0.22, -0.065, 0.317, -0.173 },
			{ 0.1538, 1.179, 0.072, 0.161, 0.036, 0.297, -0.2 },
			{ 0.1692, 2.061, 0.779, 0.162, 0.111, 0.238, -0.189 },
			{ 0.1846, 2.784, 1.529, 0.2, 0.119, 0.182, -0.154 },
			{ 0.2, 2.964, 1.945, 0.255, 0.1, 0.161, -0.132 },
			{ 0.2154, 2.786, 2.053, 0.304, 0.098, 0.16, -0.131 },
			{ 0.2308, 2.583, 2.099, 0.357, 0.097, 0.161, -0.132 },
			{ 0.2462, 2.409, 2.069, 0.374, 0.094, 0.167, -0.135 },
			{ 0.2615, 2.281, 2.014, 0.332, 0.09, 0.178, -0.141 },
			{ 0.2769, 2.203, 1.967, 0.237, 0.079, 0.187, -0.143 },
			{ 0.2923, 2.177, 1.91, 0.124, 0.061, 0.189, -0.138 },
			{ 0.3077, 2.195, 1.817, 0.041, 0.036, 0.177, -0.123 },
			{ 0.3231, 2.236, 1.655, 0.031, 0.023, 0.149, -0.101 },
			{ 0.3385, 2.245, 1.42, 0.069, 0.033, 0.128, -0.09 },
			{ 0.3538, 2.213, 1.153, 0.135, 0.05, 0.119, -0.089 },
			{ 0.3692, 2.206, 0.958, 0.219, 0.062, 0.121, -0.094 },
			{ 0.3846, 2.264, 0.924, 0.331, 0.059, 0.126, -0.097 },
			{ 0.4, 2.377, 1.035, 0.483, 0.037, 0.117, -0.085 },
			{ 0.4154, 2.444, 1.213, 0.64, 0.018, 0.098, -0.067 },
			{ 0.4308, 2.393, 1.351, 0.743, 0.032, 0.085, -0.062 },
			{ 0.4462, 2.186, 1.404, 0.78, 0.058, 0.085, -0.069 },
			{ 0.4615, 1.844, 1.421, 0.935, 0.072, 0.093, -0.078 },
			{ 0.4769, 1.369, 1.383, 1.241, 0.06, 0.107, -0.084 },
			{ 0.4923, 0.92, 1.161, 1.322, 0.023, 0.119, -0.081 },
			{ 0.5077, 0.688, 0.806, 1.145, -0.027, 0.12, -0.069 },
			{ 0.5231, 0.715, 0.572, 0.845, -0.072, 0.111, -0.052 },
			{ 0.5385, 0.79, 0.509, 0.5, -0.104, 0.096, -0.035 },
			{ 0.5538, 0.924, 0.635, 0.152, -0.117, 0.08, -0.023 },
			{ 0.5692, 1.062, 0.808, -0.025, -0.119, 0.069, -0.016 },
			{ 0.5846, 1.033, 0.845, -0.06, -0.11, 0.061, -0.014 },
			{ 0.6, 0.87, 0.755, -0.106, -0.087, 0.056, -0.016 },
			{ 0.6154, 0.694, 0.643, -0.139, -0.054, 0.051, -0.02 },
			{ 0.6308, 0.546, 0.514, -0.139, -0.025, 0.042, -0.021 },
			{ 0.6462, 0.422, 0.385, -0.112, -0.011, 0.027, -0.015 },
			{ 0.6615, 0.303, 0.288, -0.084, 0.006, 0.011, -0.008 },
			{ 0.6769, 0.208, 0.168, -0.037, -0.002, 0.001, -0.001 },
			{ 0.6923, 0.119, 0.037, 0.002, -0.023, 0.009, -0.001 },
			{ 0.7077, 0.049, -0.012, 0.008, -0.018, 0.008, -0.001 },
			{ 0.7231, 0.012, -0.008, 0.003, -0.004, 0.002, 0 },
			{ 0.7385, 0.001, -0.001, 0, 0, 0, 0 },
			{ 0.7538, 0, 0, 0, 0, 0, 0 },
			{ 0.7692, 0, 0, 0, 0, 0, 0 },
			{ 0.7846, 0, 0, 0, 0, 0, 0 },
			{ 0.8, 0, 0, 0, 0, 0, 0 },
			{ 0.8154, 0, 0, 0, 0, 0, 0 },
			{ 0.8308, 0, 0, 0, 0, 0, 0 },
			{ 0.8462, 0, 0, 0, 0, 0, 0 },
			{ 0.8615, 0, 0, 0, 0, 0, 0 },
			{ 0.8769, 0, 0, 0, 0, 0, 0 },
			{ 0.8923, 0, 0, 0, 0, 0, 0 },
			{ 0.9077, 0, 0, 0, 0, 0, 0 },
			{ 0.9231, 0, 0, 0, 0, 0, 0 },
			{ 0.9385, 0, 0, 0, 0, 0, 0 },
			{ 0.9538, 0, 0, 0, 0, 0, 0 },
			{ 0.9692, 0, 0, 0, 0, 0, 0 },
			{ 0.9846, 0, 0, 0, 0, 0, 0 },
			{ 1, 0, 0, 0, 0, 0, 0 },
		},
	},
	-- ATTENTE B (1,5 s) : un roulé du poignet ; un petit élan à l'envers, le karambit bascule d'un trait (0,10 à 0,33), la galaxie en pleine lumière, et il revient claquer
	-- à sa place (1,02).
	attenteAndromedaB = {
		duree = 1.5,
		sons = { { 0, "andromedaAttenteB" } },
		etoiles = { { 0.12, 0.36 }, { 0.82, 1.03 } },
		scintille = { { 0.46, 3 }, { 0.54, 4 }, { 0.62, 2 } },
		pieces = {},
		droite = {
			{ 0, 0, 0, 0, 0, 0, 0 },
			{ 0.0133, 0.001, 0.004, 0.018, -0.035, 0.024, -0.027 },
			{ 0.0267, 0.004, 0.013, 0.059, -0.113, 0.081, -0.085 },
			{ 0.04, 0.013, 0.027, 0.106, -0.203, 0.157, -0.147 },
			{ 0.0533, 0.023, 0.04, 0.143, -0.275, 0.225, -0.193 },
			{ 0.0667, 0.028, 0.046, 0.159, -0.306, 0.255, -0.211 },
			{ 0.08, 0.023, 0.042, 0.144, -0.279, 0.231, -0.196 },
			{ 0.0933, 0.011, 0.033, 0.103, -0.207, 0.167, -0.154 },
			{ 0.1067, -0.002, 0.022, 0.038, -0.094, 0.079, -0.079 },
			{ 0.12, -0.01, 0.014, -0.047, 0.053, -0.014, 0.031 },
			{ 0.1333, -0.008, 0.014, -0.145, 0.228, -0.095, 0.174 },
			{ 0.1467, 0.005, 0.026, -0.25, 0.421, -0.147, 0.344 },
			{ 0.16, 0.026, 0.052, -0.35, 0.613, -0.162, 0.523 },
			{ 0.1733, 0.052, 0.089, -0.438, 0.787, -0.144, 0.691 },
			{ 0.1867, 0.077, 0.129, -0.507, 0.926, -0.105, 0.833 },
			{ 0.2, 0.096, 0.164, -0.555, 1.024, -0.063, 0.936 },
			{ 0.2133, 0.106, 0.184, -0.579, 1.073, -0.037, 0.99 },
			{ 0.2267, 0.107, 0.186, -0.582, 1.077, -0.034, 0.994 },
			{ 0.24, 0.1, 0.178, -0.573, 1.051, -0.046, 0.965 },
			{ 0.2533, 0.089, 0.166, -0.559, 1.01, -0.063, 0.921 },
			{ 0.2667, 0.079, 0.154, -0.544, 0.969, -0.078, 0.876 },
			{ 0.28, 0.072, 0.147, -0.534, 0.942, -0.087, 0.847 },
			{ 0.2933, 0.071, 0.146, -0.533, 0.938, -0.088, 0.843 },
			{ 0.3067, 0.072, 0.147, -0.534, 0.942, -0.087, 0.847 },
			{ 0.32, 0.075, 0.148, -0.535, 0.95, -0.086, 0.856 },
			{ 0.3333, 0.078, 0.149, -0.537, 0.96, -0.083, 0.866 },
			{ 0.3467, 0.081, 0.151, -0.54, 0.971, -0.081, 0.878 },
			{ 0.36, 0.085, 0.153, -0.542, 0.982, -0.078, 0.891 },
			{ 0.3733, 0.088, 0.155, -0.544, 0.993, -0.075, 0.902 },
			{ 0.3867, 0.091, 0.156, -0.546, 1.001, -0.073, 0.912 },
			{ 0.4, 0.093, 0.157, -0.547, 1.008, -0.071, 0.919 },
			{ 0.4133, 0.094, 0.158, -0.547, 1.01, -0.071, 0.921 },
			{ 0.4267, 0.093, 0.157, -0.547, 1.006, -0.072, 0.917 },
			{ 0.44, 0.09, 0.155, -0.545, 0.998, -0.074, 0.908 },
			{ 0.4533, 0.086, 0.153, -0.543, 0.985, -0.077, 0.894 },
			{ 0.4667, 0.081, 0.151, -0.539, 0.969, -0.081, 0.877 },
			{ 0.48, 0.076, 0.148, -0.536, 0.953, -0.085, 0.86 },
			{ 0.4933, 0.071, 0.146, -0.533, 0.938, -0.088, 0.843 },
			{ 0.5067, 0.067, 0.145, -0.53, 0.925, -0.091, 0.829 },
			{ 0.52, 0.064, 0.143, -0.528, 0.916, -0.092, 0.819 },
			{ 0.5333, 0.063, 0.143, -0.527, 0.912, -0.093, 0.815 },
			{ 0.5467, 0.059, 0.135, -0.514, 0.889, -0.101, 0.79 },
			{ 0.56, 0.049, 0.115, -0.48, 0.825, -0.121, 0.725 },
			{ 0.5733, 0.034, 0.088, -0.426, 0.725, -0.142, 0.626 },
			{ 0.5867, 0.017, 0.06, -0.357, 0.597, -0.152, 0.502 },
			{ 0.6, 0.002, 0.037, -0.276, 0.452, -0.145, 0.368 },
			{ 0.6133, -0.008, 0.022, -0.192, 0.302, -0.115, 0.235 },
			{ 0.6267, -0.011, 0.014, -0.109, 0.16, -0.066, 0.116 },
			{ 0.64, -0.009, 0.013, -0.036, 0.037, -0.007, 0.019 },
			{ 0.6533, -0.003, 0.016, 0.021, -0.058, 0.05, -0.051 },
			{ 0.6667, 0.003, 0.019, 0.059, -0.121, 0.093, -0.094 },
			{ 0.68, 0.005, 0.021, 0.072, -0.143, 0.109, -0.108 },
			{ 0.6933, 0.004, 0.018, 0.066, -0.13, 0.098, -0.099 },
			{ 0.7067, 0.003, 0.011, 0.05, -0.096, 0.069, -0.073 },
			{ 0.72, 0.002, 0.003, 0.029, -0.052, 0.033, -0.038 },
			{ 0.7333, 0.003, -0.004, 0.008, -0.006, -0.001, -0.001 },
			{ 0.7467, 0.004, -0.009, -0.008, 0.03, -0.026, 0.028 },
			{ 0.76, 0.004, -0.011, -0.015, 0.045, -0.036, 0.04 },
			{ 0.7733, 0.004, -0.01, -0.014, 0.041, -0.033, 0.037 },
			{ 0.7867, 0.003, -0.008, -0.011, 0.031, -0.025, 0.028 },
			{ 0.8, 0.002, -0.005, -0.007, 0.019, -0.016, 0.017 },
			{ 0.8133, 0.001, -0.002, -0.003, 0.008, -0.007, 0.007 },
			{ 0.8267, 0, 0, 0, 0.001, -0.001, 0.001 },
			{ 0.84, 0, 0, 0, 0, 0, 0 },
			{ 0.8533, 0, 0, 0, 0, 0, 0 },
			{ 0.8667, 0, 0, 0, 0, 0, 0 },
			{ 0.88, 0, 0, 0, 0, 0, 0 },
			{ 0.8933, 0, 0, 0, 0, 0, 0 },
			{ 0.9067, 0, 0, 0, 0, 0, 0 },
			{ 0.92, 0, 0, 0, 0, 0, 0 },
			{ 0.9333, 0, 0, 0, 0, 0, 0 },
			{ 0.9467, 0, 0, 0, 0, 0, 0 },
			{ 0.96, 0, 0, 0, 0, 0, 0 },
			{ 0.9733, 0, 0, 0, 0, 0, 0 },
			{ 0.9867, 0, 0, 0, 0, 0, 0 },
			{ 1, 0, 0, 0, 0, 0, 0 },
		},
	},
	-- COUP 1 : le troisième geste. Coupe franche : la main est déjà en bas à gauche, paume en l'air, lame devant ; elle traverse l'écran en 0,13 s (la lame au centre
	-- à 0,09 s), sort à droite, et revient par le bas, à sa place à 0,62 s.
	coupAndromeda1 = {
		fondu = 0.001,
		brasFin = { 0.42, 0.62 }, brasStable = true,
		epaule = { -3.5, -5, -1.2, 0.155, 0.2 }, -- (x, y, z, puis de t1 à t2 elle rejoint l'épaule de tous les coups : lu par ArenaJeu si la retouche de NOTES.md est faite, sinon ignoré)
		sons = { { 0.045, "andromedaSwish1", 1, 1 } },
		pieces = {},
		piste = piste({
			{ 0, -4.558, -1.301, 1.363, 0.232, -0.7741, 0.5797, 0.1042 },
			{ 0.0083, -4.287, -0.91, 1.357, 0.1937, -0.7662, 0.6071, 0.083 },
			{ 0.0166, -3.962, -0.35, 1.356, 0.1575, -0.7684, 0.617, 0.0639 },
			{ 0.0249, -3.596, 0.095, 1.353, 0.1236, -0.7637, 0.6322, 0.0417 },
			{ 0.0332, -3.195, 0.4, 1.342, 0.0901, -0.7471, 0.6584, 0.0158 },
			{ 0.0415, -2.757, 0.709, 1.326, -0.0528, 0.7321, -0.679, 0.0126 },
			{ 0.0498, -2.314, 0.965, 1.301, -0.0049, 0.7182, -0.6943, 0.0467 },
			{ 0.0581, -1.855, 1.166, 1.265, 0.05, 0.7074, -0.6996, 0.0871 },
			{ 0.0664, -1.37, 1.323, 1.22, 0.1117, 0.7035, -0.6888, 0.1346 },
			{ 0.0747, -0.842, 1.437, 1.164, 0.1753, 0.7002, -0.6663, 0.1872 },
			{ 0.083, -0.303, 1.494, 1.113, 0.229, 0.6933, -0.6416, 0.235 },
			{ 0.0913, 0.242, 1.49, 1.069, 0.2729, 0.6851, -0.6162, 0.2767 },
			{ 0.0996, 0.793, 1.431, 1.03, 0.3087, 0.6773, -0.5899, 0.313 },
			{ 0.1079, 1.4, 1.317, 0.979, 0.3414, 0.6702, -0.557, 0.3521 },
			{ 0.1162, 2.162, 1.141, 0.902, 0.3709, 0.6608, -0.5111, 0.4057 },
			{ 0.1245, 3.206, 0.9, 0.807, 0.394, 0.6481, -0.4526, 0.469 },
			{ 0.1328, 4.414, 0.588, 0.71, 0.4055, 0.6342, -0.3882, 0.5317 },
			{ 0.1411, 5.643, 0.259, 0.621, 0.4081, 0.6204, -0.3212, 0.5877 },
			{ 0.1494, 6.585, -0.014, 0.546, 0.4039, 0.6065, -0.2654, 0.6313 },
			{ 0.1577, 6.904, -0.213, 0.497, 0.3909, 0.5953, -0.2456, 0.6576 },
			{ 0.166, 7.198, -0.676, 0.458, 0.3703, 0.5778, -0.2569, 0.6805 },
			{ 0.1743, 7.572, -1.308, 0.425, 0.3454, 0.5569, -0.278, 0.7023 },
			{ 0.1826, 7.9, -1.901, 0.397, 0.3193, 0.5378, -0.296, 0.7219 },
			{ 0.1909, 8.006, -2.231, 0.371, 0.2948, 0.5242, -0.3037, 0.739 },
			{ 0.1991, 7.902, -2.333, 0.346, 0.2718, 0.5144, -0.304, 0.7544 },
			{ 0.2074, 7.756, -2.44, 0.321, 0.2476, 0.5041, -0.3049, 0.7691 },
			{ 0.2157, 7.58, -2.55, 0.298, 0.2225, 0.4933, -0.3062, 0.7832 },
			{ 0.2489, 6.765, -3.021, 0.217, 0.1142, 0.4451, -0.3116, 0.8317 },
			{ 0.2572, 6.587, -3.142, 0.2, 0.0862, 0.4314, -0.3118, 0.8422 },
			{ 0.2738, 6.296, -3.368, 0.169, 0.0308, 0.4017, -0.3094, 0.8614 },
			{ 0.2821, 5.954, -3.405, 0.158, 0.0027, 0.3899, -0.3086, 0.8676 },
			{ 0.2904, 5.472, -3.393, 0.15, -0.026, 0.3813, -0.3084, 0.8711 },
			{ 0.2987, 4.936, -3.361, 0.144, -0.0549, 0.3751, -0.3084, 0.8725 },
			{ 0.307, 4.439, -3.34, 0.141, -0.0835, 0.3694, -0.3079, 0.8728 },
			{ 0.3153, 4.077, -3.363, 0.139, -0.1114, 0.3611, -0.3064, 0.8737 },
			{ 0.3236, 3.884, -3.423, 0.137, -0.1373, 0.3479, -0.303, 0.8765 },
			{ 0.3319, 3.603, -3.368, 0.134, -0.1599, 0.3374, -0.2968, 0.8789 },
			{ 0.3402, 3.267, -3.225, 0.132, -0.1794, 0.3233, -0.2894, 0.8829 },
			{ 0.3485, 2.966, -3.038, 0.135, -0.1956, 0.2928, -0.2824, 0.8923 },
			{ 0.3568, 2.76, -2.891, 0.148, -0.2105, 0.2486, -0.277, 0.904 },
			{ 0.3651, 2.66, -2.822, 0.173, -0.2258, 0.1972, -0.2729, 0.9142 },
			{ 0.3734, 2.538, -2.679, 0.199, -0.2372, 0.1444, -0.2659, 0.9231 },
			{ 0.3817, 2.386, -2.47, 0.224, -0.2441, 0.0913, -0.2569, 0.9306 },
			{ 0.3983, 2.033, -1.963, 0.257, -0.2378, -0.0077, -0.236, 0.9422 },
			{ 0.4066, 1.857, -1.715, 0.261, -0.2261, -0.0497, -0.2229, 0.947 },
			{ 0.4149, 1.698, -1.505, 0.258, -0.2113, -0.0845, -0.2066, 0.9516 },
			{ 0.4232, 1.567, -1.362, 0.255, -0.1985, -0.1127, -0.1882, 0.9552 },
			{ 0.4398, 1.339, -1.167, 0.252, -0.1845, -0.1538, -0.1532, 0.9586 },
			{ 0.4564, 1.112, -0.995, 0.247, -0.1849, -0.1741, -0.1296, 0.9585 },
			{ 0.4647, 1.001, -0.901, 0.235, -0.1844, -0.1722, -0.1209, 0.9601 },
			{ 0.473, 0.894, -0.801, 0.215, -0.1796, -0.1625, -0.114, 0.9635 },
			{ 0.4896, 0.702, -0.601, 0.156, -0.1502, -0.129, -0.1051, 0.9746 },
			{ 0.5062, 0.551, -0.42, 0.087, -0.099, -0.089, -0.0918, 0.9868 },
			{ 0.5228, 0.44, -0.257, 0.028, -0.0474, -0.0501, -0.0583, 0.9959 },
			{ 0.5311, 0.392, -0.19, 0.009, -0.0285, -0.0345, -0.0384, 0.9983 },
			{ 0.5394, 0.34, -0.144, 0.004, -0.0185, -0.0255, -0.026, 0.9992 },
			{ 0.5643, 0.185, -0.091, 0.028, -0.0186, -0.0232, -0.026, 0.9992 },
			{ 0.5891, 0.077, -0.042, 0.017, -0.0097, -0.0115, -0.0133, 0.9998 },
			{ 0.614, 0.019, -0.01, 0.004, -0.0024, -0.0029, -0.0033, 1 },
			{ 0.6472, 0, 0, 0 },
			{ 0.78, 0, 0, 0 },
		}),
		pisteG = piste({
			{ 0, 0, 0, 0 },
			{ 0.03, 0, -2.35, 0 },
			{ 0.32, 0, -2.35, 0 },
			{ 0.38, 0, -1.3, 0 },
			{ 0.44, 0, -0.55, 0 },
			{ 0.5, 0, -0.15, 0 },
			{ 0.56, 0, 0, 0 },
			{ 0.78, 0, 0, 0 },
		}),
	},
	-- COUP 2 : le quatrième geste. La main plonge, puis monte d'un trait, poing fermé, la lame dessous ; elle traverse le centre à 0,15 s, sort par le haut,
	-- redescend aussitôt et se recouche.
	coupAndromeda2 = {
		fondu = 0.05,
		brasFin = { 0.44, 0.66 }, brasStable = true,
		sons = { { 0.1, "andromedaSwish2", 1, 1 } },
		pieces = {},
		piste = piste({
			{ 0, 0, 0, 0 },
			{ 0.0083, 0.189, -0.169, -0.009, -0.0079, 0.005, -0.0411, 0.9991 },
			{ 0.0166, 0.446, -0.47, -0.04, -0.0169, 0.0401, -0.1043, 0.9936 },
			{ 0.0249, 0.608, -0.78, -0.072, -0.0298, 0.1008, -0.1668, 0.9804 },
			{ 0.0332, 0.667, -1.026, -0.07, -0.0538, 0.1649, -0.2104, 0.9621 },
			{ 0.0415, 0.69, -1.18, -0.026, -0.0893, 0.2157, -0.2325, 0.9442 },
			{ 0.0498, 0.701, -1.219, 0.05, -0.1322, 0.246, -0.2406, 0.9296 },
			{ 0.0581, 0.667, -1.155, 0.144, -0.177, 0.2623, -0.243, 0.917 },
			{ 0.0664, 0.576, -1.019, 0.245, -0.2197, 0.2729, -0.2439, 0.9043 },
			{ 0.0747, 0.44, -0.805, 0.353, -0.2578, 0.2813, -0.2506, 0.8897 },
			{ 0.083, 0.274, -0.566, 0.455, -0.2879, 0.2956, -0.2635, 0.8719 },
			{ 0.0913, 0.093, -0.312, 0.55, -0.3098, 0.316, -0.2811, 0.8516 },
			{ 0.1079, -0.267, 0.189, 0.741, -0.3379, 0.3744, -0.3358, 0.7955 },
			{ 0.1162, -0.423, 0.457, 0.833, -0.3447, 0.4083, -0.3627, 0.7635 },
			{ 0.1245, -0.56, 0.781, 0.888, -0.3335, 0.4523, -0.3725, 0.7386 },
			{ 0.1328, -0.654, 1.139, 0.916, -0.3126, 0.5001, -0.3645, 0.7206 },
			{ 0.1411, -0.695, 1.538, 0.912, -0.282, 0.5513, -0.3345, 0.7104 },
			{ 0.1494, -0.675, 1.986, 0.883, -0.2565, 0.6062, -0.273, 0.7016 },
			{ 0.1577, -0.587, 2.458, 0.834, -0.2432, 0.6586, -0.1878, 0.6869 },
			{ 0.166, -0.469, 2.896, 0.761, -0.2287, 0.7029, -0.0972, 0.6664 },
			{ 0.1743, -0.314, 3.289, 0.677, -0.2062, 0.7356, -0.0175, 0.645 },
			{ 0.1826, -0.073, 3.64, 0.587, -0.1721, 0.7567, 0.0446, 0.6291 },
			{ 0.1909, 0.263, 3.867, 0.503, -0.1271, 0.7596, 0.0607, 0.6349 },
			{ 0.1991, 0.672, 4.043, 0.411, -0.074, 0.7528, 0.0618, 0.6512 },
			{ 0.2074, 1.135, 4.17, 0.31, -0.0132, 0.7382, 0.0514, 0.6725 },
			{ 0.2157, 1.588, 4.257, 0.212, 0.0453, 0.7234, 0.0363, 0.688 },
			{ 0.224, 1.941, 4.316, 0.139, 0.0877, 0.7216, 0.0169, 0.6866 },
			{ 0.2323, 2.157, 4.363, 0.09, 0.1142, 0.7332, -0.0045, 0.6703 },
			{ 0.2406, 2.277, 4.407, 0.057, 0.1308, 0.7501, -0.0253, 0.6477 },
			{ 0.2489, 2.369, 4.455, 0.029, 0.1417, 0.7649, -0.044, 0.6268 },
			{ 0.2572, 2.436, 4.507, 0, 0.1487, 0.7744, -0.0585, 0.6121 },
			{ 0.2655, 2.479, 4.561, -0.031, 0.1518, 0.7777, -0.0684, 0.6062 },
			{ 0.2738, 2.496, 4.608, -0.064, 0.1494, 0.7744, -0.0742, 0.6103 },
			{ 0.2821, 2.486, 4.641, -0.097, 0.1394, 0.7638, -0.0765, 0.6256 },
			{ 0.2904, 2.452, 4.648, -0.123, 0.1198, 0.7448, -0.0755, 0.6521 },
			{ 0.2987, 2.391, 4.626, -0.137, 0.09, 0.7165, -0.0683, 0.6884 },
			{ 0.307, 2.297, 4.58, -0.131, 0.0575, 0.6839, -0.049, 0.7257 },
			{ 0.3153, 2.166, 4.524, -0.106, 0.0382, 0.6622, -0.0094, 0.7483 },
			{ 0.3236, 2.029, 4.456, -0.064, 0.038, 0.6611, 0.0347, 0.7486 },
			{ 0.3319, 1.967, 4.334, 0.009, 0.0403, 0.6721, 0.0371, 0.7385 },
			{ 0.3402, 1.96, 4.15, 0.105, 0.036, 0.6817, -0.0039, 0.7308 },
			{ 0.3485, 1.904, 3.923, 0.197, 0.0281, 0.6769, -0.0455, 0.7341 },
			{ 0.3568, 1.789, 3.648, 0.291, 0.0213, 0.6576, -0.0791, 0.7489 },
			{ 0.3651, 1.651, 3.359, 0.409, 0.0206, 0.6321, -0.1212, 0.7651 },
			{ 0.3734, 1.489, 3.138, 0.551, 0.0239, 0.6034, -0.183, 0.7758 },
			{ 0.3817, 1.281, 3.018, 0.689, 0.018, 0.5589, -0.2617, 0.7867 },
			{ 0.39, 1.086, 2.906, 0.783, 0.0085, 0.5054, -0.3342, 0.7955 },
			{ 0.3983, 0.969, 2.714, 0.811, 0.0051, 0.4606, -0.3815, 0.8014 },
			{ 0.4066, 0.898, 2.494, 0.804, -0.0011, 0.4229, -0.4123, 0.807 },
			{ 0.4149, 0.837, 2.269, 0.787, -0.0195, 0.3851, -0.4355, 0.8134 },
			{ 0.4232, 0.767, 2.055, 0.773, -0.0489, 0.3439, -0.457, 0.8188 },
			{ 0.4315, 0.683, 1.834, 0.76, -0.08, 0.2958, -0.4836, 0.8199 },
			{ 0.4398, 0.592, 1.59, 0.733, -0.1025, 0.242, -0.5136, 0.8168 },
			{ 0.4481, 0.52, 1.346, 0.655, -0.106, 0.1989, -0.5155, 0.8267 },
			{ 0.4564, 0.474, 1.134, 0.531, -0.0951, 0.1782, -0.4754, 0.8563 },
			{ 0.4647, 0.432, 0.948, 0.391, -0.0823, 0.1737, -0.4178, 0.888 },
			{ 0.473, 0.368, 0.763, 0.277, -0.0807, 0.1723, -0.3729, 0.9081 },
			{ 0.4813, 0.28, 0.571, 0.202, -0.0906, 0.1643, -0.3473, 0.9188 },
			{ 0.4896, 0.174, 0.385, 0.191, -0.1183, 0.1367, -0.3409, 0.9226 },
			{ 0.4979, 0.069, 0.217, 0.232, -0.1577, 0.0921, -0.342, 0.9218 },
			{ 0.5062, -0.023, 0.082, 0.307, -0.2015, 0.038, -0.3407, 0.9175 },
			{ 0.5145, -0.09, -0.013, 0.383, -0.2389, -0.0081, -0.3277, 0.914 },
			{ 0.5228, -0.124, -0.076, 0.422, -0.2581, -0.0263, -0.3002, 0.9179 },
			{ 0.5311, -0.129, -0.12, 0.417, -0.2565, -0.0213, -0.266, 0.929 },
			{ 0.5394, -0.121, -0.156, 0.38, -0.2355, -0.0117, -0.2332, 0.9434 },
			{ 0.5477, -0.124, -0.183, 0.321, -0.1961, -0.0073, -0.2013, 0.9597 },
			{ 0.556, -0.144, -0.197, 0.251, -0.1442, -0.0097, -0.1704, 0.9747 },
			{ 0.5643, -0.152, -0.195, 0.188, -0.094, -0.0151, -0.1406, 0.9855 },
			{ 0.5726, -0.137, -0.175, 0.138, -0.0532, -0.0195, -0.1121, 0.9921 },
			{ 0.5809, -0.11, -0.145, 0.101, -0.0237, -0.0212, -0.0863, 0.9958 },
			{ 0.5891, -0.081, -0.115, 0.074, -0.0062, -0.0195, -0.0641, 0.9977 },
			{ 0.5974, -0.057, -0.091, 0.057, 0.0001, -0.014, -0.0459, 0.9988 },
			{ 0.614, -0.029, -0.062, 0.037, -0.0085, 0.0046, -0.0209, 0.9997 },
			{ 0.6389, -0.022, -0.047, 0.019, -0.0267, 0.0287, -0.0062, 0.9992 },
			{ 0.6804, -0.019, -0.033, 0.008, -0.027, 0.0299, -0.0034, 0.9992 },
			{ 0.78, 0, 0, 0 },
		}),
		pisteG = piste({
			{ 0, 0, 0, 0 },
			{ 0.03, 0, -2.35, 0 },
			{ 0.34, 0, -2.35, 0 },
			{ 0.39, 0, -1.9, 0 },
			{ 0.44, 0, -1.2, 0 },
			{ 0.49, 0, -0.45, 0 },
			{ 0.54, 0, -0.05, 0 },
			{ 0.58, 0, 0, 0 },
			{ 0.78, 0, 0, 0 },
		}),
	},
	-- COUPE (après un kill) : le même balayage de gauche à droite en 0,12 s (la lame au centre vers 0,17 s), puis le karambit revient en finissant un tour autour du doigt
	-- (0,34 à 0,58) et se cale à 0,62.
	coupeAndromeda = {
		fondu = 0.09,
		brasFin = { 0.46, 0.66 }, brasStable = true,
		epaule = { -3.5, -5, -1.2, 0.19, 0.24 }, -- (x, y, z, puis de t1 à t2 elle rejoint l'épaule de tous les coups : lu par ArenaJeu si la retouche de NOTES.md est faite, sinon ignoré)
		entreeBas = { seuilX = -4, y = -4.2, t1 = 0.045, t2 = 0.075, fin = 0.13 },
		sons = { { 0.13, "andromedaSwish1", 1, 1 }, { 0.285, "andromedaTour", 1, 1 } },
		etoiles = { { 0.345, 0.58 } },
		pieces = {
			AnneauX = { { 0, 0, "lin" }, { 0.0417, 0.004, "lin" }, { 0.1417, 0, "lin" }, { 0.225, 0, "lin" }, { 0.2333, 0.023, "lin" }, { 0.2417, 0.026, "lin" }, { 0.25, -0.017, "lin" }, { 0.2583, -0.126, "lin" }, { 0.2667, -0.32, "lin" }, { 0.275, -0.58, "lin" }, { 0.2833, -0.808, "lin" }, { 0.2917, -1.003, "lin" }, { 0.3, -1.108, "lin" }, { 0.3083, -1.149, "lin" }, { 0.3167, -1.095, "lin" }, { 0.325, -1.006, "lin" }, { 0.3333, -0.966, "lin" }, { 0.3417, -0.899, "lin" }, { 0.3583, -0.816, "lin" }, { 0.375, -0.786, "lin" }, { 0.3833, -0.793, "lin" }, { 0.3917, -0.818, "lin" }, { 0.4, -0.864, "lin" }, { 0.4083, -0.931, "lin" }, { 0.425, -1.086, "lin" }, { 0.4333, -1.198, "lin" }, { 0.45, -1.347, "lin" }, { 0.4583, -1.374, "lin" }, { 0.4667, -1.357, "lin" }, { 0.475, -1.306, "lin" }, { 0.4917, -0.853, "lin" }, { 0.5, -0.59, "lin" }, { 0.5083, -0.358, "lin" }, { 0.5167, -0.164, "lin" }, { 0.525, 0, "lin" }, { 0.5417, 0.14, "lin" }, { 0.5583, 0.118, "lin" }, { 0.575, 0.069, "lin" }, { 0.6, 0.031, "lin" }, { 0.6167, 0.005, "lin" }, { 0.8, 0 } },
			AnneauY = { { 0, 0, "lin" }, { 0.0417, 0.002, "lin" }, { 0.225, 0, "lin" }, { 0.2333, 0.06, "lin" }, { 0.2417, 0.137, "lin" }, { 0.2583, 0.401, "lin" }, { 0.2667, 0.501, "lin" }, { 0.275, 0.548, "lin" }, { 0.2833, 0.433, "lin" }, { 0.2917, 0.28, "lin" }, { 0.3083, -0.071, "lin" }, { 0.3167, -0.225, "lin" }, { 0.325, -0.343, "lin" }, { 0.3333, -0.373, "lin" }, { 0.3417, -0.428, "lin" }, { 0.3583, -0.507, "lin" }, { 0.375, -0.541, "lin" }, { 0.3917, -0.533, "lin" }, { 0.4083, -0.478, "lin" }, { 0.4167, -0.442, "lin" }, { 0.425, -0.426, "lin" }, { 0.4333, -0.487, "lin" }, { 0.4417, -0.568, "lin" }, { 0.45, -0.68, "lin" }, { 0.4583, -0.778, "lin" }, { 0.475, -1.018, "lin" }, { 0.4917, -1.112, "lin" }, { 0.5, -1.113, "lin" }, { 0.5083, -1.084, "lin" }, { 0.5167, -0.987, "lin" }, { 0.525, -0.868, "lin" }, { 0.5417, -0.466, "lin" }, { 0.5583, -0.186, "lin" }, { 0.575, -0.042, "lin" }, { 0.5833, -0.006, "lin" }, { 0.6, 0.02, "lin" }, { 0.6417, 0, "lin" }, { 0.8, 0 } },
			AnneauZ = { { 0, 0, "lin" }, { 0.05, 0.005, "lin" }, { 0.225, 0, "lin" }, { 0.2333, 0.014, "lin" }, { 0.2417, 0.043, "lin" }, { 0.25, 0.137, "lin" }, { 0.2583, 0.259, "lin" }, { 0.2667, 0.395, "lin" }, { 0.275, 0.491, "lin" }, { 0.2833, 0.471, "lin" }, { 0.2917, 0.388, "lin" }, { 0.3, 0.242, "lin" }, { 0.3167, -0.089, "lin" }, { 0.325, -0.22, "lin" }, { 0.3333, -0.287, "lin" }, { 0.3417, -0.327, "lin" }, { 0.35, -0.333, "lin" }, { 0.3667, -0.315, "lin" }, { 0.3833, -0.275, "lin" }, { 0.4, -0.199, "lin" }, { 0.4417, 0.1, "lin" }, { 0.45, 0.226, "lin" }, { 0.4583, 0.387, "lin" }, { 0.475, 0.886, "lin" }, { 0.4833, 1.06, "lin" }, { 0.4917, 1.18, "lin" }, { 0.5, 1.174, "lin" }, { 0.5083, 1.112, "lin" }, { 0.5167, 0.973, "lin" }, { 0.525, 0.847, "lin" }, { 0.5417, 0.454, "lin" }, { 0.5583, 0.199, "lin" }, { 0.575, 0.084, "lin" }, { 0.6083, 0.01, "lin" }, { 0.6333, -0.002, "lin" }, { 0.8, 0 } },
			Couche = { { 0, 0, "lin" }, { 0.2417, -0.3, "lin" }, { 0.2667, -4.5, "lin" }, { 0.325, -14.8, "lin" }, { 0.3417, -19.1, "lin" }, { 0.35, -20.4, "lin" }, { 0.3667, -21.2, "lin" }, { 0.3833, -22.8, "lin" }, { 0.3917, -22.5, "lin" }, { 0.4, -20.9, "lin" }, { 0.4083, -18.1, "lin" }, { 0.425, -10.1, "lin" }, { 0.4333, -7.8, "lin" }, { 0.4417, -7.7, "lin" }, { 0.4667, -12, "lin" }, { 0.475, -12.7, "lin" }, { 0.4833, -12.7, "lin" }, { 0.5, -10.3, "lin" }, { 0.525, -5.2, "lin" }, { 0.55, -2.3, "lin" }, { 0.575, -1.5, "lin" }, { 0.6, -1.2, "lin" }, { 0.625, 0.1, "lin" }, { 0.8, 0 } },
			Penche = { { 0, 0, "lin" }, { 0.2333, 0, "lin" }, { 0.2417, -0.4, "lin" }, { 0.2583, -3.6, "lin" }, { 0.275, -7.7, "lin" }, { 0.2833, -9.2, "lin" }, { 0.2917, -9.9, "lin" }, { 0.3083, -9.4, "lin" }, { 0.325, -7.7, "lin" }, { 0.3417, -2.9, "lin" }, { 0.3667, -0.3, "lin" }, { 0.3833, -0.7, "lin" }, { 0.4167, -5.5, "lin" }, { 0.425, -5.4, "lin" }, { 0.4333, -3.9, "lin" }, { 0.45, 0.2, "lin" }, { 0.4583, 0.7, "lin" }, { 0.4667, 0, "lin" }, { 0.475, -2, "lin" }, { 0.5, -10.3, "lin" }, { 0.5083, -12.4, "lin" }, { 0.525, -14.7, "lin" }, { 0.55, -15.1, "lin" }, { 0.5667, -14.2, "lin" }, { 0.575, -12.8, "lin" }, { 0.5917, -7.7, "lin" }, { 0.6083, -2.3, "lin" }, { 0.6167, -0.7, "lin" }, { 0.6333, 0, "lin" }, { 0.8, 0 } },
			Tour = { { 0, -360, "lin" }, { 0.2333, -360, "lin" }, { 0.2417, -359.5, "lin" }, { 0.25, -357.7, "lin" }, { 0.2583, -354.5, "lin" }, { 0.2667, -350.1, "lin" }, { 0.275, -344.6, "lin" }, { 0.3083, -319.1, "lin" }, { 0.3167, -313.8, "lin" }, { 0.325, -309.6, "lin" }, { 0.3333, -287.9, "lin" }, { 0.3417, -268.3, "lin" }, { 0.35, -253, "lin" }, { 0.375, -217, "lin" }, { 0.3833, -205.4, "lin" }, { 0.4, -184.6, "lin" }, { 0.4083, -175.3, "lin" }, { 0.425, -157.8, "lin" }, { 0.4417, -137, "lin" }, { 0.45, -127.9, "lin" }, { 0.4667, -113.4, "lin" }, { 0.475, -105.2, "lin" }, { 0.4833, -95.5, "lin" }, { 0.4917, -83.9, "lin" }, { 0.5167, -44.4, "lin" }, { 0.525, -33.2, "lin" }, { 0.5333, -24.2, "lin" }, { 0.5417, -17, "lin" }, { 0.5583, -5.2, "lin" }, { 0.5667, -0.7, "lin" }, { 0.575, 2.4, "lin" }, { 0.5833, 4, "lin" }, { 0.5917, 4.4, "lin" }, { 0.6167, 0.9, "lin" }, { 0.65, 0, "lin" }, { 0.8, 0 } },
		},
		piste = piste({
			{ 0, -4.814, -1.948, 1.361, 0.2747, -0.7683, 0.565, 0.1227 },
			{ 0.0083, -4.78, -1.889, 1.361, 0.2691, -0.7675, 0.5693, 0.1197 },
			{ 0.0167, -4.748, -1.783, 1.362, 0.2639, -0.7695, 0.5696, 0.1178 },
			{ 0.025, -4.717, -1.641, 1.364, 0.2587, -0.7736, 0.5666, 0.1166 },
			{ 0.0583, -4.58, -0.939, 1.37, 0.2343, -0.7986, 0.5427, 0.1129 },
			{ 0.0667, -4.534, -0.781, 1.371, 0.2262, -0.8032, 0.5399, 0.1104 },
			{ 0.075, -4.462, -0.638, 1.371, 0.2158, -0.8048, 0.5428, 0.1057 },
			{ 0.0833, -4.379, -0.53, 1.371, 0.204, -0.8027, 0.5515, 0.0992 },
			{ 0.0917, -4.256, -0.426, 1.368, 0.187, -0.7959, 0.569, 0.0887 },
			{ 0.1, -4.026, -0.241, 1.363, 0.1621, -0.784, 0.595, 0.0713 },
			{ 0.1083, -3.715, 0.004, 1.355, 0.1328, -0.7687, 0.6238, 0.0489 },
			{ 0.125, -2.947, 0.576, 1.334, -0.179, 0.7567, -0.6288, 0.0001 },
			{ 0.1333, -2.544, 0.85, 1.315, -0.0306, 0.7249, -0.6876, 0.0279 },
			{ 0.1417, -2.118, 1.058, 1.286, 0.0179, 0.7127, -0.6984, 0.0632 },
			{ 0.15, -1.661, 1.228, 1.247, 0.0748, 0.7064, -0.6957, 0.1066 },
			{ 0.1583, -1.169, 1.368, 1.199, 0.1363, 0.7027, -0.6809, 0.1551 },
			{ 0.1667, -0.637, 1.474, 1.145, 0.1975, 0.6979, -0.6569, 0.2057 },
			{ 0.175, -0.089, 1.5, 1.095, 0.2472, 0.6902, -0.6317, 0.252 },
			{ 0.1833, 0.483, 1.463, 1.051, 0.2888, 0.6819, -0.6048, 0.293 },
			{ 0.1917, 1.101, 1.372, 1.003, 0.3254, 0.674, -0.5733, 0.3335 },
			{ 0.2, 1.79, 1.225, 0.94, 0.3581, 0.6661, -0.5323, 0.3804 },
			{ 0.2083, 2.567, 1.012, 0.855, 0.3837, 0.6571, -0.4776, 0.4392 },
			{ 0.2167, 3.412, 0.73, 0.762, 0.3956, 0.6486, -0.4142, 0.5013 },
			{ 0.225, 4.271, 0.423, 0.669, 0.3996, 0.6376, -0.3488, 0.5587 },
			{ 0.2333, 4.962, 0.224, 0.617, 0.397, 0.625, -0.2938, 0.6045 },
			{ 0.2417, 5.239, 0.135, 0.59, 0.3834, 0.6103, -0.2636, 0.6411 },
			{ 0.25, 5.122, 0.179, 0.607, 0.3554, 0.5859, -0.2496, 0.6842 },
			{ 0.2583, 4.828, 0.289, 0.635, 0.3182, 0.5501, -0.2377, 0.7346 },
			{ 0.2667, 4.47, 0.43, 0.689, 0.2751, 0.5031, -0.2216, 0.7887 },
			{ 0.275, 4.083, 0.606, 0.751, 0.2288, 0.4467, -0.2011, 0.8412 },
			{ 0.2833, 3.689, 0.706, 0.746, 0.1821, 0.3839, -0.1773, 0.8877 },
			{ 0.2917, 3.309, 0.829, 0.747, 0.1376, 0.3182, -0.1514, 0.9257 },
			{ 0.3, 2.958, 0.95, 0.718, 0.0977, 0.2534, -0.1249, 0.9543 },
			{ 0.3083, 2.65, 1.077, 0.694, 0.0644, 0.1933, -0.0995, 0.974 },
			{ 0.3167, 2.397, 1.175, 0.637, 0.0387, 0.1412, -0.0767, 0.9862 },
			{ 0.325, 2.205, 1.255, 0.582, 0.0209, 0.0999, -0.0579, 0.9931 },
			{ 0.3333, 2.08, 1.254, 0.584, 0.019, 0.0698, -0.0451, 0.9964 },
			{ 0.3417, 2.018, 1.179, 0.593, 0.0229, 0.0573, -0.0408, 0.9973 },
			{ 0.3583, 1.996, 0.995, 0.673, 0.0313, 0.0571, -0.0425, 0.997 },
			{ 0.375, 1.999, 0.868, 0.774, 0.0364, 0.0591, -0.0448, 0.9966 },
			{ 0.3833, 2.023, 0.831, 0.825, 0.0359, 0.0617, -0.0464, 0.9964 },
			{ 0.3917, 2.068, 0.82, 0.883, 0.0319, 0.0628, -0.0463, 0.9964 },
			{ 0.4, 2.13, 0.841, 0.952, 0.0247, 0.061, -0.0438, 0.9969 },
			{ 0.4083, 2.192, 0.891, 1.032, 0.0152, 0.0556, -0.0385, 0.9976 },
			{ 0.4167, 2.236, 0.966, 1.118, 0.0054, 0.0467, -0.0309, 0.9984 },
			{ 0.425, 2.246, 1.049, 1.203, -0.0008, 0.0362, -0.023, 0.9991 },
			{ 0.4333, 2.21, 1.12, 1.354, 0.0005, 0.0276, -0.0178, 0.9995 },
			{ 0.4417, 2.139, 1.166, 1.479, 0.0077, 0.0233, -0.0164, 0.9996 },
			{ 0.45, 1.996, 1.168, 1.609, 0.0156, 0.0236, -0.0181, 0.9994 },
			{ 0.4583, 1.818, 1.143, 1.69, 0.0201, 0.0269, -0.0211, 0.9992 },
			{ 0.4667, 1.543, 1.057, 1.749, 0.02, 0.0319, -0.0242, 0.999 },
			{ 0.475, 1.256, 0.945, 1.785, 0.0148, 0.0371, -0.0266, 0.9988 },
			{ 0.4833, 1.026, 0.797, 1.646, 0.0057, 0.0414, -0.0276, 0.9987 },
			{ 0.4917, 0.833, 0.639, 1.512, -0.0053, 0.0441, -0.0272, 0.9986 },
			{ 0.5, 0.741, 0.501, 1.322, -0.0167, 0.0446, -0.0253, 0.9985 },
			{ 0.5083, 0.693, 0.399, 1.138, -0.0269, 0.0433, -0.0225, 0.9984 },
			{ 0.5167, 0.719, 0.373, 0.936, -0.0347, 0.041, -0.0196, 0.9984 },
			{ 0.525, 0.745, 0.368, 0.74, -0.0397, 0.0386, -0.0171, 0.9983 },
			{ 0.5417, 0.923, 0.59, 0.374, -0.0447, 0.0342, -0.0133, 0.9983 },
			{ 0.5583, 0.979, 0.759, 0.202, -0.0455, 0.0302, -0.0106, 0.9985 },
			{ 0.5667, 0.941, 0.769, 0.157, -0.0439, 0.0285, -0.0098, 0.9986 },
			{ 0.575, 0.871, 0.737, 0.114, -0.0396, 0.026, -0.009, 0.9988 },
			{ 0.5833, 0.729, 0.622, 0.066, -0.0322, 0.0221, -0.0079, 0.9992 },
			{ 0.6, 0.426, 0.341, 0.007, -0.0139, 0.011, -0.0044, 0.9998 },
			{ 0.6083, 0.293, 0.216, -0.003, -0.0066, 0.0054, -0.0022, 1 },
			{ 0.6167, 0.183, 0.119, -0.005, -0.0023, 0.0015, -0.0005, 1 },
			{ 0.625, 0.096, 0.052, -0.005, -0.0004, -0.0002, 0.0002, 1 },
			{ 0.6333, 0.037, 0.016, -0.002, 0, -0.0004, 0.0002, 1 },
			{ 0.6417, 0.007, 0.002, 0, 0, -0.0001, 0.0001, 1 },
			{ 0.8, 0, 0, 0 },
		}),
	},
}

return M
