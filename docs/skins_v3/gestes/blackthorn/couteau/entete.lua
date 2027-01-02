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
--@SONS@
}
-- signature par-dessus le son de kill commun des couteaux : la meule, plus longue à chaque kill de la série
function M.sonKill(rang)
	return "blackthornKill" .. math.clamp(math.floor(tonumber(rang) or 1), 1, 5), 1, 1
end

-- parents d'abord. Les pivots sont à la prise (attribut AxePivot de l'outil)
--@ARTICULATIONS@

---------------------------------------------------------------------------
-- LA MEULE ET LA FORGE
---------------------------------------------------------------------------
local MEULE = { 0.24, 0.30, 0.37, 0.45, 0.55 } -- (s) le passage du point chaud, du talon à la pointe, selon la série
local DEBIT = { 46, 52, 58, 64, 72 } -- étincelles par seconde
local RETOUR_LAME = 0.46 -- (s depuis le clic) pendant un coup ou la coupe, la meule attend que la lame soit revenue
local FORGE = { monte = 0.12, tient = 0.50, descend = 0.38, force = 8, sombre = 0.4 } -- à 5 kills : le biseau rougit (1,0 s en tout)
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
--@POINTS@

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

