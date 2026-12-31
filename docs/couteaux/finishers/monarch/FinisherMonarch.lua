--[[
	SIX SHOTS — LE FINISHER DU « WINGBEAT » (couteau papillon, id Monarch, 2026-12-31). ModuleScript « FinisherMonarch » dans
	ReplicatedStorage, lancé par Finishers via le registre Couteaux (nom « CouteauMonarch »). Objets : ReplicatedStorage.
	MonarchEffets (docs/couteaux/finishers/monarch/papillon.py) ; moments : docs/couteaux/DIRECTION_ARTISTIQUE.md §1.6, le son
	MN_Finisher est calé dessus.
	  « BUTTERFLY EFFECT » (2,60 s) : la victime part mollement en arrière et se fige (0,30) ; la lame passe devant elle sans la
	    couper, un point orange en quitte la pointe : un minuscule monarque (0,50). Il fait une boucle et se pose sur sa tête
	    (0,95). Silence. Il ouvre les ailes (1,35), en bat UNE fois (1,50) : trois croissants d'air filent, elle est emportée
	    comme une feuille et s'effrite en écailles de lumière (1,95). Lui, reculé par son propre vent, se secoue et s'en va.
	Un seul finisher : skin LEGENDARY. Un seul papillon, jamais de nuée ; la victime n'est ni coupée ni blessée.
	Tout est local, sans collision, borné par les murs et le plafond, translucide près de la caméra, et disparaît à la fin.
	Coût : 8 pièces, 3 Beam, 1 traînée, 3 émetteurs (environ 65 particules), 1 lumière, 1 voile ; aucune connexion à lui.
]]
local M = {}
local Color3 = require(game:GetService("ReplicatedStorage"):WaitForChild("CouleursSkins")).pour(script) -- couleurs à 10 Robux : voir CouleursSkins

local ReplicatedStorage = game:GetService("ReplicatedStorage")
local O = require(ReplicatedStorage:WaitForChild("OutilsPremium"))
local seg, out3, doux, pic = O.seg, O.out3, O.doux, O.pic
local nombre, suite, emettre, unique = O.nombre, O.suite, O.emettre, O.unique

