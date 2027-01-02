--[[
	SIX SHOTS — LES GESTES ET LA MEULE DE « BLACKTHORN » (couteau Bowie EPIC, id K_Blackthorn, 2027-01-02). ModuleScript « AnimsBlackthorn » dans
	ReplicatedStorage, lu par Couteaux (fiche M.FICHES.Blackthorn). Mode d'emploi : docs/couteaux/AJOUTER_UN_COUTEAU.md.

	FICHIER ÉCRIT PAR UN SCRIPT : docs/skins_v3/gestes/blackthorn/couteau/gestes.py (les figures : choregraphie.py ; cette tête : entete.lua).
	Pour changer un geste : modifier choregraphie.py, relancer gestes.py, regarder avec apercu.py. Ne pas retoucher les nombres ici.

	LES GESTES : la sortie, l'inspection et les deux coups sont RELEVÉS image par image sur la référence du user (place de la garde, axes du couteau)
	et joués à SA vitesse. Six articulations font bouger tout le couteau autour de la prise : trois glissières (PlaceX, Y, Z), puis Couche, Penche et
	Tour. 0 partout = la tenue du modèle. Dans les coups 1 et 2, le couteau est vissé à la main ; les coups et la coupe partent d'une COUPE FRANCHE.

	LA MEULE (M.kill) : à chaque kill, un point chaud court le long du tranchant, du talon à la pointe, et jette des étincelles ; plus long à chaque
	  kill de la série. À 5 et plus, le biseau rougit pendant une seconde (EmissiveStrength ; 0 le reste du temps). Pendant la coupe, elle attend que
	  la lame soit revenue. Vingt petites pièces fabriquées avec la vue et toujours réutilisées ; au repos, rien n'est calculé ni visible.
]]
local M = {}

local RS = game:GetService("ReplicatedStorage")
local Color3 = require(RS:WaitForChild("CouleursSkins")).pour(script) -- (couleurs à 10 Robux : voir CouleursSkins)

M.SORTIE = "sortieBlackthorn"
M.INSPECTIONS = { "inspectionBlackthorn" }
M.ATTENTES = { "attenteBlackthornA", "attenteBlackthornB" }
M.COUPS = { "coupBlackthorn1", "coupBlackthorn2", "coupeBlackthorn" }
M.SWISH = { "blackthornSwish1", "blackthornSwish2" }

-- SONS : l'id est celui du fichier nommé à droite (gestes.py reprend les ids déjà posés dans src). Un son par geste, contacts compris, aux instants
-- de contacts.json
M.SONS = {
	blackthornSortie = { id = "rbxassetid://91842371193019", volume = 0.72, fondu = 0 }, -- KT_Sortie.wav
	blackthornInspect = { id = "rbxassetid://121792831872751", volume = 0.67, fondu = 0 }, -- KT_Inspect.wav
	blackthornAttenteA = { id = "rbxassetid://75244254185988", volume = 0.22, fondu = 0 }, -- KT_Attente_A.wav
	blackthornAttenteB = { id = "rbxassetid://94981444116225", volume = 0.57, fondu = 0 }, -- KT_Attente_B.wav
	blackthornSwish1 = { id = "rbxassetid://131031165912883", volume = 0.66, fondu = 0 }, -- KT_Swish_1.wav
	blackthornSwish2 = { id = "rbxassetid://112582018072995", volume = 0.53, fondu = 0 }, -- KT_Swish_2.wav
	blackthornCoupe = { id = "rbxassetid://92278957923254", volume = 0.82, fondu = 0 }, -- KT_Coupe.wav
	blackthornKill1 = { id = "rbxassetid://96115722536302", volume = 0.85, fondu = 0 }, -- KT_Kill_1.wav
	blackthornKill2 = { id = "rbxassetid://99177465925303", volume = 0.85, fondu = 0 }, -- KT_Kill_2.wav
	blackthornKill3 = { id = "rbxassetid://117070690541220", volume = 0.85, fondu = 0 }, -- KT_Kill_3.wav
	blackthornKill4 = { id = "rbxassetid://134119075752624", volume = 0.85, fondu = 0 }, -- KT_Kill_4.wav
	blackthornKill5 = { id = "rbxassetid://119362041628445", volume = 0.85, fondu = 0 }, -- KT_Kill_5.wav
}
-- signature par-dessus le son de kill commun des couteaux : la meule, plus longue à chaque kill de la série
function M.sonKill(rang)
	return "blackthornKill" .. math.clamp(math.floor(tonumber(rang) or 1), 1, 5), 1, 1
end

-- parents d'abord. Les pivots sont à la prise (attribut AxePivot de l'outil)
M.ARTICULATIONS = {
	{ nom = "PlaceX", type = "glisse", direction = Vector3.xAxis, pieces = {} },
	{ nom = "PlaceY", parent = "PlaceX", type = "glisse", direction = Vector3.yAxis, pieces = {} },
	{ nom = "PlaceZ", parent = "PlaceY", type = "glisse", direction = Vector3.zAxis, pieces = {} },
	{ nom = "Couche", parent = "PlaceZ", type = "pivot", axe = "Pivot", direction = Vector3.new(0, 0.93969, -0.34202), pieces = {} },
	{ nom = "Penche", parent = "Couche", type = "pivot", axe = "Pivot", direction = Vector3.new(0, 0.34202, 0.93969), pieces = {} },
	{ nom = "Tour", parent = "Penche", type = "pivot", axe = "Pivot", direction = Vector3.new(1, 0, 0), pieces = { "Handle", "Corps_Boulons", "Corps_Garde", "Corps_Manche", "Corps_Pommeau", "Teinte_Lame" } },
}

---------------------------------------------------------------------------
-- LA MEULE ET LA FORGE
---------------------------------------------------------------------------
local MEULE = { 0.24, 0.30, 0.37, 0.45, 0.55 } -- (s) le passage du point chaud, du talon à la pointe, selon la série
local DEBIT = { 46, 52, 58, 64, 72 } -- étincelles par seconde
local RETOUR_LAME = 0.46 -- (s depuis le clic) pendant un coup ou la coupe, la meule attend que la lame soit revenue
local FORGE = { monte = 0.12, tient = 0.50, descend = 0.38, force = 1.6, sombre = 0.45 } -- à 5 kills : le biseau rougit (1,0 s en tout)
-- les repères de couleur (CouleursSkins change ceux-là)
local BLANC_CHAUD = Color3.fromRGB(255, 236, 190) -- le point chaud
local ORANGE = Color3.fromRGB(255, 158, 62) -- l'étincelle
local BRAISE = Color3.fromRGB(226, 84, 30) -- l'étincelle qui meurt

