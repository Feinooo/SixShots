--[[
	SIX SHOTS — « ROPED IN », LE FINISHER DU SHERIFF BLACKTHORN (EPIC, 2027-01-02). ModuleScript « FinisherSheriffBlackthorn » dans
	ReplicatedStorage, lancé par Finishers via SkinsPremium. Objets : ReplicatedStorage.SheriffBlackthornEffets (docs/skins_v3/finishers/planted/
	objets.py). Moments : docs/skins_v3/DIRECTION_ARTISTIQUE.md §2, le son ST_Finisher est calé dessus (fiche.json, « instants »).
	  LA CORDE (1,60 s). 0,05 une corde vert-de-gris jaillit de l'impact et fait quatre tours autour d'elle (0,125 · 0,20 · 0,275 · 0,35). 0,35 CLAC,
	  le nœud se serre devant elle. 0,35 à 0,70 la corde tire : elle tourne comme une toupie. 0,70 POP, elle a disparu dans un nuage de fibres ;
	  les quatre boucles vides restent suspendues un instant, retombent une à une (0,92 · 0,98 · 1,04 · 1,10), et s'effacent.
	Un seul finisher (EPIC). La corde tient les bras et la taille, JAMAIS le cou ; elle n'est ni coupée, ni percée, ni écrasée : elle tourne, et pop.
	Tout est local, sans collision ni ombre, borné par les murs et le plafond, et disparaît à la fin. Chiffres et essais : NOTES.md.
]]
local M = {}
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local Color3 = require(ReplicatedStorage:WaitForChild("CouleursSkins")).pour(script) -- couleurs à 10 Robux : voir CouleursSkins
local O = require(ReplicatedStorage:WaitForChild("OutilsPremium"))
local seg, out3, in2, doux, outBack = O.seg, O.out3, O.in2, O.doux, O.outBack
local nombre, suite, emettre, unique = O.nombre, O.suite, O.emettre, O.unique

---------------------------------------------------------------------------
-- RÉGLAGES
---------------------------------------------------------------------------
local SON = { normal = "rbxassetid://114798657291856" } -- ST_Finisher.wav (à 0 : des bruits du jeu, aux mêmes moments)
local VOLUME = 0.85
local IMAGES = { -- (toutes déjà en ligne : rien à envoyer)
	poussiere = "rbxassetid://124907795471858", -- LT_Bouffee.png : un petit nuage rond
	eclat = "rbxassetid://112009485306965",     -- SB_Eclat.png : le reflet à quatre branches, au moment du nœud
	fibre = "rbxassetid://115614252751258",     -- PI_Poussiere.png : un petit losange net (les brins de corde)
}
local C = {
	FIN = 1.60, ECLAT = 0.70,
	TOURS = { 0.05, 0.35 }, SERRE = 0.06, NOEUD = 0.35, TOUPIE = { 0.35, 0.70 }, NUAGE = 0.64, CHUTE = { 0.92, 0.98, 1.04, 1.10 }, FOND = { 1.34, 1.54 },
}
M.SERIE_SPECIAL = nil -- (EPIC : une seule version)
M.NORMAL, M.IMAGES = C, IMAGES
function M.eclat() return C.ECLAT end