---------------------------------------------------------------------------
-- RÉGLAGES
---------------------------------------------------------------------------
local SON = { normal = "rbxassetid://0" } -- MN_Finisher (0 : pas encore en ligne, un souffle du jeu le remplace à 1,50 s)
local IMAGES = {
	ecaille = "rbxassetid://0", -- MN_Ecaille.png, planche 4 x 4 (0 : le pétale gris du Dawnlotus le remplace)
	souffle = "rbxassetid://0", -- MN_Souffle.png (0 : la lueur du jeu le remplace)
	lueur = "rbxassetid://113374688455200", -- (celle du Dawnlotus et du Reckoning, déjà en ligne)
}
local C = {
	FIN = 2.60, FIGE = 0.30, LAME = 0.50, POSE = 0.95, PLIE = 1.07, OUVRE = 1.35, ARME = 1.455, BATTEMENT = 1.50,
	EMPORTE = { 1.52, 1.95 }, EFFRITE = 1.70, ECLAT = 1.95, SECOUE = { 1.60, 1.88 }, ENVOL = { 1.88, 2.40 },
}
local TRAJET, MARGE, MINIMUM = 9, 1.5, 3 -- (studs) longueur du vol, arrêt avant le mur, en dessous on cherche un autre côté
local MONTEE, TOURS = 2.5, 1.5           -- (studs) et tours de la victime emportée
local ENVERGURE = 1.1                    -- (studs) le monarque (le modèle fait 1,1)
local DRESSE = 0.95                      -- (rad) posé, il se tient le nez en l'air : ses ailes ouvertes font face au tueur
-- les croissants d'air : largeur (studs), roulis (degrés), bosse vers le haut (1) ou vers le bas (-1), part du chemin parcourue :
-- le premier la traverse et file devant, les deux autres restent derrière elle et la poussent (c'est eux que voit le tueur)
local CROISSANTS = {
	{ largeur = 5, roulis = 12, sens = 1, part = 1 }, { largeur = 6, roulis = -10, sens = -1, part = 0.62 }, { largeur = 7, roulis = -6, sens = 1, part = 0.48 },
}
local OPACITE_AIR = 0.45                 -- jamais plus opaques que ça
local ECAILLES = { envol = 26, eclat = 36 }

M.SERIE_SPECIAL = nil -- (skin LEGENDARY : une seule version)
M.NORMAL, M.IMAGES = C, IMAGES
function M.eclat() return C.ECLAT end

local ORANGE = Color3.fromRGB(235, 118, 20)  -- les vitraux des ailes
local ECAILLE = Color3.fromRGB(235, 104, 14) -- écailles : de cette teinte...
local BRUNE = Color3.fromRGB(150, 52, 8)     -- ... à celle-ci
local AIR = Color3.fromRGB(235, 132, 40)     -- croissants
local AMBRE = Color3.fromRGB(235, 166, 84)   -- le voile sur la victime figée
local BLANC = Color3.new(1, 1, 1)
local HAUT = Vector3.yAxis
local PI = math.pi

local AUCUNE = "rbxassetid://0"
local SECOURS = { ecaille = "rbxassetid://87985918414740", souffle = IMAGES.lueur }
local function image(nom) return IMAGES[nom] ~= AUCUNE and IMAGES[nom] or SECOURS[nom] end

local B = O.banque("MonarchFinisher", SON, {}, {})

-- objets d'effets (lus une seule fois)
local gab
local function charger()
	if not gab then gab = O.gabarits(ReplicatedStorage:FindFirstChild("MonarchEffets")) end
	return gab
end
task.spawn(function()
	if ReplicatedStorage:WaitForChild("MonarchEffets", 20) then
		pcall(charger)
		pcall(O.precharger, ReplicatedStorage.MonarchEffets, { image("ecaille"), image("souffle"), image("lueur") })
	end
end)

---------------------------------------------------------------------------
-- LA VICTIME : ses membres, posés un par un autour des articulations R15 (comme la coupe commune des couteaux)
-- angles en radians : rx > 0 = le bras ou la cuisse vers l'avant, le torse et la tête vers l'arrière ; rz = le bras s'écarte
---------------------------------------------------------------------------
-- figée : partie en arrière, bras ouverts, genoux mous. La tête reste droite (la coupe commune la jette en arrière) :
-- le papillon doit pouvoir s'y poser, et on doit le voir
local FIGEE = {
	Waist = { 0.16, 0.10, 0.05 }, Neck = { -0.10, -0.12, 0.10 },
	RightShoulder = { 0.40, 0, 0.85 }, LeftShoulder = { 0.25, 0, -0.95 }, RightElbow = { 0.7, 0, 0 }, LeftElbow = { 0.6, 0, 0 },
	RightWrist = { 0.3, 0, 0 }, LeftWrist = { 0.3, 0, 0 }, RightHip = { 0.35, 0, 0.08 }, LeftHip = { 0.22, 0, -0.10 },
	RightKnee = { -0.75, 0, 0 }, LeftKnee = { -0.55, 0, 0 }, RightAnkle = { 0.30, 0, 0 }, LeftAnkle = { 0.25, 0, 0 },
}
-- emportée : en étoile, comme une feuille
local FEUILLE = {
	Waist = { -0.10, 0, 0 }, Neck = { 0.15, 0, 0.12 },
	RightShoulder = { 0.15, 0, 1.90 }, LeftShoulder = { 0.15, 0, -1.75 }, RightElbow = { 0.30, 0, 0 }, LeftElbow = { 0.45, 0, 0 },
	RightWrist = { 0.2, 0, 0 }, LeftWrist = { 0.2, 0, 0 }, RightHip = { 0.20, 0, 0.50 }, LeftHip = { -0.05, 0, -0.45 },
	RightKnee = { -0.35, 0, 0 }, LeftKnee = { -0.50, 0, 0 }, RightAnkle = { -0.3, 0, 0 }, LeftAnkle = { -0.3, 0, 0 },
}
-- face à un mur, ses bras se lèvent moins vers l'avant (ces articulations-là)
local TENDUS = { RightShoulder = true, LeftShoulder = true, RightElbow = true, LeftElbow = true, RightWrist = true, LeftWrist = true }
-- près d'un mur, bras et jambes s'écartent moins : { distance du pivot au bord extérieur du membre, longueur du membre }
local ECART = { RightShoulder = { 2.0, 2.2 }, LeftShoulder = { 2.0, 2.2 }, RightHip = { 1.0, 2.8 }, LeftHip = { 1.0, 2.8 } }
local BASCULE, CHUTE = 0.30, 0.40 -- (rad) penchée en arrière ; (studs) elle s'affaisse
local ANNEAU = 16                 -- directions mesurées autour d'elle

-- { ordre = { membre... } parents d'abord, tete, bras = { ... } } ; chaque membre : p, w0 (place au kill), w (place du moment)
local function squelette(f)
	local parPiece, liste, racine = {}, {}, nil
	for _, m in ipairs(f.corps.membres) do
		local e = { p = m.p, w0 = m.cf0, w = m.cf0, t0 = m.t0, decals = {}, retard = 0, r = math.clamp(math.max(m.p.Size.X, m.p.Size.Z) / 2 - 0.05, 0.2, 0.7) }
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

	-- articulations : les repères « ...RigAttachment » (une paire par articulation, même quand les joints ont été retirés)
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
			if d:IsA("Motor6D") and FIGEE[d.Name] and parPiece[d.Part0] and parPiece[d.Part1] then
				table.insert(joints, { nom = d.Name, a = parPiece[d.Part0], b = parPiece[d.Part1], ca = d.C0, cb = d.C1 })
			end
		end
	end
	local S = { ordre = { racine }, racine = racine, bras = {} }
	racine.pose = true
	local i = 1
	while S.ordre[i] do
		local e = S.ordre[i]
		for _, j in ipairs(joints) do
			local autre, c0
			if j.a == e and not j.b.pose then
				autre, c0 = j.b, j.ca
			elseif j.b == e and not j.a.pose then
				autre, c0 = j.a, j.cb
			end
			if autre then
				autre.pose, autre.parent, autre.nom, autre.c0, autre.c0inv = true, e, j.nom, c0, c0:Inverse()
				autre.rel = e.w0:Inverse() * autre.w0
				table.insert(S.ordre, autre)
			end
		end
		i = i + 1
	end
	-- le reste (cheveux, chapeau, vêtements 3D, arme) suit le membre auquel il est attaché, sinon le plus proche
	local articules = #S.ordre
	for _, e in ipairs(liste) do
		if not e.pose then
			local w = e.p:FindFirstChildWhichIsA("Weld")
			local q = w and ((w.Part1 and parPiece[w.Part1]) or (w.Part0 and parPiece[w.Part0]))
			if not q or q == e or (q ~= racine and not q.c0) then
				local dMin = math.huge
				for k = 1, articules do
					local d = (S.ordre[k].w0.Position - e.w0.Position).Magnitude
					if d < dMin then q, dMin = S.ordre[k], d end
				end
			end
			e.parent, e.rel, e.suit = q, q.w0:Inverse() * e.w0, true
			table.insert(S.ordre, e)
		end
	end
	-- elle s'effrite par les bouts : plus un membre est loin du ventre, plus il part tôt
	local loin = 1
	for _, e in ipairs(S.ordre) do loin = math.max(loin, (e.w0.Position - racine.w0.Position).Magnitude) end
	for _, e in ipairs(S.ordre) do
		if e.p.Name == "Head" then S.tete = e end
		if e.p.Name == "RightUpperArm" or e.p.Name == "LeftUpperArm" then table.insert(S.bras, e) end
		local q = e
		while q.suit and q.parent do q = q.parent end
		e.retard = 0.13 * (1 - (q.w0.Position - racine.w0.Position).Magnitude / loin)
	end
	return S
end

-- pose de tout le corps au temps t (sans le vent) : e.w. v = 0 figée, 1 en feuille
local function poser(f, t, v)
	local pr = 0.94 * out3(seg(t, 0, C.FIGE)) + 0.06 * seg(t, C.FIGE, C.LAME + 0.2)
	local base = CFrame.new(f.pied - HAUT * (CHUTE * pr)) * CFrame.fromAxisAngle(f.axeBascule, f.bascule * pr) * CFrame.new(-f.pied)
	for _, e in ipairs(f.squelette.ordre) do
		if not e.parent then
			e.w = base * e.w0
		elseif e.c0 then
			local a, b = FIGEE[e.nom], FEUILLE[e.nom]
			local rx, ry, rz = 0, 0, 0
			if a and b then
				rx = (a[1] + (b[1] - a[1]) * v) * pr
				ry = (a[2] + (b[2] - a[2]) * v) * pr
				rz = (a[3] + (b[3] - a[3]) * v) * pr
				local x = ECART[e.nom]
				if x and f.place < x[1] + x[2] then
					local m = math.asin(math.clamp((f.place - x[1]) / x[2], 0.03, 1))
					rz = math.clamp(rz, -m, m)
				end
				if TENDUS[e.nom] then rx = rx * f.tendus end
				if v > 0 then rx = rx + 0.16 * v * math.sin(t * 34 + #e.nom) end -- (les membres claquent dans le vent)
			end
			e.w = e.parent.w * e.c0 * CFrame.Angles(rx, ry, rz) * e.c0inv * e.rel
		else
			e.w = e.parent.w * e.rel
		end
	end
end

---------------------------------------------------------------------------
-- LA PLACE LIBRE
---------------------------------------------------------------------------
local function rayon(f, p, d, portee)
	local r = workspace:Raycast(p, d * portee, f.params)
	return r and r.Distance or portee
end
local function tourner(v, degres) return CFrame.fromAxisAngle(HAUT, math.rad(degres)):VectorToWorldSpace(v) end
-- distance libre dans une direction à plat : genoux, ventre et tête, tout droit et un peu de chaque côté. Les rayons partent
-- tous de l'axe du corps (un rayon qui part DANS un mur ne le voit pas)
local function libreVers(f, d)
	local portee = TRAJET + MARGE + 1 -- (penchée, son centre a déjà avancé de presque un stud)
	local mini = portee
	for _, y in ipairs({ f.bas + 1.1, f.centre.Y, f.haut - 0.3 }) do
		for _, a in ipairs({ 0, 8, -8 }) do
			local l = rayon(f, Vector3.new(f.centre.X, y, f.centre.Z), tourner(d, a), portee)
			if l < portee then mini = math.min(mini, l * math.cos(math.rad(a))) end
		end
	end
	return mini
end
-- le vent souffle à l'opposé du tueur ; s'il n'y a pas la place, à 60 puis 90 degrés, du côté le plus libre
local function choisirVent(f)
	f.vent, f.libre, f.devie = f.away, libreVers(f, f.away), 0
	if f.libre - MARGE >= MINIMUM then return end
	local note = f.libre
	for _, a in ipairs({ 60, -60, 90, -90 }) do
		local d = tourner(f.away, a)
		local l = libreVers(f, d)
		local n = l - math.abs(a) * 0.012 -- (à place égale : le moins de travers)
		if n > note then note, f.vent, f.libre, f.devie = n, d, l, a end
	end
end

-- la place à droite et à gauche du trajet, à x studs du départ (mesurée une fois en quelques points : voir preparer)
local function cotesLibres(f, x)
	local q = f.flancs
	for i = 2, #q do
		local a, b = q[i - 1], q[i]
		if x <= b.s then
			local k = math.clamp((x - a.s) / math.max(b.s - a.s, 0.01), 0, 1)
			return a.d + (b.d - a.d) * k, a.g + (b.g - a.g) * k
		end
	end
	return q[#q].d, q[#q].g
end

---------------------------------------------------------------------------
-- LE MONARQUE : place, ouverture des ailes (rad : 0 à plat, PI / 2 repliées sur le dos), échelle, transparence
---------------------------------------------------------------------------
local function catmull(p, u)
	local n = #p - 1
	local x = math.clamp(u, 0, 1) * n
	local i = math.min(math.floor(x), n - 1)
	x = x - i
	local a, b, c, d = p[math.max(i, 1)], p[i + 1], p[i + 2], p[math.min(i + 3, n + 1)]
	return 0.5 * (2 * b + (c - a) * x + (2 * a - 5 * b + 4 * c - d) * x ^ 2 + (3 * b - a - 3 * c + d) * x ^ 3)
end
local PLIEES, OUVERTES, LEVEES, BAISSEES = 1.46, 0.10, 0.95, -0.72
local function battre(t, t0, periode) return 0.28 - 0.92 * math.sin((t - t0) / periode * 2 * PI) end -- (à t0 : en pleine descente)
local function monarque(f, t)
	if t < C.POSE then
		-- le vol : une boucle, trois battements (0,55 / 0,70 / 0,85), il freine avant de se poser
		local u = seg(t, C.LAME, C.POSE)
		local s = 1 - (1 - u) ^ 1.5
		local p, q = catmull(f.vol, s), catmull(f.vol, math.min(s + 0.03, 1))
		local cap = q - p
		local cf = f.perche.Rotation
		if cap.Magnitude > 1e-3 then
			-- il vole le nez en l'air, comme un vrai papillon : le cap ne donne que la direction
			local plat = cap * Vector3.new(1, 0, 1)
			plat = plat.Magnitude > 0.02 and plat.Unit or f.vent
			cf = (CFrame.lookAt(Vector3.zero, plat + HAUT * 0.55)):Lerp(cf, doux(seg(u, 0.45, 0.95)))
		end
		local a = battre(t, C.LAME + 0.05, 0.15)
		a = a + (LEVEES - a) * doux(seg(t, C.POSE - 0.07, C.POSE))
		return CFrame.new(p) * cf, a, 0.25 + 0.75 * out3(seg(t, C.LAME, C.LAME + 0.12)), 0
	end
	if t < C.BATTEMENT then
		-- posé : il replie ses ailes, plus rien ne bouge ; puis il les ouvre lentement et les lève d'un coup
		local a = LEVEES + (PLIEES - LEVEES) * doux(seg(t, C.POSE, C.PLIE))
		a = a + (OUVERTES - a) * doux(seg(t, C.OUVRE, C.ARME))
		a = a + (LEVEES - a) * doux(seg(t, C.ARME, C.BATTEMENT))
		return f.perche, a, 1, 0
	end
	-- LE battement ; son propre vent le recule d'un demi-stud (plus si elle tourne sur place : elle l'avalerait)
	local recul = out3(seg(t, C.BATTEMENT, C.BATTEMENT + 0.14))
	local p = -f.vent * (f.recul * recul) + HAUT * (0.18 * recul)
	local a = LEVEES + (BAISSEES - LEVEES) * out3(seg(t, C.BATTEMENT, C.BATTEMENT + 0.06))
	a = a + (0.45 - a) * doux(seg(t, C.BATTEMENT + 0.07, C.SECOUE[1]))
	-- il se secoue
	local x = seg(t, C.SECOUE[1], C.SECOUE[2])
	local tremble = math.sin(x * PI) * (1 - 0.35 * x)
	local roulis = 0.55 * tremble * math.sin(x * PI * 7)
	a = a + 0.30 * tremble * math.sin(x * PI * 11)
	-- et s'en va, l'air de rien
	local v = seg(t, C.ENVOL[1], C.ENVOL[2])
	if v > 0 then
		p = p + HAUT * (f.envol * v ^ 1.4) - f.vent * (f.fuite * v) + f.travers * (f.balance * math.sin(v * PI))
		a = a + (battre(t, C.ENVOL[1], 0.15) - a) * seg(v, 0, 0.12)
		roulis = roulis - 0.5 * f.balance * math.sin(v * 4.2)
	end
	return CFrame.new(p) * f.perche * CFrame.Angles(0, 0, roulis), a, 1, seg(t, C.ENVOL[2] - 0.26, C.ENVOL[2])
end

---------------------------------------------------------------------------
-- UN CROISSANT D'AIR : un seul Beam, courbé vers l'avant et vers le haut (ou le bas) : il se lit de derrière comme de côté
---------------------------------------------------------------------------
local function nouveauCroissant(f, hote, def, i)
	local c = { largeur = def.largeur, roulis = math.rad(def.roulis), sens = def.sens, part = def.part, t0 = C.BATTEMENT + 0.025 * (i - 1), lus = false }
	c.a0, c.a1 = Instance.new("Attachment"), Instance.new("Attachment")
	c.a0.Parent, c.a1.Parent = hote, hote
	local b = Instance.new("Beam")
	b.Attachment0, b.Attachment1 = c.a0, c.a1
	b.FaceCamera, b.Segments = true, 14
	b.Texture, b.TextureMode, b.TextureLength, b.TextureSpeed = image("souffle"), Enum.TextureMode.Stretch, 1, 0
	b.Color = ColorSequence.new(AIR)
	b.LightEmission, b.LightInfluence = 0.35, 0
	b.Transparency = NumberSequence.new(1)
	b.Enabled = false
	b.Parent = hote
	c.air = b
	table.insert(f.croissants, c)
end
local PLI = 1.05 -- (rad) à quel point le croissant est courbé
local function poserCroissant(f, c, t)
	local u = seg(t, c.t0, c.t0 + 0.22)
	local actif = u > 0 and u < 1
	if c.lus ~= actif then
		c.lus = actif
		c.air.Enabled = actif
	end
	if not actif then return end
	local d = -f.souffleRecul + (f.soufflePortee * c.part + f.souffleRecul) * (1 - (1 - u) ^ 1.15)
	-- largeur : il s'ouvre, sans jamais toucher les murs de côté (ses pointes traînent derrière lui)
	local d0, g0 = cotesLibres(f, d)
	local d1, g1 = cotesLibres(f, d - 1.8)
	local L = math.max(math.min(3 + (c.largeur - 3) * out3(seg(u, 0, 0.3)), 2 * math.min(d0, g0, d1, g1) - 0.6), 0.4)
	local depart = f.perche.Position.Y - 0.2
	local y = depart + (f.centre.Y + 0.5 - depart) * doux(seg(u, 0, 0.35))
	-- hauteur : aplati sous un plafond bas ou près du sol
	local kV = math.clamp((math.min(f.yPlafond - y, y - f.bas) - 0.3) / 1.9, 0.2, 1)
	local lateral = (f.travers * math.cos(c.roulis * kV) + HAUT * math.sin(c.roulis * kV)).Unit
	local bosse = (f.vent * 0.7 + HAUT * (0.71 * c.sens * kV)).Unit
	local tirage = 0.48 * L
	local fleche = 0.75 * tirage * math.sin(PLI) -- (de combien le milieu dépasse les pointes)
	local milieu = Vector3.new(f.c1.X, y, f.c1.Z) + f.vent * (d - fleche * bosse:Dot(f.vent)) - HAUT * (fleche * bosse.Y * 0.5)
	local t0 = (lateral * math.cos(PLI) + bosse * math.sin(PLI)).Unit
	local t1 = (lateral * math.cos(PLI) - bosse * math.sin(PLI)).Unit
	c.a0.CFrame = CFrame.fromMatrix(milieu - lateral * (L / 2) - f.centre, t0, (HAUT - t0 * t0.Y).Unit)
	c.a1.CFrame = CFrame.fromMatrix(milieu + lateral * (L / 2) - f.centre, t1, (HAUT - t1 * t1.Y).Unit)
	c.air.CurveSize0, c.air.CurveSize1 = tirage, tirage
	local epais = 1.25 * kV * math.min(1, 0.4 + L / 8)
	c.air.Width0, c.air.Width1 = epais, epais
	local op = OPACITE_AIR * math.min(1, u / 0.08) * (1 - seg(u, 0.65, 1)) * (0.15 + 0.85 * seg((milieu - f.cam).Magnitude, 2.5, 5.5))
	c.air.Transparency = NumberSequence.new(1 - op)
end

---------------------------------------------------------------------------
-- IMAGE PAR IMAGE
---------------------------------------------------------------------------
local function jouerSon(f, t)
	if f.son or t > 0.45 or not B.pret(SON.normal) then return end -- (le premier bruit du fichier est à 0,50 s)
	f.son = B.jouer(SON.normal, 1.05 * f.volume, f.vitesse, C.FIN / f.vitesse + 0.5, f.dossier)
	if t > 0.02 then f.son.TimePosition = t end
end

local function dessiner(f, t, dt)
	f.cam = workspace.CurrentCamera.CFrame.Position
	jouerSon(f, t)
	local S = f.squelette

	-- LA VICTIME ------------------------------------------------------------------
	if t < C.ECLAT then
		local a, b = C.EMPORTE[1], C.EMPORTE[2]
		local u = seg(t, a, b)
		-- (posée une fois pour toutes pendant le silence : rien n'est recalculé)
		local immobile = t > C.LAME + 0.25 and u <= 0
		if not (immobile and f.repos) then
			poser(f, t, doux(seg(t, a, a + 0.13)))
			f.repos = immobile
			local vole
			if u > 0 then
				local loin = 1 - (1 - u) ^ 1.7
				local tour = 1 - (1 - u) ^ 1.45
				local onde = math.sin(u * 2 * PI)
				f.posCorps = f.c1 + f.vent * (f.trajet * loin) + HAUT * (f.montee * (1 - (1 - u) ^ 2)) + f.travers * (f.derive * onde)
				vole = CFrame.new(f.posCorps)
				if f.culbute then
					vole = vole * CFrame.fromAxisAngle(f.vent, 0.7 * f.derive * onde) * CFrame.fromAxisAngle(HAUT:Cross(f.vent).Unit, TOURS * 2 * PI * tour)
				else -- pas la place de culbuter : elle tourne debout, comme une feuille dans un coin
					vole = vole * CFrame.fromAxisAngle(HAUT, TOURS * 2 * PI * tour)
				end
				vole = vole * CFrame.new(-f.c1)
			end
			for _, e in ipairs(S.ordre) do
				if e.p.Parent then
					local w = vole and vole * e.w or e.w
					table.insert(f.bulkP, e.p)
					table.insert(f.bulkC, w)
					if vole then
						-- un membre qui dépasserait le mur ou le plafond est déjà parti en écailles
						local d = w.Position - f.centre
						local cache = d:Dot(f.vent) > f.libre - e.r or w.Position.Y > f.yPlafond - e.r
						if not cache then
							local x = w.Position - f.c1
							local cd, cg = cotesLibres(f, x:Dot(f.vent))
							local lateral = x:Dot(f.travers)
							cache = lateral > cd - e.r or -lateral > cg - e.r
						end
						if f.autour and not cache then
							local plat = Vector3.new(d.X, 0, d.Z)
							cache = plat.Magnitude > 0.5 and plat.Magnitude > O.libreVers(f.autour, plat.Unit) - e.r
						end
						if e.suit then cache = e.parent.cache end -- (cheveux et chapeau partent avec la tête, pas avant)
						e.cache = cache
						local k = math.max(e.k or 0, cache and 1 or seg(t, C.EFFRITE + e.retard, C.EFFRITE + e.retard + 0.12))
						if k > 0 and e.k ~= k then
							e.k = k
							e.p.Transparency = e.t0 + (1 - e.t0) * k
							for _, x in ipairs(e.decals) do x.p.Transparency = x.t0 + (1 - x.t0) * k end
						end
					end
				end
			end
		end
		if f.voile then
			local fige, k = seg(t, C.FIGE - 0.08, C.FIGE + 0.10), seg(t, C.EFFRITE - 0.08, C.EFFRITE + 0.12)
			f.voile.FillColor = AMBRE:Lerp(AIR, k) -- (jamais la teinte « principal » SUR la victime : rouge sur le Peacock)
			f.voile.FillTransparency = 1 - 0.20 * fige - 0.45 * k
			f.voile.OutlineTransparency = 1 - 0.45 * fige
		end
	elseif unique(f, "cache", 1) then
		O.cacherCorps(f.modele)
		if f.voile then f.voile:Destroy() f.voile = nil end
	end

	-- LE MONARQUE --------------------------------------------------------------------
	if t >= C.LAME and t < C.ENVOL[2] then
		local cf, a, k, tr = monarque(f, t)
		k = k * f.taille
		tr = math.max(tr, 0.85 * (1 - seg((cf.Position - f.cam).Magnitude, 1.2, 3))) -- (jamais devant les yeux)
		O.pose(f, f.corpsM, cf, k)
		O.pose(f, f.cadreD, cf * CFrame.Angles(0, 0, a), k)
		O.pose(f, f.vitrailD, cf * CFrame.Angles(0, 0, a), k)
		O.pose(f, f.cadreG, cf * CFrame.Angles(0, 0, -a), k)
		O.pose(f, f.vitrailG, cf * CFrame.Angles(0, 0, -a), k)
		for _, e in ipairs(f.monarque) do O.voir(e, tr) end
		table.insert(f.bulkP, f.hM)
		table.insert(f.bulkC, cf)
		local file = t < C.POSE - 0.04 or (t > C.ENVOL[1] + 0.05 and t < C.ENVOL[2] - 0.22)
		if f.trainee.Enabled ~= file then f.trainee.Enabled = file end
	elseif t >= C.ENVOL[2] and unique(f, "parti", 1) then
		for _, e in ipairs(f.monarque) do O.voir(e, 1) end
		f.trainee.Enabled = false
	end
	if t >= C.LAME + 0.01 and unique(f, "point", 1) then emettre(f.eLueur, 1) end

	-- LE SOUFFLE -----------------------------------------------------------------------
	for _, c in ipairs(f.croissants) do poserCroissant(f, c, t) end
	if t >= C.BATTEMENT and unique(f, "bat", 1) then
		emettre(f.eHalo, 1)
		if not f.son then B.jouer(O.PSE.WHOOSH, 0.5 * f.volume, 0.62, 1.4, f.dossier) end
	end
	f.lum.Brightness = 0.7 * pic(t - C.BATTEMENT, 0.03, 0.35)

	-- LES ÉCAILLES : elles naissent de son corps en vol, puis d'un coup quand il disparaît ------------------------------
	if t >= C.EFFRITE - 0.05 then
		-- (l'hôte est déplacé en fin d'image : il n'émet qu'à partir de la suivante, une fois sur elle)
		local surElle = f.hEpret
		f.hEpret = true
		table.insert(f.bulkP, f.hE)
		table.insert(f.bulkC, CFrame.lookAt(f.posCorps, f.posCorps + f.vent))
		if not surElle or t < C.EFFRITE then
			return
		elseif t < C.ECLAT then
			f.dus = f.dus + dt * ECAILLES.envol * f.lod / (C.ECLAT - C.EFFRITE)
			if f.dus >= 1 then
				emettre(f.eEcailles, f.dus)
				f.dus = f.dus % 1
			end
		elseif unique(f, "eclat", 1) then
			emettre(f.eEcailles, math.max(ECAILLES.eclat * f.lod, 12))
			emettre(f.eHalo, 1)
		end
	end
end
local function maj(f, t, dt) O.image(f, dessiner, t, dt) end

---------------------------------------------------------------------------
-- DÉMARRAGE
---------------------------------------------------------------------------
-- le dessus de la tête (cheveux et chapeau compris, dans la limite du raisonnable), une fois la victime figée
local function sommet(S)
	local tete = S.tete
	local h = tete.p.Size.Y / 2
	local limite = h + 0.9
	for _, e in ipairs(S.ordre) do
		if e.suit and e.parent == tete then
			local r, T = e.rel, e.p.Size
			local y = r.Position.Y + (math.abs(r.RightVector.Y) * T.X + math.abs(r.UpVector.Y) * T.Y + math.abs(r.LookVector.Y) * T.Z) / 2
			if math.abs(r.Position.X) < 0.7 and math.abs(r.Position.Z) < 0.7 then h = math.max(h, math.min(y, limite)) end
		end
	end
	return tete.w * Vector3.new(0, h, 0)
end

local function preparer(f, modele, posTueur)
	f.maj = maj
	f.cam = workspace.CurrentCamera.CFrame.Position
	f.dus, f.croissants, f.derive = 0, {}, 0
	local D = f.dossier
	f.pied = Vector3.new(f.centre.X, f.bas, f.centre.Z)
	f.taille = ENVERGURE / 1.1

	f.creux = O.creux(f, Vector3.new(f.centre.X, f.ySol, f.centre.Z)) -- (un étage vide dessous : rien ne doit s'y voir)

	-- la place autour d'elle : en se figeant, ni sa tête ni ses bras ne traversent un mur
	local autour = {}
	for i = 1, ANNEAU do
		local a = (i - 1) / ANNEAU * 2 * PI
		autour[i] = rayon(f, Vector3.new(f.centre.X, f.haut - 1.4, f.centre.Z), Vector3.new(math.cos(a), 0, math.sin(a)), 4)
	end
	f.bascule = BASCULE * math.clamp((O.libreVers(autour, f.away) - 1.6) / 1.4, 0, 1)
	f.axeBascule = HAUT:Cross(f.away).Unit
	-- (le centre du corps une fois figé : il tournera autour)
	f.c1 = CFrame.new(f.pied - HAUT * CHUTE) * CFrame.fromAxisAngle(f.axeBascule, f.bascule) * CFrame.new(-f.pied) * f.centre

	-- le vent : où, jusqu'où, à quelle hauteur
	choisirVent(f)
	f.travers = f.vent:Cross(HAUT).Unit
	local avance = (f.c1 - f.centre):Dot(f.vent) -- (penchée, elle a déjà fait un bout du chemin)
	-- (équité) un mur entre cet écran et elle : tout reste sur place, rien ne passe au coin du mur
	local vue = O.libre(f, f.cam, f.centre)
	f.trajet = math.clamp(f.libre - MARGE - avance, 0, vue and TRAJET or 3)
	local bouche = f.libre - MARGE < MINIMUM -- trois côtés bouchés : elle tourne sur place
	if bouche then
		f.trajet = math.max(math.min(f.trajet, f.libre - 2.2 - avance), 0)
		f.autour = autour -- (en tournant, un bras qui atteindrait un mur part tout de suite en écailles)
	end
	local plafond = 14
	for _, k in ipairs({ 0, 0.5, 1 }) do plafond = math.min(plafond, O.plafond(f, f.c1 + f.vent * (f.trajet * k), 14)) end
	f.yPlafond = f.c1.Y + plafond
	local rayonCorps = (f.haut - f.bas) / 2 + 0.3
	f.montee = math.clamp(plafond - rayonCorps - 0.5, 0, MONTEE)
	f.culbute = not bouche and f.montee >= 1 -- (plus bas : tête en bas, elle passerait à travers le sol ou le plafond)
	f.posCorps = f.c1 + f.vent * f.trajet + HAUT * f.montee

	-- le souffle : jusqu'où, et la place sur les côtés tout le long
	f.soufflePortee = math.clamp(f.libre - 0.6 - avance, 0.1, vue and 11 or 4)
	local derriere = O.libreVers(autour, -f.vent)
	f.souffleRecul = math.clamp(derriere - 1.2, 0, 1.2) -- (il part de derrière elle, côté tueur)
	-- le papillon recule d'un demi-stud, plus si elle tourne sur place (elle l'avalerait) ; puis il s'en va en reculant encore
	f.recul = math.min(0.5 + math.min(f.souffleRecul, math.max(1.2 - f.trajet, 0)), math.max(derriere - 1.1, 0.2))
	f.fuite = math.clamp(derriere - 1.1 - f.recul, 0, 0.7)
	f.flancs = {}
	local droite, gauche = 4, 4
	local function flanc(s)
		local p = Vector3.new(f.c1.X, f.centre.Y + 0.5, f.c1.Z) + f.vent * s
		local d, g = rayon(f, p, f.travers, 4), rayon(f, p, -f.travers, 4)
		droite, gauche = math.min(droite, d), math.min(gauche, g)
		table.insert(f.flancs, { s = s, d = d, g = g })
	end
	flanc(-math.clamp(derriere - 0.5, 0.1, 2))
	for k = 0, 4 do flanc(f.soufflePortee * k / 4) end
	local serre = math.min(droite, gauche)
	f.derive = math.clamp(serre - 2.4, 0, 0.5) -- (elle ondule de côté, comme une feuille)
	-- en repartant, le papillon se balance du côté le plus libre
	f.balance = droite >= gauche and math.clamp(droite - 0.9, 0, 0.75) or -math.clamp(gauche - 0.9, 0, 0.75)
	-- la place pour ses bras, de chaque côté d'elle (l'axe de ses épaules) : au départ, puis le long du vol
	local epaules = f.cote
	for _, m in ipairs(f.corps.membres) do
		if m.p.Name == "UpperTorso" or m.p.Name == "Torso" then
			local v = m.cf0.RightVector * Vector3.new(1, 0, 1)
			if v.Magnitude > 0.1 then epaules = v.Unit end
		end
	end
	local function placeBras(d, libre) -- (un mur à `libre` studs dans la direction d : jusqu'où un bras peut-il s'écarter ?)
		local c = math.abs(epaules:Dot(d))
		return c > 0.2 and (libre - 0.55 * math.sqrt(math.max(1 - c * c, 0))) / c or 9
	end
	f.place = placeBras(f.travers, serre)
	local face, devant = HAUT:Cross(epaules), 9 -- (devant elle : jusqu'où ses mains peuvent-elles aller ?)
	for i = 1, ANNEAU do
		if autour[i] < 4 then
			local a = (i - 1) / ANNEAU * 2 * PI
			local d = Vector3.new(math.cos(a), 0, math.sin(a))
			local libre = autour[i] - math.max((f.c1 - f.centre):Dot(d), 0)
			f.place = math.min(f.place, placeBras(d, libre))
			if face:Dot(d) > 0.3 then devant = math.min(devant, (libre - 0.6 * math.abs(epaules:Dot(d))) / face:Dot(d)) end
		end
	end

	f.tendus = math.clamp((devant - 1.5) / 1.2, 0, 1)

	f.squelette = squelette(f)
	local S = f.squelette
	poser(f, C.POSE, 0)

	-- où il se pose : la tête ; sous un plafond bas, l'épaule du côté du tueur
	local point = S.tete and sommet(S) or (f.c1 + HAUT * rayonCorps)
	if O.plafond(f, S.tete and S.tete.w.Position or f.c1, 14) - (S.tete and (point - S.tete.w.Position).Y or rayonCorps) < 1.2 and #S.bras > 0 then
		local mieux = -math.huge
		f.surEpaule = true
		for _, e in ipairs(S.bras) do
			local n = (e.w.Position - f.c1):Dot(-f.away + f.cote * 0.1)
			if n > mieux then
				mieux = n
				local epaule = e.parent and e.c0 and e.parent.w * e.c0 or e.w
				point = epaule.Position + HAUT * (e.p.Size.X * 0.45)
			end
		end
	end
	-- dressé, dos au tueur et de trois quarts : replié, on voit le plat de ses ailes ; ouvert, tout son dos, au-dessus des cheveux
	local cap = tourner(f.vent, f.devie == 0 and 34 or (f.devie > 0 and -45 or 45))
	local dos = (HAUT * math.cos(DRESSE) - cap * math.sin(DRESSE)).Unit
	local tete = (HAUT * math.sin(DRESSE) + cap * math.cos(DRESSE)).Unit
	f.perche = CFrame.fromMatrix(point + HAUT * 0.42 - f.away * 0.34, tete:Cross(dos), dos, -tete)
	f.envol = math.clamp(O.plafond(f, f.perche.Position, 6) - 0.8, 0, 3)

	-- là où la lame du tueur passe (ArenaJeu cale sa coupe sur cet attribut) : la taille, un peu devant. Elle ne coupe rien
	f.pointCoupe = Vector3.new(f.c1.X, S.racine.w.Position.Y + S.racine.p.Size.Y * 0.5, f.c1.Z) - f.away * 0.35
	pcall(function() modele:SetAttribute("CoupeCouteau", f.pointCoupe) end)
	-- son vol : de la pointe de la lame, par la droite, au-dessus, par la gauche, puis la tête (jamais au travers d'un mur)
	droite = math.min(1.5, O.libreVers(autour, f.cote) - 0.7)
	gauche = math.min(1.1, O.libreVers(autour, -f.cote) - 0.7)
	local dessus = math.clamp(O.plafond(f, f.perche.Position, 4) - 0.7, 0, 1.15)
	local vers = typeof(posTueur) == "Vector3" and (posTueur - f.pointCoupe).Magnitude or 5
	local H = f.perche.Position
	f.vol = {
		f.pointCoupe - f.away * math.clamp(vers * 0.3, 0.6, 1.6),
		H - f.away * 1.0 + f.cote * droite - HAUT * 0.9,
		H - f.away * 0.5 + f.cote * (droite * 0.45) + HAUT * dessus,
		H - f.away * 0.6 - f.cote * gauche + HAUT * (dessus * 0.45),
		H,
	}

	-- LES PIÈCES
	local N, P = Enum.Material.Neon, Enum.Material.SmoothPlastic
	local function objet(nom, matiere, couleur)
		return O.cloner(gab, nom, D, { Transparency = 1, Material = matiere, Color = couleur })
	end
	f.corpsM = objet("Monarque_Corps", P, BLANC)
	f.cadreD, f.cadreG = objet("Monarque_Cadre_D", P, BLANC), objet("Monarque_Cadre_G", P, BLANC)
	f.vitrailD, f.vitrailG = objet("Monarque_Vitrail_D", N, ORANGE), objet("Monarque_Vitrail_G", N, ORANGE)
	f.monarque = { f.corpsM, f.cadreD, f.cadreG, f.vitrailD, f.vitrailG }
	f.voile = O.voile(f, AMBRE, AMBRE)

	-- l'hôte du papillon : sa traînée, son point de lumière, l'éclair du battement
	f.hM = O.hote(f.perche, nil, D)
	local a0, a1 = Instance.new("Attachment"), Instance.new("Attachment")
	a0.Position, a1.Position = Vector3.new(0, 0.09, 0.1), Vector3.new(0, -0.09, 0.1)
	a0.Parent, a1.Parent = f.hM, f.hM
	local tr = Instance.new("Trail")
	tr.Attachment0, tr.Attachment1 = a0, a1
	tr.Lifetime, tr.MinLength, tr.FaceCamera = 0.20, 0.03, true
	tr.LightEmission, tr.LightInfluence = 0.5, 0
	tr.Color = ColorSequence.new(ORANGE, ECAILLE)
	tr.Transparency = suite(0, 0.45, 1, 1)
	tr.WidthScale = suite(0, 1, 1, 0.1)
	tr.Enabled = false
	tr.Parent = f.hM
	f.trainee = tr
	f.lum = O.lumiereFinisher(f, f.hM, ORANGE, 10)
	f.eLueur = O.emetteur(f.hM, {
		Texture = image("lueur"), Color = ColorSequence.new(ORANGE), LightEmission = 0.6, Lifetime = nombre(0.20, 0.20), Speed = nombre(0, 0),
		LockedToPart = true, ZOffset = 0.3, Size = suite(0, 0.9, 1, 0.3), Transparency = suite(0, 0.35, 1, 1),
	})
	-- (la lueur est moins large quand un mur est tout près : son bord ne doit pas le traverser)
	local kH = math.clamp(math.min(f.libre - avance - f.trajet, serre) / 2, 0.35, 1)
	local halo = {
		Texture = image("lueur"), Color = ColorSequence.new(AIR), LightEmission = 0.6, Lifetime = nombre(0.24, 0.24), Speed = nombre(0, 0),
		Size = suite(0, 1.2 * kH, 0.35, 3.4 * kH, 1, 4.2 * kH), Transparency = suite(0, 0.55, 0.35, 0.68, 1, 1),
	}

	-- le souffle (un effet de moins quand plusieurs finishers tournent)
	local hV = O.hote(CFrame.new(f.centre), nil, D)
	for i, def in ipairs(CROISSANTS) do
		if i < 3 or f.lod >= 0.7 then nouveauCroissant(f, hV, def, i) end
	end

	-- les écailles : leur élan s'arrête avant le mur, les côtés et le plafond (Drag = la vitesse baisse de moitié 2,4 fois par
	-- seconde : une écaille lancée à v parcourt v / (2,4 x 0,693) studs au plus)
	local reste = math.min(f.libre - avance - f.trajet - 1.1, serre - 1.1, plafond - f.montee - 1.4)
	local vMax = math.clamp(reste * 2.4 * 0.693, 0.5, 7)
	-- (l'hôte attend sur le papillon : la lueur du battement en part, puis celle de l'éclat, là où la victime disparaît)
	f.hE = O.hote(CFrame.lookAt(f.perche.Position, f.perche.Position + f.vent), Vector3.new(1.5, 2.2, 1.3), D)
	f.eHalo = O.emetteur(f.hE, halo)
	local props = {
		Texture = image("ecaille"), Color = ColorSequence.new(ECAILLE, BRUNE), LightEmission = 0.35, Lifetime = nombre(0.42, 0.64),
		Speed = nombre(vMax * 0.25, vMax), EmissionDirection = Enum.NormalId.Front, SpreadAngle = Vector2.new(65, 65), Drag = 2.4,
		Acceleration = Vector3.new(0, -1.2, 0), Rotation = nombre(0, 360), RotSpeed = nombre(-150, 150),
		Shape = Enum.ParticleEmitterShape.Box, ShapeStyle = Enum.ParticleEmitterShapeStyle.Volume,
		Size = NumberSequence.new({ NumberSequenceKeypoint.new(0, 0.28, 0.07), NumberSequenceKeypoint.new(0.75, 0.27, 0.07), NumberSequenceKeypoint.new(1, 0.12, 0.04) }),
		Transparency = suite(0, 0, 0.65, 0.1, 1, 1),
	}
	if IMAGES.ecaille ~= AUCUNE then -- la planche : l'écaille tourne sur elle-même en planant
		props.FlipbookLayout, props.FlipbookMode = Enum.ParticleFlipbookLayout.Grid4x4, Enum.ParticleFlipbookMode.Loop
		props.FlipbookFramerate, props.FlipbookStartRandom = nombre(14, 26), true
	end
	f.eEcailles = O.emetteur(f.hE, props)
	O.retenir(f)
end

function M.demarrer(modele, impact, posTueur, serie, dossierParent, charge)
	if not charger() then return nil end
	serie = math.max(1, math.floor(tonumber(serie) or 1))
	local f = O.finisher("FinisherMonarch", C, modele, impact, posTueur, serie, dossierParent, charge)
	if not f then return nil end
	local ok, err = pcall(preparer, f, modele, posTueur)
	if not ok then -- (rien ne reste derrière ; Finishers fait disparaître le corps à M.eclat)
		f.dossier:Destroy()
		error(err, 0)
	end
	jouerSon(f, 0)
	return f
end

return M