-- longueurs en studs du couteau, réduites par l'échelle de la vue au moment de poser
local ETINCELLES = 19 -- (+ le point chaud : vingt pièces)
local VIE = { 0.14, 0.27 } -- (s) au moins, au plus
local VITESSE = { 2.6, 5.2 } -- studs par seconde
local CHUTE = 11 -- studs par seconde au carré
local RETICULE = 130 -- px à 1080p : rien plus près
local FIL = { Vector3.new(0.0248, -0.1467, -0.9236), Vector3.new(-0.002, -0.1227, -1.3227), Vector3.new(-0.0088, -0.1671, -1.7172), Vector3.new(-0.002, -0.1833, -1.8287), Vector3.new(-0.0076, -0.1357, -2.0949), Vector3.new(0, -0.01586, -2.3) } -- le tranchant, du talon à la pointe (repère de l'outil)

local function valeur(cles, p) -- (= Couteaux.valeur ; toutes les clés d'ici sont en ligne droite)
	if p <= cles[1][1] then return cles[1][2] end
	for i = 1, #cles - 1 do
		local a, b = cles[i], cles[i + 1]
		if p <= b[1] then return a[2] + (b[2] - a[2]) * (p - a[1]) / math.max(1e-4, b[1] - a[1]) end
	end
	return cles[#cles][2]
end

local LOIN = CFrame.new(0, -500, 0)
local function piece(vue, nom)
	local p = Instance.new("Part")
	p.Name = nom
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
	return p
end
-- l'état d'une vue : fait une fois, à sa première image (jamais pendant un kill)
local TOUT -- (l'articulation qui porte tout le couteau)
local connues = {}
for _, a in ipairs(M.ARTICULATIONS) do
	if a.nom == "Tour" then TOUT = a end
	for _, n in ipairs(a.pieces) do connues[n] = true end
end
local function preparer(info, vue, etat, t)
	local e = { t = t, serie = tonumber(etat.serie) or 0, poignee = info.pieces.Handle, vivantes = 0, tour = 0, reste = 0, lue = 0 }
	info.forge = e
	for nom, p in pairs(info.pieces) do -- (une pièce que ce module ne connaîtrait pas suit le couteau au lieu de rester en l'air)
		if p.role == "arme" and not connues[nom] then
			connues[nom] = true
			table.insert(TOUT.pieces, nom)
		end
	end
	local lame = info.pieces.Teinte_Lame
	pcall(function()
		local a = lame.p:FindFirstChildOfClass("SurfaceAppearance")
		a.EmissiveStrength = 0 -- (en erreur : pas de carte, ou propriété refusée ; la lame reste comme elle est)
		e.carte = a
		e.teinte = a.Color
	end)
	if e.poignee and vue.modele then
		e.ech = e.poignee.p.Size.X / 0.25 -- (la poignée de l'outil fait 0,25 stud : l'échelle de la vue)
		e.point = piece(vue, "KT_Point")
		e.point.Color = BLANC_CHAUD
		e.brins = {}
		for i = 1, ETINCELLES do e.brins[i] = { p = piece(vue, "KT_Etincelle"), vit = false } end
	end
	return e
end
local function eteindre(e)
	if e.point then
		e.point.Transparency = 1
		e.point.CFrame = LOIN
		for _, s in ipairs(e.brins) do
			if s.vit then
				s.vit = false
				s.p.Transparency = 1
				s.p.CFrame = LOIN
			end
		end
	end
	e.vivantes = 0
	e.meule = nil
end
local function lueur(e, f)
	f = math.floor(f * 20 + 0.5) / 20
	if e.carte and f ~= e.lue then
		e.lue = f
		e.carte.EmissiveStrength = f
		if e.teinte then -- (l'acier s'assombrit autour du biseau, sinon le rouge tourne au rose)
			local k = 1 - FORGE.sombre * math.min(1, f / FORGE.force)
			e.carte.Color = Color3.new(e.teinte.R * k, e.teinte.G * k, e.teinte.B * k)
		end
	end
end
-- loin du réticule, et devant l'oeil (c : repère caméra, avant l'échelle de la vue)
local function permis(c, camera)
	if c.Z > -1 then return false end
	local k = 540 / math.tan(math.rad(camera.FieldOfView / 2)) / -c.Z
	return math.sqrt(c.X * c.X + c.Y * c.Y) * k >= RETICULE
end
local hasard = Random.new()
local function jeter(e, t, c, sens, camera)
	if not permis(c, camera) then return end
	e.tour = e.tour % ETINCELLES + 1
	local s = e.brins[e.tour]
	if not s.vit then e.vivantes = e.vivantes + 1 end
	s.vit, s.ne, s.c = true, t, c
	s.vie = hasard:NextNumber(VIE[1], VIE[2])
	local force = hasard:NextNumber(VITESSE[1], VITESSE[2])
	s.v = (sens + Vector3.new(hasard:NextNumber(-0.45, 0.45), hasard:NextNumber(-0.25, 0.55), hasard:NextNumber(-0.35, 0.35))).Unit * force
	s.p.Color = ORANGE
end

-- RELANCE (V, V, V...) : Couteaux ramène les pièces à leur nouvelle place en 0,08 s, trop court pour un couteau retourné. Quand une inspection
-- coupe un geste, les six articulations prennent RELANCE secondes si l'une part de loin
local RELANCE = 0.16
local FRANCS = { true, true, true } -- les coups à départ franc (1, 2, coupe) : la main passe d'un coup hors de l'écran, le couteau part avec elle
local SIX = { "PlaceX", "PlaceY", "PlaceZ", "Couche", "Penche", "Tour" }
local estInspection = {}
for _, nom in ipairs(M.INSPECTIONS) do estInspection[nom] = true end

function M.offsets(info, vue, etat, t, valeurs)
	local e = info.forge or preparer(info, vue, etat, t)
	local dt = math.clamp(t - e.t, 0, 0.1)
	e.t = t
	-- ce qui joue : un coup, un geste, ou rien (le même choix que Couteaux.offsets)
	local g, source, def, p = etat.gesteRef, nil, nil, 0
	local num = etat.coupNum or 1
	if etat.coupRef then
		source, def, p = etat.coupRef, M.GESTES[M.COUPS[num]], etat.coupTemps or 0
	elseif g and not g.annuleA then
		source, def = g, g.def
		p = math.clamp((t - g.debut) / def.duree, 0, 1)
	end
	local pistes = def and def.pieces
	if source ~= e.source then
		e.source, e.relance = source, nil
		if source and source == g and estInspection[g.nom] and info.depart
			and math.max(math.abs(info.depart.Couche or 0), math.abs(info.depart.Penche or 0), math.abs(info.depart.Tour or 0)) > 15 then
			e.relance = t
		end
		if etat.coupRef and FRANCS[num] then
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

	-- LA SÉRIE (elle monte un instant après M.kill : le même kill ne compte qu'une fois)
	local rang = tonumber(etat.serie) or 0
	if info.killRang or (rang > e.serie and t - (e.kill or -9) > 1.5) then
		e.kill = t
		e.meule = { n = math.clamp(math.floor(math.max(info.killRang or 1, rang)), 1, 5) }
		e.reste = 0
		info.killRang = nil
	end
	e.serie = rang
	if not (e.meule or e.forge or e.vivantes > 0) then return nil end
	if not e.point then
		e.meule = nil
		return nil
	end

	local camera = workspace.CurrentCamera
	local place = e.poignee.dernier -- (celle de l'image d'avant : repère caméra, avant l'échelle de la vue)
	local m = e.meule
	if m and not m.debut and place and not (etat.coupRef and p < RETOUR_LAME) then
		m.debut = t
		if m.n >= 5 then e.forge = t end
	end
	-- le point chaud, et ce qu'il jette
	if m and m.debut then
		local u = (t - m.debut) / MEULE[m.n]
		if u >= 1 or not place or (etat.coupRef and p < RETOUR_LAME) then -- (un nouveau coup part : la lame n'est plus là)
			e.meule = nil
			e.point.Transparency = 1
			e.point.CFrame = LOIN
		else
			local x = u * (#FIL - 1)
			local i = math.min(#FIL - 1, math.floor(x) + 1)
			local c = place * FIL[i]:Lerp(FIL[i + 1], x - i + 1)
			local sens = place:VectorToWorldSpace((FIL[i + 1] - FIL[i]).Unit)
			local vu = permis(c, camera)
			local d = (0.036 + 0.012 * math.sin(t * 90)) * e.ech
			e.point.Size = Vector3.new(d, d, 0.22 * e.ech) -- (un trait de feu couché sur le fil)
			e.point.Transparency = vu and 0 or 1
			e.point.CFrame = vu and camera.CFrame * CFrame.lookAt(c * e.ech, (c + sens) * e.ech) or LOIN
			e.reste = e.reste + DEBIT[m.n] * dt
			while e.reste >= 1 do
				e.reste = e.reste - 1
				jeter(e, t, c, sens + Vector3.new(0, 0.5, 0), camera)
			end
		end
	end
	-- les étincelles : un trait dans le sens de la course, qui tombe et rougit
	if e.vivantes > 0 then
		for _, s in ipairs(e.brins) do
			if s.vit then
				local a = t - s.ne
				local u = a / s.vie
				local c = s.c + s.v * a - Vector3.new(0, CHUTE * a * a / 2, 0)
				if u >= 1 or not permis(c, camera) then
					s.vit = false
					e.vivantes = e.vivantes - 1
					s.p.Transparency = 1
					s.p.CFrame = LOIN
				else
					local v = s.v - Vector3.new(0, CHUTE * a, 0)
					local fin = math.max(0.006, 0.022 * (1 - u * 0.7)) * e.ech
					s.p.Size = Vector3.new(fin, fin, math.max(0.03, v.Magnitude * 0.035 * (1 - u * 0.5)) * e.ech)
					s.p.Transparency = 0.7 * u * u
					if u > 0.55 then s.p.Color = BRAISE end
					s.p.CFrame = camera.CFrame * CFrame.lookAt(c * e.ech, (c + v) * e.ech)
				end
			end
		end
	end
	-- la forge
	if e.forge then
		local a = t - e.forge
		local f = 0
		if a >= FORGE.monte + FORGE.tient + FORGE.descend then
			e.forge = nil
		elseif a < FORGE.monte then
			f = a / FORGE.monte
		elseif a < FORGE.monte + FORGE.tient then
			f = 1
		else
			f = 1 - (a - FORGE.monte - FORGE.tient) / FORGE.descend
		end
		lueur(e, FORGE.force * f * f * (3 - 2 * f))
	end
	return nil
end
function M.kill(info, rang) info.killRang = tonumber(rang) or 1 end
-- la vue s'en va (mort, rangement, autre arme) : plus une étincelle, la lame froide ; les pièces partent avec elle
function M.nettoyer(info)
	local e = info.forge
	if not e then return end
	eteindre(e)
	e.forge = nil
	lueur(e, 0)
end

-- GESTES : moments de 0 à 1 (coups : secondes) ; PlaceX, Y, Z : studs ; Couche, Penche, Tour : degrés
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
	-- SORTIE (0,67 s, on frappe dès 0,16 s) : la main monte du bas à droite, couteau la tête en bas, manche en l'air ; la paume se retourne (0,22),
	-- la lame jaillit en haut à gauche (0,29) et se couche. Main au repos à 0,67 s.
	sortieBlackthorn = {
		duree = 0.67,
		sons = { { 0, "blackthornSortie" } },
		pieces = {
			PlaceX = { { 0, -0.574, "lin" }, { 0.0123, -0.591, "lin" }, { 0.0247, -0.582, "lin" }, { 0.0617, -0.513, "lin" }, { 0.0864, -0.422, "lin" }, { 0.0988, -0.399, "lin" }, { 0.1111, -0.404, "lin" }, { 0.1235, -0.379, "lin" }, { 0.1481, -0.305, "lin" }, { 0.1728, -0.202, "lin" }, { 0.2099, -0.005, "lin" }, { 0.2346, 0.081, "lin" }, { 0.2593, 0.136, "lin" }, { 0.2963, 0.167, "lin" }, { 0.3704, 0.166, "lin" }, { 0.3951, 0.14, "lin" }, { 0.4198, 0.096, "lin" }, { 0.4568, 0.046, "lin" }, { 0.4815, 0.05, "lin" }, { 0.5185, 0.135, "lin" }, { 0.5432, 0.19, "lin" }, { 0.5679, 0.215, "lin" }, { 0.6173, 0.216, "lin" }, { 0.8148, 0.091, "lin" }, { 0.8889, 0.03, "lin" }, { 0.9506, 0.005, "lin" }, { 1, 0 } },
			PlaceY = { { 0, -0.226, "lin" }, { 0.0123, -0.184, "lin" }, { 0.0247, -0.179, "lin" }, { 0.037, -0.266, "lin" }, { 0.0494, -0.326, "lin" }, { 0.0617, -0.372, "lin" }, { 0.0864, -0.515, "lin" }, { 0.0988, -0.543, "lin" }, { 0.1111, -0.531, "lin" }, { 0.1605, -0.647, "lin" }, { 0.1728, -0.668, "lin" }, { 0.1852, -0.676, "lin" }, { 0.1975, -0.667, "lin" }, { 0.2222, -0.615, "lin" }, { 0.2716, -0.441, "lin" }, { 0.321, -0.221, "lin" }, { 0.358, -0.007, "lin" }, { 0.3827, 0.1, "lin" }, { 0.3951, 0.134, "lin" }, { 0.4198, 0.144, "lin" }, { 0.4444, 0.111, "lin" }, { 0.4691, 0.031, "lin" }, { 0.5062, -0.139, "lin" }, { 0.5309, -0.214, "lin" }, { 0.5432, -0.231, "lin" }, { 0.5802, -0.226, "lin" }, { 0.6667, -0.125, "lin" }, { 0.7778, -0.038, "lin" }, { 0.8765, 0.013, "lin" }, { 0.9383, -0.001, "lin" }, { 1, 0 } },
			PlaceZ = { { 0, -0.374, "lin" }, { 0.0247, -0.348, "lin" }, { 0.0494, -0.35, "lin" }, { 0.1235, -0.345, "lin" }, { 0.1481, -0.352, "lin" }, { 0.1728, -0.383, "lin" }, { 0.2346, -0.518, "lin" }, { 0.3086, -0.608, "lin" }, { 0.3457, -0.609, "lin" }, { 0.358, -0.594, "lin" }, { 0.3827, -0.525, "lin" }, { 0.4074, -0.416, "lin" }, { 0.4568, -0.119, "lin" }, { 0.4691, -0.051, "lin" }, { 0.4815, 0.002, "lin" }, { 0.5062, 0.052, "lin" }, { 0.5679, 0.068, "lin" }, { 0.6543, 0.036, "lin" }, { 0.7531, 0.012, "lin" }, { 0.8889, 0.016, "lin" }, { 0.9877, 0, "lin" }, { 1, 0 } },
			Couche = { { 0, -80.4, "lin" }, { 0.037, -79.7, "lin" }, { 0.0988, -78.4, "lin" }, { 0.1852, -81.7, "lin" }, { 0.2222, -81.5, "lin" }, { 0.2469, -79.6, "lin" }, { 0.2593, -77.8, "lin" }, { 0.2963, -70.8, "lin" }, { 0.3086, -69.3, "lin" }, { 0.3333, -69, "lin" }, { 0.358, -69.9, "lin" }, { 0.3827, -73.9, "lin" }, { 0.4074, -79.5, "lin" }, { 0.4321, -81.5, "lin" }, { 0.4444, -80.2, "lin" }, { 0.4568, -78, "lin" }, { 0.4691, -73.5, "lin" }, { 0.4815, -67.8, "lin" }, { 0.5062, -59.5, "lin" }, { 0.5309, -56.3, "lin" }, { 0.5556, -55.3, "lin" }, { 0.5802, -52.1, "lin" }, { 0.6173, -40.7, "lin" }, { 0.642, -34.8, "lin" }, { 0.6667, -30.1, "lin" }, { 0.7284, -21.5, "lin" }, { 0.8025, -11, "lin" }, { 0.9012, -1.6, "lin" }, { 0.9383, -0.2, "lin" }, { 1, 0 } },
			Penche = { { 0, -16.3, "lin" }, { 0.037, -17.7, "lin" }, { 0.0617, -19, "lin" }, { 0.0864, -19.4, "lin" }, { 0.1111, -18.1, "lin" }, { 0.1481, -14.5, "lin" }, { 0.1728, -13.6, "lin" }, { 0.2099, -15.5, "lin" }, { 0.2593, -20.3, "lin" }, { 0.284, -19.4, "lin" }, { 0.3086, -16.8, "lin" }, { 0.3333, -18.3, "lin" }, { 0.358, -22, "lin" }, { 0.3951, -24.9, "lin" }, { 0.4074, -26.6, "lin" }, { 0.4321, -33.2, "lin" }, { 0.4691, -47.2, "lin" }, { 0.4815, -51, "lin" }, { 0.4938, -53, "lin" }, { 0.5062, -54.2, "lin" }, { 0.5802, -57, "lin" }, { 0.6049, -53, "lin" }, { 0.6543, -36.5, "lin" }, { 0.679, -31.3, "lin" }, { 0.716, -27.4, "lin" }, { 0.7654, -23.1, "lin" }, { 0.8148, -16.4, "lin" }, { 0.8519, -11.5, "lin" }, { 0.9259, -2.7, "lin" }, { 0.9506, -0.7, "lin" }, { 1, 0 } },
			Tour = { { 0, -367.7, "lin" }, { 0.0123, -367, "lin" }, { 0.0247, -365.4, "lin" }, { 0.037, -360.1, "lin" }, { 0.0864, -335.9, "lin" }, { 0.1481, -311, "lin" }, { 0.1728, -297.5, "lin" }, { 0.1852, -289, "lin" }, { 0.1975, -279.6, "lin" }, { 0.2099, -271.1, "lin" }, { 0.2593, -239.8, "lin" }, { 0.2963, -212.8, "lin" }, { 0.3086, -204.4, "lin" }, { 0.3457, -182.1, "lin" }, { 0.3827, -159.4, "lin" }, { 0.4074, -144.7, "lin" }, { 0.4321, -131.8, "lin" }, { 0.4444, -123.7, "lin" }, { 0.4568, -114.7, "lin" }, { 0.4691, -104, "lin" }, { 0.4815, -92.5, "lin" }, { 0.5062, -75.3, "lin" }, { 0.5185, -71, "lin" }, { 0.5432, -64.6, "lin" }, { 0.5556, -61.6, "lin" }, { 0.5802, -54.1, "lin" }, { 0.6049, -43.5, "lin" }, { 0.6173, -39.1, "lin" }, { 0.6296, -35.6, "lin" }, { 0.6914, -23.3, "lin" }, { 0.7901, -5.4, "lin" }, { 0.8272, -1.1, "lin" }, { 0.8765, 2.3, "lin" }, { 0.9012, 2.5, "lin" }, { 0.963, 0.1, "lin" }, { 1, 0 } },
		},
		droite = {
			{ 0, 0.63, -1.807, 1.152, 0.038, 0.499, -0.353 },
			{ 0.0357, 0.591, -1.367, 1.119, 0.022, 0.495, -0.347 },
			{ 0.0714, 0.48, -0.569, 1.031, 0.002, 0.492, -0.34 },
			{ 0.1071, 0.351, -0.101, 0.938, 0.011, 0.49, -0.341 },
			{ 0.1429, 0.238, -0.044, 0.842, 0.052, 0.497, -0.354 },
			{ 0.1786, 0.134, -0.063, 0.767, 0.07, 0.504, -0.363 },
			{ 0.2143, 0.032, -0.062, 0.735, 0.046, 0.505, -0.359 },
			{ 0.25, -0.038, -0.022, 0.754, -0.002, 0.492, -0.34 },
			{ 0.2857, -0.103, 0.013, 0.858, -0.009, 0.455, -0.311 },
			{ 0.3214, -0.197, 0.026, 0.936, 0.001, 0.434, -0.298 },
			{ 0.3571, -0.327, 0.08, 0.902, -0.042, 0.438, -0.295 },
			{ 0.3929, -0.529, 0.081, 0.865, -0.063, 0.474, -0.317 },
			{ 0.4286, -0.742, 0.047, 0.9, -0.144, 0.491, -0.315 },
			{ 0.4643, -0.858, -0.031, 0.965, -0.287, 0.422, -0.256 },
			{ 0.5, -0.904, -0.172, 0.986, -0.358, 0.333, -0.207 },
			{ 0.5357, -0.95, -0.302, 0.991, -0.371, 0.303, -0.193 },
			{ 0.5714, -0.982, -0.358, 0.944, -0.382, 0.286, -0.185 },
			{ 0.6071, -0.928, -0.391, 0.847, -0.343, 0.257, -0.172 },
			{ 0.6429, -0.77, -0.427, 0.736, -0.25, 0.226, -0.157 },
			{ 0.6786, -0.573, -0.445, 0.628, -0.186, 0.192, -0.136 },
			{ 0.7143, -0.402, -0.455, 0.519, -0.163, 0.163, -0.119 },
			{ 0.75, -0.249, -0.448, 0.405, -0.148, 0.132, -0.1 },
			{ 0.7857, -0.096, -0.402, 0.291, -0.128, 0.097, -0.079 },
			{ 0.8214, 0.02, -0.355, 0.186, -0.097, 0.068, -0.057 },
			{ 0.8571, 0.084, -0.306, 0.086, -0.07, 0.043, -0.039 },
			{ 0.8929, 0.081, -0.187, -0.002, -0.043, 0.018, -0.019 },
			{ 0.9286, 0.035, -0.061, -0.025, -0.017, 0.004, -0.006 },
			{ 0.9643, 0.004, -0.007, -0.004, -0.002, 0, 0 },
			{ 1, 0, 0, 0, 0, 0, 0 },
		},
		gauche = {
			{ 0, 0, -2.35, 0, 0, 0, 0 },
			{ 0.0896, 0, -2, 0, 0, 0, 0 },
			{ 0.209, 0, -1.3, 0, 0, 0, 0 },
			{ 0.3582, 0, -0.7, 0, 0, 0, 0 },
			{ 0.5075, 0, -0.3, 0, 0, 0, 0 },
			{ 0.6567, 0, -0.08, 0, 0, 0, 0 },
			{ 0.7761, 0, 0, 0, 0, 0, 0 },
			{ 1, 0, 0, 0, 0, 0, 0 },
		},
	},
	-- INSPECTION (3,0 s) : la lame se lève, pivote et passe en prise inversée (0,35) ; le plat se couche le long de l'avant-bras (pose A, 1,2 à 1,5) ;
	-- la main monte et montre le fil (pose B, 1,95 à 2,2) ; le manche se redresse, le couteau repivote (2,5) et se recale (2,85).
	inspectionBlackthorn = {
		duree = 3,
		sons = { { 0, "blackthornInspect" } },
		pieces = {
			PlaceX = { { 0, 0, "lin" }, { 0.0194, 0.024, "lin" }, { 0.0333, 0.066, "lin" }, { 0.0417, 0.106, "lin" }, { 0.05, 0.126, "lin" }, { 0.0556, 0.14, "lin" }, { 0.0583, 0.122, "lin" }, { 0.0611, 0.071, "lin" }, { 0.0639, -0.018, "lin" }, { 0.0667, -0.133, "lin" }, { 0.0722, -0.386, "lin" }, { 0.0806, -0.691, "lin" }, { 0.0833, -0.78, "lin" }, { 0.0861, -0.854, "lin" }, { 0.0889, -0.905, "lin" }, { 0.0917, -0.93, "lin" }, { 0.0972, -0.919, "lin" }, { 0.1028, -0.893, "lin" }, { 0.1139, -0.87, "lin" }, { 0.1389, -0.77, "lin" }, { 0.1722, -0.619, "lin" }, { 0.1833, -0.545, "lin" }, { 0.1944, -0.458, "lin" }, { 0.2139, -0.381, "lin" }, { 0.2222, -0.318, "lin" }, { 0.2333, -0.193, "lin" }, { 0.2389, -0.165, "lin" }, { 0.2472, -0.181, "lin" }, { 0.2583, -0.241, "lin" }, { 0.2722, -0.355, "lin" }, { 0.2806, -0.383, "lin" }, { 0.3028, -0.418, "lin" }, { 0.3222, -0.418, "lin" }, { 0.3444, -0.453, "lin" }, { 0.3722, -0.435, "lin" }, { 0.3833, -0.407, "lin" }, { 0.3944, -0.427, "lin" }, { 0.4083, -0.417, "lin" }, { 0.4167, -0.414, "lin" }, { 0.4222, -0.391, "lin" }, { 0.425, -0.397, "lin" }, { 0.4333, -0.469, "lin" }, { 0.4361, -0.473, "lin" }, { 0.4444, -0.45, "lin" }, { 0.4528, -0.45, "lin" }, { 0.4667, -0.481, "lin" }, { 0.4889, -0.487, "lin" }, { 0.4972, -0.512, "lin" }, { 0.5139, -0.471, "lin" }, { 0.5361, -0.442, "lin" }, { 0.5472, -0.418, "lin" }, { 0.5611, -0.404, "lin" }, { 0.5917, -0.356, "lin" }, { 0.6667, -0.304, "lin" }, { 0.725, -0.285, "lin" }, { 0.7333, -0.253, "lin" }, { 0.7361, -0.252, "lin" }, { 0.7389, -0.274, "lin" }, { 0.7417, -0.282, "lin" }, { 0.7472, -0.197, "lin" }, { 0.75, -0.176, "lin" }, { 0.7528, -0.19, "lin" }, { 0.7667, -0.37, "lin" }, { 0.775, -0.509, "lin" }, { 0.7833, -0.659, "lin" }, { 0.7972, -0.826, "lin" }, { 0.8028, -0.87, "lin" }, { 0.8139, -0.902, "lin" }, { 0.825, -0.938, "lin" }, { 0.8306, -0.955, "lin" }, { 0.8417, -0.932, "lin" }, { 0.8667, -0.972, "lin" }, { 0.8889, -1, "lin" }, { 0.8944, -0.974, "lin" }, { 0.8972, -0.944, "lin" }, { 0.9028, -0.847, "lin" }, { 0.9111, -0.664, "lin" }, { 0.9222, -0.365, "lin" }, { 0.9306, -0.177, "lin" }, { 0.9361, -0.07, "lin" }, { 0.9389, -0.026, "lin" }, { 0.9417, 0.003, "lin" }, { 0.9472, 0.022, "lin" }, { 0.9556, 0.024, "lin" }, { 0.9639, 0.022, "lin" }, { 0.9722, -0.01, "lin" }, { 1, 0 } },
			PlaceY = { { 0, 0, "lin" }, { 0.0167, -0.012, "lin" }, { 0.0306, -0.041, "lin" }, { 0.0417, -0.067, "lin" }, { 0.05, -0.09, "lin" }, { 0.0611, -0.08, "lin" }, { 0.0722, -0.019, "lin" }, { 0.075, -0.03, "lin" }, { 0.0778, -0.055, "lin" }, { 0.0833, -0.158, "lin" }, { 0.0917, -0.326, "lin" }, { 0.1, -0.466, "lin" }, { 0.1056, -0.527, "lin" }, { 0.1194, -0.616, "lin" }, { 0.1361, -0.793, "lin" }, { 0.1472, -0.915, "lin" }, { 0.1639, -1.001, "lin" }, { 0.1944, -1.076, "lin" }, { 0.2083, -1.1, "lin" }, { 0.2222, -1.153, "lin" }, { 0.2389, -1.175, "lin" }, { 0.2444, -1.155, "lin" }, { 0.2583, -1.071, "lin" }, { 0.2722, -0.996, "lin" }, { 0.2778, -0.984, "lin" }, { 0.2889, -0.989, "lin" }, { 0.3111, -0.971, "lin" }, { 0.325, -0.94, "lin" }, { 0.3361, -0.929, "lin" }, { 0.3472, -0.908, "lin" }, { 0.3833, -0.943, "lin" }, { 0.3917, -0.922, "lin" }, { 0.4, -0.874, "lin" }, { 0.4056, -0.871, "lin" }, { 0.4167, -0.935, "lin" }, { 0.4222, -0.935, "lin" }, { 0.4278, -0.895, "lin" }, { 0.4417, -0.778, "lin" }, { 0.4472, -0.745, "lin" }, { 0.4556, -0.734, "lin" }, { 0.4667, -0.754, "lin" }, { 0.4889, -0.824, "lin" }, { 0.525, -0.873, "lin" }, { 0.5472, -0.934, "lin" }, { 0.5833, -0.959, "lin" }, { 0.6167, -0.941, "lin" }, { 0.7111, -0.872, "lin" }, { 0.7306, -0.893, "lin" }, { 0.7333, -0.885, "lin" }, { 0.7417, -0.778, "lin" }, { 0.7444, -0.782, "lin" }, { 0.7472, -0.806, "lin" }, { 0.75, -0.814, "lin" }, { 0.7583, -0.77, "lin" }, { 0.7611, -0.769, "lin" }, { 0.7639, -0.789, "lin" }, { 0.7694, -0.88, "lin" }, { 0.7722, -0.933, "lin" }, { 0.775, -0.966, "lin" }, { 0.7778, -0.969, "lin" }, { 0.7889, -0.89, "lin" }, { 0.7944, -0.867, "lin" }, { 0.8056, -0.762, "lin" }, { 0.8139, -0.747, "lin" }, { 0.825, -0.736, "lin" }, { 0.8361, -0.708, "lin" }, { 0.8444, -0.712, "lin" }, { 0.85, -0.679, "lin" }, { 0.8583, -0.581, "lin" }, { 0.8694, -0.413, "lin" }, { 0.8889, -0.038, "lin" }, { 0.8944, 0.041, "lin" }, { 0.9, 0.088, "lin" }, { 0.9056, 0.104, "lin" }, { 0.9139, 0.075, "lin" }, { 0.9306, -0.05, "lin" }, { 0.9389, -0.083, "lin" }, { 0.9472, -0.069, "lin" }, { 0.9528, -0.059, "lin" }, { 0.9611, -0.067, "lin" }, { 0.9639, -0.059, "lin" }, { 0.9722, -0.005, "lin" }, { 0.9917, 0.004, "lin" }, { 1, 0 } },
			PlaceZ = { { 0, 0, "lin" }, { 0.025, -0.007, "lin" }, { 0.0444, -0.01, "lin" }, { 0.0556, 0.047, "lin" }, { 0.0583, 0.043, "lin" }, { 0.0639, -0.014, "lin" }, { 0.075, -0.143, "lin" }, { 0.0833, -0.284, "lin" }, { 0.0861, -0.321, "lin" }, { 0.0889, -0.336, "lin" }, { 0.0917, -0.329, "lin" }, { 0.1028, -0.22, "lin" }, { 0.1111, -0.182, "lin" }, { 0.1333, 0.006, "lin" }, { 0.1528, 0.199, "lin" }, { 0.1889, 0.491, "lin" }, { 0.1944, 0.502, "lin" }, { 0.2056, 0.497, "lin" }, { 0.2139, 0.525, "lin" }, { 0.2194, 0.502, "lin" }, { 0.2278, 0.389, "lin" }, { 0.2417, 0.191, "lin" }, { 0.25, 0.095, "lin" }, { 0.2556, 0.056, "lin" }, { 0.2694, 0.032, "lin" }, { 0.2917, 0.052, "lin" }, { 0.3083, 0.002, "lin" }, { 0.325, -0.013, "lin" }, { 0.3444, -0.049, "lin" }, { 0.3556, -0.032, "lin" }, { 0.375, -0.04, "lin" }, { 0.3889, -0.094, "lin" }, { 0.3944, -0.151, "lin" }, { 0.4, -0.214, "lin" }, { 0.4028, -0.229, "lin" }, { 0.4056, -0.219, "lin" }, { 0.4139, -0.114, "lin" }, { 0.4167, -0.096, "lin" }, { 0.4194, -0.101, "lin" }, { 0.4278, -0.152, "lin" }, { 0.4333, -0.165, "lin" }, { 0.4361, -0.182, "lin" }, { 0.4444, -0.269, "lin" }, { 0.45, -0.296, "lin" }, { 0.4556, -0.275, "lin" }, { 0.475, -0.165, "lin" }, { 0.4944, -0.105, "lin" }, { 0.5028, -0.119, "lin" }, { 0.5139, -0.133, "lin" }, { 0.525, -0.131, "lin" }, { 0.5389, -0.081, "lin" }, { 0.5556, -0.056, "lin" }, { 0.5861, -0.103, "lin" }, { 0.6333, -0.139, "lin" }, { 0.7139, -0.095, "lin" }, { 0.7306, -0.122, "lin" }, { 0.7333, -0.14, "lin" }, { 0.7389, -0.217, "lin" }, { 0.7472, -0.38, "lin" }, { 0.75, -0.424, "lin" }, { 0.7528, -0.453, "lin" }, { 0.7583, -0.474, "lin" }, { 0.7611, -0.464, "lin" }, { 0.7639, -0.435, "lin" }, { 0.7833, -0.1, "lin" }, { 0.7889, -0.035, "lin" }, { 0.8167, 0.133, "lin" }, { 0.8222, 0.132, "lin" }, { 0.8306, 0.087, "lin" }, { 0.8333, 0.089, "lin" }, { 0.8389, 0.12, "lin" }, { 0.8417, 0.126, "lin" }, { 0.8444, 0.118, "lin" }, { 0.8583, -0.048, "lin" }, { 0.8694, -0.139, "lin" }, { 0.875, -0.171, "lin" }, { 0.8806, -0.174, "lin" }, { 0.8861, -0.139, "lin" }, { 0.9028, 0.011, "lin" }, { 0.9083, 0.064, "lin" }, { 0.9167, 0.097, "lin" }, { 0.925, 0.097, "lin" }, { 0.9333, 0.051, "lin" }, { 0.9417, -0.004, "lin" }, { 0.9556, -0.034, "lin" }, { 0.9639, -0.029, "lin" }, { 0.975, 0.001, "lin" }, { 1, 0 } },
			Couche = { { 0, 0, "lin" }, { 0.0167, -1, "lin" }, { 0.0222, -2.4, "lin" }, { 0.0278, -5.1, "lin" }, { 0.0333, -9.1, "lin" }, { 0.0389, -14.6, "lin" }, { 0.0472, -25.1, "lin" }, { 0.0639, -47.7, "lin" }, { 0.0778, -63.8, "lin" }, { 0.0833, -66.8, "lin" }, { 0.1056, -68.1, "lin" }, { 0.1444, -69.2, "lin" }, { 0.1639, -65.9, "lin" }, { 0.1722, -62.9, "lin" }, { 0.1778, -63.3, "lin" }, { 0.1861, -71.5, "lin" }, { 0.1889, -74.4, "lin" }, { 0.1944, -73.4, "lin" }, { 0.1972, -71.9, "lin" }, { 0.2, -71.4, "lin" }, { 0.2028, -71.8, "lin" }, { 0.2139, -77.9, "lin" }, { 0.2194, -82.7, "lin" }, { 0.2278, -93.4, "lin" }, { 0.2333, -98, "lin" }, { 0.2389, -97.1, "lin" }, { 0.2472, -91.4, "lin" }, { 0.2611, -87.9, "lin" }, { 0.2722, -82.3, "lin" }, { 0.2778, -81.6, "lin" }, { 0.2889, -86.1, "lin" }, { 0.3, -84, "lin" }, { 0.3056, -84.5, "lin" }, { 0.3194, -88.7, "lin" }, { 0.325, -89.1, "lin" }, { 0.3444, -87.6, "lin" }, { 0.3583, -88.9, "lin" }, { 0.3722, -90.7, "lin" }, { 0.3833, -91.7, "lin" }, { 0.3917, -93.9, "lin" }, { 0.4028, -93, "lin" }, { 0.4111, -94.2, "lin" }, { 0.4167, -93, "lin" }, { 0.4222, -91.7, "lin" }, { 0.4361, -90.8, "lin" }, { 0.4556, -87.3, "lin" }, { 0.4861, -85.7, "lin" }, { 0.5194, -88.5, "lin" }, { 0.5778, -96.5, "lin" }, { 0.6028, -97.7, "lin" }, { 0.6944, -96.4, "lin" }, { 0.7278, -96.2, "lin" }, { 0.7361, -97.2, "lin" }, { 0.7417, -95.9, "lin" }, { 0.7444, -93.6, "lin" }, { 0.75, -86.4, "lin" }, { 0.7556, -80.5, "lin" }, { 0.7611, -72.8, "lin" }, { 0.7667, -65, "lin" }, { 0.7694, -62, "lin" }, { 0.7833, -54.4, "lin" }, { 0.7889, -52.7, "lin" }, { 0.8028, -53.7, "lin" }, { 0.8194, -55.3, "lin" }, { 0.8278, -57.8, "lin" }, { 0.8333, -57.7, "lin" }, { 0.8389, -56.7, "lin" }, { 0.85, -57.8, "lin" }, { 0.8639, -56.8, "lin" }, { 0.875, -56.7, "lin" }, { 0.8833, -54.2, "lin" }, { 0.8944, -47.9, "lin" }, { 0.9222, -28.6, "lin" }, { 0.9361, -16.6, "lin" }, { 0.95, -3.5, "lin" }, { 0.9583, 2.6, "lin" }, { 0.9639, 5.3, "lin" }, { 0.9694, 6, "lin" }, { 0.9778, 4.3, "lin" }, { 0.9889, 0.6, "lin" }, { 1, 0 } },
			Penche = { { 0, 0, "lin" }, { 0.0111, -1.2, "lin" }, { 0.0278, -7.4, "lin" }, { 0.0472, -11.6, "lin" }, { 0.0556, -13.8, "lin" }, { 0.0722, -14, "lin" }, { 0.0778, -12.4, "lin" }, { 0.0833, -8, "lin" }, { 0.0917, 2.5, "lin" }, { 0.1, 13.1, "lin" }, { 0.1083, 21.3, "lin" }, { 0.1167, 26.9, "lin" }, { 0.1639, 45.5, "lin" }, { 0.1722, 47.6, "lin" }, { 0.1778, 50.2, "lin" }, { 0.1861, 56.7, "lin" }, { 0.1889, 58.3, "lin" }, { 0.1944, 58.1, "lin" }, { 0.2028, 56, "lin" }, { 0.2167, 54.8, "lin" }, { 0.2222, 53.4, "lin" }, { 0.2278, 50.4, "lin" }, { 0.2444, 38.4, "lin" }, { 0.25, 35.5, "lin" }, { 0.2583, 33.5, "lin" }, { 0.2722, 31.8, "lin" }, { 0.2778, 32.4, "lin" }, { 0.2889, 37.8, "lin" }, { 0.2944, 37.6, "lin" }, { 0.3028, 36.2, "lin" }, { 0.3167, 38, "lin" }, { 0.3306, 39.9, "lin" }, { 0.3472, 40.1, "lin" }, { 0.3667, 45.8, "lin" }, { 0.375, 45.5, "lin" }, { 0.3806, 45.3, "lin" }, { 0.3861, 45.9, "lin" }, { 0.3889, 44.9, "lin" }, { 0.3917, 41.9, "lin" }, { 0.3972, 33.2, "lin" }, { 0.4, 30.1, "lin" }, { 0.4028, 29.2, "lin" }, { 0.4056, 30.5, "lin" }, { 0.4083, 33.8, "lin" }, { 0.4167, 48.5, "lin" }, { 0.4194, 51.2, "lin" }, { 0.4222, 51.1, "lin" }, { 0.425, 49, "lin" }, { 0.4278, 45.1, "lin" }, { 0.4333, 35.6, "lin" }, { 0.4389, 27.9, "lin" }, { 0.4417, 25, "lin" }, { 0.4444, 22.8, "lin" }, { 0.4472, 21.3, "lin" }, { 0.4528, 20.8, "lin" }, { 0.4583, 22.4, "lin" }, { 0.4667, 27.2, "lin" }, { 0.4778, 34.5, "lin" }, { 0.4861, 38.2, "lin" }, { 0.4944, 39.7, "lin" }, { 0.5222, 38.1, "lin" }, { 0.5278, 39.4, "lin" }, { 0.5389, 44.6, "lin" }, { 0.5472, 46.6, "lin" }, { 0.5556, 46.3, "lin" }, { 0.5833, 40.9, "lin" }, { 0.6, 38.7, "lin" }, { 0.6278, 31.7, "lin" }, { 0.6861, 26.3, "lin" }, { 0.7222, 25.3, "lin" }, { 0.7306, 24.9, "lin" }, { 0.7333, 23.7, "lin" }, { 0.7361, 19.8, "lin" }, { 0.7417, 9.5, "lin" }, { 0.7472, -2.3, "lin" }, { 0.75, -6.9, "lin" }, { 0.7528, -9.4, "lin" }, { 0.7583, -11.6, "lin" }, { 0.7611, -11.3, "lin" }, { 0.7667, -7.9, "lin" }, { 0.7722, -4.5, "lin" }, { 0.7833, 0.1, "lin" }, { 0.7972, 2.6, "lin" }, { 0.8056, 6.3, "lin" }, { 0.8167, 13.2, "lin" }, { 0.8222, 15.1, "lin" }, { 0.8361, 16.2, "lin" }, { 0.85, 21.4, "lin" }, { 0.8556, 21.4, "lin" }, { 0.8611, 18.3, "lin" }, { 0.8694, 10.2, "lin" }, { 0.875, 4.5, "lin" }, { 0.8833, -1.5, "lin" }, { 0.8917, -4.5, "lin" }, { 0.9139, -7.8, "lin" }, { 0.9389, -8.8, "lin" }, { 0.95, -8, "lin" }, { 0.9667, -3.4, "lin" }, { 0.9917, -0.1, "lin" }, { 1, 0 } },
			Tour = { { 0, 0, "lin" }, { 0.0111, 0, "lin" }, { 0.0194, -2.6, "lin" }, { 0.0278, -7.7, "lin" }, { 0.0389, -16.6, "lin" }, { 0.0444, -19.8, "lin" }, { 0.0556, -23.7, "lin" }, { 0.0694, -30.4, "lin" }, { 0.0722, -31.4, "lin" }, { 0.0778, -31.5, "lin" }, { 0.0861, -28.7, "lin" }, { 0.1, -22.5, "lin" }, { 0.1139, -17.2, "lin" }, { 0.125, -11.2, "lin" }, { 0.1444, 3.4, "lin" }, { 0.1556, 9.3, "lin" }, { 0.1639, 12, "lin" }, { 0.1722, 13.3, "lin" }, { 0.1778, 15.8, "lin" }, { 0.1889, 28.4, "lin" }, { 0.1944, 29.8, "lin" }, { 0.1972, 29.8, "lin" }, { 0.2028, 31.9, "lin" }, { 0.2111, 36.6, "lin" }, { 0.2167, 39.2, "lin" }, { 0.2194, 41.1, "lin" }, { 0.2278, 50.9, "lin" }, { 0.2333, 54.6, "lin" }, { 0.2389, 52.9, "lin" }, { 0.2472, 47.8, "lin" }, { 0.2556, 45.4, "lin" }, { 0.2583, 44.2, "lin" }, { 0.2639, 39.5, "lin" }, { 0.2722, 31, "lin" }, { 0.2778, 26.8, "lin" }, { 0.2889, 23.6, "lin" }, { 0.3, 16.9, "lin" }, { 0.3056, 15.3, "lin" }, { 0.3139, 13.6, "lin" }, { 0.3222, 9.4, "lin" }, { 0.3333, 1.7, "lin" }, { 0.3417, -1.9, "lin" }, { 0.35, -3.7, "lin" }, { 0.3639, -4.8, "lin" }, { 0.3806, -9.7, "lin" }, { 0.3861, -9.9, "lin" }, { 0.3917, -8.2, "lin" }, { 0.4, -4.8, "lin" }, { 0.4028, -4.8, "lin" }, { 0.4056, -6.1, "lin" }, { 0.4111, -11.4, "lin" }, { 0.4167, -17, "lin" }, { 0.4194, -18, "lin" }, { 0.4222, -17.7, "lin" }, { 0.4389, -10.1, "lin" }, { 0.4472, -6.2, "lin" }, { 0.4528, -5.9, "lin" }, { 0.4667, -8.6, "lin" }, { 0.4806, -13.1, "lin" }, { 0.4944, -15.3, "lin" }, { 0.5056, -14.7, "lin" }, { 0.5222, -11.2, "lin" }, { 0.5472, -10.1, "lin" }, { 0.5583, -7.9, "lin" }, { 0.5833, -1, "lin" }, { 0.6056, 3.9, "lin" }, { 0.6333, 11.5, "lin" }, { 0.6639, 17.1, "lin" }, { 0.7, 20.7, "lin" }, { 0.7194, 21.6, "lin" }, { 0.7278, 21.3, "lin" }, { 0.7306, 22.3, "lin" }, { 0.7333, 24.3, "lin" }, { 0.7389, 30.9, "lin" }, { 0.7417, 34.9, "lin" }, { 0.7444, 40.6, "lin" }, { 0.75, 53.2, "lin" }, { 0.7528, 57.7, "lin" }, { 0.7583, 65, "lin" }, { 0.7611, 68, "lin" }, { 0.7639, 69.3, "lin" }, { 0.7667, 68.7, "lin" }, { 0.7722, 64.7, "lin" }, { 0.7778, 58.9, "lin" }, { 0.7889, 42.8, "lin" }, { 0.7972, 30.4, "lin" }, { 0.8028, 21.9, "lin" }, { 0.8083, 15.4, "lin" }, { 0.8222, 2.5, "lin" }, { 0.8306, -6.4, "lin" }, { 0.8417, -14.3, "lin" }, { 0.8444, -16.9, "lin" }, { 0.8528, -27.6, "lin" }, { 0.8556, -30.6, "lin" }, { 0.8611, -33.9, "lin" }, { 0.8694, -36, "lin" }, { 0.8806, -36.5, "lin" }, { 0.9, -42.2, "lin" }, { 0.9056, -43, "lin" }, { 0.9139, -41.4, "lin" }, { 0.9222, -37.2, "lin" }, { 0.9556, -12.9, "lin" }, { 0.9639, -6.6, "lin" }, { 0.9722, -2.4, "lin" }, { 0.9806, -0.5, "lin" }, { 1, 0 } },
		},
		droite = {
			{ 0, 0, 0, 0, 0, 0, 0 },
			{ 0.0149, 0.016, -0.054, -0.039, -0.017, 0.007, -0.008 },
			{ 0.0299, -0.008, -0.265, -0.091, -0.047, 0.047, -0.038 },
			{ 0.0448, -0.18, -0.537, -0.192, -0.041, 0.144, -0.099 },
			{ 0.0597, -0.438, -0.647, -0.2, -0.025, 0.271, -0.182 },
			{ 0.0746, -0.255, -0.365, 0.282, 0.021, 0.379, -0.26 },
			{ 0.0896, 0.118, -0.286, 0.771, 0.16, 0.404, -0.295 },
			{ 0.1045, -0.081, -0.376, 1.022, 0.315, 0.358, -0.271 },
			{ 0.1194, -0.274, -0.37, 1.237, 0.394, 0.323, -0.241 },
			{ 0.1343, -0.322, -0.404, 1.429, 0.434, 0.302, -0.221 },
			{ 0.1493, -0.326, -0.498, 1.523, 0.47, 0.273, -0.19 },
			{ 0.1642, -0.278, -0.57, 1.516, 0.49, 0.239, -0.152 },
			{ 0.1791, -0.168, -0.642, 1.396, 0.516, 0.209, -0.116 },
			{ 0.194, -0.04, -0.77, 1.143, 0.579, 0.194, -0.095 },
			{ 0.209, 0.167, -0.765, 1.025, 0.575, 0.211, -0.116 },
			{ 0.2239, 0.364, -0.745, 0.781, 0.618, 0.251, -0.164 },
			{ 0.2388, 0.432, -0.643, 0.523, 0.623, 0.33, -0.268 },
			{ 0.2537, 0.436, -0.547, 0.48, 0.542, 0.363, -0.302 },
			{ 0.2687, 0.337, -0.6, 0.531, 0.497, 0.36, -0.292 },
			{ 0.2836, 0.162, -0.612, 0.615, 0.517, 0.342, -0.273 },
			{ 0.2985, -0.019, -0.464, 0.785, 0.525, 0.335, -0.266 },
			{ 0.3134, -0.163, -0.361, 0.96, 0.544, 0.339, -0.273 },
			{ 0.3284, -0.213, -0.225, 1.132, 0.566, 0.33, -0.263 },
			{ 0.3433, -0.272, -0.072, 1.287, 0.56, 0.327, -0.259 },
			{ 0.3582, -0.434, -0.061, 1.311, 0.584, 0.309, -0.238 },
			{ 0.3731, -0.447, -0.028, 1.212, 0.603, 0.297, -0.225 },
			{ 0.3881, -0.357, -0.023, 0.931, 0.613, 0.304, -0.234 },
			{ 0.403, -0.16, 0.067, 0.717, 0.53, 0.401, -0.347 },
			{ 0.4179, -0.36, -0.017, 0.881, 0.628, 0.275, -0.196 },
			{ 0.4328, -0.189, 0.047, 0.847, 0.561, 0.354, -0.293 },
			{ 0.4478, -0.15, 0.265, 1.244, 0.445, 0.43, -0.365 },
			{ 0.4627, -0.196, 0.285, 1.405, 0.461, 0.406, -0.341 },
			{ 0.4776, -0.216, 0.193, 1.329, 0.52, 0.353, -0.287 },
			{ 0.4925, -0.111, 0.074, 0.983, 0.55, 0.325, -0.255 },
			{ 0.5075, -0.038, 0.031, 0.823, 0.554, 0.33, -0.262 },
			{ 0.5224, -0.062, 0.028, 0.84, 0.558, 0.339, -0.274 },
			{ 0.5373, -0.204, 0.025, 0.987, 0.596, 0.308, -0.238 },
			{ 0.5522, -0.281, 0.038, 1.063, 0.619, 0.295, -0.223 },
			{ 0.5672, -0.271, 0.07, 1.058, 0.621, 0.316, -0.25 },
			{ 0.5821, -0.252, 0.11, 1.044, 0.617, 0.337, -0.277 },
			{ 0.597, -0.243, 0.158, 1.03, 0.614, 0.349, -0.294 },
			{ 0.6119, -0.221, 0.235, 1.043, 0.595, 0.373, -0.321 },
			{ 0.6269, -0.211, 0.318, 1.099, 0.571, 0.395, -0.347 },
			{ 0.6418, -0.231, 0.378, 1.178, 0.56, 0.406, -0.358 },
			{ 0.6567, -0.249, 0.429, 1.239, 0.551, 0.414, -0.366 },
			{ 0.6716, -0.256, 0.473, 1.271, 0.54, 0.421, -0.374 },
			{ 0.6866, -0.263, 0.507, 1.29, 0.532, 0.427, -0.379 },
			{ 0.7015, -0.27, 0.533, 1.302, 0.527, 0.431, -0.383 },
			{ 0.7164, -0.271, 0.547, 1.304, 0.524, 0.434, -0.386 },
			{ 0.7313, -0.236, 0.532, 1.237, 0.521, 0.437, -0.39 },
			{ 0.7463, -0.067, 0.626, 1.004, 0.256, 0.529, -0.427 },
			{ 0.7612, 0.131, 0.703, 1.173, 0.073, 0.45, -0.32 },
			{ 0.7761, 0.227, 0.131, 1.445, 0.107, 0.355, -0.249 },
			{ 0.791, 0.235, -0.199, 1.539, 0.129, 0.317, -0.22 },
			{ 0.806, 0.278, -0.278, 1.62, 0.172, 0.315, -0.221 },
			{ 0.8209, 0.383, -0.338, 1.783, 0.242, 0.306, -0.216 },
			{ 0.8358, 0.661, -0.317, 1.856, 0.257, 0.309, -0.22 },
			{ 0.8507, 0.838, -0.323, 1.803, 0.299, 0.298, -0.211 },
			{ 0.8657, 0.968, -0.224, 1.651, 0.241, 0.314, -0.223 },
			{ 0.8806, 1.002, -0.059, 1.397, 0.125, 0.332, -0.232 },
			{ 0.8955, 0.791, -0.028, 1.186, 0.057, 0.294, -0.199 },
			{ 0.9104, 0.43, -0.168, 0.854, 0.016, 0.235, -0.157 },
			{ 0.9254, 0.178, -0.361, 0.45, -0.016, 0.169, -0.113 },
			{ 0.9403, 0.04, -0.391, 0.154, -0.043, 0.085, -0.061 },
			{ 0.9552, -0.115, -0.135, 0.06, -0.049, 0.002, -0.01 },
			{ 0.9701, -0.128, 0.046, 0.017, -0.03, -0.035, 0.017 },
			{ 0.9851, -0.026, 0.013, -0.001, -0.007, -0.01, 0.005 },
			{ 1, 0, 0, 0, 0, 0, 0 },
		},
		gauche = {
			{ 0, 0, 0, 0, 0, 0, 0 },
			{ 0.0333, 0, -0.35, 0, 0, 0, 0 },
			{ 0.0667, 0, -1.2, 0, 0, 0, 0 },
			{ 0.1, 0, -2, 0, 0, 0, 0 },
			{ 0.1333, 0, -2.35, 0, 0, 0, 0 },
			{ 0.4, 0, -2.35, 0, 0, 0, 0 },
			{ 0.6667, 0, -2.35, 0, 0, 0, 0 },
			{ 0.8333, 0, -2.35, 0, 0, 0, 0 },
			{ 0.8667, 0, -1.9, 0, 0, 0, 0 },
			{ 0.9, 0, -1.1, 0, 0, 0, 0 },
			{ 0.9333, 0, -0.4, 0, 0, 0, 0 },
			{ 0.9667, 0, -0.06, 0, 0, 0, 0 },
			{ 1, 0, 0, 0, 0, 0, 0 },
		},
	},
	-- ATTENTE A (1,2 s) : d'un coup de poignet, la lame fait un tour complet dans la paume (0,20 à 0,66) et retombe.
	attenteBlackthornA = {
		duree = 1.2,
		sons = { { 0, "blackthornAttenteA" } },
		pieces = {
			PlaceX = { { 0, 0, "lin" }, { 0.4861, 0.002, "lin" }, { 0.5903, -0.001, "lin" }, { 1, 0 } },
			PlaceY = { { 0, 0, "lin" }, { 0.5625, 0.002, "lin" }, { 1, 0 } },
			Couche = { { 0, -360, "lin" }, { 0.1667, -359.9, "lin" }, { 0.1875, -349.4, "lin" }, { 0.1944, -344.7, "lin" }, { 0.2014, -338.3, "lin" }, { 0.2083, -328.9, "lin" }, { 0.2153, -313.9, "lin" }, { 0.2222, -289.3, "lin" }, { 0.2292, -256.6, "lin" }, { 0.2361, -230.1, "lin" }, { 0.2431, -214.2, "lin" }, { 0.25, -204.5, "lin" }, { 0.2569, -198.1, "lin" }, { 0.2639, -193.3, "lin" }, { 0.2778, -186.5, "lin" }, { 0.3194, -171, "lin" }, { 0.3333, -164.5, "lin" }, { 0.3403, -160.2, "lin" }, { 0.3472, -154.8, "lin" }, { 0.3542, -147.8, "lin" }, { 0.3611, -138.1, "lin" }, { 0.3681, -124.6, "lin" }, { 0.375, -106.4, "lin" }, { 0.3819, -85.3, "lin" }, { 0.3889, -65.7, "lin" }, { 0.3958, -50.7, "lin" }, { 0.4028, -40, "lin" }, { 0.4097, -32.3, "lin" }, { 0.4167, -26.7, "lin" }, { 0.4236, -22.4, "lin" }, { 0.4375, -16.2, "lin" }, { 0.4583, -10.2, "lin" }, { 0.4792, -6.2, "lin" }, { 0.5278, -0.8, "lin" }, { 0.5833, 2.5, "lin" }, { 0.6319, 1.8, "lin" }, { 0.6944, -0.8, "lin" }, { 0.8333, 0, "lin" }, { 1, 0 } },
			Penche = { { 0, 0, "lin" }, { 0.1667, 0, "lin" }, { 0.1875, -31, "lin" }, { 0.2014, -50.4, "lin" }, { 0.2083, -59.2, "lin" }, { 0.2153, -66.8, "lin" }, { 0.2222, -72, "lin" }, { 0.2292, -72.6, "lin" }, { 0.2361, -68.4, "lin" }, { 0.2431, -61.5, "lin" }, { 0.2708, -28.6, "lin" }, { 0.2986, 4.1, "lin" }, { 0.3194, 27, "lin" }, { 0.3403, 47.9, "lin" }, { 0.3542, 60.1, "lin" }, { 0.3611, 65.4, "lin" }, { 0.3681, 69.6, "lin" }, { 0.375, 72.3, "lin" }, { 0.3819, 72.9, "lin" }, { 0.3889, 71.4, "lin" }, { 0.3958, 68.4, "lin" }, { 0.4167, 55.7, "lin" }, { 0.4514, 34, "lin" }, { 0.4722, 22.7, "lin" }, { 0.4931, 13.5, "lin" }, { 0.5139, 6.2, "lin" }, { 0.5347, 1.4, "lin" }, { 0.5833, -7.3, "lin" }, { 0.5972, -8.6, "lin" }, { 0.6181, -7.6, "lin" }, { 0.6528, -2.4, "lin" }, { 0.6806, 1.7, "lin" }, { 0.7014, 2.9, "lin" }, { 0.7847, 0, "lin" }, { 1, 0 } },
			Tour = { { 0, 0, "lin" }, { 0.1667, 0.1, "lin" }, { 0.1806, 1.3, "lin" }, { 0.1875, 2.9, "lin" }, { 0.1944, 5.7, "lin" }, { 0.2014, 10.3, "lin" }, { 0.2083, 18, "lin" }, { 0.2153, 31.4, "lin" }, { 0.2222, 54.5, "lin" }, { 0.2292, 85.8, "lin" }, { 0.2361, 110.9, "lin" }, { 0.2431, 125.3, "lin" }, { 0.25, 133.5, "lin" }, { 0.2569, 138.4, "lin" }, { 0.2639, 141.5, "lin" }, { 0.2708, 143.6, "lin" }, { 0.2847, 145.6, "lin" }, { 0.2986, 145.9, "lin" }, { 0.3194, 143.8, "lin" }, { 0.3333, 140.1, "lin" }, { 0.3403, 137.1, "lin" }, { 0.3472, 132.9, "lin" }, { 0.3542, 127, "lin" }, { 0.3611, 118.4, "lin" }, { 0.3681, 105.8, "lin" }, { 0.375, 88.6, "lin" }, { 0.3819, 68.4, "lin" }, { 0.3889, 49.8, "lin" }, { 0.3958, 35.7, "lin" }, { 0.4028, 25.9, "lin" }, { 0.4097, 19.1, "lin" }, { 0.4167, 14.3, "lin" }, { 0.4236, 10.8, "lin" }, { 0.4375, 6.3, "lin" }, { 0.4514, 3.8, "lin" }, { 0.4931, -0.1, "lin" }, { 0.5625, 0.3, "lin" }, { 0.5833, 0.5, "lin" }, { 0.6458, 0, "lin" }, { 1, 0 } },
		},
		droite = {
			{ 0, 0, 0, 0, 0, 0, 0 },
			{ 0.037, 0.005, -0.017, -0.004, -0.006, 0, 0.019 },
			{ 0.0741, 0.015, -0.051, -0.011, -0.017, -0.001, 0.058 },
			{ 0.1111, 0.024, -0.08, -0.018, -0.028, -0.001, 0.093 },
			{ 0.1481, 0.022, -0.073, -0.016, -0.025, -0.001, 0.084 },
			{ 0.1852, -0.013, 0.043, 0.01, 0.016, 0, -0.052 },
			{ 0.2222, -0.055, 0.211, 0.05, 0.072, -0.009, -0.243 },
			{ 0.2593, -0.082, 0.337, 0.08, 0.112, -0.022, -0.381 },
			{ 0.2963, -0.084, 0.346, 0.082, 0.115, -0.023, -0.394 },
			{ 0.3333, -0.079, 0.305, 0.076, 0.107, -0.02, -0.365 },
			{ 0.3704, -0.071, 0.242, 0.066, 0.095, -0.015, -0.321 },
			{ 0.4074, -0.062, 0.173, 0.056, 0.081, -0.011, -0.274 },
			{ 0.4444, -0.054, 0.113, 0.048, 0.07, -0.008, -0.236 },
			{ 0.4815, -0.051, 0.078, 0.045, 0.065, -0.007, -0.22 },
			{ 0.5185, -0.033, 0.044, 0.027, 0.041, -0.003, -0.137 },
			{ 0.5556, 0.004, -0.04, -0.003, -0.005, 0, 0.017 },
			{ 0.5926, 0.018, -0.071, -0.014, -0.021, -0.001, 0.071 },
			{ 0.6296, 0.016, -0.057, -0.012, -0.018, -0.001, 0.061 },
			{ 0.6667, 0.01, -0.032, -0.008, -0.012, 0, 0.041 },
			{ 0.7037, 0.005, -0.01, -0.004, -0.006, 0, 0.02 },
			{ 0.7407, 0.001, -0.001, -0.001, -0.001, 0, 0.004 },
			{ 0.7778, 0, 0, 0, 0, 0, 0 },
			{ 0.8148, 0, 0, 0, 0, 0, 0 },
			{ 0.8519, 0, 0, 0, 0, 0, 0 },
			{ 0.8889, 0, 0, 0, 0, 0, 0 },
			{ 0.9259, 0, 0, 0, 0, 0, 0 },
			{ 0.963, 0, 0, 0, 0, 0, 0 },
			{ 1, 0, 0, 0, 0, 0, 0 },
		},
	},
	-- ATTENTE B (1,3 s) : la main tourne les dents vers l'oeil ; quatre crans, le pouce passe d'une dent à l'autre (0,40 à 0,80) ; retour.
	attenteBlackthornB = {
		duree = 1.3,
		sons = { { 0, "blackthornAttenteB" } },
		pieces = {
			PlaceY = { { 0, 0, "lin" }, { 0.75, -0.005, "lin" }, { 1, 0 } },
			PlaceZ = { { 0, 0, "lin" }, { 0.3141, -0.006, "lin" }, { 0.3333, -0.045, "lin" }, { 0.4038, -0.048, "lin" }, { 0.4231, -0.088, "lin" }, { 0.4936, -0.09, "lin" }, { 0.5192, -0.135, "lin" }, { 0.5897, -0.139, "lin" }, { 0.609, -0.178, "lin" }, { 0.7051, -0.175, "lin" }, { 0.7436, -0.112, "lin" }, { 0.7885, -0.022, "lin" }, { 0.8141, 0, "lin" }, { 1, 0 } },
			Couche = { { 0, 0, "lin" }, { 0.2949, -0.3, "lin" }, { 0.3077, -0.4, "lin" }, { 0.3141, 0.6, "lin" }, { 0.391, -0.4, "lin" }, { 0.3974, -0.7, "lin" }, { 0.4103, 0.1, "lin" }, { 0.4359, -0.4, "lin" }, { 0.4808, 0, "lin" }, { 0.4936, 0.2, "lin" }, { 0.5, 0.9, "lin" }, { 0.5321, -0.4, "lin" }, { 0.5705, -0.2, "lin" }, { 0.5833, -0.4, "lin" }, { 0.5962, 0.9, "lin" }, { 0.6346, 0, "lin" }, { 1, 0 } },
			Penche = { { 0, 0, "lin" }, { 0.3077, -0.1, "lin" }, { 0.3333, 0.1, "lin" }, { 0.4936, 0.1, "lin" }, { 0.5897, 0.2, "lin" }, { 0.7949, 0, "lin" }, { 1, 0 } },
			Tour = { { 0, 0, "lin" }, { 0.3141, 0.2, "lin" }, { 0.4872, 0, "lin" }, { 0.5897, 0.2, "lin" }, { 1, 0 } },
		},
		droite = {
			{ 0, 0, 0, 0, 0, 0, 0 },
			{ 0.0345, -0.013, 0.02, 0.025, -0.039, 0, -0.019 },
			{ 0.069, -0.045, 0.071, 0.087, -0.14, 0.006, -0.065 },
			{ 0.1034, -0.085, 0.142, 0.17, -0.275, 0.027, -0.123 },
			{ 0.1379, -0.124, 0.221, 0.255, -0.418, 0.066, -0.174 },
			{ 0.1724, -0.155, 0.292, 0.328, -0.544, 0.11, -0.209 },
			{ 0.2069, -0.174, 0.339, 0.375, -0.627, 0.145, -0.225 },
			{ 0.2414, -0.178, 0.35, 0.386, -0.646, 0.153, -0.228 },
			{ 0.2759, -0.178, 0.35, 0.386, -0.646, 0.153, -0.228 },
			{ 0.3103, -0.178, 0.351, 0.386, -0.647, 0.148, -0.222 },
			{ 0.3448, -0.178, 0.35, 0.386, -0.646, 0.155, -0.23 },
			{ 0.3793, -0.178, 0.35, 0.386, -0.647, 0.153, -0.228 },
			{ 0.4138, -0.178, 0.351, 0.386, -0.648, 0.14, -0.212 },
			{ 0.4483, -0.178, 0.35, 0.386, -0.646, 0.155, -0.231 },
			{ 0.4828, -0.178, 0.35, 0.386, -0.647, 0.153, -0.228 },
			{ 0.5172, -0.178, 0.35, 0.386, -0.647, 0.148, -0.222 },
			{ 0.5517, -0.178, 0.35, 0.386, -0.646, 0.154, -0.229 },
			{ 0.5862, -0.178, 0.351, 0.386, -0.647, 0.148, -0.222 },
			{ 0.6207, -0.178, 0.35, 0.386, -0.646, 0.154, -0.23 },
			{ 0.6552, -0.178, 0.35, 0.386, -0.647, 0.153, -0.228 },
			{ 0.6897, -0.178, 0.35, 0.386, -0.646, 0.153, -0.229 },
			{ 0.7241, -0.17, 0.329, 0.365, -0.609, 0.137, -0.222 },
			{ 0.7586, -0.145, 0.268, 0.304, -0.502, 0.094, -0.198 },
			{ 0.7931, -0.108, 0.186, 0.219, -0.356, 0.047, -0.153 },
			{ 0.8276, -0.064, 0.104, 0.126, -0.203, 0.014, -0.093 },
			{ 0.8621, -0.025, 0.038, 0.047, -0.075, 0.001, -0.036 },
			{ 0.8966, -0.002, 0.003, 0.003, -0.005, 0, -0.003 },
			{ 0.931, 0, 0, 0, 0, 0, 0 },
			{ 0.9655, 0, 0, 0, 0, 0, 0 },
			{ 1, 0, 0, 0, 0, 0, 0 },
		},
	},
	-- COUP 1 : coupe franche ; la lame entre en haut à droite, le fil devant, traverse le centre à 0,10 s et sort en bas à gauche (0,19) ; elle revient par le bas.
	coupBlackthorn1 = {
		fondu = 0.001,
		brasFin = { 0.56, 0.76 }, brasStable = true,
		sons = { { 0.03, "blackthornSwish1", 1, 1 } },
		pieces = {},
		piste = piste({
			{ 0, 6.264, 4.126, 0.616, -0.0341, -0.4676, -0.0996, 0.8776 },
			{ 0.0083, 5.807, 3.912, 0.606, -0.0429, -0.4573, -0.0972, 0.883 },
			{ 0.0166, 4.808, 3.445, 0.579, -0.0657, -0.4296, -0.0907, 0.8961 },
			{ 0.0249, 3.824, 2.984, 0.54, -0.0945, -0.3926, -0.0822, 0.9111 },
			{ 0.0332, 3.394, 2.782, 0.517, -0.1095, -0.3725, -0.0775, 0.9183 },
			{ 0.0415, 2.98, 2.668, 0.457, -0.1076, -0.3582, -0.0778, 0.9242 },
			{ 0.0498, 2.444, 2.52, 0.379, -0.106, -0.3379, -0.0779, 0.932 },
			{ 0.0581, 1.838, 2.345, 0.29, -0.1043, -0.3095, -0.0788, 0.9419 },
			{ 0.0664, 1.171, 2.147, 0.19, -0.1036, -0.2722, -0.0803, 0.9533 },
			{ 0.0747, 0.535, 1.954, 0.091, -0.1029, -0.2345, -0.0816, 0.9632 },
			{ 0.0913, -0.56, 1.601, -0.076, -0.0966, -0.173, -0.0853, 0.9765 },
			{ 0.1079, -1.472, 1.287, -0.206, -0.1036, -0.1101, -0.0775, 0.9855 },
			{ 0.1245, -2.507, 0.882, -0.298, -0.1375, -0.0359, -0.0544, 0.9883 },
			{ 0.1328, -3.136, 0.605, -0.326, -0.1657, 0.0072, -0.0363, 0.9855 },
			{ 0.1411, -3.798, 0.307, -0.346, -0.1946, 0.049, -0.0166, 0.9795 },
			{ 0.1494, -4.396, 0.038, -0.34, -0.2251, 0.0902, 0, 0.9702 },
			{ 0.1577, -5.026, -0.244, -0.327, -0.2561, 0.1328, 0.0164, 0.9573 },
			{ 0.166, -5.655, -0.454, -0.312, -0.2835, 0.1925, 0.0204, 0.9392 },
			{ 0.1743, -6.313, -0.653, -0.288, -0.3072, 0.2542, 0.0208, 0.9168 },
			{ 0.1826, -6.972, -0.831, -0.247, -0.3182, 0.3164, 0.0049, 0.8937 },
			{ 0.1909, -7.561, -1.001, -0.183, -0.3201, 0.3623, -0.0164, 0.8752 },
			{ 0.1991, -8.037, -1.165, -0.099, -0.312, 0.3894, -0.0441, 0.8655 },
			{ 0.2074, -8.302, -1.414, -0.004, -0.307, 0.389, -0.0663, 0.8661 },
			{ 0.2157, -8.396, -1.852, 0.091, -0.3182, 0.3765, -0.0804, 0.8663 },
			{ 0.224, -8.266, -2.341, 0.175, -0.3415, 0.3557, -0.0849, 0.8658 },
			{ 0.2323, -8.014, -2.805, 0.237, -0.3695, 0.3328, -0.0845, 0.8635 },
			{ 0.2406, -7.767, -3.182, 0.275, -0.3923, 0.3109, -0.0843, 0.8616 },
			{ 0.2489, -7.512, -3.369, 0.289, -0.4052, 0.2929, -0.0857, 0.8618 },
			{ 0.2572, -7.231, -3.392, 0.286, -0.4106, 0.2781, -0.0886, 0.8639 },
			{ 0.2655, -6.933, -3.422, 0.276, -0.4164, 0.2619, -0.0919, 0.8658 },
			{ 0.2738, -6.612, -3.457, 0.263, -0.4227, 0.2446, -0.0954, 0.8674 },
			{ 0.2821, -6.266, -3.495, 0.25, -0.4295, 0.2262, -0.0992, 0.8687 },
			{ 0.2904, -5.898, -3.534, 0.236, -0.4367, 0.2068, -0.1033, 0.8694 },
			{ 0.307, -5.101, -3.614, 0.21, -0.4522, 0.1657, -0.1123, 0.8691 },
			{ 0.3236, -4.244, -3.694, 0.186, -0.4683, 0.1216, -0.1225, 0.8666 },
			{ 0.3568, -2.474, -3.835, 0.154, -0.4955, 0.0261, -0.1453, 0.856 },
			{ 0.3734, -1.633, -3.892, 0.147, -0.5035, -0.0228, -0.1565, 0.8494 },
			{ 0.3817, -1.241, -3.912, 0.145, -0.5056, -0.0462, -0.1617, 0.8463 },
			{ 0.39, -0.877, -3.833, 0.144, -0.5029, -0.0675, -0.1668, 0.8454 },
			{ 0.3983, -0.545, -3.632, 0.143, -0.4944, -0.0868, -0.1717, 0.8477 },
			{ 0.4066, -0.244, -3.34, 0.146, -0.4806, -0.1048, -0.1764, 0.8526 },
			{ 0.4149, 0.038, -2.989, 0.151, -0.4623, -0.1227, -0.181, 0.8593 },
			{ 0.4232, 0.298, -2.608, 0.158, -0.4395, -0.1398, -0.1838, 0.8681 },
			{ 0.4315, 0.51, -2.214, 0.158, -0.4115, -0.1515, -0.1789, 0.8808 },
			{ 0.4398, 0.645, -1.824, 0.146, -0.3798, -0.1542, -0.1642, 0.8972 },
			{ 0.4481, 0.669, -1.456, 0.115, -0.3457, -0.1433, -0.1385, 0.9169 },
			{ 0.4564, 0.634, -1.186, 0.08, -0.313, -0.1244, -0.1158, 0.9344 },
			{ 0.4647, 0.591, -1.05, 0.048, -0.2862, -0.1041, -0.1007, 0.9472 },
			{ 0.473, 0.547, -0.944, 0.02, -0.2582, -0.084, -0.0924, 0.958 },
			{ 0.4979, 0.439, -0.703, -0.036, -0.1829, -0.0385, -0.0743, 0.9796 },
			{ 0.5145, 0.365, -0.559, -0.073, -0.1265, -0.0037, -0.0607, 0.9901 },
			{ 0.5311, 0.277, -0.42, -0.099, -0.0645, 0.0264, -0.0515, 0.9962 },
			{ 0.5394, 0.234, -0.353, -0.1, -0.0388, 0.0333, -0.0453, 0.9977 },
			{ 0.556, 0.157, -0.237, -0.083, -0.0056, 0.0295, -0.0273, 0.9992 },
			{ 0.5809, 0.073, -0.112, -0.046, 0.0151, 0.0135, -0.0039, 0.9998 },
			{ 0.6057, 0.033, -0.051, -0.024, 0.0162, 0.0048, 0.005, 0.9998 },
			{ 0.6638, 0.005, -0.008, -0.004, 0.0036, 0.0004, 0.0014, 1 },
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
	-- COUP 2 : coupe franche ; la pointe surgit en bas à gauche, le poing pousse droit devant (0,13), reste planté (0,25), sort en bas à droite (0,37) ;
	-- la pointe revient la première, par le bas.
	coupBlackthorn2 = {
		fondu = 0.001,
		brasFin = { 0.56, 0.76 }, brasStable = true,
		sons = { { 0.05, "blackthornSwish2", 1, 1 } },
		pieces = {
			PlaceX = { { 0, 0, "lin" }, { 0.1328, 0, "lin" }, { 0.1743, 0, "lin" }, { 0.2987, 0, "lin" }, { 0.307, -0.007, "lin" }, { 0.3734, 0, "lin" }, { 0.556, 0, "lin" }, { 0.5643, 0.009, "lin" }, { 0.5726, 0, "lin" }, { 0.78, 0 } },
			PlaceY = { { 0, -0.017, "lin" }, { 0.3734, -0.014, "lin" }, { 0.4398, 0, "lin" }, { 0.78, 0 } },
			PlaceZ = { { 0, -0.32, "lin" }, { 0.3568, -0.32, "lin" }, { 0.3651, -0.313, "lin" }, { 0.3734, -0.279, "lin" }, { 0.39, -0.16, "lin" }, { 0.4066, -0.041, "lin" }, { 0.4149, -0.007, "lin" }, { 0.5062, 0, "lin" }, { 0.6223, -0.004, "lin" }, { 0.78, 0 } },
			Couche = { { 0, 0, "lin" }, { 0.1328, 0, "lin" }, { 0.78, 0 } },
			Penche = { { 0, 0, "lin" }, { 0.6389, 0.3, "lin" }, { 0.78, 0 } },
			Tour = { { 0, 0, "lin" }, { 0.78, 0 } },
		},
		piste = piste({
			{ 0, -7.912, -2.637, 0.585, 0.5869, -0.3005, 0.5278, 0.5354 },
			{ 0.0083, -7.774, -2.463, 0.586, 0.5885, -0.3071, 0.5257, 0.532 },
			{ 0.0166, -7.429, -2.03, 0.589, 0.5924, -0.3251, 0.52, 0.5224 },
			{ 0.0332, -6.539, -0.914, 0.59, 0.6023, -0.3819, 0.5019, 0.4893 },
			{ 0.0415, -6.2, -0.487, 0.587, 0.6055, -0.4085, 0.4933, 0.4723 },
			{ 0.0498, -6.061, -0.312, 0.585, 0.6067, -0.4203, 0.4895, 0.4645 },
			{ 0.0581, -6.022, -0.309, 0.585, 0.6057, -0.421, 0.4911, 0.4635 },
			{ 0.0664, -5.915, -0.303, 0.584, 0.6039, -0.4239, 0.4947, 0.4593 },
			{ 0.0747, -5.444, -0.109, 0.563, 0.6012, -0.4333, 0.4729, 0.4767 },
			{ 0.083, -4.919, 0.088, 0.54, 0.5983, -0.4464, 0.4501, 0.4901 },
			{ 0.0996, -3.776, 0.516, 0.481, 0.5888, -0.4959, 0.4158, 0.4842 },
			{ 0.1079, -3.323, 0.673, 0.448, 0.5835, -0.5222, 0.4096, 0.4679 },
			{ 0.1162, -2.92, 0.825, 0.413, 0.5773, -0.5472, 0.4046, 0.4512 },
			{ 0.1245, -2.678, 0.916, 0.382, 0.5714, -0.5649, 0.4003, 0.4406 },
			{ 0.1328, -2.516, 1.002, 0.354, 0.5664, -0.5756, 0.3953, 0.4377 },
			{ 0.1494, -2.439, 1.057, 0.311, 0.561, -0.5862, 0.3887, 0.4365 },
			{ 0.166, -2.447, 1.042, 0.277, 0.5612, -0.5876, 0.3906, 0.4327 },
			{ 0.1991, -2.481, 0.952, 0.219, 0.5661, -0.5831, 0.4027, 0.4211 },
			{ 0.224, -2.459, 0.912, 0.167, 0.5667, -0.587, 0.4085, 0.4091 },
			{ 0.2406, -2.419, 0.893, 0.139, 0.5714, -0.5812, 0.4201, 0.3991 },
			{ 0.2489, -2.381, 0.886, 0.131, 0.5746, -0.5763, 0.4263, 0.395 },
			{ 0.2655, -2.251, 0.879, 0.125, 0.5789, -0.57, 0.4321, 0.3915 },
			{ 0.2821, -2.078, 0.881, 0.131, 0.575, -0.5658, 0.4373, 0.3975 },
			{ 0.2904, -2.02, 0.877, 0.139, 0.5716, -0.5619, 0.4393, 0.4056 },
			{ 0.2987, -1.996, 0.862, 0.151, 0.568, -0.5555, 0.4411, 0.4174 },
			{ 0.3153, -1.998, 0.797, 0.179, 0.5582, -0.5377, 0.4465, 0.4471 },
			{ 0.3236, -1.979, 0.732, 0.196, 0.5505, -0.5258, 0.4548, 0.4622 },
			{ 0.3319, -1.938, 0.653, 0.213, 0.5413, -0.5134, 0.4659, 0.4758 },
			{ 0.3402, -1.829, 0.532, 0.23, 0.5277, -0.4979, 0.4877, 0.4855 },
			{ 0.3485, -1.667, 0.39, 0.245, 0.5093, -0.4833, 0.5167, 0.49 },
			{ 0.3568, -1.429, 0.213, 0.255, 0.4822, -0.4691, 0.5576, 0.4863 },
			{ 0.3651, -1.162, -0.08, 0.254, 0.4382, -0.4505, 0.6133, 0.4784 },
			{ 0.3734, -0.986, -0.765, 0.236, 0.378, -0.4009, 0.6798, 0.4841 },
			{ 0.3817, -0.904, -1.654, 0.21, 0.3303, -0.3383, 0.7382, 0.4811 },
			{ 0.39, -0.922, -2.464, 0.22, 0.3406, -0.2838, 0.7785, 0.4443 },
			{ 0.3983, -0.908, -2.996, 0.244, 0.3907, -0.2466, 0.8052, 0.3717 },
			{ 0.4066, -0.783, -3.246, 0.241, 0.4464, -0.2224, 0.8227, 0.2728 },
			{ 0.4149, -0.623, -3.505, 0.206, 0.4952, -0.1954, 0.8291, 0.1707 },
			{ 0.4232, -0.45, -3.751, 0.152, 0.5336, -0.1683, 0.8253, 0.0762 },
			{ 0.4315, -0.255, -3.996, 0.082, -0.5664, 0.1384, -0.8122, 0.0189 },
			{ 0.4398, -0.034, -4.239, -0.001, -0.5924, 0.1065, -0.7902, 0.1158 },
			{ 0.4481, 0.203, -4.467, -0.093, -0.6119, 0.0724, -0.7586, 0.2117 },
			{ 0.4564, 0.448, -4.669, -0.185, -0.624, 0.0374, -0.7186, 0.3046 },
			{ 0.4647, 0.695, -4.84, -0.277, -0.6267, 0.0029, -0.6693, 0.3991 },
			{ 0.473, 0.932, -4.966, -0.359, -0.6197, -0.0293, -0.6105, 0.4923 },
			{ 0.4813, 1.146, -5.03, -0.421, -0.6044, -0.0576, -0.5441, 0.5791 },
			{ 0.4896, 1.322, -4.82, -0.454, -0.5766, -0.0799, -0.4738, 0.6608 },
			{ 0.4979, 1.444, -4.305, -0.451, -0.5352, -0.0972, -0.4046, 0.7351 },
			{ 0.5062, 1.452, -3.573, -0.415, -0.4785, -0.1069, -0.3449, 0.8004 },
			{ 0.5145, 1.3, -2.708, -0.357, -0.4029, -0.1034, -0.2989, 0.8589 },
			{ 0.5228, 1.076, -1.898, -0.289, -0.3216, -0.0873, -0.2635, 0.9053 },
			{ 0.5311, 0.872, -1.32, -0.218, -0.2553, -0.0645, -0.2338, 0.936 },
			{ 0.5394, 0.728, -1.054, -0.154, -0.2191, -0.0405, -0.2081, 0.9524 },
			{ 0.5477, 0.625, -0.884, -0.107, -0.1967, -0.0177, -0.1846, 0.9628 },
			{ 0.556, 0.524, -0.739, -0.072, -0.1756, 0.0007, -0.1621, 0.971 },
			{ 0.5726, 0.335, -0.505, -0.027, -0.1342, 0.0253, -0.1211, 0.9832 },
			{ 0.5891, 0.204, -0.35, -0.01, -0.0944, 0.034, -0.0868, 0.9912 },
			{ 0.6057, 0.124, -0.248, -0.004, -0.0604, 0.0335, -0.0594, 0.9958 },
			{ 0.6306, 0.058, -0.149, -0.005, -0.0242, 0.0252, -0.0297, 0.9989 },
			{ 0.6638, 0.017, -0.059, -0.005, -0.0046, 0.0109, -0.009, 0.9999 },
			{ 0.697, 0, 0, 0 },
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
	-- COUPE (après un kill) : le même passage que le coup 1, puis le couteau remonte manche en l'air, la paume se retourne et la lame jaillit (0,49).
	coupeBlackthorn = {
		fondu = 0.001,
		brasFin = { 0.24, 0.31 }, brasStable = true,
		sons = { { 0.03, "blackthornSwish1", 1, 1 }, { 0.34, "blackthornCoupe", 1, 1 } },
		pieces = {
			PlaceX = { { 0, 0, "lin" }, { 0.2417, 0, "lin" }, { 0.25, -0.015, "lin" }, { 0.2583, -0.052, "lin" }, { 0.2667, -0.108, "lin" }, { 0.2833, -0.247, "lin" }, { 0.2917, -0.304, "lin" }, { 0.3, -0.338, "lin" }, { 0.3083, -0.349, "lin" }, { 0.3167, -0.342, "lin" }, { 0.325, -0.31, "lin" }, { 0.3333, -0.243, "lin" }, { 0.3667, 0.098, "lin" }, { 0.375, 0.16, "lin" }, { 0.3833, 0.192, "lin" }, { 0.4, 0.166, "lin" }, { 0.4333, 0.162, "lin" }, { 0.45, 0.165, "lin" }, { 0.4667, 0.141, "lin" }, { 0.5, 0.051, "lin" }, { 0.5167, 0.05, "lin" }, { 0.55, 0.189, "lin" }, { 0.5667, 0.217, "lin" }, { 0.5833, 0.217, "lin" }, { 0.6417, 0.148, "lin" }, { 0.6583, 0.122, "lin" }, { 0.6833, 0.087, "lin" }, { 0.7167, 0.023, "lin" }, { 0.7583, 0.002, "lin" }, { 0.8, 0 } },
			PlaceY = { { 0, 0, "lin" }, { 0.2417, -0.001, "lin" }, { 0.25, -0.033, "lin" }, { 0.2583, -0.103, "lin" }, { 0.2833, -0.403, "lin" }, { 0.2917, -0.487, "lin" }, { 0.3, -0.554, "lin" }, { 0.3083, -0.604, "lin" }, { 0.325, -0.668, "lin" }, { 0.3417, -0.708, "lin" }, { 0.35, -0.706, "lin" }, { 0.3583, -0.687, "lin" }, { 0.375, -0.577, "lin" }, { 0.3833, -0.512, "lin" }, { 0.4, -0.359, "lin" }, { 0.4083, -0.292, "lin" }, { 0.4167, -0.24, "lin" }, { 0.425, -0.163, "lin" }, { 0.45, 0.043, "lin" }, { 0.4667, 0.131, "lin" }, { 0.475, 0.142, "lin" }, { 0.4917, 0.124, "lin" }, { 0.5, 0.095, "lin" }, { 0.5083, 0.043, "lin" }, { 0.5333, -0.158, "lin" }, { 0.55, -0.228, "lin" }, { 0.5583, -0.233, "lin" }, { 0.5833, -0.189, "lin" }, { 0.6083, -0.128, "lin" }, { 0.6583, -0.04, "lin" }, { 0.7, 0.004, "lin" }, { 0.725, 0.004, "lin" }, { 0.7333, -0.008, "lin" }, { 0.8, 0 } },
			PlaceZ = { { 0, 0, "lin" }, { 0.0917, 0, "lin" }, { 0.1, 0.007, "lin" }, { 0.1083, 0, "lin" }, { 0.1167, 0.008, "lin" }, { 0.15, 0, "lin" }, { 0.2417, 0, "lin" }, { 0.2583, 0.015, "lin" }, { 0.2667, 0.012, "lin" }, { 0.275, -0.013, "lin" }, { 0.2833, -0.06, "lin" }, { 0.3, -0.186, "lin" }, { 0.3083, -0.239, "lin" }, { 0.3417, -0.374, "lin" }, { 0.3667, -0.523, "lin" }, { 0.375, -0.563, "lin" }, { 0.3833, -0.59, "lin" }, { 0.4167, -0.618, "lin" }, { 0.4333, -0.616, "lin" }, { 0.45, -0.58, "lin" }, { 0.4667, -0.482, "lin" }, { 0.475, -0.415, "lin" }, { 0.4917, -0.246, "lin" }, { 0.5, -0.154, "lin" }, { 0.5167, -0.003, "lin" }, { 0.5333, 0.055, "lin" }, { 0.5583, 0.061, "lin" }, { 0.5833, 0.049, "lin" }, { 0.5917, 0.036, "lin" }, { 0.6333, 0.025, "lin" }, { 0.65, 0.01, "lin" }, { 0.675, 0.028, "lin" }, { 0.7167, 0.023, "lin" }, { 0.7667, -0.002, "lin" }, { 0.8, 0 } },
			Couche = { { 0, 0, "lin" }, { 0.2417, -0.1, "lin" }, { 0.25, -2.1, "lin" }, { 0.2583, -7, "lin" }, { 0.2667, -14.6, "lin" }, { 0.275, -24.5, "lin" }, { 0.2917, -48.1, "lin" }, { 0.3, -60, "lin" }, { 0.3083, -70.4, "lin" }, { 0.3167, -78.5, "lin" }, { 0.325, -83.2, "lin" }, { 0.3333, -84, "lin" }, { 0.3583, -82.8, "lin" }, { 0.375, -78.7, "lin" }, { 0.3917, -73.4, "lin" }, { 0.4083, -69.7, "lin" }, { 0.425, -68.8, "lin" }, { 0.4417, -69.4, "lin" }, { 0.4583, -73.6, "lin" }, { 0.475, -79.2, "lin" }, { 0.4833, -80.9, "lin" }, { 0.4917, -80.9, "lin" }, { 0.5, -79, "lin" }, { 0.5083, -75.5, "lin" }, { 0.5167, -68.5, "lin" }, { 0.525, -63.2, "lin" }, { 0.5333, -58.8, "lin" }, { 0.5417, -56.7, "lin" }, { 0.5583, -54.8, "lin" }, { 0.5667, -52.3, "lin" }, { 0.5917, -38.3, "lin" }, { 0.6083, -31.1, "lin" }, { 0.6333, -23.6, "lin" }, { 0.6583, -16.4, "lin" }, { 0.675, -11.2, "lin" }, { 0.7167, -2.6, "lin" }, { 0.7333, -0.7, "lin" }, { 0.7667, 0, "lin" }, { 0.8, 0 } },
			Penche = { { 0, 0, "lin" }, { 0.2417, 0, "lin" }, { 0.2667, 2, "lin" }, { 0.275, 1.5, "lin" }, { 0.3, -3.1, "lin" }, { 0.325, -3.8, "lin" }, { 0.3333, -5.2, "lin" }, { 0.35, -10.1, "lin" }, { 0.3667, -16.7, "lin" }, { 0.375, -19.1, "lin" }, { 0.3833, -20, "lin" }, { 0.3917, -19.6, "lin" }, { 0.4083, -17.1, "lin" }, { 0.425, -18, "lin" }, { 0.4417, -21.6, "lin" }, { 0.4667, -24.8, "lin" }, { 0.475, -26.8, "lin" }, { 0.4833, -30.3, "lin" }, { 0.4917, -34.7, "lin" }, { 0.5083, -46, "lin" }, { 0.5167, -50.8, "lin" }, { 0.525, -53.2, "lin" }, { 0.5333, -54.5, "lin" }, { 0.5667, -56.8, "lin" }, { 0.575, -55.1, "lin" }, { 0.5833, -51.6, "lin" }, { 0.6083, -35.1, "lin" }, { 0.6167, -31.6, "lin" }, { 0.6333, -27.6, "lin" }, { 0.6583, -23.3, "lin" }, { 0.6917, -13.2, "lin" }, { 0.7333, -3.7, "lin" }, { 0.75, -0.9, "lin" }, { 0.775, 0.1, "lin" }, { 0.8, 0 } },
			Tour = { { 0, -360, "lin" }, { 0.2417, -359.9, "lin" }, { 0.25, -357.6, "lin" }, { 0.2583, -352.6, "lin" }, { 0.275, -339.2, "lin" }, { 0.2833, -333.1, "lin" }, { 0.2917, -328.6, "lin" }, { 0.3, -325.6, "lin" }, { 0.3167, -322.1, "lin" }, { 0.325, -315, "lin" }, { 0.35, -281.1, "lin" }, { 0.375, -244.7, "lin" }, { 0.3833, -233.4, "lin" }, { 0.3917, -224, "lin" }, { 0.4083, -206.7, "lin" }, { 0.4417, -176.7, "lin" }, { 0.4583, -160.5, "lin" }, { 0.4917, -129.3, "lin" }, { 0.5, -119.3, "lin" }, { 0.5083, -107.8, "lin" }, { 0.5167, -93, "lin" }, { 0.525, -82.5, "lin" }, { 0.5333, -73.3, "lin" }, { 0.5417, -68.4, "lin" }, { 0.5583, -60.4, "lin" }, { 0.5667, -55, "lin" }, { 0.5833, -41.7, "lin" }, { 0.5917, -36.6, "lin" }, { 0.6083, -29.1, "lin" }, { 0.6667, -6.8, "lin" }, { 0.6833, -1.9, "lin" }, { 0.7083, 2.1, "lin" }, { 0.725, 2.6, "lin" }, { 0.7583, 0.2, "lin" }, { 0.8, 0 } },
		},
		piste = piste({
			{ 0, 6.264, 4.126, 0.616, -0.0341, -0.4676, -0.0996, 0.8776 },
			{ 0.0083, 5.803, 3.91, 0.606, -0.043, -0.4572, -0.0972, 0.883 },
			{ 0.0167, 4.798, 3.441, 0.579, -0.066, -0.4293, -0.0907, 0.8962 },
			{ 0.025, 3.813, 2.979, 0.54, -0.0948, -0.3922, -0.0821, 0.9113 },
			{ 0.0333, 3.394, 2.782, 0.517, -0.1095, -0.3725, -0.0775, 0.9183 },
			{ 0.0417, 2.968, 2.665, 0.455, -0.1076, -0.3578, -0.0778, 0.9243 },
			{ 0.05, 2.43, 2.516, 0.377, -0.106, -0.3373, -0.0779, 0.9322 },
			{ 0.0583, 1.818, 2.339, 0.287, -0.1042, -0.3084, -0.0789, 0.9422 },
			{ 0.0667, 1.148, 2.14, 0.187, -0.1036, -0.2708, -0.0803, 0.9537 },
			{ 0.075, 0.514, 1.948, 0.088, -0.1027, -0.2334, -0.0817, 0.9635 },
			{ 0.0917, -0.581, 1.594, -0.079, -0.0968, -0.1715, -0.0851, 0.9767 },
			{ 0.1083, -1.499, 1.278, -0.21, -0.1037, -0.1083, -0.0773, 0.9857 },
			{ 0.125, -2.541, 0.869, -0.3, -0.1386, -0.0337, -0.0536, 0.9883 },
			{ 0.1333, -3.181, 0.585, -0.328, -0.1677, 0.0102, -0.035, 0.9852 },
			{ 0.1417, -3.846, 0.285, -0.347, -0.1967, 0.0519, -0.0151, 0.979 },
			{ 0.15, -4.441, 0.018, -0.339, -0.2274, 0.0933, 0.0012, 0.9693 },
			{ 0.1583, -5.082, -0.268, -0.326, -0.2586, 0.1364, 0.0177, 0.9561 },
			{ 0.1667, -5.71, -0.472, -0.311, -0.2857, 0.1978, 0.0207, 0.9375 },
			{ 0.175, -6.373, -0.669, -0.285, -0.3082, 0.2598, 0.0194, 0.9149 },
			{ 0.1833, -7.032, -0.847, -0.243, -0.3192, 0.3221, 0.0034, 0.8913 },
			{ 0.1917, -7.612, -1.018, -0.175, -0.3193, 0.365, -0.0191, 0.8743 },
			{ 0.2, -8.079, -1.181, -0.09, -0.3111, 0.3921, -0.047, 0.8644 },
			{ 0.2083, -8.331, -1.457, 0.007, -0.3072, 0.3883, -0.0686, 0.8661 },
			{ 0.2167, -8.385, -1.904, 0.101, -0.3205, 0.3744, -0.0811, 0.8663 },
			{ 0.225, -8.238, -2.396, 0.183, -0.3449, 0.3531, -0.0849, 0.8655 },
			{ 0.2333, -7.986, -2.858, 0.242, -0.3726, 0.33, -0.0844, 0.8632 },
			{ 0.2417, -7.73, -3.218, 0.277, -0.3941, 0.3084, -0.0845, 0.8617 },
			{ 0.25, -7.216, -3.332, 0.306, -0.3915, 0.291, -0.089, 0.8684 },
			{ 0.2583, -6.405, -3.261, 0.338, -0.3649, 0.2772, -0.0981, 0.8834 },
			{ 0.2667, -5.407, -3.154, 0.38, -0.324, 0.2647, -0.1092, 0.9017 },
			{ 0.275, -4.316, -3.016, 0.431, -0.2719, 0.2547, -0.1212, 0.9201 },
			{ 0.2833, -3.221, -2.853, 0.488, -0.2121, 0.248, -0.1328, 0.9359 },
			{ 0.2917, -2.202, -2.676, 0.547, -0.1487, 0.245, -0.1429, 0.9473 },
			{ 0.3, -1.325, -2.498, 0.603, -0.0864, 0.2457, -0.151, 0.9536 },
			{ 0.3083, -0.636, -2.334, 0.652, -0.0304, 0.2493, -0.1566, 0.9552 },
			{ 0.3167, -0.167, -2.203, 0.69, 0.0137, 0.2543, -0.1598, 0.9537 },
			{ 0.325, 0.06, -2.064, 0.706, 0.0367, 0.2589, -0.1618, 0.9515 },
			{ 0.3333, 0.072, -1.894, 0.698, 0.034, 0.2601, -0.1635, 0.951 },
			{ 0.3417, 0.045, -1.648, 0.689, 0.0224, 0.2597, -0.1653, 0.9512 },
			{ 0.35, 0.021, -1.332, 0.687, 0.0081, 0.2581, -0.167, 0.9516 },
			{ 0.3667, -0.016, -0.633, 0.716, -0.0269, 0.2475, -0.1666, 0.9541 },
			{ 0.375, -0.034, -0.343, 0.749, -0.039, 0.2392, -0.1633, 0.9563 },
			{ 0.3833, -0.055, -0.142, 0.791, -0.0433, 0.2306, -0.1585, 0.9591 },
			{ 0.3917, -0.079, -0.035, 0.838, -0.0412, 0.224, -0.1538, 0.9615 },
			{ 0.4, -0.107, 0.004, 0.881, -0.0352, 0.2191, -0.1495, 0.9635 },
			{ 0.4167, -0.175, 0.023, 0.932, -0.0304, 0.2134, -0.1449, 0.9657 },
			{ 0.4333, -0.259, 0.058, 0.923, -0.0417, 0.2118, -0.146, 0.9655 },
			{ 0.45, -0.373, 0.088, 0.885, -0.0556, 0.216, -0.1513, 0.963 },
			{ 0.4667, -0.533, 0.08, 0.865, -0.0679, 0.2274, -0.161, 0.958 },
			{ 0.475, -0.621, 0.069, 0.87, -0.0787, 0.2321, -0.1661, 0.9552 },
			{ 0.4917, -0.772, 0.035, 0.915, -0.1192, 0.2232, -0.1678, 0.9528 },
			{ 0.5, -0.823, 0.006, 0.943, -0.1448, 0.2072, -0.1621, 0.9539 },
			{ 0.5167, -0.883, -0.092, 0.977, -0.1836, 0.1626, -0.1402, 0.9593 },
			{ 0.5333, -0.919, -0.219, 0.989, -0.1936, 0.1364, -0.1249, 0.9635 },
			{ 0.55, -0.96, -0.317, 0.984, -0.1971, 0.1286, -0.1204, 0.9644 },
			{ 0.5583, -0.974, -0.344, 0.964, -0.2, 0.1251, -0.1187, 0.9645 },
			{ 0.5667, -0.975, -0.361, 0.931, -0.1999, 0.1204, -0.1156, 0.9655 },
			{ 0.575, -0.955, -0.377, 0.888, -0.1917, 0.1154, -0.1108, 0.9683 },
			{ 0.5833, -0.912, -0.393, 0.839, -0.1767, 0.1107, -0.105, 0.9724 },
			{ 0.6, -0.764, -0.426, 0.735, -0.1319, 0.1019, -0.0909, 0.9818 },
			{ 0.6167, -0.581, -0.445, 0.631, -0.0995, 0.0895, -0.0769, 0.988 },
			{ 0.6417, -0.339, -0.454, 0.472, -0.0822, 0.0707, -0.0614, 0.9922 },
			{ 0.6667, -0.115, -0.407, 0.303, -0.067, 0.0478, -0.0436, 0.9957 },
			{ 0.6833, 0.007, -0.359, 0.195, -0.0507, 0.0333, -0.0311, 0.9977 },
			{ 0.7, 0.076, -0.309, 0.094, -0.0362, 0.0216, -0.0208, 0.9989 },
			{ 0.7083, 0.09, -0.27, 0.048, -0.0305, 0.0159, -0.0161, 0.9993 },
			{ 0.725, 0.073, -0.153, -0.017, -0.0186, 0.0063, -0.0076, 0.9998 },
			{ 0.7417, 0.032, -0.055, -0.024, -0.0078, 0.0014, -0.0024, 1 },
			{ 0.7583, 0.006, -0.01, -0.006, -0.0013, 0.0001, -0.0003, 1 },
			{ 0.8, 0, 0, 0 },
		}),
		pisteG = piste({
			{ 0, 0, 0, 0 },
			{ 0.03, 0, -2.35, 0 },
			{ 0.46, 0, -2.35, 0 },
			{ 0.52, 0, -1.3, 0 },
			{ 0.58, 0, -0.55, 0 },
			{ 0.64, 0, -0.15, 0 },
			{ 0.7, 0, 0, 0 },
			{ 0.8, 0, 0, 0 },
		}),
	},
}

return M
