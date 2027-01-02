--[[
	SIX SHOTS — « FANNED OUT », LE FINISHER DU SHERIFF SWITCHBACK (LEGENDARY, 2027-01-02). ModuleScript « FinisherSheriffSwitchback » dans
	ReplicatedStorage, lancé par Finishers via le registre SkinsPremium. Objets : ReplicatedStorage.SheriffSwitchbackEffets (docs/skins_v2/finishers/
	fanned_out/, fabriqués par ../folded/objets.py). Moments : docs/skins_v2/DIRECTION_ARTISTIQUE.md §1, le son SS_Finisher est calé dessus.
	  ELLE EST PLIÉE DANS L'ÉVENTAIL (1,60 s). 0,00 la balle allume un fil d'argent le long d'elle. 0,10 à 0,55 neuf lames courbes s'ouvrent derrière
	  elle, une à une, de gauche à droite ; chaque cran la soulève et l'étale à plat contre l'acier, bras et jambes en éventail. 0,62 CLAC : il se
	  referme d'un coup, elle est pliée entre les lames : plus personne. 0,75 à 1,35 l'éventail fermé monte en tournant comme une pièce, deux rubans
	  d'argent autour. 1,35 à 1,60 il s'affine et file en un trait de lumière.
	Un seul finisher (LEGENDARY). Elle n'est ni coupée, ni percée : elle est à plat AVANT que les lames bougent, et elle se plie comme le papier.
	Tout est local, sans collision ni ombre, borné par les murs et le plafond, et disparaît à la fin. Chiffres et essais : NOTES.md.
]]
local M = {}
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local Color3 = require(ReplicatedStorage:WaitForChild("CouleursSkins")).pour(script) -- couleurs à 10 Robux : voir CouleursSkins
local O = require(ReplicatedStorage:WaitForChild("OutilsPremium"))
local seg, out3, doux, outBack = O.seg, O.out3, O.doux, O.outBack
local nombre, suite, emettre, unique = O.nombre, O.suite, O.emettre, O.unique

---------------------------------------------------------------------------
-- RÉGLAGES
---------------------------------------------------------------------------
local SON = { normal = "rbxassetid://128112095473066" } -- SS_Finisher.wav (à 0 : des bruits du jeu, aux mêmes moments)
local VOLUME = 1.15
local IMAGES = {
	eclat = "rbxassetid://112009485306965",  -- SB_Eclat.png (../folded/, la même que le couteau) : le reflet d'une pointe (à 0 : la lueur commune)
	lueur = "rbxassetid://113374688455200", -- (celle du Dawnlotus et du Reckoning, déjà en ligne)
}
local C = {
	FIN = 1.60, ECLAT = 0.62,
	FIL = { 0.00, 0.09 }, TIC = 0.10, PAS = 0.05625, FERME = { 0.55, 0.62 }, TOUR = { 0.74, 1.35 }, PART = { 1.35, 1.58 }, FOND = { 1.44, 1.54 },
}
M.SERIE_SPECIAL = nil -- (LEGENDARY : une seule version)
M.NORMAL, M.IMAGES = C, IMAGES
function M.eclat() return C.ECLAT end

local PRES = { 5, 12, 0.80 }      -- tueur à moins de 5 studs : l'éventail à 80 % ; pleine taille à 12
local ELOIGNE = 6.0               -- (studs) ... et jamais plus près du tueur que ça, s'il y a la place derrière elle
local K_MIN = 0.36                -- plus petit que ça, il ne se joue pas : elle part dans une étincelle, au même moment
local DEMI = 1.33                 -- (rad) l'éventail s'ouvre de 76 degrés de chaque côté ; moins s'il y a un mur
local TOURS = 2                   -- tours de la pièce (un nombre entier : il finit debout, face au tueur)
local PENCHE = 0.62               -- (rad) l'axe de la pièce, penché comme celui d'une pièce lancée du pouce : ses deux bouts dessinent de grandes boucles
local MONTE = 2.2                 -- (studs) de combien il monte en tournant
local ECART = { 0.125, 0.050 }    -- (studs) entre deux lames : ouvert, serré
local PROFOND = -1.25             -- le milieu de la pile, derrière elle
local POSE = 0.15                 -- (s) la longue pose : la durée que couvre un arc
local OPACITE = { derriere = 0.68, pres = 0.6 } -- transparence devant un adversaire, et tout contre l'oeil

-- les teintes repères (la liste et leur rôle : NOTES.md)
local TITANE = Color3.fromRGB(160, 176, 180)   -- les joues du pivot
local VIS = Color3.fromRGB(190, 196, 202)      -- la vis six pans
local LAITON = Color3.fromRGB(198, 164, 104)   -- sa bague
local ACIER = Color3.fromRGB(222, 226, 232)    -- les neuf lames
local ARGENT = Color3.fromRGB(214, 226, 232)   -- le fil, les arcs, les étincelles, la petite lumière
local SOMBRE = Color3.fromRGB(150, 166, 178)   -- le voile des arcs (il se voit aussi sur un sol blanc)
local LAME = Color3.fromRGB(166, 174, 184)     -- l'acier qu'elle prend en se pliant
local BLANC = Color3.new(1, 1, 1)
local HAUT = Vector3.yAxis
local PI = math.pi

