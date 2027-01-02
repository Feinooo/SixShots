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
	switchbackSortie = { id = "rbxassetid://114076064834170", volume = 0.89, fondu = 0 }, -- KS_Sortie.wav
	switchbackInspect = { id = "rbxassetid://74908806833253", volume = 0.73, fondu = 0 }, -- KS_Inspect.wav
	switchbackAttenteA = { id = "rbxassetid://123394061210031", volume = 0.26, fondu = 0 }, -- KS_Attente_A.wav
	switchbackAttenteB = { id = "rbxassetid://119584673031661", volume = 0.23, fondu = 0 }, -- KS_Attente_B.wav
	switchbackSwish1 = { id = "rbxassetid://127395663411872", volume = 0.74, fondu = 0 }, -- KS_Swish_1.wav (coup 1, à 0,065 s)
	switchbackSwish2 = { id = "rbxassetid://106720919785379", volume = 0.78, fondu = 0 }, -- KS_Swish_2.wav (coup 2, à 0,060 s)
	switchbackKill1 = { id = "rbxassetid://93529426048175", volume = 0.85, fondu = 0 }, -- KS_Kill_1.wav
	switchbackKill2 = { id = "rbxassetid://111793567197423", volume = 0.85, fondu = 0 }, -- KS_Kill_2.wav
	switchbackKill3 = { id = "rbxassetid://129100197093925", volume = 0.85, fondu = 0 }, -- KS_Kill_3.wav
	switchbackKill4 = { id = "rbxassetid://98415910439948", volume = 0.85, fondu = 0 }, -- KS_Kill_4.wav
	switchbackKill5 = { id = "rbxassetid://99131276021680", volume = 0.85, fondu = 0 }, -- KS_Kill_5.wav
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
local POINTE, BOUT = Vector3.new(0, 0.0158, -2.3), Vector3.new(0, -0.0802, 0.3265) -- la pointe ; le bout du manche libre (repère de l'outil, couteau ouvert)
local AXE_LAME, AXE_MANCHE = Vector3.new(0, 0.075, -0.928), Vector3.new(0, -0.1018, -1.0302) -- (si le modèle n'a pas les attributs)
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
	{
		{ Vector3.new(3.184, 0.752, -3.02), Vector3.new(0.795, -0.04, -3.57), Vector3.new(0.851, -0.039, -3.865), Vector3.new(-1.719, -0.731, -3.077) },
		{ Vector3.new(3.055, 0.619, -3.033), Vector3.new(0.765, -0.164, -3.519), Vector3.new(0.717, -0.102, -3.663), Vector3.new(-1.656, -0.799, -2.917) },
		{ Vector3.new(2.927, 0.487, -3.046), Vector3.new(0.84, -0.258, -3.484), Vector3.new(0.437, -0.207, -3.436), Vector3.new(-1.592, -0.866, -2.757) },
		{ Vector3.new(2.798, 0.354, -3.059), Vector3.new(0.683, -0.426, -3.448), Vector3.new(0.456, -0.225, -3.262), Vector3.new(-1.529, -0.934, -2.597) },
		{ Vector3.new(2.679, 0.232, -3.071), Vector3.new(0.658, -0.547, -3.438), Vector3.new(0.278, -0.297, -3.056), Vector3.new(-1.47, -0.997, -2.448) },
		{ Vector3.new(2.551, 0.099, -3.084), Vector3.new(0.612, -0.687, -3.428), Vector3.new(0.16, -0.356, -2.86), Vector3.new(-1.407, -1.065, -2.288) },
		{ Vector3.new(2.422, -0.033, -3.098), Vector3.new(0.408, -0.873, -3.398), Vector3.new(0.155, -0.378, -2.705), Vector3.new(-1.344, -1.132, -2.128) },
	},
	{
		{ Vector3.new(2.799, -1.784, -2.598), Vector3.new(1.84, -0.91, -2.863), Vector3.new(0.492, -0.493, -3.302), Vector3.new(-0.624, 0.055, -2.79) },
		{ Vector3.new(2.667, -1.704, -2.701), Vector3.new(1.7, -0.84, -2.899), Vector3.new(0.337, -0.462, -3.339), Vector3.new(-0.799, -0.001, -2.808) },
		{ Vector3.new(2.545, -1.63, -2.796), Vector3.new(1.57, -0.776, -2.933), Vector3.new(0.192, -0.428, -3.375), Vector3.new(-0.962, -0.053, -2.825) },
		{ Vector3.new(2.413, -1.55, -2.898), Vector3.new(1.41, -0.697, -2.975), Vector3.new(0.045, -0.39, -3.414), Vector3.new(-1.138, -0.109, -2.843) },
		{ Vector3.new(2.281, -1.47, -3), Vector3.new(1.27, -0.629, -3.018), Vector3.new(-0.119, -0.34, -3.451), Vector3.new(-1.313, -0.165, -2.861) },
		{ Vector3.new(2.159, -1.395, -3.095), Vector3.new(1.145, -0.566, -3.06), Vector3.new(-0.282, -0.288, -3.485), Vector3.new(-1.476, -0.217, -2.878) },
		{ Vector3.new(2.027, -1.315, -3.197), Vector3.new(1.008, -0.499, -3.107), Vector3.new(-0.456, -0.227, -3.522), Vector3.new(-1.651, -0.273, -2.897) },
	},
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
M.GESTES = {
	-- SORTIE (0,85 s, on frappe dès 0,16 s, au repos à 0,60 s) : la sortie 1 de la vidéo. Fermé, il monte à droite ; le manche libre part dehors,
	-- passe par le haut et claque (0,217) ; la lame sort par la gauche, CLAC (0,352) ; le poignet se couche.
	sortieSwitchback = {
		duree = 0.85,
		sons = { { 0, "switchbackSortie" } },
		eclats = { { 0.217, 2 }, { 0.352, 5 } }, -- (secondes, grains)
		pieces = {
			Ecart = { { 0, -0.075, "lin" }, { 0.1176, -0.044, "lin" }, { 0.1618, -0.07, "lin" }, { 0.1912, -0.115, "lin" }, { 0.2206, -0.186, "lin" }, { 0.2794, -0.362, "lin" }, { 0.3382, -0.526, "lin" }, { 0.3676, -0.648, "lin" }, { 0.3824, -0.725, "lin" }, { 0.3971, -0.822, "lin" }, { 0.4265, -0.672, "lin" }, { 0.4412, -0.624, "lin" }, { 0.4559, -0.604, "lin" }, { 0.4706, -0.616, "lin" }, { 0.5, -0.708, "lin" }, { 0.5294, -0.737, "lin" }, { 0.5441, -0.547, "lin" }, { 0.5637, -0.237, "lin" }, { 0.5735, -0.093, "lin" }, { 0.5882, 0.009, "lin" }, { 0.6029, 0.049, "lin" }, { 0.6225, 0.056, "lin" }, { 0.6618, 0.011, "lin" }, { 0.6814, 0, "lin" }, { 1, 0, "lin" } },
			Hausse = { { 0, 0.307, "lin" }, { 0.0441, 0.317, "lin" }, { 0.1176, 0.354, "lin" }, { 0.1912, 0.402, "lin" }, { 0.2059, 0.42, "lin" }, { 0.2353, 0.384, "lin" }, { 0.2794, 0.357, "lin" }, { 0.3088, 0.312, "lin" }, { 0.3382, 0.247, "lin" }, { 0.3971, 0.093, "lin" }, { 0.4118, 0.181, "lin" }, { 0.4412, 0.276, "lin" }, { 0.4559, 0.299, "lin" }, { 0.4706, 0.298, "lin" }, { 0.4853, 0.264, "lin" }, { 0.5, 0.181, "lin" }, { 0.5294, -0.123, "lin" }, { 0.5392, -0.319, "lin" }, { 0.5441, -0.407, "lin" }, { 0.549, -0.465, "lin" }, { 0.5588, -0.562, "lin" }, { 0.5686, -0.614, "lin" }, { 0.5735, -0.629, "lin" }, { 0.6029, -0.373, "lin" }, { 0.6275, -0.193, "lin" }, { 0.6422, -0.109, "lin" }, { 0.652, -0.065, "lin" }, { 0.6716, -0.009, "lin" }, { 0.6814, 0, "lin" }, { 1, 0, "lin" } },
			Avance = { { 0, -0.607, "lin" }, { 0.2794, -0.594, "lin" }, { 0.3088, -0.56, "lin" }, { 0.3382, -0.497, "lin" }, { 0.3676, -0.407, "lin" }, { 0.3971, -0.304, "lin" }, { 0.4118, -0.336, "lin" }, { 0.4265, -0.355, "lin" }, { 0.4412, -0.366, "lin" }, { 0.4559, -0.365, "lin" }, { 0.5735, -0.272, "lin" }, { 0.5931, -0.23, "lin" }, { 0.652, -0.041, "lin" }, { 0.6765, -0.002, "lin" }, { 1, 0, "lin" } },
			Lame = { { 0, 180, "lin" }, { 0.2353, 180, "lin" }, { 0.2451, 179.2, "lin" }, { 0.25, 177.2, "lin" }, { 0.2598, 170.3, "lin" }, { 0.2696, 160.8, "lin" }, { 0.2745, 158.2, "lin" }, { 0.2843, 154.6, "lin" }, { 0.2892, 151.6, "lin" }, { 0.299, 143, "lin" }, { 0.3235, 118.8, "lin" }, { 0.3284, 113.1, "lin" }, { 0.3431, 94, "lin" }, { 0.3578, 79.2, "lin" }, { 0.3676, 67.9, "lin" }, { 0.3873, 40.8, "lin" }, { 0.4118, 4.8, "lin" }, { 0.4141, 2.5, "lin" }, { 0.4167, 1, "lin" }, { 0.4216, 0.1, "lin" }, { 0.4314, 0, "lin" }, { 1, 0, "lin" } },
			MancheA = { { 0, 180, "lin" }, { 0.0882, 175, "lin" }, { 0.1078, 177.7, "lin" }, { 0.1127, 175.8, "lin" }, { 0.1275, 162.2, "lin" }, { 0.1324, 159.3, "lin" }, { 0.1373, 157.8, "lin" }, { 0.1422, 158.1, "lin" }, { 0.1569, 163.4, "lin" }, { 0.1618, 163.7, "lin" }, { 0.1667, 162.4, "lin" }, { 0.1716, 159.4, "lin" }, { 0.1814, 150.3, "lin" }, { 0.1961, 139.3, "lin" }, { 0.2059, 129.3, "lin" }, { 0.2108, 120.7, "lin" }, { 0.2157, 104.9, "lin" }, { 0.2255, 69, "lin" }, { 0.2304, 51.9, "lin" }, { 0.2353, 39.6, "lin" }, { 0.2402, 30.1, "lin" }, { 0.2451, 22.5, "lin" }, { 0.25, 16.2, "lin" }, { 0.2553, 10.9, "lin" }, { 0.2598, 7.5, "lin" }, { 0.2647, 5.9, "lin" }, { 0.2745, 5.2, "lin" }, { 0.2843, 5.8, "lin" }, { 0.3088, 13, "lin" }, { 0.3235, 14.7, "lin" }, { 0.3333, 14.1, "lin" }, { 0.3431, 12, "lin" }, { 0.3529, 9, "lin" }, { 0.3725, 1.4, "lin" }, { 0.4069, 0.1, "lin" }, { 1, 0, "lin" } },
		},
		droite = {
			{ 0, 0.372, 0.551, 1.655, 0.528, 0.76, -2.572 },
			{ 0.0131, 0.359, 0.636, 1.653, 0.511, 0.765, -2.508 },
			{ 0.0261, 0.221, 0.888, 1.692, 0.529, 0.81, -2.469 },
			{ 0.0392, 0.11, 1.081, 1.713, 0.528, 0.849, -2.43 },
			{ 0.0523, 0.024, 1.219, 1.694, 0.566, 0.872, -2.465 },
			{ 0.0654, -0.075, 1.342, 1.702, 0.623, 0.891, -2.453 },
			{ 0.0784, -0.116, 1.397, 1.693, 0.543, 0.897, -2.332 },
			{ 0.0915, -0.168, 1.363, 1.68, 0.408, 0.918, -2.338 },
			{ 0.1046, -0.24, 1.322, 1.654, 0.32, 0.984, -2.43 },
			{ 0.1176, -0.28, 1.317, 1.6, 0.284, 0.968, -2.41 },
			{ 0.1307, -0.303, 1.327, 1.554, 0.271, 0.92, -2.327 },
			{ 0.1438, -0.348, 1.25, 1.516, 0.162, 0.988, -2.341 },
			{ 0.1569, -0.395, 1.128, 1.516, -0.064, 1.096, -2.379 },
			{ 0.1699, -0.443, 1.072, 1.497, -0.179, 1.166, -2.385 },
			{ 0.183, -0.504, 1.042, 1.429, -0.209, 1.148, -2.332 },
			{ 0.1961, -0.593, 1.01, 1.376, -0.269, 1.136, -2.268 },
			{ 0.2092, -0.653, 0.993, 1.31, -0.361, 1.105, -2.077 },
			{ 0.2222, -0.748, 0.932, 1.123, -0.373, 1.182, -1.707 },
			{ 0.2353, -0.765, 1.024, 1.089, -0.089, 1.126, -1.657 },
			{ 0.2484, -0.641, 1.135, 1.221, -0.019, 0.846, -1.672 },
			{ 0.2614, -0.555, 1.198, 1.272, -0.034, 0.574, -1.618 },
			{ 0.2745, -0.534, 1.193, 1.224, -0.158, 0.443, -1.536 },
			{ 0.2876, -0.522, 1.133, 1.227, -0.324, 0.362, -1.502 },
			{ 0.3007, -0.527, 1.045, 1.205, -0.451, 0.376, -1.446 },
			{ 0.3137, -0.538, 0.959, 1.189, -0.531, 0.404, -1.376 },
			{ 0.3268, -0.533, 0.896, 1.191, -0.561, 0.433, -1.317 },
			{ 0.3399, -0.488, 0.87, 1.224, -0.483, 0.509, -1.296 },
			{ 0.3529, -0.423, 0.882, 1.301, -0.405, 0.561, -1.304 },
			{ 0.366, -0.366, 0.938, 1.373, -0.341, 0.638, -1.257 },
			{ 0.3791, -0.292, 0.978, 1.45, -0.223, 0.729, -1.207 },
			{ 0.3922, -0.164, 0.963, 1.565, -0.145, 0.729, -1.172 },
			{ 0.4052, -0.091, 0.889, 1.661, -0.132, 0.624, -1.178 },
			{ 0.4183, -0.081, 0.795, 1.665, -0.095, 0.551, -1.203 },
			{ 0.4314, -0.061, 0.673, 1.601, 0.011, 0.54, -1.28 },
			{ 0.4444, 0.016, 0.664, 1.585, 0.021, 0.461, -1.302 },
			{ 0.4575, 0.135, 0.67, 1.608, -0.059, 0.262, -1.349 },
			{ 0.4706, 0.204, 0.661, 1.63, -0.078, 0.243, -1.361 },
			{ 0.4837, 0.262, 0.665, 1.672, -0.104, 0.201, -1.362 },
			{ 0.4967, 0.27, 0.715, 1.771, -0.167, 0.077, -1.328 },
			{ 0.5098, 0.189, 0.762, 1.876, -0.21, -0.032, -1.266 },
			{ 0.5229, 0.13, 0.76, 1.898, -0.186, -0.041, -1.177 },
			{ 0.5359, 0.032, 0.676, 1.881, -0.161, 0.001, -1.068 },
			{ 0.549, -0.137, 0.538, 1.815, -0.186, 0, -0.973 },
			{ 0.5621, -0.209, 0.36, 1.653, -0.173, 0.023, -0.854 },
			{ 0.5752, -0.25, 0.204, 1.472, -0.182, 0.002, -0.746 },
			{ 0.5882, -0.171, 0.152, 1.227, -0.171, 0.001, -0.631 },
			{ 0.6013, -0.086, 0.112, 0.97, -0.138, 0.018, -0.517 },
			{ 0.6144, -0.025, 0.076, 0.738, -0.112, 0.02, -0.409 },
			{ 0.6275, 0.01, 0.04, 0.532, -0.094, 0.028, -0.31 },
			{ 0.6405, 0.025, 0.022, 0.365, -0.077, 0.024, -0.222 },
			{ 0.6536, 0.025, 0.01, 0.228, -0.053, 0.017, -0.146 },
			{ 0.6667, 0.015, 0.006, 0.114, -0.031, 0.005, -0.083 },
			{ 0.6797, 0.002, 0.002, 0.038, -0.012, 0, -0.036 },
			{ 0.6928, -0.011, -0.004, -0.004, -0.004, -0.002, -0.009 },
			{ 0.7059, 0, 0, 0, 0, 0, 0 },
			{ 0.7647, 0, 0, 0, 0, 0, 0 },
			{ 0.8824, 0, 0, 0, 0, 0, 0 },
			{ 1, 0, 0, 0, 0, 0, 0 },
		},
	},
	-- INSPECTION (3,90 s, la vraie durée) : l'inspection 1 de la vidéo. Le manche se décroche (0,10), passe par le haut, tout se referme derrière (0,305) ;
	-- ça ressort à droite et s'ouvre en V contre la paume (0,60) ; la pose de profil (0,93 à 2,64) ; le manche repart par le haut (2,82), la lame tombe
	-- avec lui (3,115), la main se retourne et tout se rouvre vers la gauche, CLAC (3,27) ; retour au repos.
	inspectionSwitchback = {
		duree = 3.9,
		sons = { { 0, "switchbackInspect" } },
		eclats = { { 0.305, 3 }, { 0.6, 2 }, { 3.115, 3 }, { 3.272, 5 } }, -- (secondes, grains)
		pieces = {
			Ecart = { { 0, 0, "lin" }, { 0.0085, 0.002, "lin" }, { 0.0096, 0.012, "lin" }, { 0.0118, 0.051, "lin" }, { 0.0139, 0.112, "lin" }, { 0.016, 0.19, "lin" }, { 0.0214, 0.422, "lin" }, { 0.0256, 0.587, "lin" }, { 0.0288, 0.681, "lin" }, { 0.031, 0.72, "lin" }, { 0.0321, 0.731, "lin" }, { 0.0641, 0.74, "lin" }, { 0.0833, 0.762, "lin" }, { 0.0962, 0.754, "lin" }, { 0.1026, 0.771, "lin" }, { 0.1058, 0.793, "lin" }, { 0.109, 0.777, "lin" }, { 0.1122, 0.601, "lin" }, { 0.1186, 0.168, "lin" }, { 0.1218, -0.169, "lin" }, { 0.1282, -0.423, "lin" }, { 0.1346, -0.663, "lin" }, { 0.1378, -0.765, "lin" }, { 0.141, -0.795, "lin" }, { 0.1442, -0.78, "lin" }, { 0.1538, -0.682, "lin" }, { 0.1603, -0.643, "lin" }, { 0.1667, -0.627, "lin" }, { 0.1763, -0.626, "lin" }, { 0.1923, -0.572, "lin" }, { 0.1987, -0.565, "lin" }, { 0.2051, -0.575, "lin" }, { 0.2244, -0.631, "lin" }, { 0.2372, -0.648, "lin" }, { 0.4615, -0.652, "lin" }, { 0.6795, -0.75, "lin" }, { 0.6966, -0.777, "lin" }, { 0.7212, -0.775, "lin" }, { 0.7286, -0.782, "lin" }, { 0.7703, -0.745, "lin" }, { 0.7959, -0.779, "lin" }, { 0.8024, -0.767, "lin" }, { 0.8109, -0.726, "lin" }, { 0.8152, -0.721, "lin" }, { 0.8184, -0.732, "lin" }, { 0.8216, -0.759, "lin" }, { 0.8301, -0.889, "lin" }, { 0.8312, -0.886, "lin" }, { 0.8333, -0.828, "lin" }, { 0.8344, -0.789, "lin" }, { 0.8376, -0.635, "lin" }, { 0.8419, -0.453, "lin" }, { 0.8451, -0.334, "lin" }, { 0.8483, -0.232, "lin" }, { 0.8515, -0.147, "lin" }, { 0.8547, -0.078, "lin" }, { 0.8579, -0.027, "lin" }, { 0.8611, 0.004, "lin" }, { 0.8643, 0.015, "lin" }, { 0.8718, 0, "lin" }, { 1, 0, "lin" } },
			Hausse = { { 0, 0, "lin" }, { 0.0085, -0.001, "lin" }, { 0.0107, -0.015, "lin" }, { 0.0139, -0.058, "lin" }, { 0.0192, -0.163, "lin" }, { 0.0214, -0.195, "lin" }, { 0.0246, -0.229, "lin" }, { 0.0278, -0.243, "lin" }, { 0.0321, -0.23, "lin" }, { 0.0513, -0.075, "lin" }, { 0.0609, -0.017, "lin" }, { 0.0673, -0.022, "lin" }, { 0.0737, -0.061, "lin" }, { 0.0929, -0.271, "lin" }, { 0.0994, -0.367, "lin" }, { 0.1026, -0.433, "lin" }, { 0.1058, -0.509, "lin" }, { 0.109, -0.621, "lin" }, { 0.1122, -0.804, "lin" }, { 0.1154, -0.931, "lin" }, { 0.1186, -1.07, "lin" }, { 0.1218, -1.077, "lin" }, { 0.1282, -0.788, "lin" }, { 0.1346, -0.522, "lin" }, { 0.141, -0.244, "lin" }, { 0.1442, -0.146, "lin" }, { 0.1474, -0.075, "lin" }, { 0.1506, -0.023, "lin" }, { 0.1603, 0.05, "lin" }, { 0.1763, 0.077, "lin" }, { 0.1923, 0.123, "lin" }, { 0.2019, 0.123, "lin" }, { 0.2276, 0.03, "lin" }, { 0.2404, 0.013, "lin" }, { 0.4615, -0.002, "lin" }, { 0.6763, -0.12, "lin" }, { 0.6891, -0.118, "lin" }, { 0.6955, -0.14, "lin" }, { 0.703, -0.197, "lin" }, { 0.7115, -0.236, "lin" }, { 0.7179, -0.241, "lin" }, { 0.7286, -0.227, "lin" }, { 0.734, -0.24, "lin" }, { 0.7404, -0.277, "lin" }, { 0.7564, -0.397, "lin" }, { 0.7607, -0.416, "lin" }, { 0.766, -0.422, "lin" }, { 0.7724, -0.414, "lin" }, { 0.7917, -0.361, "lin" }, { 0.7987, -0.365, "lin" }, { 0.8088, -0.394, "lin" }, { 0.812, -0.393, "lin" }, { 0.8152, -0.38, "lin" }, { 0.8184, -0.352, "lin" }, { 0.8205, -0.323, "lin" }, { 0.8248, -0.239, "lin" }, { 0.8301, -0.087, "lin" }, { 0.8312, -0.044, "lin" }, { 0.8333, 0.075, "lin" }, { 0.8344, 0.114, "lin" }, { 0.8397, 0.169, "lin" }, { 0.844, 0.189, "lin" }, { 0.8483, 0.189, "lin" }, { 0.8536, 0.163, "lin" }, { 0.859, 0.113, "lin" }, { 0.8654, 0.032, "lin" }, { 0.8707, 0.001, "lin" }, { 1, 0, "lin" } },
			Avance = { { 0, 0, "lin" }, { 0.0085, -0.001, "lin" }, { 0.0118, -0.021, "lin" }, { 0.016, -0.076, "lin" }, { 0.0267, -0.255, "lin" }, { 0.0299, -0.291, "lin" }, { 0.0331, -0.304, "lin" }, { 0.0481, -0.295, "lin" }, { 0.0673, -0.307, "lin" }, { 0.0833, -0.292, "lin" }, { 0.0994, -0.302, "lin" }, { 0.109, -0.287, "lin" }, { 0.1122, -0.323, "lin" }, { 0.1218, -0.262, "lin" }, { 0.1346, -0.305, "lin" }, { 0.141, -0.294, "lin" }, { 0.1538, -0.309, "lin" }, { 0.1763, -0.301, "lin" }, { 0.1923, -0.307, "lin" }, { 0.4615, -0.306, "lin" }, { 0.6763, -0.605, "lin" }, { 0.7019, -0.597, "lin" }, { 0.7179, -0.608, "lin" }, { 0.7607, -0.614, "lin" }, { 0.8056, -0.592, "lin" }, { 0.8141, -0.57, "lin" }, { 0.8184, -0.539, "lin" }, { 0.8237, -0.474, "lin" }, { 0.8269, -0.42, "lin" }, { 0.8312, -0.328, "lin" }, { 0.8344, -0.273, "lin" }, { 0.8408, -0.225, "lin" }, { 0.859, -0.057, "lin" }, { 0.8643, -0.021, "lin" }, { 0.8686, -0.004, "lin" }, { 1, 0, "lin" } },
			Lame = { { 0, 0, "lin" }, { 0.0288, 4.3, "lin" }, { 0.031, 5.2, "lin" }, { 0.0321, 6.8, "lin" }, { 0.0331, 10.1, "lin" }, { 0.0342, 15, "lin" }, { 0.0363, 26.9, "lin" }, { 0.0395, 40.7, "lin" }, { 0.0406, 44.5, "lin" }, { 0.0438, 50.1, "lin" }, { 0.0449, 53.7, "lin" }, { 0.0459, 59.1, "lin" }, { 0.047, 66.4, "lin" }, { 0.0481, 75.9, "lin" }, { 0.0491, 86.3, "lin" }, { 0.0502, 91.2, "lin" }, { 0.0513, 93.5, "lin" }, { 0.0545, 107.6, "lin" }, { 0.0566, 111.2, "lin" }, { 0.0577, 112.2, "lin" }, { 0.0609, 112.7, "lin" }, { 0.062, 113.9, "lin" }, { 0.0641, 118.8, "lin" }, { 0.0662, 126.7, "lin" }, { 0.0705, 147.3, "lin" }, { 0.0748, 165.6, "lin" }, { 0.0769, 173.7, "lin" }, { 0.078, 176.6, "lin" }, { 0.0801, 179.5, "lin" }, { 0.0865, 180, "lin" }, { 0.0929, 179.8, "lin" }, { 0.094, 179.1, "lin" }, { 0.0951, 177.4, "lin" }, { 0.0962, 173.9, "lin" }, { 0.0972, 168.4, "lin" }, { 0.1026, 133.1, "lin" }, { 0.1036, 127.4, "lin" }, { 0.1047, 123.3, "lin" }, { 0.1058, 120.6, "lin" }, { 0.109, 115.6, "lin" }, { 0.1122, 109.5, "lin" }, { 0.1165, 104.6, "lin" }, { 0.1175, 102, "lin" }, { 0.1186, 97.1, "lin" }, { 0.1197, 89.8, "lin" }, { 0.1229, 62.7, "lin" }, { 0.1239, 55, "lin" }, { 0.125, 48.4, "lin" }, { 0.1261, 43, "lin" }, { 0.1271, 39.4, "lin" }, { 0.1282, 37.3, "lin" }, { 0.1314, 34.9, "lin" }, { 0.1346, 30.7, "lin" }, { 0.1378, 28.4, "lin" }, { 0.1421, 20.3, "lin" }, { 0.1432, 19.9, "lin" }, { 0.1496, 24.1, "lin" }, { 0.1517, 23.7, "lin" }, { 0.1613, 16.4, "lin" }, { 0.1656, 9.1, "lin" }, { 0.1677, 6.8, "lin" }, { 0.1763, 2, "lin" }, { 0.1806, 0.4, "lin" }, { 0.1934, 0, "lin" }, { 0.1987, 0.6, "lin" }, { 0.2126, 5.4, "lin" }, { 0.2244, 8.5, "lin" }, { 0.2404, 11.5, "lin" }, { 0.6752, 11.5, "lin" }, { 0.6859, 10.9, "lin" }, { 0.6966, 8.2, "lin" }, { 0.7051, 9.4, "lin" }, { 0.7169, 6.6, "lin" }, { 0.7212, 3.5, "lin" }, { 0.7244, 2.1, "lin" }, { 0.735, 0.6, "lin" }, { 0.7575, 0.2, "lin" }, { 0.7596, 1.2, "lin" }, { 0.7618, 3.8, "lin" }, { 0.7682, 20.2, "lin" }, { 0.7703, 28.8, "lin" }, { 0.7788, 70.1, "lin" }, { 0.7831, 89.6, "lin" }, { 0.7853, 98.5, "lin" }, { 0.7874, 105.3, "lin" }, { 0.7927, 118.5, "lin" }, { 0.7949, 122.3, "lin" }, { 0.8002, 126.8, "lin" }, { 0.8034, 128.5, "lin" }, { 0.8056, 127.9, "lin" }, { 0.8066, 126.5, "lin" }, { 0.8077, 124.3, "lin" }, { 0.8088, 121, "lin" }, { 0.8098, 116.3, "lin" }, { 0.8109, 110, "lin" }, { 0.812, 102.6, "lin" }, { 0.8184, 52.9, "lin" }, { 0.8205, 37.6, "lin" }, { 0.8226, 23.4, "lin" }, { 0.8248, 11.3, "lin" }, { 0.8259, 6.5, "lin" }, { 0.8269, 3.2, "lin" }, { 0.8291, 0.4, "lin" }, { 1, 0, "lin" } },
			MancheA = { { 0, 0, "lin" }, { 0.016, 0.3, "lin" }, { 0.0192, 2.6, "lin" }, { 0.0214, 5.9, "lin" }, { 0.0224, 9, "lin" }, { 0.0235, 13.3, "lin" }, { 0.0256, 25.2, "lin" }, { 0.0267, 29.8, "lin" }, { 0.0299, 36.8, "lin" }, { 0.0353, 44.6, "lin" }, { 0.0395, 53.1, "lin" }, { 0.0406, 56.7, "lin" }, { 0.0417, 62.8, "lin" }, { 0.0438, 78.1, "lin" }, { 0.0449, 83.7, "lin" }, { 0.0459, 87.2, "lin" }, { 0.047, 88.2, "lin" }, { 0.0481, 86.6, "lin" }, { 0.0491, 83.3, "lin" }, { 0.0502, 83.6, "lin" }, { 0.0513, 85.8, "lin" }, { 0.0545, 87.5, "lin" }, { 0.0566, 93.6, "lin" }, { 0.0577, 97.6, "lin" }, { 0.0588, 103.1, "lin" }, { 0.0652, 147, "lin" }, { 0.0662, 153.1, "lin" }, { 0.0673, 157.5, "lin" }, { 0.0684, 160.3, "lin" }, { 0.0694, 161, "lin" }, { 0.0726, 160.6, "lin" }, { 0.0865, 163.9, "lin" }, { 0.0887, 166.1, "lin" }, { 0.0919, 172.5, "lin" }, { 0.0929, 173.7, "lin" }, { 0.094, 173.3, "lin" }, { 0.0951, 171.1, "lin" }, { 0.0962, 167.4, "lin" }, { 0.0972, 162.6, "lin" }, { 0.0994, 151.7, "lin" }, { 0.1004, 148.3, "lin" }, { 0.1015, 147.4, "lin" }, { 0.1047, 150.1, "lin" }, { 0.1058, 149.7, "lin" }, { 0.1111, 141.7, "lin" }, { 0.1132, 139.9, "lin" }, { 0.1154, 140.1, "lin" }, { 0.1175, 141.5, "lin" }, { 0.1197, 145.7, "lin" }, { 0.1218, 152.1, "lin" }, { 0.1239, 156.9, "lin" }, { 0.125, 157.9, "lin" }, { 0.1261, 157.4, "lin" }, { 0.1271, 154.8, "lin" }, { 0.1282, 150.3, "lin" }, { 0.1325, 126.1, "lin" }, { 0.1357, 110.2, "lin" }, { 0.1389, 90.8, "lin" }, { 0.1432, 71.2, "lin" }, { 0.1506, 43.6, "lin" }, { 0.1528, 38.1, "lin" }, { 0.1549, 36, "lin" }, { 0.1592, 36.3, "lin" }, { 0.1677, 39, "lin" }, { 0.1731, 39.8, "lin" }, { 0.1806, 42.8, "lin" }, { 0.1848, 43, "lin" }, { 0.187, 44.1, "lin" }, { 0.1923, 49.9, "lin" }, { 0.2009, 53.7, "lin" }, { 0.203, 54, "lin" }, { 0.2115, 50.7, "lin" }, { 0.2179, 45, "lin" }, { 0.2297, 32.8, "lin" }, { 0.2361, 28.8, "lin" }, { 0.2404, 27.4, "lin" }, { 0.6816, 27.1, "lin" }, { 0.6934, 28.6, "lin" }, { 0.6955, 28.4, "lin" }, { 0.7009, 25.2, "lin" }, { 0.703, 25, "lin" }, { 0.7083, 28.2, "lin" }, { 0.7169, 29.2, "lin" }, { 0.719, 32.1, "lin" }, { 0.7222, 37.9, "lin" }, { 0.7276, 45.3, "lin" }, { 0.7297, 49.2, "lin" }, { 0.735, 60.9, "lin" }, { 0.7415, 77.3, "lin" }, { 0.7447, 87.3, "lin" }, { 0.75, 107, "lin" }, { 0.7564, 126.1, "lin" }, { 0.7618, 139.8, "lin" }, { 0.765, 145.8, "lin" }, { 0.7692, 151.4, "lin" }, { 0.7767, 158.3, "lin" }, { 0.7788, 158.6, "lin" }, { 0.7842, 157.7, "lin" }, { 0.7863, 159.2, "lin" }, { 0.7917, 167.8, "lin" }, { 0.7959, 176.5, "lin" }, { 0.7981, 179.3, "lin" }, { 0.8056, 180, "lin" }, { 0.813, 179.3, "lin" }, { 0.8184, 173.8, "lin" }, { 0.8205, 170.3, "lin" }, { 0.8216, 167.9, "lin" }, { 0.8237, 160.9, "lin" }, { 0.8301, 133.3, "lin" }, { 0.8312, 126.7, "lin" }, { 0.8323, 116.4, "lin" }, { 0.8333, 102.1, "lin" }, { 0.8344, 83.8, "lin" }, { 0.8365, 41.6, "lin" }, { 0.8376, 24, "lin" }, { 0.8387, 10.5, "lin" }, { 0.839, 7.5, "lin" }, { 0.8397, 1.9, "lin" }, { 0.8408, 0, "lin" }, { 0.8419, 0.7, "lin" }, { 0.8462, 0, "lin" }, { 1, 0, "lin" } },
		},
		droite = {
			{ 0, 0, 0, 0, 0, 0, 0 },
			{ 0.0028, -0.004, -0.026, 0.023, -0.07, 0.013, -0.028 },
			{ 0.0057, 0.027, -0.038, 0.133, -0.151, 0.052, -0.075 },
			{ 0.0085, 0.068, -0.05, 0.29, -0.254, 0.106, -0.131 },
			{ 0.0114, 0.08, -0.103, 0.472, -0.387, 0.162, -0.189 },
			{ 0.0142, 0.051, -0.194, 0.727, -0.562, 0.201, -0.249 },
			{ 0.0171, -0.038, -0.258, 1.005, -0.738, 0.216, -0.289 },
			{ 0.0199, -0.147, -0.282, 1.294, -0.883, 0.238, -0.3 },
			{ 0.0228, -0.228, -0.248, 1.607, -1.174, 0.359, -0.177 },
			{ 0.0256, -0.284, -0.202, 1.879, -1.504, 0.488, 0.093 },
			{ 0.0285, -0.353, -0.169, 2.08, -1.751, 0.557, 0.321 },
			{ 0.0313, -0.392, -0.107, 2.23, -2.017, 0.573, 0.536 },
			{ 0.0342, -0.382, 0.01, 2.3, -2.201, 0.523, 0.657 },
			{ 0.037, -0.313, 0.161, 2.34, -2.283, 0.461, 0.655 },
			{ 0.0399, -0.222, 0.307, 2.313, -2.353, 0.413, 0.709 },
			{ 0.0427, -0.041, 0.432, 2.116, -2.334, 0.321, 0.809 },
			{ 0.0456, 0.137, 0.55, 1.937, -2.306, 0.274, 0.864 },
			{ 0.0484, 0.353, 0.748, 1.95, -2.427, 0.148, 0.902 },
			{ 0.0513, 0.529, 0.943, 2.036, -2.696, -0.226, 1.045 },
			{ 0.0541, 0.626, 1.081, 2.007, -2.881, -0.699, 1.19 },
			{ 0.057, 0.711, 1.093, 1.96, -2.763, -0.709, 1.365 },
			{ 0.0598, 0.786, 1.071, 1.899, -2.691, -0.677, 1.501 },
			{ 0.0627, 0.812, 1.051, 1.886, -2.643, -0.639, 1.562 },
			{ 0.0655, 0.788, 1.048, 1.949, -2.59, -0.606, 1.535 },
			{ 0.0684, 0.74, 1.03, 2.049, -2.574, -0.592, 1.455 },
			{ 0.0712, 0.715, 0.999, 2.097, -2.602, -0.584, 1.424 },
			{ 0.0741, 0.705, 0.961, 2.111, -2.634, -0.551, 1.435 },
			{ 0.0769, 0.704, 0.921, 2.122, -2.676, -0.501, 1.455 },
			{ 0.0798, 0.7, 0.873, 2.135, -2.731, -0.443, 1.477 },
			{ 0.0826, 0.69, 0.817, 2.151, -2.797, -0.381, 1.502 },
			{ 0.0855, 0.685, 0.75, 2.171, -2.873, -0.318, 1.532 },
			{ 0.0883, 0.689, 0.684, 2.191, -2.958, -0.259, 1.556 },
			{ 0.0912, 0.711, 0.649, 2.208, -3.048, -0.206, 1.566 },
			{ 0.094, 0.751, 0.646, 2.217, -3.131, -0.157, 1.572 },
			{ 0.0969, 0.811, 0.668, 2.22, -3.197, -0.115, 1.584 },
			{ 0.0997, 0.936, 0.706, 2.21, -3.267, -0.111, 1.539 },
			{ 0.1026, 1.032, 0.724, 2.196, -3.3, -0.086, 1.467 },
			{ 0.1054, 1.044, 0.677, 2.179, -3.266, -0.032, 1.452 },
			{ 0.1083, 1.075, 0.668, 2.144, -3.262, 0.023, 1.419 },
			{ 0.1111, 1.117, 0.68, 1.952, -3.244, 0.128, 1.386 },
			{ 0.114, 1.099, 0.682, 1.72, -3.12, 0.24, 1.327 },
			{ 0.1168, 1.032, 0.762, 1.606, -2.953, 0.322, 1.202 },
			{ 0.1197, 0.966, 0.81, 1.484, -2.84, 0.409, 1.12 },
			{ 0.1225, 0.837, 0.799, 1.383, -2.756, 0.524, 1.068 },
			{ 0.1254, 0.62, 0.793, 1.404, -2.667, 0.622, 1.003 },
			{ 0.1282, 0.391, 0.803, 1.387, -2.573, 0.687, 0.917 },
			{ 0.1311, 0.174, 0.833, 1.413, -2.431, 0.786, 0.775 },
			{ 0.1339, 0.043, 0.866, 1.527, -2.098, 0.972, 0.486 },
			{ 0.1368, -0.078, 0.886, 1.555, -1.865, 1.022, 0.225 },
			{ 0.1396, -0.213, 0.817, 1.505, -1.852, 1.039, 0.135 },
			{ 0.1425, -0.341, 0.687, 1.446, -1.909, 1.055, 0.078 },
			{ 0.1453, -0.411, 0.647, 1.471, -1.872, 1.02, -0.077 },
			{ 0.1481, -0.458, 0.636, 1.494, -1.828, 0.982, -0.198 },
			{ 0.151, -0.508, 0.607, 1.497, -1.795, 0.96, -0.266 },
			{ 0.1538, -0.555, 0.561, 1.49, -1.771, 0.969, -0.299 },
			{ 0.1567, -0.582, 0.512, 1.486, -1.762, 0.977, -0.33 },
			{ 0.1595, -0.6, 0.465, 1.476, -1.752, 0.995, -0.355 },
			{ 0.1624, -0.6, 0.47, 1.487, -1.726, 1.022, -0.389 },
			{ 0.1652, -0.603, 0.511, 1.465, -1.674, 1.085, -0.384 },
			{ 0.1681, -0.589, 0.563, 1.466, -1.616, 1.127, -0.42 },
			{ 0.1709, -0.575, 0.603, 1.463, -1.576, 1.168, -0.443 },
			{ 0.1738, -0.563, 0.625, 1.461, -1.528, 1.214, -0.478 },
			{ 0.1766, -0.552, 0.637, 1.474, -1.458, 1.262, -0.54 },
			{ 0.1795, -0.545, 0.641, 1.501, -1.36, 1.31, -0.638 },
			{ 0.1838, -0.546, 0.63, 1.481, -1.294, 1.396, -0.698 },
			{ 0.188, -0.542, 0.602, 1.508, -1.017, 1.472, -0.988 },
			{ 0.1923, -0.537, 0.575, 1.572, 0.134, 1.502, -2.153 },
			{ 0.1966, -0.526, 0.568, 1.533, 1.237, 1.453, -3.226 },
			{ 0.2009, -0.502, 0.578, 1.508, 1.521, 1.366, -3.486 },
			{ 0.2051, -0.468, 0.613, 1.459, 1.712, 1.276, -3.644 },
			{ 0.2094, -0.431, 0.65, 1.45, 1.773, 1.191, -3.681 },
			{ 0.2137, -0.393, 0.692, 1.45, 1.806, 1.115, -3.692 },
			{ 0.218, -0.359, 0.725, 1.461, 1.83, 1.051, -3.696 },
			{ 0.2222, -0.335, 0.754, 1.457, 1.869, 1.001, -3.711 },
			{ 0.2265, -0.312, 0.767, 1.467, 1.869, 0.976, -3.697 },
			{ 0.2308, -0.304, 0.781, 1.485, 1.881, 0.95, -3.703 },
			{ 0.2351, -0.298, 0.79, 1.482, 1.899, 0.939, -3.711 },
			{ 0.2393, -0.292, 0.798, 1.472, 1.912, 0.935, -3.714 },
			{ 0.2436, -0.29, 0.799, 1.469, 1.916, 0.935, -3.716 },
			{ 0.2564, -0.29, 0.798, 1.469, 1.916, 0.935, -3.716 },
			{ 0.359, -0.284, 0.796, 1.473, 1.916, 0.935, -3.716 },
			{ 0.4615, -0.279, 0.793, 1.476, 1.917, 0.936, -3.717 },
			{ 0.5641, -0.144, 0.878, 1.471, 1.917, 0.936, -3.718 },
			{ 0.6615, -0.015, 0.958, 1.466, 1.917, 0.936, -3.718 },
			{ 0.6718, -0.001, 0.983, 1.464, 1.92, 0.937, -3.719 },
			{ 0.6769, -0.021, 1.036, 1.461, 1.935, 0.96, -3.737 },
			{ 0.6803, -0.074, 1.087, 1.455, 1.963, 1.012, -3.773 },
			{ 0.6838, -0.14, 1.143, 1.446, 2.011, 1.08, -3.835 },
			{ 0.6872, -0.248, 1.177, 1.439, 2.131, 1.17, -3.989 },
			{ 0.6906, -0.365, 1.192, 1.436, 2.357, 1.251, -4.245 },
			{ 0.694, -0.496, 1.17, 1.405, 2.779, 1.267, -4.715 },
			{ 0.6974, -0.665, 1.121, 1.292, 3.137, 1.148, -5.123 },
			{ 0.7009, -0.822, 1.078, 1.166, 3.322, 1.004, -5.328 },
			{ 0.7043, -0.907, 1.054, 1.101, 3.442, 0.919, -5.445 },
			{ 0.7077, -0.926, 1.039, 1.111, 3.546, 0.902, -5.56 },
			{ 0.7111, -0.918, 1.078, 1.094, 3.551, 0.877, -5.547 },
			{ 0.7145, -0.909, 1.127, 1.057, 3.466, 0.827, -5.463 },
			{ 0.7179, -0.831, 1.203, 1.079, 3.404, 0.837, -5.378 },
			{ 0.7214, -0.612, 1.309, 1.209, 3.341, 0.978, -5.254 },
			{ 0.7248, -0.42, 1.407, 1.279, 3.275, 1.082, -5.09 },
			{ 0.7282, -0.233, 1.477, 1.329, 3.196, 1.136, -4.874 },
			{ 0.7316, -0.021, 1.505, 1.393, 3.018, 1.173, -4.574 },
			{ 0.735, 0.171, 1.486, 1.427, 2.843, 1.155, -4.294 },
			{ 0.7385, 0.333, 1.425, 1.426, 2.743, 1.092, -4.112 },
			{ 0.7419, 0.49, 1.356, 1.417, 2.655, 1.006, -3.96 },
			{ 0.7453, 0.619, 1.253, 1.419, 2.533, 0.925, -3.815 },
			{ 0.7487, 0.707, 1.184, 1.382, 2.517, 0.819, -3.772 },
			{ 0.7521, 0.725, 1.203, 1.266, 2.675, 0.659, -3.854 },
			{ 0.7556, 0.745, 1.201, 1.187, 2.769, 0.539, -3.884 },
			{ 0.759, 0.758, 1.172, 1.139, 2.793, 0.446, -3.864 },
			{ 0.7624, 0.717, 1.104, 1.141, 2.749, 0.372, -3.828 },
			{ 0.7658, 0.658, 1.058, 1.165, 2.713, 0.334, -3.82 },
			{ 0.7692, 0.652, 1.051, 1.136, 2.736, 0.358, -3.835 },
			{ 0.7726, 0.629, 1.032, 1.123, 2.731, 0.415, -3.863 },
			{ 0.7761, 0.599, 1.017, 1.112, 2.728, 0.477, -3.898 },
			{ 0.7795, 0.562, 0.989, 1.104, 2.718, 0.579, -3.956 },
			{ 0.7829, 0.518, 0.942, 1.112, 2.678, 0.694, -4.009 },
			{ 0.7859, 0.472, 0.911, 1.126, 2.675, 0.807, -4.079 },
			{ 0.7885, 0.4, 0.87, 1.117, 2.716, 0.882, -4.196 },
			{ 0.791, 0.306, 0.824, 1.082, 2.797, 0.917, -4.356 },
			{ 0.7936, 0.203, 0.79, 1.095, 2.906, 0.968, -4.542 },
			{ 0.7962, 0.043, 0.769, 1.152, 3.079, 0.956, -4.786 },
			{ 0.7987, -0.032, 0.749, 1.16, 3.294, 0.994, -5.07 },
			{ 0.8013, -0.024, 0.728, 1.106, 3.633, 1.077, -5.466 },
			{ 0.8038, -0.097, 0.711, 1.089, 3.885, 1.026, -5.76 },
			{ 0.8064, -0.179, 0.666, 1.098, 4.012, 0.96, -5.965 },
			{ 0.809, -0.233, 0.67, 1.179, 4.258, 0.921, -6.228 },
			{ 0.8115, -0.299, 0.701, 1.218, 4.423, 0.869, -6.266 },
			{ 0.8141, -0.388, 0.739, 1.086, 4.357, 0.812, -5.983 },
			{ 0.8167, -0.507, 0.767, 0.885, 4.202, 0.745, -5.658 },
			{ 0.8192, -0.59, 0.746, 0.747, 4.053, 0.725, -5.472 },
			{ 0.8218, -0.618, 0.726, 0.684, 3.949, 0.74, -5.422 },
			{ 0.8244, -0.588, 0.7, 0.671, 3.919, 0.787, -5.518 },
			{ 0.8269, -0.493, 0.709, 0.764, 4.036, 0.824, -5.764 },
			{ 0.8295, -0.378, 0.754, 0.866, 4.183, 0.737, -6.065 },
			{ 0.8321, -0.332, 0.734, 0.881, 4.216, 0.572, -6.208 },
			{ 0.8346, -0.363, 0.653, 0.849, 4.209, 0.398, -6.174 },
			{ 0.8372, -0.272, 0.604, 0.964, 4.212, 0.27, -6.262 },
			{ 0.8397, -0.184, 0.569, 1.127, 4.244, 0.223, -6.37 },
			{ 0.8423, -0.179, 0.488, 1.188, 4.261, 0.202, -6.383 },
			{ 0.8449, -0.159, 0.411, 1.276, 4.272, 0.182, -6.412 },
			{ 0.85, -0.121, 0.308, 1.437, 4.279, 0.174, -6.427 },
			{ 0.8551, -0.068, 0.2, 1.548, 4.277, 0.173, -6.427 },
			{ 0.8603, -0.015, 0.14, 1.622, 4.287, 0.171, -6.428 },
			{ 0.8654, 0.031, 0.149, 1.645, 4.315, 0.167, -6.43 },
			{ 0.8705, 0.057, 0.172, 1.613, 4.364, 0.16, -6.432 },
			{ 0.8756, 0.058, 0.159, 1.559, 4.43, 0.15, -6.433 },
			{ 0.8808, 0.075, 0.132, 1.493, 4.513, 0.138, -6.435 },
			{ 0.8859, 0.091, 0.092, 1.411, 4.613, 0.123, -6.436 },
			{ 0.891, 0.104, 0.043, 1.317, 4.728, 0.106, -6.435 },
			{ 0.8962, 0.116, -0.003, 1.211, 4.856, 0.088, -6.431 },
			{ 0.9013, 0.123, -0.04, 1.096, 4.995, 0.069, -6.423 },
			{ 0.9064, 0.129, -0.054, 0.976, 5.143, 0.05, -6.413 },
			{ 0.9115, 0.132, -0.047, 0.852, 5.295, 0.034, -6.4 },
			{ 0.9167, 0.131, -0.028, 0.728, 5.448, 0.019, -6.385 },
			{ 0.9218, 0.126, -0.01, 0.607, 5.596, 0.008, -6.368 },
			{ 0.9269, 0.116, 0, 0.49, 5.735, 0, -6.352 },
			{ 0.9321, 0.104, 0.004, 0.382, 5.862, -0.004, -6.335 },
			{ 0.9372, 0.088, 0.003, 0.283, 5.975, -0.006, -6.321 },
			{ 0.9423, 0.072, -0.001, 0.198, 6.07, -0.006, -6.309 },
			{ 0.9474, 0.055, -0.005, 0.128, 6.147, -0.005, -6.299 },
			{ 0.9526, 0.04, -0.008, 0.074, 6.206, -0.004, -6.292 },
			{ 0.9577, 0.027, -0.009, 0.036, 6.246, -0.003, -6.287 },
			{ 0.9628, 0.016, -0.008, 0.013, 6.27, -0.001, -6.285 },
			{ 0.9679, 0.008, -0.005, 0.003, 6.28, -0.001, -6.283 },
			{ 0.9731, 0.003, -0.002, 0, 6.283, 0, -6.283 },
			{ 0.9782, 0.001, 0, 0, 6.283, 0, -6.283 },
			{ 0.9833, 0, 0, 0, 6.283, 0, -6.283 },
			{ 0.9885, 0, 0, 0, 6.283, 0, -6.283 },
			{ 0.9936, 0, 0, 0, 6.283, 0, -6.283 },
			{ 1, 0, 0, 0, 6.283, 0, -6.283 },
		},
	},
	-- ATTENTE A (1,20 s) : le manche libre saute hors du poing, hésite en l'air, retombe, clac (0,62).
	attenteSwitchbackA = {
		duree = 1.2,
		sons = { { 0, "switchbackAttenteA" } },
		eclats = { { 0.62, 2 } }, -- (secondes, grains)
		pieces = {
			Ecart = { { 0, 0, "lin" }, { 0.0417, 0, "lin" }, { 0.0486, 0.01, "lin" }, { 0.0556, 0.037, "lin" }, { 0.0625, 0.078, "lin" }, { 0.0729, 0.162, "lin" }, { 0.1042, 0.479, "lin" }, { 0.1181, 0.602, "lin" }, { 0.1285, 0.668, "lin" }, { 0.1389, 0.7, "lin" }, { 0.5833, 0.71, "lin" }, { 0.625, 0.705, "lin" }, { 0.6389, 0.684, "lin" }, { 0.6528, 0.646, "lin" }, { 0.6667, 0.596, "lin" }, { 0.684, 0.519, "lin" }, { 0.7396, 0.233, "lin" }, { 0.7604, 0.135, "lin" }, { 0.7812, 0.058, "lin" }, { 0.7986, 0.016, "lin" }, { 0.816, 0, "lin" }, { 1, 0, "lin" } },
			Hausse = { { 0, 0, "lin" }, { 0.0417, 0, "lin" }, { 0.0486, -0.007, "lin" }, { 0.0556, -0.027, "lin" }, { 0.0625, -0.057, "lin" }, { 0.0729, -0.119, "lin" }, { 0.1146, -0.424, "lin" }, { 0.125, -0.48, "lin" }, { 0.1354, -0.513, "lin" }, { 0.1562, -0.52, "lin" }, { 0.3542, -0.523, "lin" }, { 0.6285, -0.512, "lin" }, { 0.6458, -0.487, "lin" }, { 0.6667, -0.436, "lin" }, { 0.691, -0.355, "lin" }, { 0.7569, -0.11, "lin" }, { 0.7778, -0.051, "lin" }, { 0.7951, -0.016, "lin" }, { 0.816, 0, "lin" }, { 1, 0, "lin" } },
			Avance = { { 0, 0, "lin" }, { 0.0417, 0, "lin" }, { 0.0486, -0.008, "lin" }, { 0.0556, -0.032, "lin" }, { 0.0625, -0.069, "lin" }, { 0.0729, -0.143, "lin" }, { 0.1042, -0.421, "lin" }, { 0.1181, -0.53, "lin" }, { 0.1285, -0.587, "lin" }, { 0.1389, -0.615, "lin" }, { 0.5625, -0.621, "lin" }, { 0.6215, -0.619, "lin" }, { 0.6354, -0.604, "lin" }, { 0.6493, -0.575, "lin" }, { 0.6667, -0.522, "lin" }, { 0.684, -0.455, "lin" }, { 0.7396, -0.204, "lin" }, { 0.7604, -0.119, "lin" }, { 0.7812, -0.051, "lin" }, { 0.7986, -0.014, "lin" }, { 0.816, 0, "lin" }, { 1, 0, "lin" } },
			Lame = { { 0, 0, "lin" }, { 0.5167, 0, "lin" }, { 0.5312, 2.1, "lin" }, { 0.5486, 3, "lin" }, { 0.566, 2.3, "lin" }, { 0.5833, 0, "lin" }, { 1, 0, "lin" } },
			MancheA = { { 0, 0, "lin" }, { 0.1493, 0, "lin" }, { 0.1528, 3.7, "lin" }, { 0.1632, 16.9, "lin" }, { 0.1771, 33.4, "lin" }, { 0.1979, 55.4, "lin" }, { 0.2188, 74.3, "lin" }, { 0.2292, 82.6, "lin" }, { 0.2431, 92.4, "lin" }, { 0.2639, 104.5, "lin" }, { 0.2743, 109.4, "lin" }, { 0.2882, 114.6, "lin" }, { 0.309, 119.9, "lin" }, { 0.3194, 121.3, "lin" }, { 0.3333, 122, "lin" }, { 0.3438, 121.6, "lin" }, { 0.3576, 119.9, "lin" }, { 0.3785, 114.6, "lin" }, { 0.3889, 110.8, "lin" }, { 0.4028, 104.5, "lin" }, { 0.4236, 92.4, "lin" }, { 0.4444, 77.2, "lin" }, { 0.4549, 68.4, "lin" }, { 0.4688, 55.4, "lin" }, { 0.4826, 41.1, "lin" }, { 0.4931, 29.4, "lin" }, { 0.5167, 0, "lin" }, { 0.5347, 5.1, "lin" }, { 0.5451, 6.6, "lin" }, { 0.5556, 7, "lin" }, { 0.5729, 5.2, "lin" }, { 0.5938, 0, "lin" }, { 1, 0, "lin" } },
		},
		droite = {
			{ 0, 0, 0, 0, 0, 0, 0 },
			{ 0.0167, 0.003, 0.01, 0.011, 0.003, -0.001, -0.006 },
			{ 0.0333, 0.011, 0.037, 0.043, 0.012, -0.005, -0.021 },
			{ 0.05, 0.013, 0.06, 0.082, 0.025, -0.01, -0.045 },
			{ 0.0667, -0.041, -0.011, 0.09, 0.041, -0.017, -0.074 },
			{ 0.0833, -0.143, -0.142, 0.067, 0.059, -0.027, -0.107 },
			{ 0.1, -0.274, -0.284, 0.025, 0.078, -0.037, -0.142 },
			{ 0.1167, -0.403, -0.393, -0.016, 0.097, -0.049, -0.176 },
			{ 0.1333, -0.494, -0.432, -0.033, 0.115, -0.061, -0.208 },
			{ 0.15, -0.519, -0.384, -0.007, 0.13, -0.072, -0.237 },
			{ 0.1667, -0.529, -0.335, 0.02, 0.142, -0.081, -0.259 },
			{ 0.1833, -0.537, -0.302, 0.038, 0.15, -0.087, -0.274 },
			{ 0.2, -0.539, -0.291, 0.044, 0.152, -0.089, -0.279 },
			{ 0.2167, -0.539, -0.29, 0.045, 0.153, -0.09, -0.28 },
			{ 0.2333, -0.538, -0.285, 0.046, 0.154, -0.091, -0.283 },
			{ 0.25, -0.537, -0.279, 0.048, 0.156, -0.094, -0.288 },
			{ 0.2667, -0.536, -0.271, 0.05, 0.159, -0.096, -0.293 },
			{ 0.2833, -0.535, -0.262, 0.053, 0.162, -0.099, -0.299 },
			{ 0.3, -0.534, -0.252, 0.055, 0.165, -0.103, -0.306 },
			{ 0.3167, -0.532, -0.243, 0.058, 0.168, -0.106, -0.312 },
			{ 0.3333, -0.531, -0.235, 0.06, 0.17, -0.109, -0.318 },
			{ 0.35, -0.531, -0.229, 0.061, 0.172, -0.111, -0.322 },
			{ 0.3667, -0.53, -0.224, 0.063, 0.173, -0.113, -0.325 },
			{ 0.3833, -0.53, -0.223, 0.063, 0.174, -0.113, -0.326 },
			{ 0.4, -0.528, -0.226, 0.063, 0.172, -0.111, -0.321 },
			{ 0.4167, -0.525, -0.236, 0.063, 0.168, -0.106, -0.308 },
			{ 0.4333, -0.519, -0.251, 0.063, 0.163, -0.098, -0.289 },
			{ 0.45, -0.513, -0.267, 0.062, 0.156, -0.089, -0.267 },
			{ 0.4667, -0.507, -0.284, 0.061, 0.148, -0.08, -0.245 },
			{ 0.4833, -0.501, -0.299, 0.06, 0.141, -0.072, -0.224 },
			{ 0.5, -0.497, -0.311, 0.058, 0.136, -0.066, -0.208 },
			{ 0.5167, -0.495, -0.318, 0.057, 0.133, -0.063, -0.198 },
			{ 0.5333, -0.515, -0.334, 0.058, 0.133, -0.084, -0.23 },
			{ 0.55, -0.531, -0.364, 0.053, 0.127, -0.092, -0.249 },
			{ 0.5667, -0.538, -0.399, 0.045, 0.118, -0.086, -0.25 },
			{ 0.5833, -0.532, -0.423, 0.036, 0.11, -0.064, -0.229 },
			{ 0.6, -0.537, -0.437, 0.033, 0.107, -0.064, -0.233 },
			{ 0.6167, -0.536, -0.44, 0.031, 0.106, -0.064, -0.231 },
			{ 0.6333, -0.521, -0.435, 0.033, 0.104, -0.062, -0.226 },
			{ 0.65, -0.484, -0.409, 0.046, 0.1, -0.059, -0.218 },
			{ 0.6667, -0.43, -0.365, 0.066, 0.095, -0.055, -0.207 },
			{ 0.6833, -0.365, -0.308, 0.09, 0.089, -0.051, -0.194 },
			{ 0.7, -0.294, -0.241, 0.115, 0.083, -0.046, -0.179 },
			{ 0.7167, -0.221, -0.169, 0.138, 0.075, -0.041, -0.162 },
			{ 0.7333, -0.152, -0.095, 0.157, 0.067, -0.036, -0.145 },
			{ 0.75, -0.09, -0.026, 0.168, 0.059, -0.031, -0.127 },
			{ 0.7667, -0.039, 0.033, 0.172, 0.05, -0.025, -0.108 },
			{ 0.7833, -0.002, 0.076, 0.166, 0.042, -0.021, -0.09 },
			{ 0.8, 0.02, 0.097, 0.149, 0.034, -0.016, -0.073 },
			{ 0.8167, 0.023, 0.089, 0.12, 0.026, -0.012, -0.056 },
			{ 0.8333, 0.017, 0.065, 0.088, 0.019, -0.009, -0.041 },
			{ 0.85, 0.012, 0.044, 0.059, 0.013, -0.006, -0.027 },
			{ 0.8667, 0.007, 0.026, 0.034, 0.007, -0.003, -0.016 },
			{ 0.8833, 0.003, 0.012, 0.016, 0.003, -0.001, -0.007 },
			{ 0.9, 0.001, 0.003, 0.004, 0.001, 0, -0.002 },
			{ 0.9167, 0, 0, 0, 0, 0, 0 },
			{ 0.9333, 0, 0, 0, 0, 0, 0 },
			{ 0.95, 0, 0, 0, 0, 0, 0 },
			{ 0.9667, 0, 0, 0, 0, 0, 0 },
			{ 0.9833, 0, 0, 0, 0, 0, 0 },
			{ 1, 0, 0, 0, 0, 0, 0 },
		},
	},
	-- ATTENTE B (1,40 s) : le manche passe par-dessus et se ferme sur la lame (0,42), les deux plongent, tout se rouvre, clac (0,86).
	attenteSwitchbackB = {
		duree = 1.4,
		sons = { { 0, "switchbackAttenteB" } },
		eclats = { { 0.42, 2 }, { 0.86, 3 } }, -- (secondes, grains)
		pieces = {
			Ecart = { { 0, 0, "lin" }, { 0.0357, 0, "lin" }, { 0.0417, 0.007, "lin" }, { 0.0476, 0.025, "lin" }, { 0.0625, 0.113, "lin" }, { 0.0893, 0.332, "lin" }, { 0.0982, 0.397, "lin" }, { 0.1071, 0.447, "lin" }, { 0.1161, 0.476, "lin" }, { 0.2411, 0.475, "lin" }, { 0.2589, 0.483, "lin" }, { 0.2768, 0.515, "lin" }, { 0.2857, 0.548, "lin" }, { 0.2946, 0.598, "lin" }, { 0.3036, 0.668, "lin" }, { 0.3125, 0.756, "lin" }, { 0.3214, 0.863, "lin" }, { 0.3304, 0.939, "lin" }, { 0.3393, 0.869, "lin" }, { 0.3482, 0.816, "lin" }, { 0.3571, 0.777, "lin" }, { 0.3661, 0.751, "lin" }, { 0.3839, 0.733, "lin" }, { 0.5089, 0.737, "lin" }, { 0.5268, 0.776, "lin" }, { 0.5357, 0.814, "lin" }, { 0.5446, 0.864, "lin" }, { 0.5536, 0.932, "lin" }, { 0.5625, 0.856, "lin" }, { 0.5714, 0.756, "lin" }, { 0.5804, 0.671, "lin" }, { 0.5893, 0.605, "lin" }, { 0.6071, 0.528, "lin" }, { 0.625, 0.491, "lin" }, { 0.6429, 0.478, "lin" }, { 0.6786, 0.472, "lin" }, { 0.7024, 0.433, "lin" }, { 0.7292, 0.349, "lin" }, { 0.7917, 0.102, "lin" }, { 0.8185, 0.026, "lin" }, { 0.8423, 0, "lin" }, { 1, 0, "lin" } },
			Hausse = { { 0, 0, "lin" }, { 0.0357, 0, "lin" }, { 0.0417, -0.012, "lin" }, { 0.0476, -0.045, "lin" }, { 0.0536, -0.095, "lin" }, { 0.0625, -0.196, "lin" }, { 0.0893, -0.573, "lin" }, { 0.1012, -0.717, "lin" }, { 0.1071, -0.771, "lin" }, { 0.1131, -0.81, "lin" }, { 0.122, -0.83, "lin" }, { 0.2411, -0.798, "lin" }, { 0.2589, -0.787, "lin" }, { 0.2768, -0.757, "lin" }, { 0.2946, -0.693, "lin" }, { 0.3036, -0.646, "lin" }, { 0.3214, -0.528, "lin" }, { 0.3304, -0.358, "lin" }, { 0.3482, -0.239, "lin" }, { 0.3571, -0.197, "lin" }, { 0.375, -0.15, "lin" }, { 0.4018, -0.131, "lin" }, { 0.4911, -0.14, "lin" }, { 0.5089, -0.152, "lin" }, { 0.5179, -0.169, "lin" }, { 0.5268, -0.195, "lin" }, { 0.5357, -0.234, "lin" }, { 0.5536, -0.345, "lin" }, { 0.5625, -0.498, "lin" }, { 0.5804, -0.653, "lin" }, { 0.5893, -0.717, "lin" }, { 0.5982, -0.756, "lin" }, { 0.6071, -0.776, "lin" }, { 0.625, -0.797, "lin" }, { 0.6786, -0.797, "lin" }, { 0.6964, -0.755, "lin" }, { 0.7143, -0.676, "lin" }, { 0.7351, -0.554, "lin" }, { 0.7768, -0.27, "lin" }, { 0.7946, -0.159, "lin" }, { 0.8125, -0.069, "lin" }, { 0.8274, -0.019, "lin" }, { 0.8423, 0, "lin" }, { 1, 0, "lin" } },
			Avance = { { 0, 0, "lin" }, { 0.0357, 0, "lin" }, { 0.0417, -0.008, "lin" }, { 0.0476, -0.032, "lin" }, { 0.0536, -0.067, "lin" }, { 0.0625, -0.14, "lin" }, { 0.0893, -0.409, "lin" }, { 0.0982, -0.488, "lin" }, { 0.1101, -0.564, "lin" }, { 0.119, -0.589, "lin" }, { 0.2143, -0.607, "lin" }, { 0.2679, -0.603, "lin" }, { 0.2946, -0.587, "lin" }, { 0.3304, -0.535, "lin" }, { 0.3571, -0.586, "lin" }, { 0.3839, -0.603, "lin" }, { 0.5089, -0.599, "lin" }, { 0.5357, -0.576, "lin" }, { 0.5536, -0.543, "lin" }, { 0.6071, -0.602, "lin" }, { 0.6607, -0.608, "lin" }, { 0.6845, -0.598, "lin" }, { 0.6964, -0.573, "lin" }, { 0.7083, -0.535, "lin" }, { 0.7321, -0.434, "lin" }, { 0.7946, -0.117, "lin" }, { 0.8125, -0.05, "lin" }, { 0.8274, -0.014, "lin" }, { 0.8423, 0, "lin" }, { 1, 0, "lin" } },
			Lame = { { 0, 0, "lin" }, { 0.3, 0, "lin" }, { 0.3155, 16.8, "lin" }, { 0.3333, 33.6, "lin" }, { 0.3512, 47.7, "lin" }, { 0.3661, 57.5, "lin" }, { 0.3839, 66.6, "lin" }, { 0.4018, 73.1, "lin" }, { 0.4196, 76.9, "lin" }, { 0.4345, 78, "lin" }, { 0.4524, 77.1, "lin" }, { 0.4732, 73.6, "lin" }, { 0.4911, 68.3, "lin" }, { 0.5119, 59.7, "lin" }, { 0.5327, 48.3, "lin" }, { 0.5536, 34.1, "lin" }, { 0.5714, 19.8, "lin" }, { 0.5923, 0.6, "lin" }, { 0.622, 3, "lin" }, { 0.6339, 2.4, "lin" }, { 0.6518, 0, "lin" }, { 1, 0, "lin" } },
			MancheA = { { 0, 0, "lin" }, { 0.1131, 0, "lin" }, { 0.125, 0.6, "lin" }, { 0.1369, 2.7, "lin" }, { 0.1488, 6.2, "lin" }, { 0.1607, 11.2, "lin" }, { 0.1726, 17.8, "lin" }, { 0.1875, 28, "lin" }, { 0.2024, 40.5, "lin" }, { 0.2173, 55.3, "lin" }, { 0.2351, 76.2, "lin" }, { 0.253, 100.4, "lin" }, { 0.2679, 123.1, "lin" }, { 0.2827, 148.1, "lin" }, { 0.3, 180, "lin" }, { 0.3125, 174, "lin" }, { 0.3244, 172, "lin" }, { 0.3363, 173.6, "lin" }, { 0.3512, 180, "lin" }, { 0.4018, 180, "lin" }, { 0.4137, 177.9, "lin" }, { 0.4196, 175.7, "lin" }, { 0.4286, 171.3, "lin" }, { 0.4375, 165.4, "lin" }, { 0.4464, 158.3, "lin" }, { 0.4554, 150.2, "lin" }, { 0.4673, 137.9, "lin" }, { 0.4851, 117.4, "lin" }, { 0.5357, 54.9, "lin" }, { 0.5476, 41.4, "lin" }, { 0.5595, 29.3, "lin" }, { 0.5714, 18.7, "lin" }, { 0.5833, 10.2, "lin" }, { 0.5952, 4, "lin" }, { 0.6042, 1.2, "lin" }, { 0.6143, 0, "lin" }, { 0.628, 5.1, "lin" }, { 0.6429, 7, "lin" }, { 0.6577, 5.1, "lin" }, { 0.6726, 0, "lin" }, { 1, 0, "lin" } },
		},
		droite = {
			{ 0, 0, 0, 0, 0, 0, 0 },
			{ 0.0143, 0.002, 0.018, 0.015, 0.003, -0.001, -0.006 },
			{ 0.0286, 0.008, 0.065, 0.057, 0.013, -0.004, -0.021 },
			{ 0.0429, 0.007, 0.111, 0.118, 0.027, -0.01, -0.044 },
			{ 0.0571, -0.05, 0.047, 0.189, 0.043, -0.016, -0.071 },
			{ 0.0714, -0.157, -0.095, 0.254, 0.062, -0.024, -0.1 },
			{ 0.0857, -0.291, -0.259, 0.306, 0.08, -0.033, -0.13 },
			{ 0.1, -0.422, -0.394, 0.344, 0.096, -0.041, -0.157 },
			{ 0.1143, -0.512, -0.457, 0.372, 0.11, -0.049, -0.178 },
			{ 0.1286, -0.534, -0.428, 0.396, 0.119, -0.054, -0.193 },
			{ 0.1429, -0.539, -0.409, 0.404, 0.123, -0.056, -0.199 },
			{ 0.1571, -0.542, -0.404, 0.403, 0.125, -0.057, -0.202 },
			{ 0.1714, -0.549, -0.393, 0.402, 0.129, -0.061, -0.212 },
			{ 0.1857, -0.557, -0.378, 0.402, 0.137, -0.067, -0.226 },
			{ 0.2, -0.564, -0.359, 0.405, 0.146, -0.075, -0.243 },
			{ 0.2143, -0.571, -0.338, 0.409, 0.155, -0.084, -0.263 },
			{ 0.2286, -0.576, -0.318, 0.414, 0.166, -0.094, -0.283 },
			{ 0.2429, -0.581, -0.297, 0.416, 0.175, -0.104, -0.303 },
			{ 0.2571, -0.582, -0.275, 0.411, 0.184, -0.113, -0.322 },
			{ 0.2714, -0.578, -0.251, 0.387, 0.192, -0.122, -0.337 },
			{ 0.2857, -0.563, -0.225, 0.334, 0.197, -0.128, -0.349 },
			{ 0.3, -0.53, -0.198, 0.23, 0.2, -0.132, -0.355 },
			{ 0.3143, -0.643, -0.22, 0.082, 0.17, -0.282, -0.589 },
			{ 0.3286, -0.649, -0.158, -0.099, 0.11, -0.409, -0.822 },
			{ 0.3429, -0.684, -0.035, -0.064, 0.025, -0.509, -1.056 },
			{ 0.3571, -0.709, 0.058, -0.018, -0.075, -0.577, -1.286 },
			{ 0.3714, -0.736, 0.113, 0.004, -0.178, -0.617, -1.499 },
			{ 0.3857, -0.764, 0.149, 0.008, -0.271, -0.634, -1.683 },
			{ 0.4, -0.791, 0.175, 0.002, -0.345, -0.636, -1.827 },
			{ 0.4143, -0.816, 0.194, -0.001, -0.395, -0.633, -1.923 },
			{ 0.4286, -0.831, 0.204, -0.001, -0.418, -0.63, -1.969 },
			{ 0.4429, -0.832, 0.197, -0.001, -0.417, -0.631, -1.963 },
			{ 0.4571, -0.824, 0.176, -0.003, -0.395, -0.634, -1.915 },
			{ 0.4714, -0.805, 0.144, -0.003, -0.355, -0.638, -1.828 },
			{ 0.4857, -0.779, 0.111, 0.002, -0.296, -0.638, -1.705 },
			{ 0.5, -0.747, 0.075, 0.004, -0.221, -0.627, -1.55 },
			{ 0.5143, -0.719, 0.027, -0.007, -0.137, -0.601, -1.368 },
			{ 0.5286, -0.694, -0.043, -0.035, -0.05, -0.554, -1.167 },
			{ 0.5429, -0.668, -0.147, -0.081, 0.029, -0.484, -0.957 },
			{ 0.5571, -0.651, -0.279, -0.087, 0.092, -0.389, -0.744 },
			{ 0.5714, -0.648, -0.348, 0.094, 0.133, -0.273, -0.531 },
			{ 0.5857, -0.548, -0.366, 0.242, 0.148, -0.14, -0.317 },
			{ 0.6, -0.507, -0.376, 0.33, 0.143, -0.079, -0.221 },
			{ 0.6143, -0.537, -0.389, 0.383, 0.142, -0.092, -0.237 },
			{ 0.6286, -0.55, -0.406, 0.406, 0.138, -0.093, -0.243 },
			{ 0.6429, -0.551, -0.436, 0.411, 0.129, -0.08, -0.237 },
			{ 0.6571, -0.555, -0.471, 0.408, 0.12, -0.069, -0.236 },
			{ 0.6714, -0.569, -0.499, 0.405, 0.114, -0.07, -0.248 },
			{ 0.6857, -0.558, -0.487, 0.406, 0.113, -0.07, -0.249 },
			{ 0.7, -0.52, -0.447, 0.407, 0.111, -0.068, -0.245 },
			{ 0.7143, -0.462, -0.39, 0.404, 0.107, -0.065, -0.236 },
			{ 0.7286, -0.39, -0.32, 0.397, 0.102, -0.061, -0.224 },
			{ 0.7429, -0.312, -0.242, 0.385, 0.095, -0.056, -0.209 },
			{ 0.7571, -0.232, -0.159, 0.368, 0.087, -0.051, -0.192 },
			{ 0.7714, -0.155, -0.076, 0.343, 0.079, -0.044, -0.173 },
			{ 0.7857, -0.087, 0.001, 0.313, 0.07, -0.038, -0.153 },
			{ 0.8, -0.032, 0.066, 0.277, 0.06, -0.032, -0.131 },
			{ 0.8143, 0.008, 0.113, 0.237, 0.05, -0.026, -0.11 },
			{ 0.8286, 0.028, 0.134, 0.193, 0.041, -0.021, -0.089 },
			{ 0.8429, 0.03, 0.121, 0.15, 0.032, -0.015, -0.069 },
			{ 0.8571, 0.023, 0.089, 0.11, 0.023, -0.011, -0.05 },
			{ 0.8714, 0.016, 0.061, 0.074, 0.015, -0.007, -0.034 },
			{ 0.8857, 0.009, 0.036, 0.044, 0.009, -0.004, -0.02 },
			{ 0.9, 0.004, 0.017, 0.02, 0.004, -0.002, -0.009 },
			{ 0.9143, 0.001, 0.004, 0.005, 0.001, 0, -0.002 },
			{ 0.9286, 0, 0, 0, 0, 0, 0 },
			{ 0.9429, 0, 0, 0, 0, 0, 0 },
			{ 0.9571, 0, 0, 0, 0, 0, 0 },
			{ 0.9714, 0, 0, 0, 0, 0, 0 },
			{ 0.9857, 0, 0, 0, 0, 0, 0 },
			{ 1, 0, 0, 0, 0, 0, 0 },
		},
	},
	-- COUP 1 de la vidéo : la main saute à droite, pointe en haut, et coupe en biais vers le bas à gauche ; la lame passe au réticule à 0,11 s, sort de l'écran,
	-- revient par le bas.
	coupSwitchback1 = {
		sons = { { 0.065, "switchbackSwish1", 1, 1 } },
		pieces = {},
		piste = construire({
			{ 0, 0, 0, 0, 0, 0, 0, 1 },
			{ 0.0083, 0.24, 0.206, 0.004, -0.019, 0.0378, -0.0772, 0.9961 },
			{ 0.0167, 0.675, 0.36, 0.021, -0.0695, 0.139, -0.2664, 0.9513 },
			{ 0.025, 0.905, 0.478, 0.109, -0.1276, 0.2792, -0.4881, 0.817 },
			{ 0.0333, 0.866, 0.701, 0.355, -0.1817, 0.414, -0.6618, 0.598 },
			{ 0.0417, 0.789, 1.001, 0.706, -0.2209, 0.4998, -0.7513, 0.3701 },
			{ 0.05, 0.78, 1.134, 0.935, -0.2381, 0.5294, -0.7782, 0.2398 },
			{ 0.0583, 0.501, 0.989, 0.933, -0.2389, 0.5034, -0.7926, 0.2478 },
			{ 0.0667, 0.101, 0.815, 0.918, -0.2606, 0.4949, -0.7911, 0.2477 },
			{ 0.075, -0.392, 0.658, 0.96, -0.3171, 0.5002, -0.7789, 0.2062 },
			{ 0.0833, -0.939, 0.567, 1.156, -0.4046, 0.5005, -0.7582, 0.1046 },
			{ 0.0917, -1.429, 0.535, 1.47, 0.4956, -0.4799, 0.7236, 0.0221 },
			{ 0.1, -1.825, 0.498, 1.802, 0.5744, -0.4403, 0.6783, 0.1269 },
			{ 0.1083, -2.096, 0.429, 2.083, 0.6528, -0.3942, 0.6137, 0.2046 },
			{ 0.1167, -2.256, 0.356, 2.308, 0.7287, -0.3236, 0.5539, 0.2396 },
			{ 0.125, -2.415, 0.243, 2.403, 0.7944, -0.2579, 0.4975, 0.2342 },
			{ 0.1333, -2.604, 0.102, 2.404, 0.8421, -0.2145, 0.4466, 0.213 },
			{ 0.1417, -2.873, -0.042, 2.397, 0.858, -0.1989, 0.4257, 0.2073 },
			{ 0.15, -3.219, -0.249, 2.395, 0.8593, -0.1971, 0.4227, 0.21 },
			{ 0.1583, -3.571, -0.509, 2.396, 0.859, -0.196, 0.4229, 0.2118 },
			{ 0.17, -4.07, -0.963, 2.401, 0.8569, -0.1955, 0.4268, 0.2127 },
			{ 0.1811, -4.55, -1.494, 2.408, 0.8539, -0.1961, 0.4331, 0.2118 },
			{ 0.1922, -4.603, -2.11, 2.422, 0.8483, -0.1943, 0.4433, 0.2146 },
			{ 0.2033, -4.621, -2.823, 2.434, 0.8426, -0.1938, 0.4538, 0.2156 },
			{ 0.2144, -4.598, -3.075, 2.434, 0.843, -0.1931, 0.4571, 0.2077 },
			{ 0.2256, -4.454, -3.05, 2.412, 0.8529, -0.189, 0.4559, 0.1701 },
			{ 0.2367, -4.204, -3.001, 2.37, 0.8669, -0.1812, 0.4523, 0.1053 },
			{ 0.2478, -3.863, -2.925, 2.306, 0.8794, -0.1693, 0.4445, 0.0182 },
			{ 0.2589, -3.45, -2.814, 2.221, -0.8853, 0.1529, -0.4308, 0.0857 },
			{ 0.27, -2.983, -2.663, 2.121, -0.88, 0.1317, -0.4102, 0.1998 },
			{ 0.2811, -2.486, -2.471, 2.015, -0.8611, 0.106, -0.3831, 0.3172 },
			{ 0.2922, -1.985, -2.241, 1.916, -0.8282, 0.0761, -0.3503, 0.4309 },
			{ 0.3033, -1.505, -1.988, 1.835, -0.7833, 0.0432, -0.3138, 0.5348 },
			{ 0.3144, -1.07, -1.73, 1.779, -0.7309, 0.0092, -0.2761, 0.624 },
			{ 0.3256, -0.702, -1.489, 1.748, -0.6771, -0.0232, -0.2401, 0.6953 },
			{ 0.3367, -0.417, -1.29, 1.736, -0.629, -0.0505, -0.2093, 0.747 },
			{ 0.3478, -0.232, -1.154, 1.735, -0.5943, -0.0696, -0.1875, 0.779 },
			{ 0.3589, -0.158, -1.098, 1.736, -0.5798, -0.0774, -0.1784, 0.7912 },
			{ 0.37, -0.175, -0.947, 1.736, -0.5782, -0.077, -0.1784, 0.7924 },
			{ 0.3811, -0.194, -0.78, 1.735, -0.5761, -0.0763, -0.1784, 0.794 },
			{ 0.3922, -0.213, -0.612, 1.733, -0.5735, -0.0754, -0.1785, 0.796 },
			{ 0.4033, -0.19, -0.538, 1.725, -0.5607, -0.0697, -0.1814, 0.8049 },
			{ 0.4144, -0.158, -0.484, 1.72, -0.5501, -0.0636, -0.185, 0.8119 },
			{ 0.4256, -0.125, -0.434, 1.711, -0.5438, -0.0523, -0.1883, 0.8162 },
			{ 0.4367, -0.087, -0.405, 1.671, -0.5341, -0.0214, -0.1906, 0.8234 },
			{ 0.455, -0.041, -0.351, 1.63, -0.5187, 0.018, -0.1994, 0.8312 },
			{ 0.4717, -0.005, -0.249, 1.673, -0.498, 0.0393, -0.212, 0.84 },
			{ 0.4883, 0.013, -0.179, 1.638, -0.4712, 0.0547, -0.2175, 0.853 },
			{ 0.505, 0.027, -0.113, 1.572, -0.4383, 0.0607, -0.22, 0.8693 },
			{ 0.5217, 0.058, -0.041, 1.513, -0.4057, 0.0915, -0.2179, 0.8829 },
			{ 0.5383, 0.067, 0.032, 1.44, -0.3677, 0.1107, -0.2132, 0.8984 },
			{ 0.555, 0.06, 0.1, 1.34, -0.3264, 0.112, -0.2065, 0.9156 },
			{ 0.5717, 0.059, 0.157, 1.214, -0.2848, 0.1142, -0.1943, 0.9317 },
			{ 0.5883, 0.062, 0.209, 1.094, -0.2451, 0.1311, -0.1767, 0.9442 },
			{ 0.605, 0.06, 0.25, 0.969, -0.213, 0.1486, -0.1568, 0.9529 },
			{ 0.6217, 0.051, 0.253, 0.826, -0.1805, 0.1435, -0.1394, 0.963 },
			{ 0.6383, 0.047, 0.253, 0.687, -0.1512, 0.1414, -0.1191, 0.9711 },
			{ 0.655, 0.046, 0.246, 0.577, -0.125, 0.148, -0.0996, 0.976 },
			{ 0.6717, 0.059, 0.229, 0.501, -0.1003, 0.1468, -0.0818, 0.9807 },
			{ 0.6883, 0.066, 0.194, 0.401, -0.0753, 0.125, -0.0638, 0.9872 },
			{ 0.705, 0.037, 0.135, 0.263, -0.0475, 0.0582, -0.0404, 0.9964 },
			{ 0.7217, 0.006, 0.081, 0.13, -0.025, 0.0224, -0.0205, 0.9992 },
			{ 0.7383, 0, 0.042, 0.058, -0.0093, 0.0128, -0.0089, 0.9998 },
			{ 0.755, -0.009, 0.014, 0.006, -0.0016, 0.002, -0.001, 1 },
			{ 0.7717, 0, 0, 0, 0, 0, 0, 1 },
			{ 0.78, 0, 0, 0, 0, 0, 0, 1 },
		}),
	},
	-- COUP 2 de la vidéo, le revers : poing en bas à droite, pointe en bas ; la lame balaie vers la gauche, passe au réticule à 0,105 s, reste tendue à
	-- gauche, sort par le bas.
	coupSwitchback2 = {
		sons = { { 0.06, "switchbackSwish2", 1, 1 } },
		pieces = {},
		piste = construire({
			{ 0, 0, 0, 0, 0, 0, 0, 1 },
			{ 0.0083, 0.212, -0.012, -0.077, 0.0148, 0.0971, -0.009, 0.9951 },
			{ 0.0167, 0.538, -0.011, -0.25, 0.0516, 0.3333, -0.0297, 0.9409 },
			{ 0.025, 0.606, 0.06, -0.306, 0.0949, 0.6086, -0.0509, 0.7861 },
			{ 0.0333, 0.464, 0.182, -0.046, 0.1265, 0.8205, -0.0636, 0.5539 },
			{ 0.0417, 0.367, 0.277, 0.348, 0.1398, 0.924, -0.0676, 0.3494 },
			{ 0.05, 0.194, 0.4, 0.504, 0.1421, 0.9511, -0.0674, 0.2658 },
			{ 0.0583, -0.46, 0.787, 0.584, 0.1331, 0.9712, -0.0658, 0.1865 },
			{ 0.0667, -1.067, 1.066, 0.644, 0.1066, 0.9842, -0.0663, 0.1251 },
			{ 0.075, -1.628, 1.137, 0.61, 0.0516, 0.9902, -0.0804, 0.102 },
			{ 0.0833, -2.206, 1.165, 0.641, -0.0109, 0.993, -0.0891, 0.0773 },
			{ 0.0917, -2.766, 1.196, 0.758, -0.0753, 0.9934, -0.0726, 0.0473 },
			{ 0.1, -3.148, 1.183, 0.867, -0.1346, 0.9898, -0.0333, 0.0331 },
			{ 0.1083, -3.37, 1.131, 0.956, -0.188, 0.9816, 0.0096, 0.0331 },
			{ 0.1167, -3.512, 1.067, 1.034, -0.2355, 0.9702, 0.0419, 0.0373 },
			{ 0.125, -3.636, 1.002, 1.068, -0.2754, 0.9599, 0.0467, 0.0252 },
			{ 0.1333, -3.738, 0.951, 1.063, 0.3056, -0.9514, -0.037, 0.0026 },
			{ 0.1417, -3.802, 0.922, 1.039, 0.3221, -0.9462, -0.0141, 0.0276 },
			{ 0.15, -3.841, 0.906, 1.024, 0.3304, -0.9431, 0.0091, 0.0366 },
			{ 0.1583, -3.874, 0.899, 1, 0.3353, -0.9415, 0.0126, 0.0322 },
			{ 0.17, -3.902, 0.868, 1.014, 0.3465, -0.9367, 0.0252, 0.0434 },
			{ 0.1811, -3.932, 0.834, 1.017, 0.3558, -0.9321, 0.0387, 0.0557 },
			{ 0.1922, -3.96, 0.794, 1.011, 0.3632, -0.9282, 0.0479, 0.0648 },
			{ 0.2033, -3.976, 0.741, 1.019, 0.3699, -0.9256, 0.043, 0.0676 },
			{ 0.2144, -3.983, 0.686, 1.032, 0.374, -0.9248, 0.0144, 0.0677 },
			{ 0.2256, -3.994, 0.633, 1.039, 0.3771, -0.923, -0.0173, 0.0742 },
			{ 0.2367, -4.016, 0.582, 1.025, 0.3797, -0.9208, -0.0344, 0.0817 },
			{ 0.2478, -4.04, 0.533, 0.993, 0.3811, -0.9209, -0.0325, 0.0753 },
			{ 0.2589, -4.05, 0.477, 1.005, 0.386, -0.918, -0.0349, 0.0839 },
			{ 0.27, -4.047, 0.424, 1.046, 0.3912, -0.9151, -0.041, 0.0881 },
			{ 0.2811, -4.047, 0.389, 1.069, 0.3931, -0.9153, -0.0495, 0.073 },
			{ 0.2922, -4.057, 0.365, 1.082, 0.3949, -0.9134, -0.0679, 0.0721 },
			{ 0.3033, -4.078, 0.345, 1.088, 0.3989, -0.9102, -0.0773, 0.08 },
			{ 0.3144, -4.109, 0.32, 1.089, 0.4046, -0.9072, -0.0724, 0.0897 },
			{ 0.3256, -4.145, 0.298, 1.086, 0.4105, -0.9047, -0.0582, 0.0985 },
			{ 0.3367, -4.207, 0.214, 1.121, 0.4185, -0.8985, -0.0576, 0.1196 },
			{ 0.3478, -4.287, 0.061, 1.216, 0.4315, -0.887, -0.0444, 0.158 },
			{ 0.3589, -4.374, -0.129, 1.346, 0.4423, -0.8739, -0.0315, 0.1994 },
			{ 0.37, -4.469, -0.408, 1.578, 0.4514, -0.8403, 0.0539, 0.2953 },
			{ 0.3811, -4.96, -0.853, 1.786, 0.44, -0.8072, 0.1204, 0.3747 },
			{ 0.3922, -4.971, -1.473, 1.791, 0.4352, -0.8081, 0.1369, 0.3727 },
			{ 0.4033, -4.983, -2.098, 1.79, 0.4316, -0.8097, 0.1498, 0.3683 },
			{ 0.4144, -4.995, -2.728, 1.785, 0.4291, -0.8119, 0.1592, 0.3625 },
			{ 0.4256, -5.007, -3.362, 1.777, 0.4275, -0.8143, 0.1658, 0.356 },
			{ 0.4367, -4.837, -3.327, 1.86, 0.3897, -0.8125, 0.1594, 0.4033 },
			{ 0.455, -3.435, -2.167, 2.223, 0.0937, -0.7193, 0.0912, 0.6823 },
			{ 0.4717, -1.556, -1.254, 2.107, -0.2894, -0.4508, -0.0309, 0.8438 },
			{ 0.4883, -0.378, -1.084, 1.807, -0.533, -0.1589, -0.1482, 0.8177 },
			{ 0.505, -0.17, -0.987, 1.736, -0.5786, -0.0772, -0.1784, 0.7921 },
			{ 0.5217, -0.213, -0.617, 1.733, -0.5736, -0.0754, -0.1785, 0.7959 },
			{ 0.5383, -0.153, -0.474, 1.719, -0.5489, -0.0625, -0.1856, 0.8126 },
			{ 0.555, -0.075, -0.396, 1.653, -0.5304, -0.0097, -0.1919, 0.8257 },
			{ 0.5717, -0.016, -0.285, 1.661, -0.5066, 0.0319, -0.2079, 0.8362 },
			{ 0.5883, 0.014, -0.173, 1.631, -0.4681, 0.0554, -0.2178, 0.8546 },
			{ 0.605, 0.045, -0.068, 1.54, -0.4182, 0.0733, -0.2201, 0.8782 },
			{ 0.6217, 0.067, 0.036, 1.436, -0.3654, 0.1107, -0.213, 0.8994 },
			{ 0.6383, 0.059, 0.131, 1.276, -0.3049, 0.1127, -0.2008, 0.9241 },
			{ 0.655, 0.062, 0.209, 1.094, -0.2452, 0.131, -0.1768, 0.9442 },
			{ 0.6717, 0.055, 0.253, 0.904, -0.1978, 0.1479, -0.1489, 0.9575 },
			{ 0.6883, 0.047, 0.253, 0.694, -0.1528, 0.1411, -0.1203, 0.9707 },
			{ 0.705, 0.05, 0.241, 0.542, -0.1144, 0.1492, -0.0921, 0.9778 },
			{ 0.7217, 0.066, 0.199, 0.415, -0.0783, 0.1295, -0.066, 0.9863 },
			{ 0.7383, 0.022, 0.114, 0.21, -0.0386, 0.0402, -0.0323, 0.9979 },
			{ 0.755, 0.002, 0.047, 0.069, -0.0113, 0.0146, -0.0107, 0.9998 },
			{ 0.7717, -0.006, 0.007, 0.001, -0.0005, 0.0008, -0.0002, 1 },
			{ 0.78, 0, 0, 0, 0, 0, 0, 1 },
		}),
	},
	-- LA COUPE (0,30 s après le kill) : la coupe horizontale du Classic (trajet, main gauche, entrée par le bas), avec l'arc d'argent ; le son est celui du finisher.
	coupeSwitchback = {
		pieces = {},
	},
}

return M
