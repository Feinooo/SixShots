--[[
	SIX SHOTS — LES GESTES DU « SWITCHBACK » (couteau papillon, id Switchback, 2027-01-02). ModuleScript « AnimsSwitchback » dans
	ReplicatedStorage, lu par Couteaux (fiche M.FICHES.Switchback). Mode d'emploi : docs/couteaux/AJOUTER_UN_COUTEAU.md.

	FICHIER ÉCRIT PAR UN SCRIPT : blender/skins_v2/switchback/gestes/gestes.py (les gestes : choregraphie.py ; cette tête : entete.lua).
	La sortie, l'inspection et les deux coups sont RELEVÉS image par image sur la vidéo du user (dossier releve/) : ne pas retoucher les
	nombres ici. Pour changer quelque chose : choregraphie.py, puis gestes.py, simuler.py, controler.py.

	Pièces : le manche TENU (Corps_MancheB) est fixe dans la main ; la lame tourne autour de lui (Lame), le manche LIBRE (Corps_MancheA)
	tourne autour de la lame (MancheA) : 0 = ouvert, 180 = fermé. + = sens inverse des aiguilles d'une montre à l'écran.
	Ecart, Hausse, Avance ne portent pas de figure : elles posent le couteau contre la paume (notre poing est un bloc sans doigts) pour que
	rien ne le traverse ; la main bouge d'autant dans `droite`, le couteau ne bouge pas à l'écran.
	Tout finit à 0 et la main finit au repos : une inspection se relance ou se coupe à n'importe quelle image.

	LES ARCS D'ARGENT (M.offsets) : pendant un flip rapide, une fine courbe suit le bout de la lame et le bout du manche libre, et s'éteint en
	0,18 s. Un kill : l'éventail du coup, 1, 2, 3, 5 puis 7 traits avec la série. Jamais à moins de 40 px du réticule (à 1080p). Les pièces
	(11 faisceaux, une étincelle) sont faites une fois par vue, réutilisées, éteintes et jamais touchées hors des gestes.
]]
local M = {}
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local Color3 = require(ReplicatedStorage:WaitForChild("CouleursSkins")).pour(script) -- (couleurs à 10 Robux : voir CouleursSkins)

-- LES COULEURS
local ARC = Color3.fromRGB(214, 226, 232) -- les arcs d'argent
local ECLAT = Color3.fromRGB(240, 246, 248) -- l'étincelle du « clac »

M.SORTIE = "sortieSwitchback"
M.INSPECTIONS = { "inspectionSwitchback" }
M.ATTENTES = { "attenteSwitchbackA", "attenteSwitchbackB" }
M.COUPS = { "coupSwitchback1", "coupSwitchback2", "coupeSwitchback" }
M.SWISH = { "switchbackSwish1", "switchbackSwish2" }

-- SONS (audio/skins_v2/switchback/, volumes : SONS.md). L'id est celui du fichier nommé à droite : 0 tant qu'il n'est pas envoyé (gestes.py reprend les ids déjà
-- posés dans src/ReplicatedStorage/AnimsSwitchback.lua). Un son par geste, chocs compris, aux instants de contacts.json
M.SONS = {
	switchbackSortie = { id = "rbxassetid://0", volume = 0.89, fondu = 0 }, -- KS_Sortie.wav
	switchbackInspect = { id = "rbxassetid://0", volume = 0.73, fondu = 0 }, -- KS_Inspect.wav
	switchbackAttenteA = { id = "rbxassetid://0", volume = 0.26, fondu = 0 }, -- KS_Attente_A.wav
	switchbackAttenteB = { id = "rbxassetid://0", volume = 0.23, fondu = 0 }, -- KS_Attente_B.wav
	switchbackSwish1 = { id = "rbxassetid://0", volume = 0.74, fondu = 0 }, -- KS_Swish_1.wav (coup 1, à 0,065 s)
	switchbackSwish2 = { id = "rbxassetid://0", volume = 0.78, fondu = 0 }, -- KS_Swish_2.wav (coup 2, à 0,060 s)
	switchbackKill1 = { id = "rbxassetid://0", volume = 0.85, fondu = 0 }, -- KS_Kill_1.wav
	switchbackKill2 = { id = "rbxassetid://0", volume = 0.85, fondu = 0 }, -- KS_Kill_2.wav
	switchbackKill3 = { id = "rbxassetid://0", volume = 0.85, fondu = 0 }, -- KS_Kill_3.wav
	switchbackKill4 = { id = "rbxassetid://0", volume = 0.85, fondu = 0 }, -- KS_Kill_4.wav
	switchbackKill5 = { id = "rbxassetid://0", volume = 0.85, fondu = 0 }, -- KS_Kill_5.wav
}
-- signature par-dessus le son de kill commun des couteaux : un trait de plus à chaque kill de la série, l'éventail entier au 5e
function M.sonKill(rang)
	local n = math.clamp(math.floor(tonumber(rang) or 1), 1, 5)
	return "switchbackKill" .. n, 1, 1