local TOURS = 2                   -- tours de toupie (plus vite, l'oeil ne suit plus : 48° par image à 60 images/s)
local LEVE = 0.60                 -- (studs) de combien la corde la soulève
local PRECESSION = 0.13           -- (rad) ... et de combien elle penche, comme une toupie
local LARGE = 2.00                -- (studs) la place qu'il faut autour d'elle ; moins : la corde la serre davantage
local K_MIN = 0.62                -- moins de place que ça (x LARGE) : pas de toupie, un nœud qui claque et un pop au même moment
local ETROITE = 0.76              -- sa largeur une fois les bras serrés contre elle
local PAS = 0.42                  -- (studs) d'un tour de corde au suivant
local RONDE = 1.18                -- (studs) le rayon des boucles vides

-- les teintes repères (la liste et leur rôle : NOTES.md). Les sommets sont peints en gris : cette teinte est celle des torons, les creux sont plus sombres
local CORDE = Color3.fromRGB(170, 178, 156)     -- la corde, le nœud (le micarta vert-de-gris du couteau)
local FIBRE = Color3.fromRGB(206, 212, 192)     -- les brins qui volent, les traits de vitesse
local BOUFFEE = Color3.fromRGB(208, 208, 194)   -- le nuage du pop
local ECLAIR = Color3.fromRGB(236, 240, 244)    -- l'éclat du nœud
local MATIERE, REFLET = "SmoothPlastic", 0      -- (à essayer dans le jeu : « Fabric », si l'atelier du Sheriff s'en sert pour sa crosse)
local HAUT = Vector3.yAxis
local PI = math.pi
local GROS = 1.80                 -- l'échelle qui donne à la corde sa grosseur (0,19 stud de rayon ; 1,45 = 0,15) : forme.py

local AUCUNE = "rbxassetid://0"
local function image(nom) return IMAGES[nom] ~= AUCUNE and IMAGES[nom] or "rbxasset://textures/particles/smoke_main.dds" end
local B = O.banque("SheriffBlackthornFinisher", SON, {}, {})

-- objets d'effets (lus une seule fois)
local NOMS = { "Quart", "Boucle", "Noeud", "Bout" }
local gab
local function charger()
	if not gab then
		local g = O.gabarits(ReplicatedStorage:FindFirstChild("SheriffBlackthornEffets"))
		for _, nom in ipairs(g and NOMS or {}) do
			if not g[nom] then return nil end -- (modèle pas encore arrivé en entier : ce kill se fera sans corde)
		end
		gab = g
	end
	return gab
end
task.spawn(function()
	if ReplicatedStorage:WaitForChild("SheriffBlackthornEffets", 20) then
		pcall(O.precharger, ReplicatedStorage.SheriffBlackthornEffets, IMAGES)
		pcall(charger)
	end
end)

---------------------------------------------------------------------------
-- LA VICTIME : ses membres, posés un par un autour des articulations R15 (le squelette des autres finishers de bundle)
---------------------------------------------------------------------------
-- ficelée : bien droite, les bras le long du corps, les jambes serrées, le menton levé (radians : { à plat face au tueur, vers l'avant })
local LIEE = {
	Waist = { 0, 0.05 }, Neck = { 0, 0.22 }, RightShoulder = { 0, 0 }, LeftShoulder = { 0, 0 }, RightElbow = { 0, 0 }, LeftElbow = { 0, 0 }, RightWrist = { 0, 0 }, LeftWrist = { 0, 0 },
	RightHip = { 0, 0 }, LeftHip = { 0, 0 }, RightKnee = { 0, 0 }, LeftKnee = { 0, 0 }, RightAnkle = { 0, 0 }, LeftAnkle = { 0, 0 },
}

-- { ordre = { membre... } parents d'abord, racine, articules } ; chaque membre : p, w0 (place au kill), w (place du moment),
-- c0 / c1inv (l'articulation chez le parent, chez lui), T0 (son angle au kill), suit (cheveux, chapeau, vêtement 3D)
local function squelette(f)
	local parPiece, liste, racine = {}, {}, nil
	for _, m in ipairs(f.corps.membres) do
		local e = { p = m.p, w0 = m.cf0, w = m.cf0, t0 = m.t0, taille = m.p.Size, decals = {} }
		local sm = m.p:FindFirstChildWhichIsA("SpecialMesh") -- (les chapeaux d'avant : la taille de la pièce n'y change rien, c'est Scale qui compte)
		if sm then e.sm, e.smTaille, e.smPlace = sm, sm.Scale, sm.Offset end
		parPiece[m.p] = e
		table.insert(liste, e)
		if m.p.Name == "LowerTorso" then racine = e end
	end
	for _, d in ipairs(f.corps.decals) do
		local e = parPiece[d.p.Parent]
		if e then table.insert(e.decals, d) end
	end
	if not racine then
		for _, e in ipairs(liste) do
			if e.p.Name == "UpperTorso" or e.p.Name == "Torso" then racine = e end
		end
	end
	racine = racine or liste[1]
	local joints, paires = {}, {}
	for _, e in ipairs(liste) do
		-- (les membres seulement : un vêtement 3D peut porter des repères du même nom)
		for _, a in ipairs(e.p.Parent == f.modele and e.p:GetChildren() or {}) do
			if a:IsA("Attachment") and string.sub(a.Name, -13) == "RigAttachment" then
				local nom = string.sub(a.Name, 1, -14)
				local p = paires[nom]
				if p then
					table.insert(joints, { nom = nom, a = p.e, b = e, ca = p.cf, cb = a.CFrame })
				else
					paires[nom] = { e = e, cf = a.CFrame }
				end
			end
		end
	end
	if #joints < 3 then
		for _, d in ipairs(f.modele:GetDescendants()) do
			if d:IsA("Motor6D") and LIEE[d.Name] and parPiece[d.Part0] and parPiece[d.Part1] then
				table.insert(joints, { nom = d.Name, a = parPiece[d.Part0], b = parPiece[d.Part1], ca = d.C0, cb = d.C1 })
			end
		end
	end
	local S = { ordre = { racine }, racine = racine }
	racine.pose = true
	local i = 1
	while S.ordre[i] do
		local e = S.ordre[i]
		for _, j in ipairs(joints) do
			local autre, c0, c1
			if j.a == e and not j.b.pose then
				autre, c0, c1 = j.b, j.ca, j.cb
			elseif j.b == e and not j.a.pose then
				autre, c0, c1 = j.a, j.cb, j.ca
			end
			if autre then
				autre.pose, autre.parent, autre.nom, autre.c0, autre.c1inv = true, e, j.nom, c0, c1:Inverse()
				autre.T0 = c0:Inverse() * (e.w0:Inverse() * autre.w0) * c1
				local b = LIEE[j.nom] or { 0, 0 }
				autre.but = CFrame.Angles(b[2], 0, b[1])
				table.insert(S.ordre, autre)
			end
		end
		i = i + 1
	end
	S.articules = #S.ordre
	for _, e in ipairs(liste) do
		if not e.pose then
			local w = e.p:FindFirstChildWhichIsA("Weld")
			local q = w and ((w.Part1 and parPiece[w.Part1]) or (w.Part0 and parPiece[w.Part0]))
			if not q or q == e or (q ~= racine and not q.c0) then
				local dMin = math.huge
				for k = 1, S.articules do
					local d = (S.ordre[k].w0.Position - e.w0.Position).Magnitude
					if d < dMin then q, dMin = S.ordre[k], d end
				end
			end
			e.parent, e.rel, e.suit = q, q.w0:Inverse() * e.w0, true
			table.insert(S.ordre, e)
		end
	end
	return S
end
local function articuler(f, racine, v)
	for _, e in ipairs(f.squelette.ordre) do
		if not e.parent then
			e.w = racine
		elseif e.c0 then
			e.w = e.parent.w * e.c0 * (v >= 1 and e.but or v <= 0 and e.T0 or e.T0:Lerp(e.but, v)) * e.c1inv
		else
			e.w = e.parent.w * e.rel
		end
	end
end
-- un membre serré de s dans le repère K (les bras rentrent contre le corps : rien n'est coupé ni écrasé)
local function serrer(f, e, K, s)
	local r = K:ToObjectSpace(e.w)
	local v = Vector3.new((r.RightVector * s).Magnitude, (r.UpVector * s).Magnitude, (r.LookVector * s).Magnitude)
	if e.v == nil or (e.v - v).Magnitude > 0.020 then
		e.v = v
		local t = e.taille * v
		e.p.Size = Vector3.new(math.max(t.X, 0.01), math.max(t.Y, 0.01), math.max(t.Z, 0.01))
		if e.sm and e.sm.Parent then e.sm.Scale, e.sm.Offset = e.smTaille * v, e.smPlace * v end
	end
	table.insert(f.bulkP, e.p)
	table.insert(f.bulkC, K * CFrame.new(r.Position * s) * r.Rotation)
end
local function opacite(e, k) -- (k : 0 visible, 1 disparue)
	if e.k == k then return end
	e.k = k
	e.p.Transparency = e.t0 + (1 - e.t0) * k
	for _, x in ipairs(e.decals) do x.p.Transparency = x.t0 + (1 - x.t0) * k end
end
local function effacer(f)
	if unique(f, "cache", 1) then O.cacherCorps(f.modele) end
end

---------------------------------------------------------------------------
-- LES MOUVEMENTS : des fonctions du temps seul
---------------------------------------------------------------------------
-- une pièce étirée (x, y, z de l'objet) : la corde s'ovalise autour d'elle et garde sa grosseur
local function poser(f, e, cf, s)
	local r = e.g.rel
	local v = Vector3.new((r.RightVector * s).Magnitude, (r.UpVector * s).Magnitude, (r.LookVector * s).Magnitude)
	if e.v == nil or (e.v - v).Magnitude > 0.030 then -- (un écart de 3 centièmes ne se voit pas ; réécrire une taille coûte)
		e.v = v
		e.p.Size = e.g.taille * v
	end
	table.insert(f.bulkP, e.p)
	table.insert(f.bulkC, cf * CFrame.new(r.Position * s) * r.Rotation)
end
local function toupie(t) -- (son angle : elle part lourdement, et finit à pleine vitesse)
	return 2 * PI * TOURS * seg(t, C.TOUPIE[1], C.TOUPIE[2]) ^ 1.4
end
-- le repère de la toupie : son milieu, debout, qui monte un peu, penche et tourne
local function repere(f, t)
	local u = seg(t, C.TOUPIE[1], C.TOUPIE[2])
	local a = toupie(t)
	-- (chaque tour de corde la secoue d'un côté, puis de l'autre)
	local coup = 0
	for i = 0, 3 do coup = coup + (i % 2 == 0 and 1 or -1) * 0.055 * O.pic(t - C.TOURS[1] - 0.075 * i, 0.03, 0.10) end
	local pen = PRECESSION * doux(seg(u, 0, 0.35)) * f.aise
	return CFrame.new(f.base + HAUT * f.leve * doux(u)) * f.axes * CFrame.Angles(pen * math.cos(a * 0.5), 0, pen * math.sin(a * 0.5) + coup * f.aise) * CFrame.Angles(0, a, 0)
end
local function serrage(f, t) -- (1 : la corde est lâche ; f.etroite : bien serrée ; elle s'affine encore un rien avant le pop)
	local s = 1 + (f.etroite - 1) * (0.45 * doux(seg(t, 0.05, 0.16)) + 0.55 * doux(seg(t, 0.16, 0.34)))
	s = s * (1 - 0.06 * O.pic(t - C.NOEUD, 0.03, 0.12))
	local fin = seg(t, C.ECLAT - 0.07, C.ECLAT) ^ 2
	return s * (1 - 0.16 * fin), 1 + 0.10 * fin
end

---------------------------------------------------------------------------
-- LA CORDE QUI SERRE : seize quarts de tour (ou quatre tours entiers quand il y a trop de kills à la fois)
---------------------------------------------------------------------------
local function hauteurTour(f, x) return f.yCorde + f.pas * (x - 2) end -- (x : de 0 à 4 tours ; l'hélice monte des hanches à la poitrine)
local function rayons(f, t)
	local s = serrage(f, t)
	return f.demiX * s + 0.13, f.demiZ + 0.20
end
local function poserQuarts(f, t, K)
	local rx, rz = rayons(f, t)
	for j, e in ipairs(f.quarts) do
		local i = j - 1
		local d = t - (C.TOURS[1] + i * (C.TOURS[2] - C.TOURS[1]) / 16)
		if d >= 0 then
			local lache = 1 + f.lache * (1 - out3(seg(d, 0, C.SERRE)))
			local impair = i % 2 == 1
			local x, z = math.min(rx * lache, math.max(f.rMax, f.rxSerre)), rz * lache
			local a, b = impair and z or x, impair and x or z
			local corde = math.sqrt(a * a + b * b)
			local pente = f.pas / 4 / corde
			O.voir(e, 0)
			-- (le quart va de +x à +z dans son repère ; il monte d'un quart de pas : penché autour de la corde de l'arc)
			poser(f, e, K * CFrame.Angles(0, -i * PI / 2, 0) * CFrame.new(0, hauteurTour(f, (i + 0.5) / 4) - pente * (b * b - a * a) / (2 * corde), 0)
				* CFrame.fromAxisAngle(Vector3.new(-b, 0, -a) / corde, pente), Vector3.new(a, GROS, b))
		end
	end
	for j, e in ipairs(f.tours) do -- (version légère)
		local d = t - (C.TOURS[1] + (j - 1) * 0.075)
		if d >= 0 then
			local lache = 1 + f.lache * (1 - out3(seg(d, 0, C.SERRE)))
			O.voir(e, 0)
			poser(f, e, K * CFrame.new(0, hauteurTour(f, j - 0.5), 0), Vector3.new(math.min(rx * lache, math.max(f.rMax, f.rxSerre)), GROS, rz * lache))
		end
	end
end

---------------------------------------------------------------------------
-- LES TRAITS DE VITESSE : des Beam calculés (pas des Trail) : aussi ronds à 20 images par seconde qu'à 120
---------------------------------------------------------------------------
local function base(p, x) -- (un repère dont X suit la courbe)
	local y = math.abs(x.Y) < 0.95 and HAUT or Vector3.xAxis
	local z = x:Cross(y).Unit
	return CFrame.fromMatrix(p, x, z:Cross(x), z)
end
local function ruban(f, h, rayon, phase, large, arc, couleur)
	local r = { lus = false, h = h, R = rayon, phase = phase, large = large, arc = arc }
	r.a0, r.a1 = Instance.new("Attachment"), Instance.new("Attachment")
	r.a0.Parent, r.a1.Parent = f.hA, f.hA
	local b = Instance.new("Beam")
	b.Attachment0, b.Attachment1 = r.a0, r.a1
	b.FaceCamera, b.Segments = true, 12
	b.Color = ColorSequence.new(couleur)
	b.LightEmission, b.LightInfluence, b.ZOffset = 0.05, 0.8, 0
	b.Enabled = false
	b.Parent = f.hA
	r.b = b
	return r
end
local function poserRuban(f, r, t, K)
	local u = seg(t, C.TOUPIE[1] + 0.06, C.TOUPIE[2])
	local o = math.min(seg(u, 0, 0.3), 1) * (1 - seg(t, C.ECLAT, C.ECLAT + 0.07))
	local actif = o * f.loin > 0.02
	if r.lus ~= actif then
		r.lus = actif
		r.b.Enabled = actif
	end
	if not actif then return end
	local R = r.R
	local centre = f.base + HAUT * (f.leve * doux(u) + r.h)
	-- (la tête suit le bout de corde, la traîne reste derrière : l'angle mesuré depuis la droite du tueur, le nœud étant devant)
	local a = -toupie(math.min(t, C.ECLAT)) + PI / 2 + r.phase - 1.5 * math.max(t - C.ECLAT, 0) / 0.07
	local arc = r.arc * (0.4 + 0.6 * u)
	local function point(x) return centre + f.cote * (math.cos(x) * R) - f.away * (math.sin(x) * R) end
	local function sens(x) return f.cote * -math.sin(x) - f.away * math.cos(x) end
	local c = 4 / 3 * math.tan(arc / 4) * R
	local p = f.hA.Position
	r.a0.CFrame, r.a1.CFrame = base(point(a) - p, sens(a)), base(point(a + arc) - p, sens(a + arc))
	r.b.CurveSize0, r.b.CurveSize1 = c, c
	r.b.Width0, r.b.Width1 = r.large, r.large * 0.2
	r.b.Transparency = NumberSequence.new(1 - 0.6 * o * f.loin, 1)
end

---------------------------------------------------------------------------
-- LE DESSIN
---------------------------------------------------------------------------
local SECOURS = { -- (tant que ST_Finisher n'est pas en ligne) moment, bruit, volume, hauteur
	{ 0.02, "WHOOSH", 0.50, 1.40 }, { 0.125, "CLIC", 0.45, 0.80 }, { 0.20, "CLIC", 0.50, 0.90 }, { 0.275, "CLIC", 0.55, 1.00 }, { 0.35, "CLAC", 0.95, 0.80 }, { 0.35, "CLUNK", 0.55, 1.10 },
	{ 0.38, "WHOOSH", 0.50, 1.00 }, { 0.54, "WHOOSH", 0.55, 1.50 }, { 0.70, "CLUNK", 0.80, 1.50 }, { 0.70, "WHOOSH", 0.45, 1.70 },
	{ 0.92, "CLUNK", 0.25, 1.50 }, { 0.98, "CLUNK", 0.22, 1.60 }, { 1.04, "CLUNK", 0.20, 1.70 }, { 1.10, "CLUNK", 0.24, 1.45 },
}
local function jouerSon(f, t)
	if not f.son and t <= 0.10 and B.pret(SON.normal) then
		f.son = B.jouer(SON.normal, VOLUME * f.volume, f.vitesse, C.FIN / f.vitesse + 0.5, f.dossier)
		if t > 0.02 then f.son.TimePosition = t end
	end
	while not f.son and SECOURS[f.bruit] and t >= SECOURS[f.bruit][1] do
		local s = SECOURS[f.bruit]
		f.bruit = f.bruit + 1
		if B.pret(O.PSE[s[2]]) then B.jouer(O.PSE[s[2]], s[3] * f.volume, s[4] * f.vitesse, 1.5, f.dossier) end
	end
end

local function dessinerVictime(f, t, K)
	if t >= C.ECLAT then effacer(f) return end
	local S = f.squelette
	local k = seg(t, C.ECLAT - 0.035, C.ECLAT - 0.005)
	if f.bouche then
		for _, e in ipairs(S.ordre) do opacite(e, k) end
		return
	end
	local v = doux(seg(t, 0.03, 0.17)) -- (elle se redresse, les bras contre elle)
	articuler(f, f.depart:Lerp(K * f.racineLiee, v), v)
	local s, h = serrage(f, t)
	for _, e in ipairs(S.ordre) do
		if e.p.Parent then
			serrer(f, e, K, Vector3.new(s, h, s + (1 - s) * 0.6))
			opacite(e, e.deborde and math.max(seg(t, 0.08, 0.25), k) or k)
		end
	end
end

-- une boucle vide : elle s'arrondit, reste suspendue un instant, tombe, s'empile et oscille comme une pièce
local function boucle(f, i, t)
	local x = t - C.ECLAT
	local y0 = f.leve + hauteurTour(f, i - 0.5)
	local y1 = f.ySol - f.base.Y + 0.14 + (i - 1) * 0.225
	local depart, arrivee = 0.10 + 0.045 * (i - 1), C.CHUTE[i] - C.ECLAT
	local saut = 0.34 * (i - 2.2) * out3(seg(x, 0, 0.11)) + 0.20 * O.cloche(seg(x, 0, depart + 0.06), 0, 1)
	local u = seg(x, depart, arrivee)
	local y = (y0 + saut) * (1 - u * u) + y1 * u * u
	local d = x - arrivee
	local tangue
	if d < 0 then
		tangue = 0.16 * seg(x, 0, 0.08) * (1 - 0.3 * u)
	else
		y = y + 0.24 * math.abs(math.sin(PI * d / 0.11)) * math.exp(-d * 15) -- (un petit rebond, puis elle se couche en tournoyant)
		tangue = 0.16 * math.exp(-d * 9)
	end
	if f.vide then -- (rien dessous : elles tombent et s'effacent)
		y = y0 + saut - 30 * math.max(x - depart, 0) ^ 2
		tangue = 0.16 + 0.5 * x
	end
	if not f.vide then y = y + tangue * RONDE * 0.9 * seg(u, 0.5, 1) end -- (penchée, c'est son bord qui touche le sol)
	local a = f.hasard[i] + 9 * (1 - math.exp(-3.2 * x))
	local c = f.cale[i] * u
	return CFrame.new(f.base + f.cote * c.X + f.away * (f.recul * out3(seg(x, 0, 0.22)) - c.Z) + HAUT * y) * CFrame.Angles(tangue * math.cos(a * 1.7), 0, tangue * math.sin(a * 1.7)) * CFrame.Angles(0, a, 0)
end

-- tout contre l'oeil, une pièce devient translucide (elle boucherait l'écran)
local function pres(f, p, rayon) return 1 - 0.65 * (1 - seg((p - f.cam).Magnitude - rayon, 0.9, 2.3)) end
local function dessiner(f, t, dt)
	f.cam = workspace.CurrentCamera.CFrame.Position
	jouerSon(f, t)
	local K = not f.bouche and repere(f, math.min(t, C.ECLAT)) or nil
	dessinerVictime(f, t, K)
	-- L'IMPACT : des brins jaillissent
	if unique(f, "impact", 1) then emettre(f.eImpact, 6 * f.lod) end
	-- LE NUAGE OÙ ELLE DISPARAÎT
	if t >= C.NUAGE and unique(f, "nuage", 1) then emettre(f.eNuage, 5 * f.lod) end
	if t >= C.ECLAT - 0.01 and unique(f, "pop", 1) then
		emettre(f.eNuage, 7 * f.lod)
		emettre(f.eBrins, 16 * f.lod)
	end
	if t >= C.NOEUD and unique(f, "noeud", 1) then
		emettre(f.eEclat, 1)
		emettre(f.eSerre, 6 * f.lod)
	end
	if f.bouche then return end -- (pas la place de tourner : le nœud claque, et pop, aux mêmes moments)

	if t < C.ECLAT then
		poserQuarts(f, t, K)
	elseif unique(f, "vides", 1) then
		for _, e in ipairs(f.quarts) do O.voir(e, 1) end
	end
	for _, r in ipairs(f.rubans) do poserRuban(f, r, t, K) end

	-- LE NŒUD ET SES DEUX BOUTS
	local reste = 1 - (f.vide and seg(t, 0.95, 1.25) or seg(t, C.FOND[1], C.FOND[2]))
	local haute = nil
	if t >= C.ECLAT then
		for i, e in ipairs(f.boucles) do
			local c = boucle(f, i, t)
			haute = c
			local rx, rz = rayons(f, C.ECLAT)
			local u = outBack(seg(t, C.ECLAT, C.ECLAT + 0.09), 2.2)
			local R = RONDE * f.aise
			O.voir(e, 1 - reste * pres(f, c.Position, R))
			poser(f, e, c, Vector3.new(rx + (R - rx) * u, GROS, rz + (R - rz) * u))
		end
	end
	local N, k
	if t < C.NOEUD - 0.02 then
		-- (pas encore de nœud : le premier bout file au bout de la corde, et fouette autour d'elle)
		local x = math.clamp((t - C.TOURS[1]) / (C.TOURS[2] - C.TOURS[1]), 0, 1) * 4
		local a = 2 * PI * x
		local rx, rz = rayons(f, t)
		local m = 1 + f.lache * 0.9
		local e = f.bouts[1]
		if t >= C.TOURS[1] then
			O.voir(e, 0)
			local p = Vector3.new(math.cos(a) * math.min(rx * m, math.max(f.rMax, f.rxSerre)), hauteurTour(f, x), math.sin(a) * rz * m)
			O.pose(f, e, K * base(p, Vector3.new(-math.sin(a + 0.5), 0.05, math.cos(a + 0.5))), 1)
		end
		return
	elseif t < C.ECLAT then
		local _, rz = rayons(f, t)
		N = K * CFrame.new(0, hauteurTour(f, 2), rz + 0.17)
		k = 0.35 + 1.05 * outBack(seg(t, C.NOEUD - 0.02, C.NOEUD + 0.07), 3.0) + 0.25 * O.pic(t - C.NOEUD - 0.02, 0.02, 0.10)
	else -- (il retombe avec la dernière boucle, à plat, sur le bord de la pile)
		local u = seg(t, C.ECLAT, C.CHUTE[4])
		local pos = haute.Position
		local bord = f.cote * 0.25 - f.away * (RONDE * f.aise + 0.05)
		local depart = f.noeudPop or repere(f, C.ECLAT - 0.001) * CFrame.new(0, hauteurTour(f, 2), 1)
		f.noeudPop = depart
		local but = CFrame.new(pos + bord + HAUT * 0.12) * f.axes * CFrame.Angles(-1.05, 0.2, 0.25)
		N = depart:Lerp(but, out3(seg(t, C.ECLAT, C.ECLAT + 0.26)))
		k = 1.40 - 0.15 * u
	end
	local vu = t >= C.ECLAT and reste * pres(f, N.Position, 0.6) or 1
	O.voir(f.noeud, 1 - vu)
	O.pose(f, f.noeud, N, k)
	-- les bouts : ils pendent, puis la vitesse les couche à l'horizontale
	local w = seg(t, C.TOUPIE[1], C.TOUPIE[1] + 0.20) * (1 - seg(t, C.ECLAT, C.ECLAT + 0.2))
	for i, e in ipairs(f.bouts) do
		local s = i == 1 and 1 or -1
		local bat = 0.10 * math.sin(t * 38 + i * 2) * (1 - seg(t, 0.9, 1.1))
		O.voir(e, 1 - vu)
		O.pose(f, e, N * CFrame.new(0.20 * s * k, -0.10 * k, 0.02) * (s < 0 and CFrame.Angles(0, PI, 0) or CFrame.new()) * CFrame.Angles(0, t >= C.ECLAT and 0 or -0.25 * s * w, -0.75 + 0.95 * w + bat), 0.95 * math.min(k, 1.05))
	end
end
local function maj(f, t, dt) O.image(f, dessiner, t, dt) end

---------------------------------------------------------------------------
-- DÉMARRAGE
---------------------------------------------------------------------------
local function preparer(f, impact, posTueur)
	f.maj = maj
	f.cam = workspace.CurrentCamera.CFrame.Position
	f.bruit, f.fantome = 1, 0 -- (fantome : rien à rendre translucide, l'effet tient dans la place qu'elle occupait déjà)
	local D = f.dossier
	f.creux = O.creux(f, Vector3.new(f.centre.X, f.ySol, f.centre.Z)) -- (un étage vide dessous : rien ne doit s'y voir)
	f.squelette = squelette(f)
	f.axes = CFrame.fromMatrix(Vector3.zero, f.cote, HAUT, -f.away)
	local S = f.squelette
	-- LA PLACE : autour d'elle, et au-dessus
	local centre, rayon = O.placerCercle(f, f.centre, LARGE, 1.3)
	local kPlace = rayon / LARGE
	f.k = math.min(kPlace, 1)
	f.bouche = f.k < K_MIN
	f.leve, f.aise = 0, math.clamp((f.k - 0.5) / 0.5, 0.15, 1)
	local lieu = f.centre
	if not f.bouche then
		-- ELLE, ficelée, dans son repère à elle : debout, face au tueur ou de dos, au plus près de sa pose
		local r = S.racine.w0
		local face = f.axes:VectorToObjectSpace(r.LookVector).Z >= 0 -- (elle regarde le tueur)
		local tourne = face and CFrame.Angles(0, PI, 0) or CFrame.new()
		articuler(f, tourne, 1)
		local function demi(c, t) return Vector3.new(
			(math.abs(c.RightVector.X) * t.X + math.abs(c.UpVector.X) * t.Y + math.abs(c.LookVector.X) * t.Z) / 2,
			(math.abs(c.RightVector.Y) * t.X + math.abs(c.UpVector.Y) * t.Y + math.abs(c.LookVector.Y) * t.Z) / 2,
			(math.abs(c.RightVector.Z) * t.X + math.abs(c.UpVector.Z) * t.Y + math.abs(c.LookVector.Z) * t.Z) / 2) end
		local entier = S.articules >= 10 -- (un corps sans articulations reste d'un bloc)
		local y0, y1, torse0, torse1 = math.huge, -math.huge, nil, nil
		for _, e in ipairs(S.ordre) do
			if not e.suit or not entier then
				local p, h = e.w.Position, demi(e.w, e.taille)
				y0, y1 = math.min(y0, p.Y - h.Y), math.max(y1, p.Y + h.Y)
				if e.p.Name == "LowerTorso" then torse0 = p.Y end
				if e.p.Name == "UpperTorso" then torse1 = p.Y + h.Y * 0.55 end -- (sous les épaules : la corde ne touche jamais le cou)
			end
		end
		local H = y1 - y0
		if not torse0 or not torse1 or torse1 - torse0 < 0.4 then torse0, torse1 = y0 + 0.42 * H, y0 + 0.68 * H end
		local demiX, demiZ = 0.5, 0.3
		for _, e in ipairs(S.ordre) do
			local p, h = e.w.Position, demi(e.w, e.taille)
			if (not e.suit or not entier) and p.Y + h.Y > torse0 - 0.2 and p.Y - h.Y < torse1 and not string.find(e.p.Name, "Leg") and not string.find(e.p.Name, "Foot") and e.p.Name ~= "Head" then
				demiX, demiZ = math.max(demiX, math.abs(p.X) + h.X), math.max(demiZ, math.abs(p.Z) + h.Z)
			end
		end
		f.demiX, f.demiZ = math.min(demiX, 2.6), math.min(demiZ, 1.1)
		f.etroite = math.min(ETROITE, (rayon - 0.28) / f.demiX)
		f.pas = math.min(PAS, (torse1 - torse0) / 4 + 0.06)
		-- (le milieu du repère : à mi-hauteur d'elle)
		local milieu = (y0 + y1) / 2
		f.racineLiee = CFrame.new(0, -milieu, 0) * tourne
		f.yCorde = (torse0 + torse1) / 2 - milieu
		f.depart = r
		local pieds = math.max(f.bas, f.ySol)
		f.base = Vector3.new(centre.X, pieds + H / 2, centre.Z)
		local plafond = O.plafond(f, Vector3.new(f.base.X, pieds + 0.5, f.base.Z), 14) + 0.5
		f.leve = math.clamp(plafond - H * 1.1 - 0.15, 0, LEVE)
		if plafond < H + 0.1 then f.base = f.base - HAUT * math.min(H + 0.1 - plafond, 0.6) end
		lieu = f.base
		-- (des ailes, une cape, un vêtement en couches : ce qui sortirait de la corde s'efface)
		for _, e in ipairs(S.ordre) do
			if e.suit and entier then
				local p, h = e.w.Position, demi(e.w, e.taille)
				e.deborde = math.abs(p.X) + h.X > 1.7 or math.abs(p.Z) + h.Z > 1.2 or e.p:FindFirstChildWhichIsA("WrapLayer") ~= nil
			end
		end
		local sol = workspace:Raycast(lieu, Vector3.new(0, -14, 0), f.params)
		f.vide = not sol
		if sol then f.ySol = sol.Position.Y end
		-- la corde arrive de plus loin, sauf contre un mur ou tout contre l'œil du tueur
		f.lache = math.clamp(math.min(rayon / (f.demiX * f.etroite + 0.25) - 1, ((f.cam - lieu) * Vector3.new(1, 0, 1)).Magnitude / 2.6 - 0.6), 0, 0.5)
		f.rMax, f.rxSerre = rayon + 0.05, f.demiX * f.etroite + 0.13
		f.rRuban = math.min(f.demiX * f.etroite + 0.30, rayon)
		-- le tueur est tout contre elle : les traits ne se dessinent pas, et les boucles vides reculent (s'il y a la place derrière)
		local oeil = ((f.cam - lieu) * Vector3.new(1, 0, 1)).Magnitude
		f.loin = seg(oeil, 3, 5)
		local derriere = workspace:Blockcast(CFrame.new(lieu) * f.axes, Vector3.new(2.2, 2, 0.4), f.away * 4, f.params)
		f.recul = math.clamp(math.min(4.2 - oeil, (derriere and derriere.Distance or 4) - RONDE - 0.3), 0, 1.8)
		f.hasard, f.cale = { 0.4, 2.1, 3.7, 5.2 }, { Vector3.new(0.06, 0, -0.05), Vector3.new(-0.10, 0, 0.07), Vector3.new(0.09, 0, 0.08), Vector3.new(-0.04, 0, -0.06) }

		-- LES PIÈCES
		local function objet(nom, couleur) return O.cloner(gab, nom, D, { Color = couleur or CORDE, Material = Enum.Material[MATIERE], Reflectance = REFLET, Transparency = 1 }) end
		f.quarts, f.boucles, f.tours, f.rubans, f.bouts = {}, {}, {}, {}, {}
		for i = 1, 4 do f.boucles[i] = objet("Boucle") end
		if f.lod >= 0.8 then
			for i = 1, 16 do f.quarts[i] = objet("Quart") end
		else
			f.tours = f.boucles
		end
		local clair = CORDE:Lerp(FIBRE, 0.6) -- (le nœud se détache des spires)
		f.noeud = objet("Noeud", clair)
		f.bouts = { objet("Bout", clair), objet("Bout", clair) }
		f.hA = O.hote(CFrame.new(lieu), nil, D)
		local r = f.rRuban
		f.rubans[1] = ruban(f, f.yCorde, r, 0.75, 0.34, 2.5, CORDE) -- (la traîne de chaque bout de corde)
		if f.lod >= 0.8 then
			f.rubans[2] = ruban(f, f.yCorde - 0.05, r, -0.75, 0.34, 2.5, CORDE)
			f.rubans[3] = ruban(f, -H * 0.40, math.min(0.95, r), 2.4, 0.30, 2.8, FIBRE) -- (et l'air qui tourne à ses pieds)
		end
	end

	-- LES BRINS, LE NUAGE, L'ÉCLAT DU NŒUD
	local a = f.bouche and 0.35 or f.aise
	f.hN = O.hote(CFrame.new(lieu + HAUT * f.leve) * f.axes, Vector3.new(2.6 * a, 2.4, 0.9 * a), D)
	local n = a * (0.5 + 0.5 * seg(((f.cam - lieu) * Vector3.new(1, 0, 1)).Magnitude, 2.5, 6)) -- (tout près, un petit nuage : il ne bouche pas l'écran)
	f.eNuage = O.emetteur(f.hN, {
		Texture = image("poussiere"), Color = ColorSequence.new(BOUFFEE), LightEmission = 0, LightInfluence = 0.8, Rotation = nombre(0, 360), RotSpeed = nombre(-60, 60), ZOffset = 0.2,
		Lifetime = nombre(0.15, 0.21), Speed = nombre(4 * a, 13 * a), SpreadAngle = Vector2.new(180, 180), Drag = 8, Size = suite(0, 1.5 * n, 0.2, 2.7 * n, 1, 3.3 * n), Transparency = suite(0, 0.05, 0.3, 0.32, 0.55, 0.80, 1, 1),
	})
	local function brins(hote, v0, v1, vie0, vie1, taille, ouvert)
		return O.emetteur(hote, {
			Texture = image("fibre"), Color = ColorSequence.new(CORDE, FIBRE), LightEmission = 0.1, LightInfluence = 0.8, Lifetime = nombre(vie0, vie1), Speed = nombre(v0, v1), SpreadAngle = Vector2.new(ouvert or 180, ouvert or 180), EmissionDirection = Enum.NormalId.Top,
			Drag = 4, Acceleration = Vector3.new(0, -6, 0), ZOffset = 0.3, Rotation = nombre(0, 360), RotSpeed = nombre(-420, 420), Size = suite(0, taille, 0.7, taille * 0.8, 1, 0), Transparency = suite(0, 0, 0.7, 0.1, 1, 1),
		})
	end
	-- (les brins volent aussi loin que les murs et le plafond le permettent : ils s'arrêtent à v x 0,23)
	local libre = math.min(O.plafond(f, lieu, 7.5), 7.5)
	for i = 0, 7 do
		local d = CFrame.Angles(0, i * PI / 4, 0).LookVector
		local r = workspace:Raycast(lieu + HAUT * 0.3, d * 7.5, f.params)
		if r then libre = math.min(libre, r.Distance) end
	end
	local v = math.clamp((libre - 1.1) / 0.23, 3, 28)
	f.eBrins = brins(f.hN, v * 0.35, v, 0.30, 0.55, 0.85, 88) -- (en gerbe : rien ne part sous le sol)
	local p = typeof(impact) == "Vector3" and (impact - f.centre).Magnitude < 5 and impact or f.centre - f.away * 0.6
	f.hI = O.hote(CFrame.new(p), nil, D)
	f.eImpact = brins(f.hI, 6 * a, 18 * a, 0.14, 0.28, 0.65)
	f.hK = O.hote(CFrame.new(lieu - f.away * 0.9 * math.max(a, 0.6) + (f.bouche and Vector3.zero or HAUT * (f.yCorde + 0.42) + f.cote * 0.45)), nil, D)
	f.eSerre = brins(f.hK, 6 * a, 17 * a, 0.14, 0.26, 0.60)
	f.eEclat = O.emetteur(f.hK, {
		Texture = image("eclat"), Color = ColorSequence.new(ECLAIR), LightEmission = 0.7, Lifetime = nombre(0.11, 0.11), Speed = nombre(0, 0), ZOffset = 0.9, Rotation = nombre(8, 8), RotSpeed = nombre(60, 60),
		Size = suite(0, 0.9 * a, 0.25, 3.2 * a, 1, 0.3 * a), Transparency = suite(0, 0.05, 0.4, 0.15, 1, 1),
	})
	O.retenir(f)
end

function M.demarrer(modele, impact, posTueur, serie, dossierParent, charge)
	if not charger() then return nil end
	serie = math.max(1, math.floor(tonumber(serie) or 1))
	local f = O.finisher("FinisherSheriffBlackthorn", C, modele, impact, posTueur, serie, dossierParent, charge)
	if not f then return nil end
	local ok, err = pcall(preparer, f, impact, posTueur)
	if not ok then -- (rien ne reste derrière ; Finishers fait disparaître le corps à M.eclat)
		f.dossier:Destroy()
		error(err, 0)
	end
	jouerSon(f, 0)
	return f
end

return M
