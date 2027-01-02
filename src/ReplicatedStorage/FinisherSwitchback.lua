--[[
	SIX SHOTS — « FOLDED », LE FINISHER DU COUTEAU SWITCHBACK (LEGENDARY, 2027-01-02). ModuleScript « FinisherSwitchback » dans ReplicatedStorage,
	lancé par Finishers via le registre Couteaux (nom « CouteauSwitchback »). Objets : ReplicatedStorage.SwitchbackEffets (docs/skins_v2/finishers/
	folded/objets.py). Moments : docs/skins_v2/DIRECTION_ARTISTIQUE.md §1, le son KS_Finisher est calé dessus.
	  ELLE ÉTAIT LA LAME (1,55 s). 0,00 la racine d'un couteau papillon géant la cueille sous les pieds, ses deux manches s'ouvrent en V ; elle se
	  tend, bras au-dessus de la tête, et prend l'éclat de l'acier : une lame. 0,28 clac, le manche de gauche se rabat. 0,42 CLAC, celui de droite :
	  on ne la voit plus. 0,45 à 0,95 le couteau fermé saute et tourne sur lui-même, arcs d'argent. 0,95 il se rouvre d'un coup, même image qu'au
	  début : personne. 1,05 à 1,55 les manches repartent en flip et s'effacent.
	Un seul finisher (LEGENDARY). Elle n'est ni coupée, ni percée, ni choquée : elle s'amincit AVANT que les manches arrivent.
	LES ARCS : des Beam calculés sur le vrai trajet du bout des manches (pas des Trail) : aussi ronds à 20 images par seconde qu'à 120.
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
local SON = { normal = "rbxassetid://121630445065918" } -- KS_Finisher.wav (à 0 : des bruits du jeu, aux mêmes moments)
local VOLUME = 1.15
local IMAGES = {
	eclat = "rbxassetid://112009485306965",  -- SB_Eclat.png : l'étincelle du « clac » (à 0 : la lueur commune)
	lueur = "rbxassetid://113374688455200", -- (celle du Dawnlotus et du Reckoning, déjà en ligne)
}
local C = {
	FIN = 1.55, ECLAT = 0.42,
	OUVRE = { 0.00, 0.11 }, CLAC = 0.28, CLAC2 = 0.42, TOUR = { 0.46, 0.95 }, ROUVRE = 0.95, PART = { 1.05, 1.52 }, FOND = { 1.40, 1.50 },
}
M.SERIE_SPECIAL = nil -- (LEGENDARY : une seule version)
M.NORMAL, M.IMAGES = C, IMAGES
function M.eclat() return C.ECLAT end

local PRES = { 5, 12, 0.74 }      -- tueur à moins de 5 studs (c'est un couteau : presque toujours) : le couteau géant à 74 % ; pleine taille à 12
local ELOIGNE = 4.8                -- (studs) ... et jamais plus près du tueur que ça, s'il y a la place derrière elle
local K_MIN = 0.38                -- plus petit que ça, il ne se joue pas : elle part dans une étincelle, au même moment
local LACET = 0.20                -- (rad) il se présente un peu de biais : on voit l'épaisseur des manches
local V_OUVERT = 1.02             -- (rad) chaque manche, au départ et quand il se rouvre : la même image, avec et sans elle
local COURBE = 0.30               -- (studs) elle est cambrée comme une vraie lame : la flèche, vers le fil (à gauche)
local TOURS = 2                   -- tours du couteau fermé (un nombre entier : il finit comme il a commencé, et on voit qu'elle n'y est plus)
local SAUT = 1.5                  -- (studs) de combien il saute en tournant
local POSE = 0.16                 -- (s) la longue pose : la durée que couvre un arc
local OPACITE = { derriere = 0.65, pres = 0.6 } -- transparence devant un adversaire, et tout contre l'oeil

-- les teintes repères (la liste et leur rôle : NOTES.md)
local TITANE = Color3.fromRGB(160, 176, 180)   -- les manches (l'arête ; le plat est peint à 70 % dans les sommets)
local RAINURE = Color3.fromRGB(52, 61, 67)     -- le fond de la rainure
local VIS = Color3.fromRGB(190, 196, 202)      -- les vis six pans
local LAITON = Color3.fromRGB(198, 164, 104)   -- la bague des vis
local ACIER = Color3.fromRGB(222, 226, 232)    -- la racine de la lame
local LAME = Color3.fromRGB(166, 174, 184)     -- l'acier brossé qu'elle devient
local SOMBRE = Color3.fromRGB(150, 166, 178)   -- le voile des arcs (il se voit aussi sur un sol blanc)
local ARGENT = Color3.fromRGB(214, 226, 232)   -- les arcs, les étincelles, la petite lumière
local BLANC = Color3.new(1, 1, 1)
local HAUT = Vector3.yAxis
local PI = math.pi

-- le modèle (forme.py), en studs ; repère de l'objet : X = la droite du tueur, Y = le long des manches fermés, l'avant (-Z) = loin du tueur
local AXE_G, AXE_D = Vector3.new(-0.50, 0.25, 0), Vector3.new(0.50, -0.25, 0) -- les deux axes, autour du milieu de la racine
local BOUT = 6.23                 -- de l'axe au bout d'un manche
local LARGE = 0.66                -- sa demi-largeur, bosse comprise
local EPAIS = 0.71                -- sa demi-épaisseur, vis comprises
local MILIEU = Vector3.new(-0.10, 2.90, 0) -- le milieu du couteau fermé : il tourne autour de là
local RAYON = 3.72                -- ... et son bout le plus loin de ce milieu
local PIED = 0.80                 -- le milieu de la racine est à cette hauteur
local CANAL = { -0.80, 0.63, 0.62, 5.75 } -- le creux entre les manches fermés : gauche, droite, profondeur, hauteur utile
local SEMELLE = 0.14              -- ses pieds sont à cette hauteur au-dessus du milieu de la racine

local AUCUNE = "rbxassetid://0"
local function image(nom) return IMAGES[nom] ~= AUCUNE and IMAGES[nom] or nil end
local B = O.banque("SwitchbackFinisher", SON, {}, {})

-- objets d'effets (lus une seule fois)
local NOMS = { "Talon" }
for _, n in ipairs({ "Manche", "Rainure", "Vis", "Laiton" }) do
	table.insert(NOMS, n .. "_G")
	table.insert(NOMS, n .. "_D")
end
local gab
local function charger()
	if not gab then
		local g = O.gabarits(ReplicatedStorage:FindFirstChild("SwitchbackEffets"))
		for _, nom in ipairs(g and NOMS or {}) do
			if not g[nom] then return nil end -- (modèle pas encore arrivé en entier : ce kill se fera sans couteau géant)
		end
		gab = g
	end
	return gab
end
task.spawn(function()
	if ReplicatedStorage:WaitForChild("SwitchbackEffets", 20) then
		pcall(O.precharger, ReplicatedStorage.SwitchbackEffets, { image("eclat"), image("lueur") })
		pcall(charger)
	end
end)

---------------------------------------------------------------------------
-- LA VICTIME : ses membres, posés un par un autour des articulations R15 (le squelette des autres finishers de bundle)
---------------------------------------------------------------------------
-- en lame : droite, les bras tendus au-dessus de la tête, les mains jointes : une pointe (radians, tout est à plat face au tueur)
local EN_LAME = {
	Waist = 0, Neck = 0, RightShoulder = 2.80, LeftShoulder = -2.80, RightElbow = 0.36, LeftElbow = -0.36, RightWrist = 0.05, LeftWrist = -0.05,
	RightHip = -0.03, LeftHip = 0.03, RightKnee = 0, LeftKnee = 0, RightAnkle = 0, LeftAnkle = 0,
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
			if d:IsA("Motor6D") and EN_LAME[d.Name] and parPiece[d.Part0] and parPiece[d.Part1] then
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
				autre.but = CFrame.Angles(0, 0, EN_LAME[j.nom] or 0)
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
-- pose tout le corps (e.w), à sa vraie taille : sa racine, à quel point elle est en lame (0 à 1)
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
local function mettre(f, p, c)
	table.insert(f.bulkP, p)
	table.insert(f.bulkC, c)
end
-- un membre étiré de s (x, y, z du repère cf) : il s'amincit avec elle. cf : ce repère, dans le monde ; but : où il va ; c : cambrée, de 0 à 1
local function etirer(f, e, cf, but, s, c)
	local r = cf:ToObjectSpace(e.w)
	if c ~= 0 then -- (cambrée : chaque membre glisse vers le fil et s'incline ; les bras, en haut, se resserrent en pointe)
		local u = math.clamp(r.Y / f.haute, 0, 1)
		local fin = 1 - 0.45 * seg(u, 0.72, 0.95) * math.min(c, 1)
		r = CFrame.new(r.X * fin - COURBE * f.k / s.X * 4 * u * (1 - u) * c + 0.10 * c * u, r.Y, r.Z) * CFrame.Angles(0, 0, COURBE * f.k * 4 * (1 - 2 * u) / f.haute * c) * r.Rotation
		s = Vector3.new(s.X * (e.parent and fin or 1), s.Y, s.Z)
		r = CFrame.new(r.X / (e.parent and fin or 1), r.Y, r.Z) * r.Rotation
	end
	local v = Vector3.new((r.RightVector * s).Magnitude, (r.UpVector * s).Magnitude, (r.LookVector * s).Magnitude)
	if e.v == nil or (e.v - v).Magnitude > 0.004 then
		e.v = v
		local t = e.taille * v
		e.p.Size = Vector3.new(math.max(t.X, 0.01), math.max(t.Y, 0.01), math.max(t.Z, 0.01))
		if e.sm and e.sm.Parent then e.sm.Scale, e.sm.Offset = e.smTaille * v, e.smPlace * v end
	end
	mettre(f, e.p, but * CFrame.new(r.Position * s) * r.Rotation)
end
local function opacite(e, k) -- (k : 0 visible, 1 disparue)
	if e.k == k then return end
	e.k = k
	e.p.Transparency = e.t0 + (1 - e.t0) * k
	for _, x in ipairs(e.decals) do x.p.Transparency = x.t0 + (1 - x.t0) * k end
end
local function effacer(f)
	if not unique(f, "cache", 1) then return end
	O.cacherCorps(f.modele)
	if f.voile then f.voile:Destroy() f.voile = nil end
end

---------------------------------------------------------------------------
-- LE COUTEAU : où il est, à quel point chaque manche est ouvert, sa taille. Des fonctions du temps seul : les arcs les rejouent en arrière
---------------------------------------------------------------------------
local function ressort(t, a, freq, amorti) -- une vibration qui part de a et s'éteint
	local x = t - a
	return x > 0 and math.sin(x * freq) * math.exp(-x * amorti) or 0
end
-- un manche qui se rabat : il part lentement, arrive à pleine vitesse, rebondit à peine
local function rabat(t, a, b, ouvert)
	local u = seg(t, a, b)
	return ouvert * (1 - u ^ 2.3) + (t > b and 0.10 * math.abs(ressort(t, b, 46, 17)) or 0)
end
-- le tour : il s'élance (un cinquième du temps), file à vitesse constante, freine (un tiers)
local function elan(u)
	if u < 0.20 then return 3.333 * u * u elseif u > 0.70 then return 1 - 2.222 * (1 - u) ^ 2 end
	return 1.333 * (u - 0.10)
end
-- K (le milieu de la racine ; le repère de l'objet), l'angle du manche de gauche, de droite, l'échelle
local function couteau(f, t)
	local k, c = f.k, f.place
	if t < C.TOUR[1] then
		local s = out3(seg(t, C.OUVRE[1], C.OUVRE[2]))
		local a = f.vG * (0.35 + 0.65 * outBack(seg(t, C.OUVRE[1], C.OUVRE[2] + 0.03), 1.3))
		local b = f.vD * (0.35 + 0.65 * outBack(seg(t, C.OUVRE[1], C.OUVRE[2] + 0.03), 1.3))
		if t > C.OUVRE[2] + 0.03 then
			a = rabat(t, 0.13, C.CLAC, f.vG)
			b = rabat(t, 0.25, C.CLAC2, f.vD)
		end
		-- le coup de gauche la pousse à droite, celui de droite la ramène ; puis il se ramasse avant de sauter
		local penche = -0.085 * ressort(t, C.CLAC, 24, 9) + 0.13 * ressort(t, C.CLAC2, 24, 8)
		local bas = 0.10 * in2(seg(t, C.CLAC2, C.TOUR[1]))
		local kk = k * (0.45 + 0.55 * s)
		return c * CFrame.new(0, (PIED - bas) * k, 0) * CFrame.Angles(0, 0, penche * f.aise), a, b, kk
	elseif t < C.PART[1] then
		-- il saute, tourne autour de son milieu, retombe ; puis il s'ouvre d'un coup
		local u = seg(t, C.TOUR[1], C.TOUR[2])
		local angle = TOURS * 2 * PI * elan(u)
		local y = (PIED - 0.10) + 0.10 * seg(u, 0, 0.15) + f.saut * 4 * u * (1 - u) + f.reste * doux(u)
		local o = t > C.ROUVRE and outBack(seg(t, C.ROUVRE, C.ROUVRE + 0.10), 2.4) or 0
		local K = c * CFrame.new(MILIEU.X * k, (y + MILIEU.Y) * k, 0) * CFrame.Angles(0, 0, -angle - 0.10 * f.aise * ressort(t, C.ROUVRE, 30, 9)) * CFrame.new(-MILIEU * k)
		return K, f.vG * o, f.vD * o, k
	end
	-- un temps d'arrêt, grand ouvert, vide ; puis les manches se referment à la volée, il part en tournant, s'éloigne, rapetisse
	local u = seg(t, C.PART[1], C.PART[2])
	local o = 1 + 0.07 * O.cloche(u, 0, 0.30) - doux(seg(u, 0.20, 0.52))
	local v = seg(u, 0.16, 1)
	local kk = k * (1 - 0.80 * v ^ 1.5)
	local y = PIED + f.reste + MILIEU.Y + 2.4 * f.envol * out3(v)
	local K = c * CFrame.new(MILIEU.X * k, y * k, -f.recule * doux(v)) * CFrame.Angles(0, 0, -2 * PI * (0.25 * v + 0.75 * v * v)) * CFrame.new(-MILIEU * kk)
	return K, f.vG * o, f.vD * o, kk
end
-- rien ne sort de la place libre : ce qui dépasserait fait rapetisser le tout autour de son milieu
local function borner(f, t)
	local K, a, b, k = couteau(f, t)
	local Q = f.place:PointToObjectSpace(K.Position)
	local L = f.libre
	local y0, y1 = 0.05, L.haut
	-- (le point fixe : la racine si elle est ouverte, le milieu si elle est fermée)
	if a + b < 1 then Q = f.place:PointToObjectSpace(K * (MILIEU * k)) end
	Q = Vector3.new(math.clamp(Q.X, -L.gauche + 0.1, L.droite - 0.1), math.clamp(Q.Y, y0 + 0.1, y1 - 0.1), math.clamp(Q.Z, -L.fond + 0.1, L.devant - 0.1))
	local s = 1
	for i = 1, 2 do
		local P = K * CFrame.new((i == 1 and AXE_G or AXE_D) * k) * CFrame.Angles(0, 0, i == 1 and a or -b)
		for _, v in ipairs(f.coins) do
			local p = f.place:PointToObjectSpace(P * (v * k))
			if p.X > L.droite then s = math.min(s, (L.droite - Q.X) / (p.X - Q.X)) elseif p.X < -L.gauche then s = math.min(s, (-L.gauche - Q.X) / (p.X - Q.X)) end
			if p.Y > y1 then s = math.min(s, (y1 - Q.Y) / (p.Y - Q.Y)) elseif p.Y < y0 then s = math.min(s, (y0 - Q.Y) / (p.Y - Q.Y)) end
			if p.Z > L.devant then s = math.min(s, (L.devant - Q.Z) / (p.Z - Q.Z)) elseif p.Z < -L.fond then s = math.min(s, (-L.fond - Q.Z) / (p.Z - Q.Z)) end
		end
	end
	if s < 1 then
		local q = f.place * Q
		K = CFrame.new(q + (K.Position - q) * s) * K.Rotation
	end
	return K, a, b, k * s
end
-- un point du bout d'un manche (1 gauche, 2 droite), ou du talon (3), au temps t, à x studs du bord : c'est lui qui dessine les arcs
local function bout(f, i, t, x)
	local K, a, b, k = borner(f, t)
	if i == 3 then return K * Vector3.new(0, (-0.62 + x) * k, 0) end
	return K * CFrame.new((i == 1 and AXE_G or AXE_D) * k) * CFrame.Angles(0, 0, i == 1 and a or -b) * Vector3.new(0.05 * k, (BOUT - x) * k, 0)
end

---------------------------------------------------------------------------
-- LES ARCS D'ARGENT : une courbe exacte entre où est le bout et où il était, d'après ses vitesses aux deux moments
---------------------------------------------------------------------------
local function base(p, x) -- (un repère dont X suit la courbe)
	local y = math.abs(x.Y) < 0.95 and HAUT or Vector3.xAxis
	local z = x:Cross(y).Unit
	return CFrame.fromMatrix(p, x, z:Cross(x), z)
end
-- deux épaisseurs, sans image (un fil d'argent vif au bord, un voile d'acier en dedans) ; part0, part1 : le morceau de la longue pose
local function nouvelArc(f, i, part0, part1, fil)
	f.longs = f.longs or { {}, {}, {} }
	local r = { i = i, t0 = part0, t1 = part1, fil = fil, large = (fil and 0.15 or 1.00) * (i == 3 and 0.7 or 1), x = fil and 0.02 or (i == 3 and 0.35 or 0.50), o = fil and 1 or 0.36 }
	r.a0, r.a1 = Instance.new("Attachment"), Instance.new("Attachment")
	r.a0.Parent, r.a1.Parent = f.hA, f.hA
	local b = Instance.new("Beam")
	b.Attachment0, b.Attachment1 = r.a0, r.a1
	b.FaceCamera, b.Segments = true, 12
	b.Color = ColorSequence.new(fil and ARGENT or SOMBRE)
	b.LightEmission, b.LightInfluence = fil and 0.45 or 0.10, fil and 0.2 or 0.7
	b.ZOffset = fil and 0.05 or 0
	b.Enabled = false
	b.Parent = f.hA
	r.b = b
	table.insert(f.arcs, r)
end
-- la longueur de l'arc entier d'un bout (deux cordes) ; les six rubans du même bout la partagent
local function longueur(f, i, t, pose)
	local m = f.longs[i]
	if m.t ~= t or m.pose ~= pose then
		local a, b, c = bout(f, i, t, 0), bout(f, i, t - pose * 0.5, 0), bout(f, i, t - pose, 0)
		m.t, m.pose, m.l = t, pose, (a - b).Magnitude + (b - c).Magnitude
	end
	return m.l
end
-- à la réouverture les manches vont trop loin puis reviennent : l'arc revient avec eux au lieu de se plier en deux
local function tempsArc(t)
	if t <= C.ROUVRE + 0.053 or t >= C.PART[1] + 0.12 then return t end
	return C.ROUVRE + 0.053 - 0.024 * seg(t, C.ROUVRE + 0.053, C.ROUVRE + 0.10)
end
-- force : 0 à 1 ; debut : l'arc ne remonte jamais avant ce moment (le début du geste)
local function poserArc(f, r, t, force, debut)
	local pose = math.clamp(t - debut, 0, POSE) -- (le geste vient de commencer : l'arc est plus court, mais s'éteint toujours au bout)
	local ta, tb = t - pose * r.t0, t - pose * r.t1
	local actif = force > 0.02 and ta - tb > 0.006
	local p0, p1, v0, v1
	if actif then
		local e = 0.004
		p0, p1 = bout(f, r.i, ta, r.x), bout(f, r.i, tb, r.x)
		v0, v1 = (bout(f, r.i, ta - e, r.x) - p0) * (1 / e), (p1 - bout(f, r.i, tb + e, r.x)) * (1 / e) -- (vers le passé)
		actif = (p1 - p0).Magnitude > 0.25 and v0.Magnitude > 2 and v1.Magnitude > 2
	end
	if r.lus ~= actif then
		r.lus = actif
		r.b.Enabled = actif
	end
	if not actif then return end
	local d = ta - tb
	local o = f.hA.Position
	local long = longueur(f, r.i, t, pose) / f.k
	r.a0.CFrame, r.a1.CFrame = base(p0 - o, v0.Unit), base(p1 - o, v1.Unit)
	r.b.CurveSize0, r.b.CurveSize1 = v0.Magnitude * d / 3, v1.Magnitude * d / 3
	local k = r.large * f.k * math.min(1, long / 4) -- (un arc court est fin : large, ce serait une écharde)
	r.b.Width0, r.b.Width1 = k * (1 - 0.7 * r.t0), k * (1 - 0.7 * r.t1)
	force = force * seg(long, 0.6, 2.2)
	local pres = 0.25 + 0.75 * seg(((p0 + p1) * 0.5 - f.cam).Magnitude, 1.5, 4)
	local o0, o1 = force * pres * r.o * (1 - r.t0) ^ 1.3, force * pres * r.o * (1 - r.t1) ^ 1.3
	r.b.Transparency = NumberSequence.new(1 - o0, 1 - o1)
end

---------------------------------------------------------------------------
-- ÉQUITÉ
---------------------------------------------------------------------------
-- un adversaire que cet écran verrait, sans le couteau, est-il derrière lui ?
local function plein(f, t, dt, milieu)
	if t >= (f.verif or 0) then
		f.verif = t + 1 / 15
		local axe = (milieu - f.cam)
		local r = RAYON * f.k + 0.6
		if O.adversaireDerriere(f, function(p)
			local d = p - f.cam
			if d:Dot(axe) <= axe:Dot(axe) then return false end
			return (f.cam + d * (axe:Dot(axe) / d:Dot(axe)) - milieu).Magnitude < r
		end) then f.libreA = t + 0.25 end
	end
	local but = t < (f.libreA or 0) and 1 or 0
	f.fantome = but > f.fantome and math.min(f.fantome + dt / 0.09, 1) or math.max(f.fantome - dt / 0.20, but)
	return (1 - OPACITE.derriere * f.fantome) * (1 - OPACITE.pres * (1 - seg((milieu - f.cam).Magnitude, 1.4, 2.8)))
end

---------------------------------------------------------------------------
-- LE DESSIN
---------------------------------------------------------------------------
local SECOURS = { -- (tant que KS_Finisher n'est pas en ligne) moment, bruit, volume, hauteur
	{ 0.02, "WHOOSH", 0.45, 1.30 }, { 0.28, "CLAC", 0.75, 1.10 }, { 0.42, "CLUNK", 0.95, 0.80 }, { 0.42, "CLAC", 0.60, 0.85 }, { 0.50, "WHOOSH", 0.60, 0.85 },
	{ 0.95, "CLAC", 0.70, 1.30 }, { 1.08, "WHOOSH", 0.45, 1.10 },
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

local function dessinerVictime(f, t, K, k)
	if t >= C.ECLAT then effacer(f) return end
	local S = f.squelette
	if f.bouche then
		for _, e in ipairs(S.ordre) do opacite(e, seg(t, C.ECLAT - 0.10, C.ECLAT - 0.01)) end
		return
	end
	local v = doux(seg(t, 0.00, 0.15))                  -- elle se tend...
	local m = doux(seg(t, 0.01, 0.18))         -- ... et s'amincit, avant que le premier manche n'arrive
	articuler(f, CFrame.new():Lerp(f.tourne, v), v) -- (dans un repère à elle : la racine en 0)
	-- son repère suit la racine du couteau
	local debout = K * CFrame.new(0, SEMELLE * k, 0)
	local s = Vector3.one:Lerp(f.mince, m)
	local cf = f.depart:Lerp(debout, v)
	for _, e in ipairs(S.ordre) do
		if e.p.Parent then
			etirer(f, e, f.assise, cf, s, m)
			if e.deborde then opacite(e, seg(t, 0.06, 0.22)) end
		end
	end
	if f.voile then
		f.voile.FillTransparency = 1 - 0.86 * doux(seg(t, 0.04, 0.20))
		f.voile.OutlineTransparency = 1 - 0.75 * seg(t, 0.05, 0.16)
	end
end

local function dessiner(f, t, dt)
	f.cam = workspace.CurrentCamera.CFrame.Position
	jouerSon(f, t)
	if f.bouche then -- (pas la place d'un couteau géant : elle part dans une étincelle, au même moment)
		dessinerVictime(f, t)
		if t >= C.ECLAT and unique(f, "bouffee", 1) then emettre(f.eEclat, 1) emettre(f.eLimaille, 8 * f.lod) end
		return
	end
	local K, a, b, k = borner(f, t)
	local milieu = K * (MILIEU * k)
	local op = plein(f, t, dt, milieu)
	local tr = 1 - op * seg(t, -0.02, 0.03) * (1 - seg(t, C.FOND[1], C.FOND[2]))
	dessinerVictime(f, t, K, k)

	-- LE COUTEAU
	local G, D = K * CFrame.new(AXE_G * k) * CFrame.Angles(0, 0, a), K * CFrame.new(AXE_D * k) * CFrame.Angles(0, 0, -b)
	O.pose(f, f.talon, K, k)
	for _, e in ipairs(f.piecesG) do O.pose(f, e, G, k) end
	for _, e in ipairs(f.piecesD) do O.pose(f, e, D, k) end
	tr = math.clamp(tr, 0, 1)
	if math.abs(tr - f.tr) > 0.004 or (tr == 1 or tr == 0) and tr ~= f.tr then
		f.tr = tr
		for _, e in ipairs(f.pieces) do O.voir(e, tr) end
	end

	-- LES ARCS
	local force, debut
	if t < C.TOUR[1] then
		force, debut = 1, 0.13
	elseif t < C.ROUVRE then
		force, debut = 1 - 0.6 * seg(t, C.TOUR[2] - 0.10, C.TOUR[2]), C.TOUR[1]
	elseif t < C.PART[1] + 0.12 then
		force, debut = 1 - seg(t, C.ROUVRE + 0.07, C.ROUVRE + 0.16), C.ROUVRE
	else
		force, debut = 1 - seg(t, C.FOND[1], C.FOND[2]), C.PART[1] + 0.12
	end
	local ferme = t >= C.TOUR[1] and a + b < 0.25
	for _, r in ipairs(f.arcs) do
		local x = force
		if t < C.TOUR[1] then -- (chaque manche dessine le sien, et seulement quand il se rabat)
			x = r.i == 1 and seg(t, 0.15, 0.20) * (1 - seg(t, C.CLAC + 0.01, C.CLAC + 0.10)) or r.i == 2 and seg(t, 0.27, 0.31) * (1 - seg(t, C.CLAC2, C.TOUR[1])) or 0
		elseif r.i == 2 and ferme or r.i == 3 and not ferme then x = 0 end -- (fermé : les deux bouts n'en font qu'un, et le talon répond en face)
		poserArc(f, r, tempsArc(t), x, debut)
	end

	-- LES ÉTINCELLES : au bout des manches quand ils se touchent ; et là où elle aurait dû être
	local function etincelle(moment, p, n, grand)
		if t < moment or not unique(f, "e" .. moment, 1) then return end
		f.hE.CFrame = CFrame.new(p)
		emettre(grand and f.eEclat or f.ePetit, 1)
		emettre(f.eLimaille, n * f.lod)
	end
	etincelle(0.17, K * (Vector3.new(0, CANAL[4] - 0.2, 0.5) * k), 0, false) -- (le fil de la lame qu'elle est devenue)
	etincelle(C.CLAC, K * (Vector3.new(-0.15, 3.1, 0.75) * k), 4, false)
	etincelle(C.CLAC2, K * (Vector3.new(-0.05, 3.6, 0.80) * k), 9, true)
	etincelle(C.ROUVRE, K * (Vector3.new(0, 1.4, 0.3) * k), 5, false)
	etincelle(1.34, milieu, 0, false)
	if f.lum then
		f.lum.Brightness = 0.55 * O.pic(t - C.CLAC, 0.02, 0.14) + 0.9 * O.pic(t - C.CLAC2, 0.02, 0.24) + 0.5 * O.pic(t - C.ROUVRE, 0.02, 0.2)
	end
end
local function maj(f, t, dt) O.image(f, dessiner, t, dt) end

---------------------------------------------------------------------------
-- DÉMARRAGE
---------------------------------------------------------------------------
local function course(f, c, taille, d) -- (jusqu'où cette boîte peut glisser)
	local r = workspace:Blockcast(c, taille, d, f.params)
	return r and r.Distance or d.Magnitude
end

-- où il est, dans quel plan il tourne, à quelle échelle : face au tueur si on peut, sinon de biais (dans un couloir), puis plus petit
local function placer(f, posTueur)
	f.pieds = math.max(f.bas, f.ySol)
	if f.pieds - f.ySol < 2.5 then f.pieds = math.max(f.ySol, f.pieds - 0.6) end -- (elle est cueillie : en plein saut, il l'attrape en l'air)
	local pied = Vector3.new(f.centre.X, f.pieds, f.centre.Z)
	local plafond = f.centre.Y - f.pieds + O.plafond(f, f.centre, 16)
	local ecart = typeof(posTueur) == "Vector3" and ((posTueur - f.centre) * Vector3.new(1, 0, 1)).Magnitude or PRES[2]
	local kVoulu = math.min(PRES[3] + (1 - PRES[3]) * seg(ecart, PRES[1], PRES[2]), (plafond - 0.12) / (2 * RAYON + 0.05))
	if ecart < ELOIGNE then -- (tout contre le tueur : le couteau l'emporte d'un pas en arrière, sinon il remplirait l'écran)
		local d = math.min(ELOIGNE - ecart, 2.6)
		local r = course(f, CFrame.new(f.centre), Vector3.new(1.4, 2, 0.2), f.away * (d + 0.9))
		pied = pied + f.away * math.clamp(r - 0.9, 0, d)
	end
	local meilleur
	for _, lacet in ipairs({ LACET, -LACET, 0.65, -0.65, 1.10, -1.10 }) do
		if meilleur and meilleur.k >= kVoulu - 0.01 then break end
		local axes = CFrame.fromMatrix(Vector3.zero, f.cote, HAUT, -f.away) * CFrame.Angles(0, lacet, 0)
		local x, z = axes.RightVector, -axes.LookVector
		local k = kVoulu
		for _ = 1, 3 do
			local h = math.max(2 * RAYON * k, 1)
			local function boite(p, a, b) return CFrame.new(p + HAUT * (0.12 + h / 2)) * axes, Vector3.new(a, h, b) end
			-- devant, derrière : l'épaisseur des manches, sur la largeur du couteau fermé
			local c, t = boite(pied, 1.4 * k, 0.1)
			local fond, devant = course(f, c, t, z * -3), course(f, c, t, z * 3)
			local dz = math.clamp((fond < EPAIS * k + 0.05 and EPAIS * k + 0.05 - fond or 0) - (devant < EPAIS * k + 0.05 and EPAIS * k + 0.05 - devant or 0), -1, 1)
			c, t = boite(pied + z * dz, 0.1, math.min(2 * EPAIS * k, math.max(fond + devant - 0.1, 0.1)))
			local g, d = course(f, c, t, x * -8), course(f, c, t, x * 8)
			local k2 = math.min(k, (g + d - 0.12) / (2 * RAYON), (fond + devant - 0.06) / (2 * EPAIS))
			if k2 > k - 0.005 or k2 < K_MIN then
				k = k2
				local dx = math.clamp(math.max(RAYON * k + 0.05 - g, 0) - math.max(RAYON * k + 0.05 - d, 0), -2.5, 2.5)
				local note = k * (1 - 0.18 * math.abs(lacet))
				if not meilleur or note > meilleur.note + 0.02 then
					meilleur = { k = k, note = note, axes = axes, p = pied + z * dz + x * dx, g = g + dx, d = d - dx, fond = fond + dz, devant = devant - dz }
				end
				break
			end
			k = k2
		end
	end
	local P = meilleur
	if not P or P.k < K_MIN then f.bouche = true return end
	f.k = P.k
	f.place = CFrame.new(P.p) * P.axes
	f.libre = { gauche = P.g - 0.05, droite = P.d - 0.05, fond = math.max(P.fond, EPAIS * P.k + 0.02), devant = math.max(P.devant, EPAIS * P.k + 0.02), haut = plafond - 0.06 }
	local k, L = f.k, f.libre
	-- jusqu'où chaque manche peut s'ouvrir sans toucher un mur
	local function ouverture(libre, voulu) return math.min(voulu, math.max(math.asin(math.clamp((libre - 1.05 * k) / (BOUT * k), 0.05, 1)), 0.05)) end
	f.vG, f.vD = ouverture(L.gauche, V_OUVERT), ouverture(L.droite, V_OUVERT)
	-- le saut : ce que laisse le plafond
	local place = math.max(L.haut / k - 2 * RAYON - 0.1, 0)
	f.saut = math.min(SAUT, place)
	f.reste = math.min(0.35, math.max(L.haut / k - PIED - BOUT - 0.6, 0))
	f.envol = math.clamp(place / 2, 0, 1)
	f.recule = math.clamp(L.fond - EPAIS * k, 0, 1.6)
	f.aise = math.min(1, math.min(L.gauche, L.droite) / (2.2 * k)) -- (à l'étroit, il tremble moins)
end

local function preparer(f, modele, posTueur)
	f.maj = maj
	f.cam = workspace.CurrentCamera.CFrame.Position
	f.fantome, f.bruit, f.tr, f.arcs = 0, 1, 1, {}
	local D = f.dossier
	f.creux = O.creux(f, Vector3.new(f.centre.X, f.ySol, f.centre.Z)) -- (un étage vide dessous : rien ne doit s'y voir)
	f.squelette = squelette(f)
	placer(f, posTueur)
	local S = f.squelette
	-- là où la lame du tueur passe (ArenaJeu cale sa coupe sur cet attribut) : la taille, un peu devant. Elle ne coupe rien
	pcall(function() modele:SetAttribute("CoupeCouteau", f.centre - f.away * 0.35) end)

	local P, N = Enum.Material.Metal, Enum.Material.SmoothPlastic
	if not f.bouche then
		f.coins = { Vector3.new(-LARGE, BOUT, -EPAIS), Vector3.new(LARGE, BOUT, EPAIS), Vector3.new(-LARGE, BOUT, EPAIS), Vector3.new(LARGE, BOUT, -EPAIS), Vector3.new(-0.69, 3.2, 0), Vector3.new(0.50, -0.50, EPAIS), Vector3.new(-0.50, -0.50, -EPAIS) }
		-- ELLE, dans son repère à elle (f.assise : sous ses pieds, face au tueur ou dos à lui, au plus près de sa pose)
		local r = S.racine.w0
		local local_ = f.place:VectorToObjectSpace(r.LookVector)
		local face = local_.Z >= 0 and CFrame.Angles(0, PI, 0) or CFrame.new() -- (vers le tueur : +Z de l'objet)
		f.tourne = face
		articuler(f, f.tourne, 1)
		local x0, x1, y0, y1, z1 = math.huge, -math.huge, math.huge, -math.huge, 0.3
		local function demi(c, t) return Vector3.new(
			(math.abs(c.RightVector.X) * t.X + math.abs(c.UpVector.X) * t.Y + math.abs(c.LookVector.X) * t.Z) / 2,
			(math.abs(c.RightVector.Y) * t.X + math.abs(c.UpVector.Y) * t.Y + math.abs(c.LookVector.Y) * t.Z) / 2,
			(math.abs(c.RightVector.Z) * t.X + math.abs(c.UpVector.Z) * t.Y + math.abs(c.LookVector.Z) * t.Z) / 2) end
		for _, e in ipairs(S.ordre) do
			if not e.suit or S.articules < 10 then -- (un corps sans articulations reste d'un bloc)
				local p, h = e.w.Position, demi(e.w, e.taille)
				x0, x1, y0, y1 = math.min(x0, p.X - h.X), math.max(x1, p.X + h.X), math.min(y0, p.Y - h.Y), math.max(y1, p.Y + h.Y)
				z1 = math.max(z1, math.abs(p.Z) + h.Z)
			end
		end
		local k = f.k
		f.haute = y1 - y0
		f.mince = Vector3.new(math.min((CANAL[2] - CANAL[1]) * k / (x1 - x0), 1), math.min(CANAL[4] * k / (y1 - y0), 1.15), math.min(CANAL[3] * k / (2 * z1), 1))
		-- (le repère de sa pose : ses pieds en y = 0, son axe au milieu du creux)
		f.assise = CFrame.new((x0 + x1) / 2 - (CANAL[1] + CANAL[2]) / 2 * k / f.mince.X, y0, 0)
		-- (des ailes, une cape, un vêtement en couches : ce qui sortirait des manches s'efface)
		for _, e in ipairs(S.ordre) do
			if e.suit and S.articules >= 10 then
				local p, h = (e.w.Position - f.assise.Position) * f.mince, demi(e.w, e.taille) * f.mince
				e.deborde = math.abs(p.X) + h.X > 1.05 * k or math.abs(p.Z) + h.Z > 0.48 * k or p.Y + h.Y > 6.0 * k or e.p:FindFirstChildWhichIsA("WrapLayer") ~= nil
			end
		end
		-- au départ : la même chose, là où elle est (sa racine à sa place, sans rien bouger)
		f.depart = r * f.assise
		f.voile = O.voile(f, LAME, BLANC)

		-- LES PIÈCES
		f.pieces = {}
		local function objet(nom, couleur, matiere, reflet)
			local e = O.cloner(gab, nom, D, { Color = couleur, Material = matiere, Reflectance = reflet or 0, Transparency = 1 })
			table.insert(f.pieces, e)
			return e
		end
		local function cote(c)
			return { objet("Manche" .. c, TITANE, P, 0.04), objet("Rainure" .. c, RAINURE, N), objet("Vis" .. c, VIS, P, 0.10), objet("Laiton" .. c, LAITON, P, 0.05) }
		end
		f.piecesG, f.piecesD = cote("_G"), cote("_D")
		f.talon = objet("Talon", ACIER, P, 0.08)

		-- LES ARCS
		f.hA = O.hote(CFrame.new(f.place.Position), nil, D)
		for i = 1, 3 do
			local n = f.lod >= 0.8 and 3 or 2
			for j = 1, n do
				nouvelArc(f, i, (j - 1) / n, j / n, true)
				if f.lod >= 0.6 then nouvelArc(f, i, (j - 1) / n, j / n, false) end
			end
		end
	end

	-- LES ÉTINCELLES
	local k = f.k or 0.5
	local aise = f.libre and math.clamp(math.min(f.libre.gauche, f.libre.droite, f.libre.devant + 1) / 2.4, 0.25, 1) or 0.35
	f.hE = O.hote(CFrame.new(f.centre), nil, D)
	local function glint(taille)
		return O.emetteur(f.hE, {
			Texture = image("eclat") or IMAGES.lueur, Color = ColorSequence.new(ARGENT), LightEmission = 0.8, Lifetime = nombre(0.16, 0.16), Speed = nombre(0, 0), ZOffset = 0.8,
			Rotation = nombre(8, 8), RotSpeed = nombre(60, 60), Size = suite(0, taille * 0.35, 0.25, taille, 1, taille * 0.15), Transparency = suite(0, 0.05, 0.4, 0.15, 1, 1),
		})
	end
	f.eEclat, f.ePetit = glint(3.4 * k * aise), glint(1.9 * k * aise)
	f.eLimaille = O.emetteur(f.hE, {
		Texture = image("eclat") or IMAGES.lueur, Color = ColorSequence.new(ARGENT), LightEmission = 0.8, Lifetime = nombre(0.14, 0.28), Speed = nombre(3 * aise, 9 * aise), SpreadAngle = Vector2.new(180, 180),
		Drag = 4, Acceleration = Vector3.new(0, -9, 0), ZOffset = 0.5, Rotation = nombre(0, 90), Size = suite(0, 0.34, 1, 0.08), Transparency = suite(0, 0.05, 0.6, 0.2, 1, 1),
	})
	if f.lod >= 0.9 and not f.bouche then
		f.hL = O.hote(f.place * CFrame.new(0, 3.2 * k, math.min(f.libre.devant, 1.8)), nil, D)
		f.lum = O.lumiereFinisher(f, f.hL, ARGENT, 10)
	end
	O.retenir(f)
end

function M.demarrer(modele, impact, posTueur, serie, dossierParent, charge)
	if not charger() then return nil end
	serie = math.max(1, math.floor(tonumber(serie) or 1))
	local f = O.finisher("FinisherSwitchback", C, modele, impact, posTueur, serie, dossierParent, charge)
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