end

-- parents d'abord. Axes = attributs de l'outil (Marqueur_AxeLame, Marqueur_AxeMancheA du modèle)
M.ARTICULATIONS = {
	{ nom = "Ecart", type = "glisse", direction = Vector3.xAxis, pieces = {} },
	{ nom = "Hausse", parent = "Ecart", type = "glisse", direction = Vector3.yAxis, pieces = {} },
	{ nom = "Avance", parent = "Hausse", type = "glisse", direction = -Vector3.zAxis, pieces = { "Corps_MancheB", "Corps_VisB" } },
	{ nom = "Lame", parent = "Avance", type = "pivot", direction = Vector3.xAxis, pieces = { "Teinte_Lame", "Corps_Goujon" } },
	{ nom = "MancheA", parent = "Lame", type = "pivot", direction = Vector3.xAxis, pieces = { "Corps_MancheA", "Corps_VisA" } },
}

---------------------------------------------------------------------------
-- LES ARCS D'ARGENT
---------------------------------------------------------------------------
local POINTE, BOUT = Vector3.new(@POINTE@), Vector3.new(@BOUT@) -- la pointe ; le bout du manche libre (repère de l'outil, couteau ouvert)
local AXE_LAME, AXE_MANCHE = Vector3.new(@AXE_LAME@), Vector3.new(@AXE_MANCHE@) -- (si le modèle n'a pas les attributs)
local FENETRE, PLUS = 0.085, 0.011 -- (s) ce que l'arc garde du passé, et un peu plus à chaque kill de la série
local EXTINCTION = 0.18 -- (s)
local VITE = { 13, 24 } -- studs par seconde du bout (par rapport au manche tenu) : invisible en dessous du premier, entier au second
local VITE_COUP = { 22, 42 } -- pendant un coup : par rapport à l'œil
local FORCE, FORCE_COUP = 0.85, 0.5
local RETICULE = { 60, 130 } -- px à 1080p : rien plus près que le premier, entier au-delà du second
local FIN, GROS = 0.0045, 0.0135 -- largeur de la queue et de la tête (studs avant l'échelle de la vue)
local TRAITS = { 1, 2, 3, 5, 7 } -- au kill, selon la série
local LONGUEUR = { 0.55, 0.66, 0.78, 0.90, 1 }
local PREMIER, SUIVANT, TENUE = 0.110, { 0, 0.050, 0.045, 0.038, 0.032 }, 0.05 -- (s après le kill : les instants de KS_Kill_1 à 5)
-- L'ÉVENTAIL : le vrai balayage de la lame pendant le coup 1 et le coup 2, 7 points du couteau, de la lame vers le manche (4 points de contrôle, repère caméra)
local EVENTAIL = {
@EVENTAIL@
}

local PALIERS = 8 -- (les transparences sont faites une fois : 8 niveaux)
local VOILES = { {}, {}, {} } -- 1 : moitié ancienne d'un arc ; 2 : moitié récente ; 3 : trait d'éventail
for k = 0, PALIERS do
	local a = k / PALIERS
	local function suite(...)
		local c = {}
		for _, x in ipairs({ ... }) do table.insert(c, NumberSequenceKeypoint.new(x[1], 1 - x[2] * a)) end
		return NumberSequence.new(c)
	end
	VOILES[1][k] = suite({ 0, 0 }, { 0.5, 0.14 }, { 1, 0.42 })
	VOILES[2][k] = suite({ 0, 0.42 }, { 0.7, 0.85 }, { 1, 0.92 })
	VOILES[3][k] = suite({ 0, 0 }, { 0.35, 0.45 }, { 0.8, 0.9 }, { 1, 0 })
end
local function marche(x, a, b)
	local u = math.clamp((x - a) / (b - a), 0, 1)
	return u * u * (3 - 2 * u)
end
local function fabriquer(vue, ech)
	local p = Instance.new("Part")
	p.Name = "KS_Arcs"
	p.Size = Vector3.new(0.05, 0.05, 0.05)
	p.Transparency = 1
	p.Anchored = true
	p.CanCollide, p.CanQuery, p.CanTouch, p.CastShadow = false, false, false, false
	p.CFrame = CFrame.new(0, -500, 0)
	local faisceaux = {}
	for i = 1, 11 do -- 1 à 4 : les deux arcs (deux moitiés chacun) ; 5 à 11 : l'éventail
		local a, b, f = Instance.new("Attachment"), Instance.new("Attachment"), Instance.new("Beam")
		f.Name = "KS_Arc"
		f.Enabled = false
		f.Attachment0, f.Attachment1 = a, b
		f.Color = ColorSequence.new(ARC)
		f.LightEmission, f.LightInfluence = 0.35, 0.15
		f.FaceCamera = true
		f.Segments = 14
		f.Width0 = (i <= 4 and i % 2 == 0 and (FIN + GROS) / 2 or FIN) * ech
		f.Width1 = (i <= 4 and i % 2 == 1 and (FIN + GROS) / 2 or GROS) * ech
		f.Transparency = VOILES[1][0]
		a.Parent, b.Parent, f.Parent = p, p, p
		faisceaux[i] = { f = f, a = a, b = b, palier = 0 }
	end
	local ici = Instance.new("Attachment")
	local s = Instance.new("ParticleEmitter")
	s.Name = "KS_Eclat"
	s.Enabled = false
	s.Texture = "rbxasset://textures/particles/sparkles_main.dds"
	s.Color = ColorSequence.new(ECLAT)
	s.LightEmission, s.LightInfluence = 0.7, 0
	s.Lifetime = NumberRange.new(0.07, 0.15)
	s.Speed = NumberRange.new(0.9 * ech, 2.2 * ech)
	s.Drag = 4
	s.SpreadAngle = Vector2.new(180, 180)
	s.Size = NumberSequence.new({ NumberSequenceKeypoint.new(0, 0.085 * ech), NumberSequenceKeypoint.new(1, 0.01 * ech) })
	s.Transparency = NumberSequence.new({ NumberSequenceKeypoint.new(0, 0.1), NumberSequenceKeypoint.new(1, 1) })
	s.ZOffset = 0.1 * ech
	s.Parent, ici.Parent = ici, p
	p.Parent = vue.modele -- (part avec la vue)
	return { p = p, faisceaux = faisceaux, ici = ici, s = s }
end
local function preparer(info, vue, etat)
	local poignee, at = info.pieces.Handle, vue.attributs or {}
	local e = { serie = tonumber(etat.serie) or 0, poignee = poignee, h = {}, pistes = { { force = 0 }, { force = 0 } },
		lame = typeof(at.AxeLame) == "Vector3" and at.AxeLame or AXE_LAME, manche = typeof(at.AxeMancheA) == "Vector3" and at.AxeMancheA or AXE_MANCHE }
	info.arcs = e
	if poignee and vue.modele then
		e.ech = poignee.p.Size.X / 0.25 -- (la poignée de l'outil fait 0,25 stud : l'échelle de la vue)
		e.pieces = fabriquer(vue, e.ech)
	end
	return e
end
-- une courbe (4 points de contrôle, repère caméra avant l'échelle) posée sur un faisceau ; force 0 : éteint
local function poser(x, voile, p0, p1, p2, p3, force, ech)
	local k = math.floor(force * PALIERS + 0.5)
	local d0, d1 = p1 - p0, p3 - p2
	if k <= 0 or d0.Magnitude < 1e-3 or d1.Magnitude < 1e-3 then
		if x.palier ~= 0 then
			x.palier, x.f.Enabled = 0, false
		end
		return
	end
	if x.palier ~= k then
		if x.palier == 0 then x.f.Enabled = true end
		x.palier, x.f.Transparency = k, VOILES[voile][k]
	end
	local function repere(o, d) -- (l'axe X du point d'attache donne la tangente)
		local h = math.abs(d.Unit.Y) > 0.9 and Vector3.xAxis or Vector3.yAxis
		local z = d:Cross(h).Unit
		return CFrame.fromMatrix(o * ech, d.Unit, z:Cross(d).Unit)
	end
	x.a.CFrame, x.b.CFrame = repere(p0, d0), repere(p3, d1)
	x.f.CurveSize0, x.f.CurveSize1 = d0.Magnitude * ech, d1.Magnitude * ech
end
local function bezier(p0, p1, p2, p3, u)
	local v = 1 - u
	return p0 * (v * v * v) + p1 * (3 * v * v * u) + p2 * (3 * v * u * u) + p3 * (u * u * u)
end
-- 0 tout près du réticule, 1 au large
local function loin(p0, p1, p2, p3, foc)
	local pire = 1e9
	for i = 0, 8 do
		local q = bezier(p0, p1, p2, p3, i / 8)
		if q.Z < -0.2 then pire = math.min(pire, math.sqrt(q.X * q.X + q.Y * q.Y) * foc / -q.Z) end
	end
	return marche(pire, RETICULE[1], RETICULE[2])
end
-- place et vitesse d'un bout à l'instant t, lues dans le passé récent (h : du plus vieux au plus récent)
local function lire(h, quoi, t)
	local n = #h
	if n < 2 then return nil end
	local i = 1
	while i < n - 1 and h[i + 1].t < t do i = i + 1 end
	local a, b = h[i], h[i + 1]
	local dt = math.max(1e-4, b.t - a.t)
	local v = (b[quoi] - a[quoi]) / dt
	local u = math.clamp((t - a.t) / dt, 0, 1)
	local av, ap = h[i - 1], h[i + 2]
	local va = av and (b[quoi] - av[quoi]) / math.max(1e-4, b.t - av.t) or v
	local vb = ap and (ap[quoi] - a[quoi]) / math.max(1e-4, ap.t - a.t) or v
	return a[quoi]:Lerp(b[quoi], u), va:Lerp(vb, u)
end
local function eteindre(e)
	if e.pieces then
		for _, x in ipairs(e.pieces.faisceaux) do
			if x.palier ~= 0 then x.palier, x.f.Enabled = 0, false end
		end
	end
	table.clear(e.h)
	e.pistes[1].force, e.pistes[2].force, e.eventail, e.vif, e.h0 = 0, 0, nil, false, nil
end
local function arcs(info, vue, etat, t, valeurs, source, def, tau)
	local e = info.arcs or preparer(info, vue, etat)
	-- le kill (Couteaux.kill ; ou la série qui monte sans lui)
	local rang = tonumber(etat.serie) or 0
	local kill = info.killRang or (rang > e.serie and t - (e.dernierKill or -9) > 1.5 and rang)
	e.serie, info.killRang = rang, nil
	if kill then e.dernierKill = t end
	if not e.pieces then return end
	local coup = etat.coupRef and (etat.coupNum or 1)
	if kill and coup and EVENTAIL[coup] then
		local n = math.clamp(math.floor(kill), 1, 5)
		e.eventail = { t = t, n = n, lignes = EVENTAIL[coup] }
	end
	if not source and not e.vif and not e.eventail then return end -- (au repos : rien, pas même une lecture)
	e.vif = true
	local camera, poignee = workspace.CurrentCamera, e.poignee.dernier
	if not camera or not poignee then return end
	local foc = 540 / math.tan(math.rad(camera.FieldOfView / 2))
	local X = e.pieces.faisceaux
	local pose = false

	-- où sont les bouts, maintenant ? (la place de la main est celle de l'image d'avant : on la prolonge d'une image ; les pièces, elles, sont exactes)
	local main = poignee
	if e.h0 and (poignee.Position - e.h0.Position).Magnitude < 1.2 then main = poignee * (e.h0:Inverse() * poignee) end
	e.h0 = poignee
	local dos = CFrame.new(valeurs.Ecart or 0, valeurs.Hausse or 0, -(valeurs.Avance or 0))
	local lame = CFrame.new(e.lame) * CFrame.Angles(math.rad(valeurs.Lame or 0), 0, 0) * CFrame.new(-e.lame)
	local manche = lame * CFrame.new(e.manche) * CFrame.Angles(math.rad(valeurs.MancheA or 0), 0, 0) * CFrame.new(-e.manche)
	local r1, r2 = lame * POINTE, manche * BOUT
	local h = e.h
	local avant = h[#h]
	if avant and t - avant.t > 0.1 then
		table.clear(h)
		avant = nil
	end
	local ici = { t = t, r1 = r1, r2 = r2, main * dos * r1, main * dos * r2 }
	if avant and t - avant.t < 1 / 150 and #h > 1 then table.remove(h) end -- (à 240 images/s, une sur deux suffit)
	table.insert(h, ici)
	while #h > 2 and h[2].t < t - 0.34 do table.remove(h, 1) end

	local longueur = FENETRE + PLUS * math.clamp(rang, 0, 5)
	for i, q in ipairs(e.pistes) do
		local vitesse, trace = 0, false
		if avant and source then
			local dt = math.max(1e-3, t - avant.t)
			vitesse = coup and (i == 1 and (ici[1] - avant[1]).Magnitude / dt or 0) or (ici["r" .. i] - avant["r" .. i]).Magnitude / dt
		end
		local seuil = coup and VITE_COUP or VITE
		local but = marche(vitesse, seuil[1], seuil[2]) * (coup and FORCE_COUP or FORCE)
		if but > 0.05 then q.fin = t end
		q.force = math.max(but, q.force - (t - (q.vu or t)) / EXTINCTION)
		q.vu = t
		local force = q.force
		if force > 0.03 and q.fin then
			local t1, t0 = q.fin, math.max(q.fin - longueur, h[1].t)
			local m = (t0 + t1) / 2
			local pa, va = lire(h, i, t0)
			local pm, vm = lire(h, i, m)
			local pb, vb = lire(h, i, t1)
			if pa and t1 - t0 > 0.01 then
				local k = (t1 - t0) / 6
				local a1, a2, b1, b2 = pa + va * k, pm - vm * k, pm + vm * k, pb - vb * k
				poser(X[2 * i - 1], 1, pa, a1, a2, pm, force * loin(pa, a1, a2, pm, foc), e.ech)
				poser(X[2 * i], 2, pm, b1, b2, pb, force * loin(pm, b1, b2, pb, foc), e.ech)
				pose, trace = true, true
			end
		end
		if not trace then
			poser(X[2 * i - 1], 1, r1, r1, r1, r1, 0, 1)
			poser(X[2 * i], 2, r1, r1, r1, r1, 0, 1)
		end
	end

	-- l'éventail du kill : chaque trait naît à son heure, file le long du balayage, et s'éteint
	local v = e.eventail
	if v then
		local reste = false
		for i = 1, 7 do
			local l, ne = v.lignes[i], v.t + PREMIER + SUIVANT[v.n] * (i - 1)
			local age = t - ne
			local force = 0
			if i <= TRAITS[v.n] and age < TENUE + EXTINCTION then
				reste = true
				if age >= 0 then force = math.min(1, (age + 0.02) / 0.03) * (1 - marche(age, TENUE, TENUE + EXTINCTION)) end
			end
			if force > 0 then
				-- (la part [u0, u1] de la courbe : la tête part, la queue suit)
				local u1 = math.min(1, 0.25 + 0.75 * (age + 0.016) / 0.045)
				local u0 = math.max(0, u1 - LONGUEUR[v.n])
				local function coupe(p0, p1, p2, p3, u) -- (de Casteljau : la moitié gauche)
					local a, b, c = p0:Lerp(p1, u), p1:Lerp(p2, u), p2:Lerp(p3, u)
					local d, f = a:Lerp(b, u), b:Lerp(c, u)
					return p0, a, d, d:Lerp(f, u)
				end
				local p0, p1, p2, p3 = coupe(l[1], l[2], l[3], l[4], u1)
				if u0 > 0 then
					local q3, q2, q1, q0 = coupe(p3, p2, p1, p0, 1 - u0 / u1)
					p0, p1, p2, p3 = q0, q1, q2, q3
				end
				poser(X[4 + i], 3, p0, p1, p2, p3, force, e.ech)
				pose = true
			else
				poser(X[4 + i], 3, r1, r1, r1, r1, 0, 1)
			end
		end
		if not reste then e.eventail = nil end
	end

	-- l'étincelle des « clac »
	local liste = not coup and def and def.eclats
	if liste then
		if e.eclatsDe ~= source then e.eclatsDe, e.eclatsN = source, 0 end
		local suivant = liste[e.eclatsN + 1]
		if suivant and tau >= suivant[1] then
			e.eclatsN = e.eclatsN + 1
			if tau - suivant[1] < 0.06 then
				e.pieces.ici.CFrame = CFrame.new(main * dos * e.lame * e.ech)
				e.pieces.s:Emit(suivant[2])
				pose = true
			end
		end
	end
	if pose then e.pieces.p.CFrame = camera.CFrame end
	if not source and not pose and not e.eventail then eteindre(e) end
end

-- RELANCE EN RAFALE (V, V, V...) : Couteaux ramène les pièces à leur nouvelle place en 0,08 s. Un papillon fermé devrait alors tourner d'un
-- demi-tour en 5 images : illisible. Quand une inspection en coupe une autre, les deux pivots prennent 0,18 s : il se rouvre d'un coup de
-- fouet et la nouvelle figure l'attrape au vol. Les coups gardent 0,08 s, et les trois glissières aussi (comme la main)
local RELANCE = 0.18
local PIVOTS = { Lame = 20, MancheA = 20 } -- (seulement ce qui part de plus loin que ça, en degrés)
local estInspection = {}
for _, nom in ipairs(M.INSPECTIONS) do estInspection[nom] = true end
local COURBE = { lin = function(u) return u end, vif = function(u) return 1 - (1 - u) * (1 - u) end, lent = function(u) return u * u end }
local function valeur(cles, p) -- (= Couteaux.valeur)
	if p <= cles[1][1] then return cles[1][2] end
	for i = 1, #cles - 1 do
		local a, b = cles[i], cles[i + 1]
		if p <= b[1] then return a[2] + (b[2] - a[2]) * COURBE[a[3] or "lin"]((p - a[1]) / math.max(1e-4, b[1] - a[1])) end
	end
	return cles[#cles][2]
end
local function relancer(info, etat, t, valeurs)
	local g = etat.gesteRef
	if etat.coupRef or (g and g.annuleA) then g = nil end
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
	local p = math.clamp((t - g.debut) / g.def.duree, 0, 1)
	for nom, seuil in pairs(PIVOTS) do
		local depart, cles = info.depart[nom] or 0, g.def.pieces[nom]
		if math.abs(depart) > seuil then valeurs[nom] = depart + ((cles and valeur(cles, p) or 0) - depart) * u end
	end
end

function M.offsets(info, vue, etat, t, valeurs)
	relancer(info, etat, t, valeurs)
	-- ce qui joue : un coup, un geste, ou rien (le même choix que Couteaux.offsets)
	local g, source, def, tau = etat.gesteRef, nil, nil, 0
	if etat.coupRef then
		source, def, tau = etat.coupRef, M.GESTES[M.COUPS[etat.coupNum or 1]], etat.coupTemps or 0
		if def and tau >= (def.duree or 0.8) then source = nil end
	elseif g and not g.annuleA then
		source, def, tau = g, g.def, t - g.debut
	end
	if not info.arcsFaux then -- (un effet ne doit jamais empêcher le couteau de bouger)
		local ok, err = pcall(arcs, info, vue, etat, t, valeurs, source, def, tau)
		if not ok then
			info.arcsFaux = true
			warn("[SIX SHOTS] SWITCHBACK, arcs : " .. tostring(err))
		end
	end
	return nil
end
function M.kill(info, rang) info.killRang = tonumber(rang) or 1 end
-- la vue s'en va (mort, rangement, autre arme) : tout s'éteint ; les pièces partent avec elle
function M.nettoyer(info)
	if info.arcs then
		eteindre(info.arcs)
		if info.arcs.pieces then info.arcs.pieces.s:Clear() end
	end
end

-- piste d'un coup : { s depuis le clic, x, y, z, qx, qy, qz, qw } = la main par rapport à sa place au repos (repère caméra)
local function construire(brut)
	local piste = {}
	for i, l in ipairs(brut) do
		local cf = CFrame.new(l[2], l[3], l[4], l[5], l[6], l[7], l[8])
		piste[i] = { t = l[1], arme = cf, main = cf }
	end
	return piste
end

-- GESTES : moments de 0 à 1 (coups, `eclats` : secondes) ; pièces : degrés ; Ecart, Hausse, Avance en studs (prise -> pointe = 2,3)
