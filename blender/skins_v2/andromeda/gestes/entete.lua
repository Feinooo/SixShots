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
--@SONS@
}
-- signature par-dessus le son de kill commun des couteaux : une note de plus à chaque kill de la série
function M.sonKill(rang)
	return "andromedaKill" .. math.clamp(math.floor(tonumber(rang) or 1), 1, 5), 1, 1
end

-- parents d'abord. Axes = attributs de l'outil (Marqueur_AxeAnneau, AxeGalaxie, AxeOrbite, AxePlanete)
--@ARTICULATIONS@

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
--@POINTS@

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