-- le modèle (../folded/forme.py), en studs ; repère de l'objet : X = la droite du tueur, Y = vers la pointe, l'avant (-Z) = loin du tueur
local N = 9
local LONG = 6.60                 -- de la vis à la pointe
local AXE = 0.80                  -- la vis est à cette hauteur
local MILIEU_X = -0.22            -- le milieu d'une lame debout : la pièce tourne autour de là
local TETE = 4.10                 -- du milieu d'une lame au bord du pivot : ce qui monte le plus haut quand il fait la roue
local JOUE = 0.62                 -- une joue du pivot est à cette distance du milieu de la pile
local CONTOUR = { Vector3.new(0.13, 6.60, 0), Vector3.new(-0.62, 5.78, 0), Vector3.new(-1.07, 3.99, 0), Vector3.new(-0.89, 1.92, 0), Vector3.new(0.47, 3.99, 0), Vector3.new(0.49, 1.06, 0) }
local SEMELLE = 1.45              -- ses pieds montent jusqu'au dessus de la vis

local AUCUNE = "rbxassetid://0"
local function image(nom) return IMAGES[nom] ~= AUCUNE and IMAGES[nom] or nil end
local B = O.banque("SheriffSwitchbackFinisher", SON, {}, {})

-- objets d'effets (lus une seule fois)
local NOMS = { "Lame", "Moyeu", "Moyeu_Vis", "Moyeu_Laiton" }
local gab
local function charger()
	if not gab then
		local g = O.gabarits(ReplicatedStorage:FindFirstChild("SheriffSwitchbackEffets"))
		for _, nom in ipairs(g and NOMS or {}) do
			if not g[nom] then return nil end -- (modèle pas encore arrivé en entier : ce kill se fera sans éventail)
		end
		gab = g
	end
	return gab
end
task.spawn(function()
	if ReplicatedStorage:WaitForChild("SheriffSwitchbackEffets", 20) then
		pcall(O.precharger, ReplicatedStorage.SheriffSwitchbackEffets, { image("eclat"), image("lueur") })
		pcall(charger)
	end
end)

---------------------------------------------------------------------------
-- LA VICTIME : ses membres, posés un par un autour des articulations R15 (le squelette des autres finishers de bundle)
---------------------------------------------------------------------------
-- étalée à plat contre l'éventail, face au tueur : bras et jambes ouverts comme des lames (radians)
local EN_ETOILE = {
	Waist = 0, Neck = 0, RightShoulder = 2.05, LeftShoulder = -2.05, RightElbow = 0.12, LeftElbow = -0.12, RightWrist = 0, LeftWrist = 0,
	RightHip = 0.42, LeftHip = -0.42, RightKnee = 0, LeftKnee = 0, RightAnkle = 0, LeftAnkle = 0,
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
			if d:IsA("Motor6D") and EN_ETOILE[d.Name] and parPiece[d.Part0] and parPiece[d.Part1] then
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
				autre.but = CFrame.Angles(0, 0, EN_ETOILE[j.nom] or 0)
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
-- pose tout le corps (e.w), à sa vraie taille : sa racine, à quel point elle se redresse (v), et à quel point chaque côté s'étale (selon l'écran)
local function articuler(f, racine, v, gauche, droite, tete)
	for _, e in ipairs(f.squelette.ordre) do
		if not e.parent then
			e.w = racine
		elseif e.c0 then
			local cote = string.sub(e.nom, 1, 5) == "Right" and (f.face > 0 and droite or gauche) or string.sub(e.nom, 1, 4) == "Left" and (f.face > 0 and gauche or droite) or 1
			local but = CFrame.Angles(0, e.nom == "Neck" and tete or 0, (EN_ETOILE[e.nom] or 0) * cote)
			e.w = e.parent.w * e.c0 * (v >= 1 and but or v <= 0 and e.T0 or e.T0:Lerp(but, v)) * e.c1inv
		else
			e.w = e.parent.w * e.rel
		end
	end
end
local function mettre(f, p, c)
	table.insert(f.bulkP, p)
	table.insert(f.bulkC, c)
end
-- un membre aminci de s (dans le repère cf), puis plié vers le haut avec les lames : son angle autour de la vis devient pli x cet angle
local function plier(f, e, cf, but, s, pli)
	local r = cf:ToObjectSpace(e.w)
	local v = Vector3.new((r.RightVector * s).Magnitude, (r.UpVector * s).Magnitude, (r.LookVector * s).Magnitude)
	if e.v == nil or (e.v - v).Magnitude > 0.004 then
		e.v = v
		local t = e.taille * v
		e.p.Size = Vector3.new(math.max(t.X, 0.01), math.max(t.Y, 0.01), math.max(t.Z, 0.01))
		if e.sm and e.sm.Parent then e.sm.Scale, e.sm.Offset = e.smTaille * v, e.smPlace * v end
	end
	local w = but * CFrame.new(r.Position * s) * r.Rotation
	if pli < 1 then
		local P = f.place * CFrame.new(0, AXE * f.k, 0)
		local q = P:ToObjectSpace(w)
		local a = math.atan2(q.X, math.max(q.Y, 1.1 * f.k)) * (1 - pli)
		w = P * CFrame.Angles(0, 0, a) * q
	end
	mettre(f, e.p, w)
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
-- L'ÉVENTAIL : des fonctions du temps seul (les arcs les rejouent en arrière)
---------------------------------------------------------------------------
local function ressort(t, a, freq, amorti) -- une vibration qui part de a et s'éteint
	local x = t - a
	return x > 0 and math.sin(x * freq) * math.exp(-x * amorti) or 0
end
-- le cran où en est la pile : 0 (toutes à gauche) à 8 (grand ouvert). Chaque cran part doucement et claque à l'heure
local function cran(t)
	local x = (t - C.TIC) / C.PAS
	if x <= 0 then return 0 elseif x >= N - 1 then return N - 1 end
	local i = math.floor(x)
	return i + seg(x - i, 0.15, 1) ^ 2.2
end
-- l'angle de la lame j (0 à 8) autour de la vis, vers la droite
local function angle(f, j, t)
	local a = -f.aG + (f.aG + f.aD) * math.min(j, cran(t)) / (N - 1)
	local u = seg(t, C.FERME[1], C.FERME[2])
	if u > 0 then
		a = a * (1 - u ^ 2.4) + (j - 4) * (0.010 + 0.022 * math.abs(ressort(t, C.FERME[2], 42, 15))) * u
	end
	return a
end
-- serré : de 0 (les lames derrière elle, la dernière passe devant) à 1 (une seule plaque)
local function serre(t) return seg(t, C.FERME[1], C.FERME[2]) ^ 2 end
local function profondeur(j, t)
	local u = serre(t)
	local ouvert = PROFOND + (j - 4) * ECART[1]
	if j == N - 1 then ouvert = ouvert + (0.62 - ouvert) * doux(seg(t, C.FERME[1] - 0.06, C.FERME[1] + 0.005)) end
	return ouvert + (-0.35 + (j - 4) * ECART[2] - ouvert) * u
end
local function rotation(t) -- (elle part lourdement, et s'arrête droite)
	local u = seg(t, C.TOUR[1], C.TOUR[2])
	return TOURS * 2 * PI * (0.40 * u * u * (2 - u) + 0.60 * doux(u))
end
-- le repère de la vis, l'échelle, et l'étirement (x, y, z) de la fin
local function eventail(f, t)
	local k = f.k
	local y, x, z = AXE * k, 0, 0
	local kk = k * (0.20 + 0.80 * math.min(outBack(seg(t, 0.02, C.TIC), 1.2), 1.06))
	local K = f.place
	if t < C.FERME[2] then
		-- (chaque cran le fait frémir)
		local i = math.floor((t - C.TIC) / C.PAS)
		local r = i >= 0 and i < N and 0.012 * ressort(t, C.TIC + i * C.PAS, 90, 40) or 0
		return K * CFrame.new(0, y, 0) * CFrame.Angles(0, 0, r), kk, 1, 1
	end
	local u, v = seg(t, C.TOUR[1], C.TOUR[2]), seg(t, C.PART[1], C.PART[2])
	local choc = ressort(t, C.FERME[2], 30, 10)
	y = y - 0.16 * k * choc * f.aise + f.monte * (0.25 * u + 0.75 * out3(u)) + f.file.Y * v * v
	local a = rotation(t)
	local c = Vector3.new(MILIEU_X * k, 3.3 * k, -0.35 * k)
	K = K * CFrame.new(0, y, 0) + f.file * Vector3.new(1, 0, 1) * (v * v)
	K = K * CFrame.new(c) * CFrame.Angles(0, 0, f.aise * 0.09 * choc - f.roue * 2 * PI * (0.3 * u + 0.7 * doux(u))) * CFrame.fromAxisAngle(Vector3.new(math.sin(f.penche), math.cos(f.penche), 0), a) * CFrame.new(-c)
	return K, kk, 1 - 0.94 * out3(v), 1 + 0.25 * v * f.etire
end
-- une pièce étirée (x, y, z de l'objet)
local function poser(f, e, cf, s)
	local r = e.g.rel
	local v = Vector3.new((r.RightVector * s).Magnitude, (r.UpVector * s).Magnitude, (r.LookVector * s).Magnitude)
	if e.v == nil or (e.v - v).Magnitude > 0.002 then
		e.v = v
		e.p.Size = e.g.taille * v
	end
	mettre(f, e.p, cf * CFrame.new(r.Position * s) * r.Rotation)
end

---------------------------------------------------------------------------
-- LES ARCS D'ARGENT : des Beam calculés (pas des Trail) : aussi ronds à 20 images par seconde qu'à 120
---------------------------------------------------------------------------
local function base(p, x) -- (un repère dont X suit la courbe)
	local y = math.abs(x.Y) < 0.95 and HAUT or Vector3.xAxis
	local z = x:Cross(y).Unit
	return CFrame.fromMatrix(p, x, z:Cross(x), z)
end
-- deux épaisseurs, sans image (un fil d'argent vif au bord, un voile d'acier en dedans) ; part0, part1 : le morceau de la longue pose
local function nouveauRuban(f, couleur, emission, z)
	local r = { lus = false }
	r.a0, r.a1 = Instance.new("Attachment"), Instance.new("Attachment")
	r.a0.Parent, r.a1.Parent = f.hA, f.hA
	local b = Instance.new("Beam")
	b.Attachment0, b.Attachment1 = r.a0, r.a1
	b.FaceCamera, b.Segments = true, 12
	b.Color = ColorSequence.new(couleur)
	b.LightEmission, b.LightInfluence, b.ZOffset = emission, emission < 0.3 and 0.7 or 0.2, z
	b.Enabled = false
	b.Parent = f.hA
	r.b = b
	return r
end
local function nouvelArc(f, i, part0, part1, fil)
	local r = nouveauRuban(f, fil and ARGENT or SOMBRE, fil and 0.45 or 0.10, fil and 0.05 or 0)
	r.i, r.t0, r.t1, r.large, r.x, r.o = i, part0, part1, fil and 0.15 or 1.00, fil and 0.02 or 0.52, fil and 1 or 0.36
	table.insert(f.arcs, r)
end
local function allumer(r, actif)
	if r.lus ~= actif then
		r.lus = actif
		r.b.Enabled = actif
	end
	return actif
end
local function tendre(f, r, p0, p1, d0, d1, c0, c1, l0, l1, o0, o1)
	local o = f.hA.Position
	r.a0.CFrame, r.a1.CFrame = base(p0 - o, d0.Unit), base(p1 - o, d1.Unit)
	r.b.CurveSize0, r.b.CurveSize1 = c0, c1
	r.b.Width0, r.b.Width1 = l0, l1
	r.b.Transparency = NumberSequence.new(1 - math.clamp(o0, 0, 1), 1 - math.clamp(o1, 0, 1))
end
-- l'arc d'une pointe (1 : la dernière lame ; 2 : la première) : un vrai arc de cercle autour de la vis
local function arcPointe(f, r, t, force, debut)
	local pose = math.clamp(t - debut, 0, POSE) -- (le geste vient de commencer : l'arc est plus court, mais s'éteint toujours au bout)
	local ta, tb = t - pose * r.t0, t - pose * r.t1
	local j = r.i == 1 and N - 1 or 0
	local a, b = angle(f, j, ta) + 0.02, angle(f, j, tb) + 0.02
	if not allumer(r, force > 0.02 and math.abs(a - b) > 0.03) then return end
	local R = (LONG - r.x) * f.k
	local P = f.place * CFrame.new(0, AXE * f.k, profondeur(j, t) * f.k)
	local s = a > b and -1 or 1 -- (vers le passé)
	local function point(x) return P * Vector3.new(math.sin(x) * R, math.cos(x) * R, 0) end
	local function sens(x) return P:VectorToWorldSpace(Vector3.new(math.cos(x), -math.sin(x), 0) * s) end
	local c = 4 / 3 * math.tan(math.abs(a - b) / 4) * R
	local long = math.abs(angle(f, j, t) - angle(f, j, t - pose)) * LONG
	local l = r.large * f.k * math.min(1, long / 4) -- (un arc court est fin : large, ce serait une écharde)
	force = force * seg(long, 0.6, 2.0)
	tendre(f, r, point(a), point(b), sens(a), sens(b), c, c, l * (1 - 0.7 * r.t0), l * (1 - 0.7 * r.t1), force * r.o * (1 - r.t0) ^ 1.3, force * r.o * (1 - r.t1) ^ 1.3)
end
-- les deux rubans de la pièce : la pointe et la vis, d'après leurs vitesses
local function bordPiece(f, i, t, x)
	local K, kk, _, sy = eventail(f, t)
	return K * Vector3.new(MILIEU_X * 0.5 * kk, (i == 1 and LONG - 0.05 - x or -0.70 + x) * sy * kk, -0.35 * kk)
end
local function arcPiece(f, r, t, force)
	local pose = math.clamp(t - C.TOUR[1], 0, POSE)
	local ta, tb = t - pose * r.t0, t - pose * r.t1
	local e = 0.004
	local actif = force > 0.02 and ta - tb > 0.006
	local p0, p1, v0, v1
	if actif then
		p0, p1 = bordPiece(f, r.i, ta, r.x), bordPiece(f, r.i, tb, r.x)
		v0, v1 = (bordPiece(f, r.i, ta - e, r.x) - p0) * (1 / e), (p1 - bordPiece(f, r.i, tb + e, r.x)) * (1 / e)
		actif = (p1 - p0).Magnitude > 0.1 and v0.Magnitude > 1 and v1.Magnitude > 1
	end
	if not allumer(r, actif) then return end
	local a, b, c = bordPiece(f, r.i, t, 0), bordPiece(f, r.i, t - pose * 0.5, 0), bordPiece(f, r.i, t - pose, 0)
	local long = ((a - b).Magnitude + (b - c).Magnitude) / f.k
	local l = r.large * f.k * (r.i == 1 and 1 or 0.75) * math.min(1, long / 4)
	force = force * seg(long, 0.6, 2.2)
	tendre(f, r, p0, p1, v0, v1, v0.Magnitude * (ta - tb) / 3, v1.Magnitude * (ta - tb) / 3, l * (1 - 0.7 * r.t0), l * (1 - 0.7 * r.t1), force * r.o * (1 - r.t0) ^ 1.3, force * r.o * (1 - r.t1) ^ 1.3)
end

---------------------------------------------------------------------------
-- ÉQUITÉ
---------------------------------------------------------------------------
-- un adversaire que cet écran verrait, sans l'éventail, est-il derrière lui ?
local function plein(f, t, dt, K)
	local milieu = K * Vector3.new(MILIEU_X * f.k, 3.0 * f.k, -0.35 * f.k)
	if t >= (f.verif or 0) then
		f.verif = t + 1 / 15
		local axe = milieu - f.cam
		local vis, centre = K.Position, milieu - K.Position
		if O.adversaireDerriere(f, function(p)
			local d = p - f.cam
			if d:Dot(axe) <= axe:Dot(axe) then return false end
			local q = f.cam + d * (axe:Dot(axe) / d:Dot(axe)) - vis
			if t < C.FERME[2] then return q.Magnitude < LONG * f.k + 0.6 and q.Y > -1 end
			return (q - centre).Magnitude < 3.7 * f.k + 0.5
		end) then f.libreA = t + 0.25 end
	end
	local but = t < (f.libreA or 0) and 1 or 0
	f.fantome = but > f.fantome and math.min(f.fantome + dt / 0.09, 1) or math.max(f.fantome - dt / 0.20, but)
	return (1 - OPACITE.derriere * f.fantome) * (1 - OPACITE.pres * (1 - seg((milieu - f.cam).Magnitude, 1.4, 2.8)))
end

---------------------------------------------------------------------------
-- LE DESSIN
---------------------------------------------------------------------------
local SECOURS = {} -- (tant que SS_Finisher n'est pas en ligne) moment, bruit, volume, hauteur
for i = 0, N - 1 do SECOURS[i + 1] = { C.TIC + i * C.PAS, "CLIC", 0.55, 1.00 + 0.09 * i } end
for _, s in ipairs({ { 0.60, "WHOOSH", 0.40, 1.50 }, { 0.62, "CLAC", 0.95, 0.90 }, { 0.62, "CLUNK", 0.80, 0.90 }, { 0.78, "WHOOSH", 0.55, 0.95 }, { 1.35, "WHOOSH", 0.50, 1.60 } }) do table.insert(SECOURS, s) end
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

local function dessinerVictime(f, t)
	if t >= C.ECLAT then effacer(f) return end
	local S = f.squelette
	if f.bouche then
		for _, e in ipairs(S.ordre) do opacite(e, seg(t, C.ECLAT - 0.10, C.ECLAT - 0.01)) end
		return
	end
	local v = doux(seg(t, 0.02, 0.16))                   -- elle se raidit...
	local plat = doux(seg(t, 0.14, 0.50))                -- ... les lames la soulèvent et l'aplatissent contre elles
	local u = seg(t, C.FERME[1], C.FERME[2]) ^ 2.4       -- ... puis elle se plie avec elles
	articuler(f, CFrame.new():Lerp(f.tourne, v), v, f.etaleG * outBack(seg(t, 0.14, 0.36), f.etaleG), f.etaleD * outBack(seg(t, 0.32, 0.54), f.etaleD), f.face * (0.55 - 1.10 * seg(t, 0.12, 0.55)) * v)
	local k = f.k
	local debout = f.place * CFrame.new(0, SEMELLE * k * plat, (-0.30 * plat - 0.20 * serre(t)) * k)
	local s = Vector3.new(1 + (f.etroite - 1) * plat, 1 + (f.haute - 1) * plat, 1 - 0.72 * plat)
	s = Vector3.new(s.X * (1 - 0.70 * u), s.Y, s.Z * (1 - 0.80 * u))
	local cf = f.depart:Lerp(debout, v)
	for _, e in ipairs(S.ordre) do
		if e.p.Parent then
			plier(f, e, f.assise, cf, s, 1 - 0.97 * u)
			if e.deborde then opacite(e, seg(t, 0.10, 0.40)) end
		end
	end
	if f.voile then
		f.voile.FillTransparency = 1 - 0.30 * plat - 0.55 * u
		f.voile.OutlineTransparency = 1 - 0.80 * seg(t, 0.02, 0.10)
	end
end

local function dessiner(f, t, dt)
	f.cam = workspace.CurrentCamera.CFrame.Position
	jouerSon(f, t)
	dessinerVictime(f, t)
	if f.bouche then -- (pas la place d'un éventail : elle part dans une étincelle, au même moment)
		if t >= C.ECLAT and unique(f, "bouffee", 1) then emettre(f.eEclat, 1) emettre(f.eLimaille, 8 * f.lod) end
		return
	end
	local K, k, sx, sy = eventail(f, t)
	local op = plein(f, t, dt, K)
	local tr = math.clamp(1 - op * seg(t, 0.01, 0.05) * (1 - seg(t, C.FOND[1], C.FOND[2])), 0, 1)

	-- LES LAMES ET LA VIS (tout s'amincit autour de l'axe de la pièce, à la fin)
	local z0, z1 = math.huge, -math.huge
	local P = K * CFrame.new(MILIEU_X * (1 - sx) * k, 0, 0)
	for j = 0, N - 1 do
		local z = profondeur(j, t)
		z0, z1 = math.min(z0, z), math.max(z1, z)
		poser(f, f.lames[j + 1], P * CFrame.new(0, 0, z * k) * CFrame.Angles(0, 0, -angle(f, j, t)), Vector3.new(k * sx, k * sy, k))
	end
	local demi = (z1 - z0) / 2 + 0.16
	for _, e in ipairs(f.moyeu) do poser(f, e, P * CFrame.new(0, 0, (z0 + z1) / 2 * k), Vector3.new(k * sx, k * sy, k * demi / JOUE)) end
	if math.abs(tr - f.tr) > 0.004 or (tr == 1 or tr == 0) and tr ~= f.tr then
		f.tr = tr
		for _, e in ipairs(f.pieces) do O.voir(e, tr) end
	end

	-- LES ARCS
	for _, r in ipairs(f.arcs) do
		if t < C.TOUR[1] then
			local x = r.i == 1 and seg(t, C.TIC, C.TIC + 0.05) * (1 - seg(t, C.FERME[2], C.FERME[2] + 0.09)) or r.i == 2 and seg(t, C.FERME[1], C.FERME[1] + 0.02) * (1 - seg(t, C.FERME[2], C.FERME[2] + 0.09)) or 0
			arcPointe(f, r, t, x * op, t >= C.FERME[1] and C.FERME[1] or C.TIC)
		else
			arcPiece(f, r, t, op * seg(t, C.TOUR[1] + 0.05, C.TOUR[1] + 0.20) * (1 - seg(t, C.PART[1], C.PART[1] + 0.10)))
		end
	end

	-- LE FIL D'ARGENT : il court de la balle à ses pieds et à sa tête ; à la fin, c'est le trait de lumière
	local a, b, o, l
	if t < C.PART[1] then
		local u = out3(seg(t, C.FIL[1], C.FIL[2]))
		o, l = 1 - seg(t, 0.13, 0.24), 0.16
		a, b = f.filImpact:Lerp(f.filBas, u), f.filImpact:Lerp(f.filHaut, u)
	else
		local u, w = seg(t, C.PART[1], C.PART[1] + 0.07), seg(t, 1.46, 1.585)
		o, l = u * (1 - w), 0.08 + 0.26 * u * (1 - w)
		local d = f.cam - K.Position
		d = d.Magnitude > 0.1 and d.Unit * 0.4 or Vector3.zero
		local y0, y1 = (0.2 - 1.0 * u) * k, (LONG + 1.2 * u) * k
		a, b = P * Vector3.new(MILIEU_X * k * sx, y0 + (y1 - y0) * w * w, -0.35 * k) + d, P * Vector3.new(MILIEU_X * k * sx, y1, -0.35 * k) + d
		if b.Y > f.toit then b = Vector3.new(b.X, f.toit, b.Z) end
		if a.Y > b.Y - 0.05 then o = 0 end
	end
	if allumer(f.fil, o > 0.02 and (b - a).Magnitude > 0.05) then tendre(f, f.fil, a, b, b - a, b - a, 0, 0, l * f.k, l * f.k, o, o) end

	-- LES ÉTINCELLES : une pointe qui prend la lumière à chaque cran ; le clac ; la pièce, chaque fois qu'elle fait face
	local i = math.floor((t - C.TIC) / C.PAS + 1e-4)
	if i >= 0 and i < N and t < C.FERME[1] + 0.02 and unique(f, "tic" .. i, 1) then
		f.hT.CFrame = f.place * CFrame.new(0, AXE * f.k, (profondeur(i, t) + 0.3) * f.k) * CFrame.Angles(0, 0, -angle(f, i, t)) * CFrame.new(0.05 * f.k, (LONG - 0.25) * f.k, 0)
		emettre(f.eTic, 1)
	end
	local function etincelle(cle, moment, p, n, grand)
		if t < moment or not unique(f, cle, 1) then return end
		f.hE.CFrame = CFrame.new(p)
		emettre(grand and f.eEclat or f.ePetit, 1)
		if n > 0 then emettre(f.eLimaille, n * f.lod) end
	end
	etincelle("clac", C.FERME[2], K * (Vector3.new(0, 5.4, 0.5) * f.k), 10, true)
	local tour = math.floor(rotation(t) / PI + 0.02)
	if tour >= 1 and t < C.PART[1] + 0.02 then etincelle("face" .. tour, 0, K * (Vector3.new(MILIEU_X, 2.2 + 0.8 * tour, -0.35) * f.k) + (f.cam - K.Position).Unit * 0.7, 0, false) end
	if f.lum then
		f.lum.Brightness = 0.35 * O.pic(t, 0.03, 0.2) + 0.9 * O.pic(t - C.FERME[2], 0.02, 0.26) + 0.6 * O.pic(t - C.PART[1], 0.04, 0.16)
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

-- de combien une lame peut s'ouvrir d'un côté (signe : -1 gauche, 1 droite) sans dépasser « libre » studs
local function ouverture(libre, k, signe)
	for i = 0, 19 do
		local a = DEMI * (1 - i / 20)
		local r = CFrame.Angles(0, 0, -signe * a)
		local x = 0
		for _, p in ipairs(CONTOUR) do x = math.max(x, signe * (r * p).X) end
		if x * k <= libre then return a end
	end
	return 0
end

-- où il est, dans quel plan il s'ouvre, à quelle échelle, de combien de chaque côté
local function placer(f, posTueur)
	f.pieds = math.max(f.bas, f.ySol)
	if f.pieds - f.ySol < 2.5 then f.pieds = f.ySol end -- (en plein saut, il l'attrape en l'air)
	local pied = Vector3.new(f.centre.X, f.pieds, f.centre.Z)
	local plafond = f.centre.Y - f.pieds + O.plafond(f, f.centre, 18)
	local ecart = typeof(posTueur) == "Vector3" and ((posTueur - f.centre) * Vector3.new(1, 0, 1)).Magnitude or PRES[2]
	if ecart < ELOIGNE then
		local d = math.min(ELOIGNE - ecart, 3.0)
		local r = course(f, CFrame.new(f.centre), Vector3.new(1.4, 2, 0.2), f.away * (d + 1.2))
		pied = pied + f.away * math.clamp(r - 1.2, 0, d)
	end
	local kVoulu = math.min(PRES[3] + (1 - PRES[3]) * seg(ecart, PRES[1], PRES[2]), (plafond - 0.25) / (AXE + LONG + 0.05))
	local meilleur
	for _, lacet in ipairs({ 0, 0.5, -0.5, 1.0, -1.0 }) do
		if meilleur and meilleur.note >= kVoulu * 0.9 then break end
		local axes = CFrame.fromMatrix(Vector3.zero, f.cote, HAUT, -f.away) * CFrame.Angles(0, lacet, 0)
		local x, z = axes.RightVector, -axes.LookVector
		for _, reduit in ipairs({ 1, 0.85, 0.7, 0.55, 0.42 }) do
			local k = kVoulu * reduit
			if k < K_MIN or meilleur and k <= meilleur.note then break end
			local h = math.max((AXE + LONG) * k, 1)
			local function boite(p, a, b) return CFrame.new(p + HAUT * (0.12 + h / 2)) * axes, Vector3.new(a, h, b) end
			local c, t = boite(pied, 1.6 * k, 0.1)
			local arriere, avant = 1.98 * k, 0.80 * k -- (la pile derrière elle, la dernière lame devant)
			local fond, devant = course(f, c, t, z * -(arriere + 2)), course(f, c, t, z * (avant + 2))
			local dz = math.clamp(math.max(arriere - fond, 0) - math.max(avant - devant, 0), -1.4, 1.4)
			if fond + dz >= arriere - 0.02 and devant - dz >= avant - 0.02 then
				local m = pied + z * (dz + (avant - arriere) / 2)
				c, t = boite(m, 0.1, arriere + avant - 0.1)
				local large = (LONG + 0.3) * k
				local g, d = course(f, c, t, x * -large), course(f, c, t, x * large)
				-- (contre un mur, il se décale un peu : fermé, il lui faut sa demi-largeur)
				local dx = math.clamp(math.max(1.3 * k - g, 0) - math.max(1.3 * k - d, 0), -1, 1)
				g, d = g + dx - 0.06, d - dx - 0.06
				if g >= 1.1 * k and d >= 0.75 * k then
					local aG, aD = ouverture(g, k, -1), ouverture(d, k, 1)
					local note = k * math.min(1, 0.25 + 0.75 * (aG + aD) / (2 * DEMI)) * (1 - 0.12 * math.abs(lacet))
					if aG + aD > 0.6 and (not meilleur or note > meilleur.note + 0.02) then
						meilleur = { k = k, note = note, axes = axes, p = pied + z * dz + x * dx, g = g, d = d, aG = aG, aD = aD, fond = fond + dz, devant = devant - dz }
					end
				end
			end
		end
	end
	local Q = meilleur
	if not Q then f.bouche = true return end
	f.k, f.aG, f.aD = Q.k, Q.aG, Q.aD
	f.place = CFrame.new(Q.p) * Q.axes
	local k = f.k
	local reste = math.max(plafond - (AXE + LONG) * k - 0.3, 0)
	f.aise = math.clamp(math.min(Q.g, Q.d) / (1.1 * k) - 1, 0, 1) -- (à l'étroit, il ne penche pas)
	f.toit = f.place.Y + plafond - 0.15
	local haut = plafond - (AXE + LONG / 2 + TETE) * k - 0.3
	f.penche, f.roue = 0, haut >= 0 and math.min(Q.g, Q.d) >= (TETE + 0.3) * k and 1 or 0 -- (et il fait la roue, s'il y a la largeur et la hauteur)
	f.monte = math.min(MONTE * k, f.roue == 1 and haut or reste * 0.8)
	for i = 0, 12 do
		local p = PENCHE * (1 - i / 12)
		if (f.roue == 1 or (TETE * math.sin(2 * p) + 0.95) * k <= math.min(Q.g, Q.d)) and (TETE * math.sin(p) + 1.0) * k <= math.min(Q.fond - 0.35 * k, Q.devant + 0.35 * k) then f.penche = p break end
	end
	-- (le trait file vers le haut et au loin, tant qu'il y a la place)
	local loin = course(f, CFrame.new(f.place * Vector3.new(0, 3.3 * k + f.monte, -0.35 * k)), Vector3.new(0.6, 1, 0.1), f.away * 7)
	f.etire = math.clamp(reste - f.monte, 0, 1)
	f.file = f.away * math.max(math.min(loin, 7) - 1.2, 0) + HAUT * math.min(2.4, math.max(reste - f.monte - 1.8 * k * f.etire, 0))
	f.libre = { gauche = Q.g, droite = Q.d, fond = Q.fond, devant = Q.devant }
end

local function preparer(f, impact, posTueur)
	f.maj = maj
	f.cam = workspace.CurrentCamera.CFrame.Position
	f.fantome, f.bruit, f.tr, f.arcs = 0, 1, 1, {}
	local D = f.dossier
	f.creux = O.creux(f, Vector3.new(f.centre.X, f.ySol, f.centre.Z)) -- (un étage vide dessous : rien ne doit s'y voir)
	f.squelette = squelette(f)
	f.face, f.toit = 1, f.centre.Y + O.plafond(f, f.centre, 18) - 0.15
	placer(f, posTueur)
	local S = f.squelette
	local P, L = Enum.Material.Metal, Enum.Material.SmoothPlastic
	if not f.bouche then
		-- ELLE, dans son repère à elle (f.assise : sous ses pieds), face au tueur ou dos à lui, au plus près de sa pose
		local r = S.racine.w0
		f.face = f.place:VectorToObjectSpace(r.LookVector).Z >= 0 and -1 or 1 -- (-1 : elle regarde le tueur, sa droite est à gauche de l'écran)
		f.tourne = f.face < 0 and CFrame.Angles(0, PI, 0) or CFrame.new()
		local k = f.k
		articuler(f, f.tourne, 1, 0, 0, 0)
		local x0, x1, y0, y1 = math.huge, -math.huge, math.huge, -math.huge
		local function demi(c, t) return Vector3.new(
			(math.abs(c.RightVector.X) * t.X + math.abs(c.UpVector.X) * t.Y + math.abs(c.LookVector.X) * t.Z) / 2,
			(math.abs(c.RightVector.Y) * t.X + math.abs(c.UpVector.Y) * t.Y + math.abs(c.LookVector.Y) * t.Z) / 2,
			(math.abs(c.RightVector.Z) * t.X + math.abs(c.UpVector.Z) * t.Y + math.abs(c.LookVector.Z) * t.Z) / 2) end
		for _, e in ipairs(S.ordre) do
			if not e.suit or S.articules < 10 then -- (un corps sans articulations reste d'un bloc)
				local p, h = e.w.Position, demi(e.w, e.taille)
				x0, x1, y0, y1 = math.min(x0, p.X - h.X), math.max(x1, p.X + h.X), math.min(y0, p.Y - h.Y), math.max(y1, p.Y + h.Y)
			end
		end
		f.haute = math.min((AXE + LONG - 0.9 - SEMELLE) * k / (y1 - y0), 1) -- (elle tient sous les pointes)
		f.etroite = math.min(f.haute * 1.1, 1)
		-- (ses bras s'ouvrent autant que le mur le permet)
		local function etale(libre)
			local x = (libre / f.etroite - 1.6) / 2.3
			return x >= 1 and 1 or math.asin(math.max(x, 0)) / (EN_ETOILE.RightShoulder + 0.12)
		end
		f.etaleG, f.etaleD = etale(f.libre.gauche), etale(f.libre.droite)
		f.assise = CFrame.new((x0 + x1) / 2, y0, 0)
		-- (des ailes, une cape, un vêtement en couches : ce qui sortirait de l'éventail s'efface)
		for _, e in ipairs(S.ordre) do
			if e.suit and S.articules >= 10 then
				local p, h = e.w.Position - f.assise.Position, demi(e.w, e.taille)
				e.deborde = math.abs(p.X) + h.X > 1.7 or math.abs(p.Z) + h.Z > 1.1 or e.p:FindFirstChildWhichIsA("WrapLayer") ~= nil
			end
		end
		f.depart = r * f.assise
		f.voile = O.voile(f, LAME, BLANC)

		-- LES PIÈCES
		f.pieces, f.lames = {}, {}
		local function objet(nom, couleur, matiere, reflet)
			local e = O.cloner(gab, nom, D, { Color = couleur, Material = matiere, Reflectance = reflet or 0, Transparency = 1 })
			table.insert(f.pieces, e)
			return e
		end
		for j = 1, N do f.lames[j] = objet("Lame", ACIER, P, 0.10) end
		f.moyeu = { objet("Moyeu", TITANE, P, 0.04), objet("Moyeu_Vis", VIS, P, 0.10), objet("Moyeu_Laiton", LAITON, P, 0.05) }

		-- LES ARCS, LE FIL
		f.hA = O.hote(CFrame.new(f.place.Position), nil, D)
		for i = 1, 2 do
			local n = f.lod >= 0.8 and 3 or 2
			for j = 1, n do
				nouvelArc(f, i, (j - 1) / n, j / n, true)
				if f.lod >= 0.6 then nouvelArc(f, i, (j - 1) / n, j / n, false) end
			end
		end
		f.fil = nouveauRuban(f, ARGENT, 0.7, 0.6)
		local devant = -f.away * 0.65
		f.filBas, f.filHaut = Vector3.new(f.centre.X, f.bas + 0.1, f.centre.Z) + devant, Vector3.new(f.centre.X, math.max(f.haut, f.bas + 3), f.centre.Z) + devant
		local y = typeof(impact) == "Vector3" and impact.Y or f.centre.Y
		f.filImpact = Vector3.new(f.centre.X, math.clamp(y, f.filBas.Y, f.filHaut.Y), f.centre.Z) + devant
	end

	-- LES ÉTINCELLES
	local k = f.k or 0.5
	local aise = f.libre and math.clamp(math.min(f.libre.gauche, f.libre.droite, f.libre.devant + 1) / 2.4, 0.25, 1) or 0.35
	f.hE, f.hT = O.hote(CFrame.new(f.centre), nil, D), O.hote(CFrame.new(f.centre), nil, D)
	local function glint(hote, taille, vie)
		return O.emetteur(hote, {
			Texture = image("eclat") or IMAGES.lueur, Color = ColorSequence.new(ARGENT), LightEmission = 0.8, Lifetime = nombre(vie, vie), Speed = nombre(0, 0), ZOffset = 0.8,
			Rotation = nombre(8, 8), RotSpeed = nombre(60, 60), Size = suite(0, taille * 0.35, 0.25, taille, 1, taille * 0.15), Transparency = suite(0, 0.05, 0.4, 0.15, 1, 1),
		})
	end
	f.eEclat, f.ePetit, f.eTic = glint(f.hE, 3.6 * k * aise, 0.16), glint(f.hE, 2.0 * k * aise, 0.16), glint(f.hT, 1.5 * k, 0.15)
	f.eLimaille = O.emetteur(f.hE, {
		Texture = image("eclat") or IMAGES.lueur, Color = ColorSequence.new(ARGENT), LightEmission = 0.8, Lifetime = nombre(0.14, 0.28), Speed = nombre(3 * aise, 9 * aise), SpreadAngle = Vector2.new(180, 180),
		Drag = 4, Acceleration = Vector3.new(0, -9, 0), ZOffset = 0.5, Rotation = nombre(0, 90), Size = suite(0, 0.34, 1, 0.08), Transparency = suite(0, 0.05, 0.6, 0.2, 1, 1),
	})
	if f.lod >= 0.9 and not f.bouche then
		f.hL = O.hote(f.place * CFrame.new(0, 3.4 * k, math.min(f.libre.devant, 1.8)), nil, D)
		f.lum = O.lumiereFinisher(f, f.hL, ARGENT, 10)
	end
	O.retenir(f)
end

function M.demarrer(modele, impact, posTueur, serie, dossierParent, charge)
	if not charger() then return nil end
	serie = math.max(1, math.floor(tonumber(serie) or 1))
	local f = O.finisher("FinisherSheriffSwitchback", C, modele, impact, posTueur, serie, dossierParent, charge)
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
