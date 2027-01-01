--[[
	SIX SHOTS — LE FINISHER DU SHERIFF BIG CATCH (EPIC, 2027-01-01) : « GULP ». ModuleScript « FinisherSheriffBigCatch » dans
	ReplicatedStorage, lancé par Finishers via la fiche du skin (SkinsPremium). Objets : ReplicatedStorage.SheriffBigCatchEffets
	(docs/bundles/finishers/gulp/leurre.py). Moments : docs/bundles/DIRECTION_ARTISTIQUE.md §2.6 ; le son SB_Finisher est calé dessus.
	  Un gag, deux secondes. La victime se fige ; un rond d'eau s'ouvre à côté d'elle, une ombre passe dessous (0,15 à 0,45). Un leurre
	  de pêche géant, en bois verni, en jaillit gueule ouverte (0,45), la gobe (0,70, CLAC), finit sa courbe, une bosse gigote deux fois
	  dans son flanc (0,82 et 0,95), plonge dans un second rond (1,10, PLOC), la queue en l'air. Une bulle remonte (1,50), éclate (1,70).
	LE LEURRE EST UN JOUET ARTICULÉ : tête, mâchoire, avant, arrière, queue. Ses articulations suivent une courbe tendue d'un rond à
	l'autre, en travers de la vue du tueur, dans la direction la plus libre. Pas de place, ou un mur entre cet écran et la victime :
	il sort tout droit sous elle, la gobe et redescend dans le même rond.
	ÉQUITÉ : il est plein (c'est du bois), donc il va vite : un adversaire derrière lui n'est jamais caché plus d'un quart de seconde
	(mesuré : etude/couverture.py). Il s'efface à l'approche d'une caméra. Les ronds sont à plat au sol. Aucune lumière, aucune
	secousse, aucun voile sur la victime. Tout est local, sans collision ni ombre, et disparaît à la fin.
]]
local M = {}
local Color3 = require(game:GetService("ReplicatedStorage"):WaitForChild("CouleursSkins")).pour(script) -- couleurs à 10 Robux : voir CouleursSkins

local ReplicatedStorage = game:GetService("ReplicatedStorage")
local O = require(ReplicatedStorage:WaitForChild("OutilsPremium"))
local seg, out3, doux, outBack, pic = O.seg, O.out3, O.doux, O.outBack, O.pic
local nombre, suite, emettre, unique = O.nombre, O.suite, O.emettre, O.unique

---------------------------------------------------------------------------
-- RÉGLAGES
---------------------------------------------------------------------------
local AUCUNE = "rbxassetid://0"
local SON = { finisher = "rbxassetid://139743940803276" } -- SB_Finisher.wav (« rbxassetid://0 » : deux sons du jeu le remplacent)
local VOLUME = 1.1
local IMAGES = {
	leurre = "rbxassetid://138415487459397", -- SB_Leurre.png (« rbxassetid://0 » : l'image arrivée avec le FBX reste)
	eau = "rbxassetid://104951204910173",    -- SB_Eau.png
	cercle = "rbxassetid://139401680775006", -- SB_Cercle.png
	goutte = "rbxassetid://84591862972620", -- SB_Goutte.png
	bulle = "rbxassetid://121587349668770",  -- SB_Bulle.png
	clac = "rbxassetid://90248736755606",   -- SB_Clac.png
}
-- le leurre repeint, pour les 4 couleurs à 10 Robux (couleurs/SB_Leurre_<Nom>.png ; « rbxassetid://0 » : il garde la peinture de base)
local PEINTURES = {
	BigCatch_FireTiger = "rbxassetid://84855699354629", BigCatch_Bobber = "rbxassetid://136592651017351",
	BigCatch_Bluegill = "rbxassetid://75506661207964", BigCatch_RainbowTrout = "rbxassetid://104464755782821",
}
local SECOURS = {
	eau = "rbxassetid://80535389390886", cercle = "rbxassetid://80535389390886", -- (l'onde du Dawnlotus, déjà en ligne)
	goutte = "rbxasset://textures/particles/sparkles_main.dds", bulle = "rbxassetid://80535389390886",
}
local function image(nom) return IMAGES[nom] ~= AUCUNE and IMAGES[nom] or SECOURS[nom] end

local C = {
	FIN = 2.00, ECLAT = 0.70, FIGE = 0.22,
	ROND_1 = { 0.02, 0.20, 0.84, 1.08 }, -- il s'ouvre, il est ouvert, il se referme, il est refermé
	ROND_2 = { 0.86, 1.04, 1.66, 1.94 },
	OMBRE = { 0.15, 0.45 }, REGARD = { 0.20, 0.34 }, BOND = { 0.47, 0.60 },
	JAILLIT = 0.45, OUVRE = 0.55, MORD = 0.655, CLAC = 0.70, BOSSES = { 0.82, 0.95 }, PLONGE = 1.10, COULE = 1.40,
	BULLE = { 1.50, 1.70 },
	CERCLES = { { 1, 0.05, 0.50 }, { 1, 0.17, 0.55 }, { 1, 0.47, 0.50 }, { 2, 1.11, 0.50 }, { 2, 1.23, 0.55 }, { 2, 1.38, 0.55 } }, -- { rond, départ, durée }
}
M.NORMAL, M.IMAGES = C, IMAGES -- (pas de SERIE_SPECIAL : un EPIC n'a qu'un finisher)
function M.eclat() return C.ECLAT end

local TAILLE = { 1, 0.56 }          -- le leurre fait 9 studs, 5 au moins ; en dessous, il sort à la verticale
local PRES = { 2.5, 12, 0.50 }      -- tueur à moins de 2,5 studs de la victime : à 50 % ; pleine taille à 12
local ARC = { avant = 4.0, apres = 9.6, mini = 5.6, haut = 4.7, puissance = 1.8 } -- (studs, à la taille 1) du rond 1 à elle, d'elle au rond 2, hauteur de la gueule quand il mord
local ROND = 3.5                    -- (studs) rayon des ronds d'eau
local BOUCHEE = 1.75                -- elle est à cette distance du museau quand la gueule se ferme
local GUEULE, NUQUE = 64, 17        -- (degrés) la mâchoire ouverte, la tête relevée
local LARGE, DOS = 1.75, 2.35       -- demi-largeur et hauteur au-dessus de l'axe, nageoires comprises
-- les directions essayées : { -1 : de droite à gauche pour le tueur (son arme cache le bas droit de l'écran : on voit mieux le plongeon), degrés }
local VOIES = { { -1, 0 }, { 1, 0 }, { -1, 25 }, { -1, -25 }, { 1, 25 }, { 1, -25 }, { -1, 50 }, { -1, -50 }, { 1, 50 }, { 1, -50 } } -- (au-delà, on ne verrait que son dos ou sa gorge : le puits est plus drôle)

local EAU = Color3.fromRGB(120, 205, 165)        -- les ronds d'eau
local EAU_CLAIRE = Color3.fromRGB(200, 235, 215) -- les cercles, les gouttes, la bulle
local EAU_SOMBRE = Color3.fromRGB(46, 98, 48)    -- l'ombre sous la surface (le vert des écailles)
local CREME = Color3.fromRGB(232, 218, 184)      -- les traits du clac
local BLANC = Color3.new(1, 1, 1)                -- (le leurre : toutes ses couleurs sont dans son image)
local HAUT = Vector3.yAxis
local PI = math.pi
local rad, sin, cos = math.rad, math.sin, math.cos

-- les articulations, du museau (0) au bout de la queue (9)
local COU, JOINT, QUEUE, BOUT = 2.95, 5.45, 7.10, 9.0

local B = O.banque("SheriffBigCatchFinisher", SON, {}, {})
local VARIANTE = script:GetAttribute("Variante")
local function peinture()
	local p = VARIANTE and PEINTURES[VARIANTE]
	if p and p ~= AUCUNE then return p end
	return IMAGES.leurre ~= AUCUNE and IMAGES.leurre or nil
end
-- (PretChargement la garde dessinée avec l'arme, sinon le leurre sortait gris au premier kill) l'image des pièces, pour cette couleur du
-- skin (nil : celle d'origine), et une pièce qui la porte : dossier, nom
function M.peinture(couleur)
	local p = couleur and PEINTURES[couleur]
	return p and p ~= AUCUNE and p or IMAGES.leurre, "SheriffBigCatchEffets", "Leurre_Tete"
end
-- et si elle n'est toujours pas arrivée : un leurre uni, { le corps, les nageoires }, jamais gris
local UNIS = {
	base = { Color3.new(0.26, 0.46, 0.23), Color3.new(0.80, 0.36, 0.12) },
	BigCatch_FireTiger = { Color3.new(0.80, 0.90, 0.16), Color3.new(1, 0.41, 0.06) }, BigCatch_Bobber = { Color3.new(0.84, 0.10, 0.10), Color3.new(0.95, 0.94, 0.91) },
	BigCatch_Bluegill = { Color3.new(0.31, 0.42, 0.78), Color3.new(0.95, 0.48, 0.09) }, BigCatch_RainbowTrout = { Color3.new(0.77, 0.79, 0.82), Color3.new(0.94, 0.51, 0.67) },
}
local OEIL = Color3.new(0.08, 0.08, 0.09)
local function uni(nom)
	local u = VARIANTE and UNIS[VARIANTE] or UNIS.base
	return string.find(nom, "Oeil", 1, true) and OEIL or u[(string.find(nom, "Nageoire", 1, true) or nom == "Leurre_Queue") and 2 or 1]
end

-- objets d'effets (lus une seule fois) ; P : les pivots, dans le repère du leurre
local NOMS = {
	"Leurre_Tete", "Leurre_Machoire", "Leurre_Avant", "Leurre_Arriere", "Leurre_Queue", "Leurre_Nageoire_G", "Leurre_Nageoire_D",
	"Leurre_Oeil_G", "Leurre_Oeil_D", "Leurre_Bosse_1", "Leurre_Bosse_2", "Ombre",
}
local REPERES = { "Machoire", "Oeil_G", "Oeil_D", "Regard_G", "Regard_D", "Nageoire_G", "Nageoire_D" }
local gab, P
local function charger()
	if not gab then
		local g, r = O.gabarits(ReplicatedStorage:FindFirstChild("SheriffBigCatchEffets"))
		if not g then return nil end
		for _, nom in ipairs(NOMS) do
			if not g[nom] then return nil end -- (modèle pas encore arrivé en entier : ce kill se fera sans leurre)
		end
		for _, nom in ipairs(REPERES) do
			if not r[nom] then return nil end
		end
		gab, P = g, r
	end
	return gab
end
task.spawn(function()
	if ReplicatedStorage:WaitForChild("SheriffBigCatchEffets", 20) then
		pcall(O.precharger, ReplicatedStorage.SheriffBigCatchEffets, { peinture() or image("eau"), image("eau"), image("cercle"), image("goutte"), image("bulle"), IMAGES.clac ~= AUCUNE and IMAGES.clac or nil })
		pcall(charger)
	end
end)

---------------------------------------------------------------------------
-- LA VICTIME : ses membres, posés un par un autour des articulations R15 (comme les finishers des couteaux)
-- angles en radians : rx > 0 = le bras ou la cuisse vers l'avant, le torse et la tête vers l'arrière ; rz = le bras s'écarte
---------------------------------------------------------------------------
-- figée : raide, les bras un peu écartés (s'ajoute à sa pose du moment)
local FIGEE = {
	Waist = { 0.06, 0, 0 }, Neck = { 0.04, 0, 0 },
	RightShoulder = { 0.10, 0, 0.42 }, LeftShoulder = { 0.10, 0, -0.42 }, RightElbow = { 0.25, 0, 0 }, LeftElbow = { 0.25, 0, 0 },
	RightWrist = { -0.5, 0, 0 }, LeftWrist = { -0.5, 0, 0 }, RightHip = { 0.08, 0, 0.05 }, LeftHip = { 0.06, 0, -0.05 },
	RightKnee = { -0.16, 0, 0 }, LeftKnee = { -0.14, 0, 0 }, RightAnkle = { 0.08, 0, 0 }, LeftAnkle = { 0.08, 0, 0 },
}
-- elle bondit, les bras en l'air, les pieds en avant (une pose entière) : il la gobe par les pieds, sa tête et ses mains disparaissent en dernier
local AVALEE = {
	Waist = { 0.05, 0, 0 }, Neck = { -0.25, 0, 0 },
	RightShoulder = { 2.75, 0, 0.30 }, LeftShoulder = { 2.75, 0, -0.30 }, RightElbow = { 0.20, 0, 0 }, LeftElbow = { 0.20, 0, 0 },
	RightWrist = { 0, 0, 0 }, LeftWrist = { 0, 0, 0 }, RightHip = { 0.55, 0, 0.06 }, LeftHip = { 0.15, 0, -0.06 },
	RightKnee = { -0.95, 0, 0 }, LeftKnee = { -0.60, 0, 0 }, RightAnkle = { -0.3, 0, 0 }, LeftAnkle = { -0.3, 0, 0 },
}
local RAMASSE = 0.45 -- dans la gueule, ses membres se rapprochent de son ventre (1 : tous au même point) : elle tient en entier dedans
local VENTRE = 0.4   -- (studs) le milieu de son corps est à cette hauteur au-dessus de son bassin

-- { ordre = { membre... } parents d'abord, racine, articules } ; chaque membre : p, w0 (place au kill), w (place du moment),
-- c0 / c1inv (l'articulation chez le parent, chez lui), T0 (son angle au kill)
local function squelette(f)
	local parPiece, liste, racine = {}, {}, nil
	for _, m in ipairs(f.corps.membres) do
		local e = { p = m.p, w0 = m.cf0, w = m.cf0 }
		parPiece[m.p] = e
		table.insert(liste, e)
		if m.p.Name == "LowerTorso" then racine = e end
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
	local S = { ordre = { racine }, racine = racine, torse = racine }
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
			e.parent, e.rel = q, q.w0:Inverse() * e.w0
			table.insert(S.ordre, e)
		end
	end
	for _, e in ipairs(S.ordre) do
		if e.p.Name == "UpperTorso" then S.torse = e end
	end
	S.articules = articules
	return S
end

-- pose tout le corps : sa racine, à quel point elle est figée (0 à 1), à quel point elle bondit (0 à 1), ramassée (0 à 1)
local function poserCorps(f, racine, pr, v, ramasse)
	local milieu = f.ventre
	for _, e in ipairs(f.squelette.ordre) do
		if not e.parent then
			e.w = racine
		elseif e.c0 then
			local a, b = FIGEE[e.nom], AVALEE[e.nom]
			local T = e.T0
			if a then T = CFrame.Angles(a[1] * pr, a[2] * pr, a[3] * pr * f.ecarte) * T end
			if e.nom == "Neck" then T = CFrame.Angles(0, f.tete, 0) * T end
			if b and v > 0 then
				local rx = b[1]
				if e.nom == "RightShoulder" or e.nom == "LeftShoulder" then
					-- (elle gesticule ; plafond bas : les bras moins haut ; contre un mur : le long du corps)
					rx = 1.1 + (rx - 1.1) * f.leve + 0.28 * sin(f.agite + (e.nom == "LeftShoulder" and 1.7 or 0))
					rx = 0.2 + (rx - 0.2) * f.bras
				end
				local but = CFrame.Angles(rx, b[2], b[3] * f.ecarte)
				if e.nom == "Neck" then but = CFrame.Angles(0, f.tete, 0) * but end
				T = T:Lerp(but, v)
			end
			e.w = e.parent.w * e.c0 * T * e.c1inv
		else
			e.w = e.parent.w * e.rel
		end
		if e.p.Parent then
			table.insert(f.bulkP, e.p)
			table.insert(f.bulkC, ramasse > 0 and e.w + (milieu - e.w.Position) * (RAMASSE * ramasse) or e.w)
		end
	end
end

---------------------------------------------------------------------------
-- LA VOIE : d'un rond à l'autre, là où il y a la place
---------------------------------------------------------------------------
local function rayon(f, p, d, portee)
	local r = workspace:Raycast(p, d * portee, f.params)
	return r and r.Distance or portee
end
local function tourner(v, degres) return CFrame.fromAxisAngle(HAUT, rad(degres)):VectorToWorldSpace(v) end

-- le sol sous un rond de rayon r : sa hauteur, ou nil s'il n'est pas à plat (marche, bord, caisse)
local function solDuRond(f, c, r)
	if f.flottant then return f.ySurface end
	local y
	for i = 0, 6 do
		local a = i / 6 * 2 * PI
		local p = c + (i == 0 and Vector3.zero or Vector3.new(cos(a), 0, sin(a)) * (r * 0.9))
		local s = workspace:Raycast(Vector3.new(p.X, f.ySurface + 2.2, p.Z), Vector3.new(0, -5.2, 0), f.params)
		if not s or (y and math.abs(s.Position.Y - y) > 0.3) then return nil end
		y = y or s.Position.Y
	end
	return y
end

-- une voie possible. On pousse une plaque (la section du leurre) depuis la victime, en arrière puis en avant ; puis une plaque
-- longue comme sa course, vers chaque côté. Un tir de forme ne voit pas ce qu'il touche déjà : le premier part d'un peu en arrière
local function mesurer(f, signe, angle)
	local sens = tourner(f.cote * signe, angle * signe) -- (angle > 0 : il s'éloigne du tueur)
	local R = sens:Cross(HAUT)
	local base = Vector3.new(f.centre.X, f.ySurface, f.centre.Z)
	local v = { sens = sens, R = R, k = 0, e = 0, note = -1 }
	local haut = math.min(f.plafond - 0.4, 6.6)
	local bloc = Vector3.new(3 * f.kMax, math.max(haut - 0.5, 0.5), 0.1)
	local function libre(d, portee)
		local depart = base + HAUT * ((haut + 0.5) / 2)
		local r = workspace:Blockcast(CFrame.lookAt(depart, depart + d) - d * 0.4, bloc, d * (portee + 0.4), f.params)
		return math.min(r and r.Distance - 0.4 or portee, rayon(f, base + HAUT * 2.6, d, portee))
	end
	local arriere = libre(-sens, 8)
	if arriere < (ARC.avant + 2) * TAILLE[2] then return v end
	local avant = libre(sens, 14)
	if avant < (ARC.mini + 2) * TAILLE[2] then return v end
	-- la place de chaque côté de l'axe : une plaque aussi longue que la course, poussée à gauche puis à droite
	local u0, u1 = math.max(-ARC.avant - 1, 0.6 - arriere), math.min(ARC.apres + 1, avant - 0.6)
	local long = Vector3.new(u1 - u0, math.max(haut - 0.5, 0.5), 0.1)
	local function flanc(d)
		local depart = base + sens * ((u0 + u1) / 2) + HAUT * ((haut + 0.5) / 2)
		local r = workspace:Blockcast(CFrame.lookAt(depart, depart + d), long, d * 4.5, f.params)
		return r and r.Distance or 4.5
	end
	local g, d = flanc(-R), flanc(R)
	v.e = math.clamp((d - g) / 2, -1.2, 1.2) -- (l'axe se décale un peu, si un mur est tout près)
	if math.abs(v.e) < 0.05 or (g >= ROND + 0.2 and d >= ROND + 0.2) then v.e = 0 end
	v.cote = math.min(g + v.e, d - v.e) - 0.15
	v.k = math.min(f.kMax, (arriere - 0.2) / (ARC.avant + 2.85), (avant - 0.2) / (ARC.mini + 2.6), v.cote / LARGE)
	if v.k < TAILLE[2] then return v end
	-- les deux ronds : le second le plus loin possible, sur un sol plat
	local axe = base + R * v.e
	v.r = math.min(ROND * (0.25 + 0.75 * v.k), v.cote, arriere - ARC.avant * v.k - 0.1)
	v.a = ARC.avant * v.k
	v.c1 = axe - sens * v.a
	v.cote_1 = math.min(v.cote, arriere - v.a - 0.1)
	v.y1 = solDuRond(f, v.c1, v.r)
	local loin = math.min(ARC.apres * (0.5 + 0.5 * v.k), avant - 2.7 * v.k - 0.1)
	for i = 0, 2 do
		local b = loin + (ARC.mini * v.k - loin) * i / 2
		v.b, v.c2, v.cote_2 = b, axe + sens * b, math.min(v.cote, avant - b - 0.1)
		v.y2 = v.y1 and solDuRond(f, v.c2, v.r)
		if v.y2 or b <= ARC.mini * v.k + 0.1 then break end
	end
	if not (v.y1 and v.y2) then return v end
	v.note = 10 * v.k + 0.15 * v.b - 0.02 * math.abs(angle) - (signe > 0 and 0.4 or 0)
	-- jamais droit sur quelqu'un : le tueur, ou cette caméra
	for _, p in ipairs({ f.tueur, f.cam }) do
		local w = p - axe
		local u, x = w:Dot(sens), w:Dot(R)
		if u > -v.a - 2 and u < v.b + 2 and math.abs(x) < LARGE * v.k + 1 and p.Y - f.ySurface < 9 then v.note = v.note - 4 * (1 - seg(math.abs(w:Dot(f.cote)), 0, 9)) end
	end
	return v
end
local function choisirVoie(f)
	local mieux
	for i, x in ipairs(VOIES) do
		local v = mesurer(f, x[1], x[2])
		if v.note > 0 and (not mieux or v.note > mieux.note) then mieux = v end
		if i <= 2 and mieux and mieux.note >= 10 * f.kMax then break end -- (rien ne gêne : inutile de chercher plus loin)
	end
	return mieux
end

-- la courbe : une arche au sommet plat, aux bouts raides, rangée en points avec sa longueur ; au-delà des ronds elle continue tout droit
local function tendre(f, v)
	local a, b, k = v.a, v.b, v.k
	local w, us, n = (a + b) / 2, (b - a) / 2, ARC.puissance
	local part = 1 - math.abs(us / w) ^ n -- (la hauteur à la victime, pour un sommet de 1)
	local gueule = math.max(ARC.haut * (0.35 + 0.65 * k), f.centre.Y - f.ySurface)
	local sommet = math.max(math.min(gueule / part, f.plafond - 1 - DOS * k), 1.9)
	f.gueule = sommet * part
	local pts, N = {}, 36
	for i = 0, N do
		local u = -a + (a + b) * i / N
		local h = sommet * (1 - math.abs((u - us) / w) ^ n) + v.y1 + (v.y2 - v.y1) * i / N
		local p = Vector3.new(f.centre.X, h, f.centre.Z) + v.R * v.e + v.sens * u
		pts[i + 1] = { p = p, s = i == 0 and 0 or pts[i].s + (p - pts[i].p).Magnitude, u = u }
	end
	local d0, d1 = (pts[2].p - pts[1].p).Unit, (pts[N + 1].p - pts[N].p).Unit
	f.longueur = pts[N + 1].s
	for i = 1, N do
		if pts[i].u <= 0 and pts[i + 1].u > 0 then
			f.sVictime = pts[i].s + (pts[i + 1].s - pts[i].s) * (-pts[i].u) / (pts[i + 1].u - pts[i].u)
		end
	end
	function f.courbe(s)
		if s <= 0 then return pts[1].p + d0 * s end
		if s >= f.longueur then return pts[N + 1].p + d1 * (s - f.longueur) end
		local i, j = 1, N + 1
		while j - i > 1 do
			local m = math.floor((i + j) / 2)
			if pts[m].s <= s then i = m else j = m end
		end
		return pts[i].p:Lerp(pts[j].p, (s - pts[i].s) / (pts[j].s - pts[i].s))
	end
	-- où est le museau, le long de la courbe : il gicle, ralentit au sommet, retombe de plus en plus vite ; son gros corps coule d'un trait
	-- (équité : c'est lui qui cache), sa queue s'attarde, seule, en l'air
	f.temps = { { C.JAILLIT, 0 }, { C.CLAC, f.sVictime + BOUCHEE * k }, { C.PLONGE, f.longueur }, { C.PLONGE + 0.135, f.longueur + 6.3 * k }, { C.COULE, f.longueur + 9.5 * k } }
end
-- à la verticale, sous elle : il monte, la gobe, redescend
local function dresser(f)
	local k = f.k
	local bas = f.c1 - f.R:Cross(HAUT) * (0.24 * k) -- (sa dorsale dépasse d'un côté : il est centré avec elle)
	function f.courbe(s) return bas + HAUT * s end
	f.gueule = math.min(math.max(f.centre.Y - f.ySurface, 2.6 * k), math.max(f.plafond - 0.5 - BOUCHEE * k, 1.2))
	f.sVictime, f.longueur = f.gueule, 0
	local top = math.max(math.min(f.gueule + (BOUCHEE + 0.9) * k, f.plafond - 0.5), f.gueule + BOUCHEE * k)
	f.temps = { { C.JAILLIT, 0 }, { C.CLAC, f.gueule + BOUCHEE * k }, { 0.80, top }, { C.PLONGE, top * 0.35 }, { 1.24, -0.8 * k } }
end
-- une courbe douce par ces points, qui ne dépasse jamais (interpolation monotone)
local function preparerTemps(l)
	local n = #l
	local pente = {}
	for i = 1, n - 1 do pente[i] = (l[i + 1][2] - l[i][2]) / (l[i + 1][1] - l[i][1]) end
	l[1].m, l[n].m = pente[1], pente[n - 1]
	for i = 2, n - 1 do
		local p, q = pente[i - 1], pente[i]
		l[i].m = p * q <= 0 and 0 or 2 * p * q / (p + q)
	end
end
local function museau(f, t)
	local l = f.temps
	local n = #l
	if t <= l[1][1] then return l[1][2] + l[1].m * (t - l[1][1]) end
	if t >= l[n][1] then return l[n][2] + l[n].m * (t - l[n][1]) end
	local i = 1
	while t > l[i + 1][1] do i = i + 1 end
	local h = l[i + 1][1] - l[i][1]
	local x = (t - l[i][1]) / h
	local x2, x3 = x * x, x * x * x
	return (2 * x3 - 3 * x2 + 1) * l[i][2] + (x3 - 2 * x2 + x) * h * l[i].m + (3 * x2 - 2 * x3) * l[i + 1][2] + (x3 - x2) * h * l[i + 1].m
end

---------------------------------------------------------------------------
-- LE LEURRE
---------------------------------------------------------------------------
-- les pièces sont fabriquées quelques-unes par image, avant d'être utiles : le kill lui-même ne coûte presque rien
local function commander(f, nom, pivot, couleur)
	local g = gab[nom]
	local q = { nom = nom, rot = g.rel.Rotation, pos = g.rel.Position - pivot, T = g.taille, r = g.rel.RightVector, u = g.rel.UpVector, l = g.rel.LookVector }
	table.insert(f.chantier, function()
		local im = not couleur and peinture()
		if im and not O.prete(im) then im = nil end
		local e = O.cloner(gab, nom, f.dossier, { Transparency = 1, Color = couleur or im and BLANC or uni(nom), Material = Enum.Material.SmoothPlastic })
		q.p, q.tr = e.p, 1
		if im and q.p:IsA("MeshPart") then
			local s = q.p:FindFirstChildOfClass("SurfaceAppearance") -- (elle passerait devant l'image)
			if s then s:Destroy() end
			q.p.TextureID = im
		end
	end)
	f.leurre[nom] = q
	return q
end
local function fabriquer(f, t)
	local n = #f.chantier
	if f.fait >= n then return end
	local jusque = math.clamp(math.ceil(n * t / 0.30), math.min(f.fait + 1, n), n)
	for i = f.fait + 1, jusque do f.chantier[i]() end
	f.fait = jusque
end
local function voir(q, tr)
	if q.p and q.tr ~= tr then
		q.tr = tr
		q.p.Transparency = tr
	end
end
-- place une pièce : cf = son pivot dans le monde, (x, y, z) = son étirement dans le repère du leurre
local function placer(f, q, cf, x, y, z)
	if not q.p then return end
	if q.x == nil or math.abs(q.x - x) > 0.004 or math.abs(q.y - y) > 0.004 or math.abs(q.z - z) > 0.004 then
		q.x, q.y, q.z = x, y, z
		local function k(v) return math.abs(v.X) * x + math.abs(v.Y) * y + math.abs(v.Z) * z end
		q.p.Size = Vector3.new(q.T.X * k(q.r), q.T.Y * k(q.u), q.T.Z * k(q.l))
	end
	table.insert(f.bulkP, q.p)
	table.insert(f.bulkC, cf * CFrame.new(q.pos.X * q.x, q.pos.Y * q.y, q.pos.Z * q.z) * q.rot)
end
local function cadre(p, L, R) -- (L : vers le museau, R : en travers ; le dos est au-dessus)
	return CFrame.fromMatrix(p, R, R:Cross(L), -L)
end
local function rang(l)
	for _, q in pairs(l) do voir(q, 1) end
end

local function poserLeurre(f, t)
	local l, k = f.leurre, f.k
	local nez = museau(f, t)
	-- l'étirement : il gicle tout en longueur, se tasse quand il mord, reprend sa forme
	local long = 1 + 0.10 * (1 - seg(t, C.JAILLIT + 0.06, C.JAILLIT + 0.18)) - 0.07 * pic(t - C.MORD - 0.02, 0.04, 0.16) + 0.05 * seg(t, 0.98, 1.10)
	long = math.floor(long * 80 + 0.5) / 80 -- (par petits crans : on ne retaille pas dix maillages à chaque image)
	local gros = 1 - (long - 1) * 0.6
	local kx, ky, kz = k * gros, k * gros, k * long
	-- les articulations glissent le long de la courbe
	local pN, pC, pJ, pQ, pB = f.courbe(nez), f.courbe(nez - COU * kz), f.courbe(nez - JOINT * kz), f.courbe(nez - QUEUE * kz), f.courbe(nez - BOUT * kz)
	local R = f.R
	-- un coup de queue : ample quand il gicle, frénétique quand elle dépasse seule de l'eau
	local bat = f.vertical and 0.6 or 1
	local fou = seg(t, 1.08, 1.16)
	local w = sin((t - C.JAILLIT) * (21 + 13 * fou) + 0.6)
	local w2 = sin((t - C.JAILLIT) * (21 + 13 * fou) - 0.5)
	local roule = CFrame.Angles(0, 0, rad(f.penche * (6 * pic(t - C.BOSSES[1] + 0.03, 0.03, 0.13) - 7 * pic(t - C.BOSSES[2] + 0.03, 0.03, 0.15))))
	local ouvre = doux(seg(t, C.JAILLIT - 0.01, C.OUVRE)) * (1 - seg(t, C.MORD, C.CLAC) ^ 1.6)
	local gueule = GUEULE * ouvre + 2.5 * pic(t - C.CLAC - 0.03, 0.03, 0.05) -- (elle claque et reste fermée)
	local nuque = NUQUE * ouvre - 9 * pic(t - C.CLAC + 0.01, 0.03, 0.14)

	local gC = cadre(pC, (pN - pC).Unit, R) * roule
	local gTete = gC * CFrame.Angles(rad(nuque), rad(-3 * w * bat), 0)
	local gAvant = cadre(pC, (pC - pJ).Unit, R) * roule
	local aJoint = gAvant * CFrame.new(0, 0, (JOINT - COU) * kz)
	local gArriere = cadre(aJoint.Position, (pJ - pQ).Unit, R) * roule * CFrame.Angles(0, rad(8 * w * bat), 0)
	local aQueue = gArriere * CFrame.new(0, 0, (QUEUE - JOINT) * kz)
	local gQueue = cadre(aQueue.Position, (pQ - pB).Unit, R) * roule * CFrame.Angles(0, rad((20 + 12 * fou) * w2 * bat), 0)

	-- s'efface à l'approche d'une caméra (jamais un écran de bois devant les yeux)
	local proche = math.huge
	local a, b = gC * Vector3.new(0, 0, -COU * kz), aQueue.Position
	for _, s in ipairs({ { a, pC }, { pC, aJoint.Position }, { aJoint.Position, b } }) do
		local d = s[2] - s[1]
		local u = math.clamp((f.cam - s[1]):Dot(d) / math.max(d:Dot(d), 0.01), 0, 1)
		proche = math.min(proche, (f.cam - s[1] - d * u).Magnitude)
	end
	local tr = 1 - seg(proche - 1.5 * k, 0.2, 1.0)
	-- sous la surface, on ne le voit pas (le sol le cache) ; s'il n'y a pas de sol, ou un étage vide dessous, il est rangé tronçon par tronçon,
	-- et coule en se raccourcissant : un tronçon s'aplatit contre la surface au lieu de pendre dessous
	local function dehors(s0, s1, marge, devant) -- (distances depuis le museau ; marge, devant : ce qui pendrait encore sous la surface, derrière lui et devant)
		if not f.rogne then return true end
		local m = nez - (s0 + s1) / 2 * kz
		if f.vertical then return m > ((s1 - s0) / 2 - 0.55) * k end
		return m > marge * k and m < f.longueur - (devant or marge) * k
	end
	local function pose(q, vu, cf, x, y, z)
		voir(q, vu and tr or 1)
		if vu then placer(f, q, cf, x or kx, y or ky, z or kz) end
	end
	local pend = f.flottant and 0.4 or 0.15
	local function reste(s0, s1) -- (ce qui dépasse encore, 1 à 0 ; s0 : le bout avant du tronçon, s1 : son articulation arrière)
		if not f.rogne or f.vertical then return 1 end
		return math.clamp((f.longueur - nez + s1 * kz + pend * k) / ((s1 - s0) * kz), 0, 1)
	end
	local xA, xR = reste(1.73, JOINT), reste(4.48, QUEUE)
	local vT, vA, vR, vQ = dehors(0, COU, 1.5, f.flottant and 0.3 or 0.9), dehors(COU, JOINT, 1.6, -9) and xA > 0.15, dehors(JOINT, QUEUE, 0.6, -9) and xR > 0.15, dehors(QUEUE, BOUT, 1.1, 0.4)
	pose(l.Leurre_Tete, vT, gTete)
	local function surTete(p) return gTete * CFrame.new(p.X * kx, p.Y * ky, (p.Z - COU) * kz) end
	pose(l.Leurre_Machoire, vT and (not f.rogne or nez > 3.1 * k), surTete(P.Machoire) * CFrame.Angles(rad(-gueule), 0, 0))
	pose(l.Leurre_Avant, vA, gAvant * CFrame.new(0, 0, (JOINT - COU) * kz * (1 - xA)), kx, ky, kz * xA)
	pose(l.Leurre_Arriere, vR, gArriere * CFrame.new(0, 0, (QUEUE - JOINT) * kz * (1 - xR)), kx, ky, kz * xR)
	pose(l.Leurre_Queue, vQ, gQueue)
	-- les yeux : droit devant en chassant, puis ils roulent vers le tueur, l'air de rien
	local vers = doux(seg(t, C.CLAC + 0.03, C.CLAC + 0.13))
	for _, c in ipairs({ "G", "D" }) do
		local q = l["Leurre_Oeil_" .. c]
		local o = surTete(P["Oeil_" .. c])
		local n = (P["Regard_" .. c] - P["Oeil_" .. c]).Unit
		local but = o:VectorToObjectSpace((f.cam - o.Position).Unit)
		local devant = Vector3.new(n.X, n.Y * 0.4, n.Z - 0.75).Unit
		if but:Dot(n) < 0.35 then but = n end
		but = devant:Lerp(but, vers).Unit
		local angle = math.min(math.acos(math.clamp(n:Dot(but), -1, 1)), rad(27))
		local axe = n:Cross(but)
		pose(q, vT, axe.Magnitude > 0.01 and o * CFrame.fromAxisAngle(axe.Unit, angle) or o)
		-- les pectorales : plaquées contre le flanc et rabattues en arrière dans l'eau, ouvertes en vol
		local p = P["Nageoire_" .. c]
		local s = p.X > 0 and 1 or -1
		local vol = doux(seg(t, C.JAILLIT + 0.10, C.JAILLIT + 0.24)) * (1 - seg(t, 1.04, 1.14)) * f.aile
		pose(l["Leurre_Nageoire_" .. c], vA and xA > 0.75, gAvant * CFrame.new(p.X * kx, p.Y * ky, (p.Z - COU) * kz) * CFrame.Angles(rad(-38 * (1 - vol)), 0, 0) * CFrame.Angles(0, 0, rad(s * (vol * (16 + 12 * sin(t * 24)) - 40 * (1 - vol)))))
	end
	-- LES BOSSES : elle gigote dedans. Une bosse est un bout de ventre (1) ou de dos (2) repoussé, rentré sous la peau
	-- tant qu'il n'est pas étiré en hauteur : de profil, on la voit dans sa silhouette
	for i = 1, 2 do
		local q = l["Leurre_Bosse_" .. i]
		if q then
			local force = 0.30 * seg(t, C.CLAC + 0.02, C.CLAC + 0.06) + 0.75 * pic(t - C.BOSSES[i] + 0.035, 0.035, 0.15) + 0.22 * pic(t - C.BOSSES[3 - i] + 0.01, 0.03, 0.10)
			local vu = vA and xA > 0.95 and t > C.CLAC and t < 1.30
			pose(q, vu, gAvant, kx, ky * (0.66 + (i == 1 and 0.46 or 0.38) * force * f.gonfle), kz)
		end
	end
	f.gorge = gC * Vector3.new(0, -0.15 * k, 0.25 * kz) -- (là où elle finit : au fond, la tête juste derrière les lèvres)
	f.pMuseau, f.sensClac = gTete * Vector3.new(0, 0, -COU * kz), (pN - pC).Unit
end

---------------------------------------------------------------------------
-- L'EAU : des images à plat sur des plaques invisibles. Un rond net, des cercles fins, quelques gouttes ; rien ne mouille autour
---------------------------------------------------------------------------
local function plaque(f, p, nom, couleur)
	local q = { p = O.hote(CFrame.new(p) * CFrame.Angles(0, O.hasard(0, 2 * PI), 0), Vector3.new(0.2, 0.05, 0.2), f.dossier), tr = 1, d = 0.2 }
	local i = Instance.new("Decal")
	i.Texture, i.Color3, i.Face, i.Transparency = image(nom), couleur, Enum.NormalId.Top, 1
	i.Parent = q.p
	q.i = i
	return q
end
local function etaler(q, diametre, opacite)
	local tr = 1 - opacite
	if math.abs(q.tr - tr) > 0.004 or (tr == 1 and q.tr ~= 1) then
		q.tr = tr
		q.i.Transparency = tr
	end
	if opacite > 0 and math.abs(q.d - diametre) > 0.01 then
		q.d = diametre
		q.p.Size = Vector3.new(diametre, 0.05, diametre)
	end
end
local function poserEau(f, t)
	for _, r in ipairs(f.ronds) do
		local T = r.T
		local g = outBack(seg(t, T[1], T[2]), 1.5) * (1 - doux(seg(t, T[3], T[4])))
		-- (la surface se soulève à peine quand il arrive dessous, puis tremble)
		if t > T[2] then g = g * (1 + 0.05 * pic(t - r.coup + 0.05, 0.05, 0.25)) end
		etaler(r.q, math.max(2 * r.r * g, 0.1), g > 0.03 and 0.92 * math.min(1, g * 2.5) or 0)
	end
	for _, c in ipairs(f.cercles) do
		local x = seg(t, c.t, c.t + c.d)
		local vu = x > 0 and x < 1
		etaler(c.q, 2 * c.r * (0.20 + 0.80 * out3(x)), vu and 0.95 * math.min(1, (1 - x) * 1.8) or 0)
	end
	-- l'ombre du poisson tourne sous la surface, puis monte
	local q = f.leurre.Ombre
	if q then
		local x = seg(t, C.OMBRE[1], C.OMBRE[2])
		if x <= 0 or x >= 1 or not q.p then
			voir(q, 1)
		else
			local r = f.ronds[1]
			local a = (1 - x) * 2.3
			local k = f.k * (0.42 + 0.44 * doux(x))
			local place = CFrame.fromMatrix(f.c1 + HAUT * 0.045, f.sens:Cross(HAUT), HAUT, -f.sens) * CFrame.Angles(0, a, 0) * CFrame.new((1 - x) * 0.34 * r.r, 0, 0)
			voir(q, 1 - 0.62 * seg(x, 0, 0.25) * (1 - seg(x, 0.94, 1)))
			placer(f, q, place * CFrame.Angles(0, 0.16 * sin(t * 26), 0), k, 1, k)
		end
	end
end

---------------------------------------------------------------------------
-- IMAGE PAR IMAGE
---------------------------------------------------------------------------
local function jouerSon(f, t)
	if f.son or t > 0.12 or not B.pret(SON.finisher) then return end
	f.son = B.jouer(SON.finisher, VOLUME * f.volume, f.vitesse, C.FIN / f.vitesse + 0.5, f.dossier)
	if t > 0.02 then f.son.TimePosition = t end
end

local function dessinerVictime(f, t)
	if t >= C.CLAC - 0.012 then
		if unique(f, "gobee", 1) then O.cacherCorps(f.modele) end
		return
	end
	local S = f.squelette
	local pr = out3(seg(t, 0, C.FIGE))
	if t < C.BOND[1] then
		local g = doux(seg(t, C.REGARD[1], C.REGARD[2]))
		if pr < 1 or g ~= f.gPrec then -- (figée : plus rien n'est recalculé)
			f.gPrec = g
			f.tete = f.regard * g
			poserCorps(f, S.racine.w0, pr, 0, 0)
		end
		return
	end
	-- elle bondit, et bascule les pieds vers lui ; la gueule arrive, elle glisse dedans jusqu'au fond, les mains en dernier
	local w0 = S.racine.w0
	local v = doux(seg(t, C.BOND[1], C.BOND[2]))
	local p = (w0.Position + HAUT * VENTRE):Lerp(f.milieu, v)
	local x = seg(t, C.BOND[2], C.CLAC - 0.012)
	if x > 0 then p = p:Lerp(f.gorge, x ^ 1.4) end
	local rot = CFrame.identity
	local axe = HAUT:Cross(f.sensClac)
	if axe.Magnitude > 0.05 then
		rot = CFrame.fromAxisAngle(axe.Unit, math.acos(math.clamp(f.sensClac.Y, -1, 1)) * doux(seg(t, C.BOND[1] + 0.04, C.BOND[2] + 0.05)))
	end
	f.ventre = p
	f.agite = t * 34
	f.tete = f.regard * (1 - 0.6 * v)
	poserCorps(f, rot * w0.Rotation + (p - rot * (HAUT * VENTRE)), 1, v, doux(x))
end

local function dessiner(f, t)
	f.cam = workspace.CurrentCamera.CFrame.Position
	jouerSon(f, t)
	fabriquer(f, t)
	poserEau(f, t)
	if t >= C.JAILLIT - 0.02 then
		if t < f.coule then
			poserLeurre(f, t)
		elseif unique(f, "coule", 1) then
			rang(f.leurre)
		end
	end
	dessinerVictime(f, t) -- (après lui : elle va où est sa gueule)
	if t >= C.JAILLIT + 0.01 and unique(f, "jaillit", 1) then emettre(f.eau1, math.max(9 * f.lod, 4)) end
	if t >= C.CLAC and unique(f, "clac", 1) then
		if f.eClac then
			f.aClac.WorldCFrame = CFrame.lookAt(f.pMuseau, f.pMuseau + f.sensClac) -- (les traits partent avec lui)
			emettre(f.eClac, 1)
		end
		if not f.son then B.jouer(O.PSE.CLAC, 0.7 * f.volume, 0.62, 1, f.dossier) end
	end
	if t >= C.PLONGE and unique(f, "plonge", 1) then emettre(f.eau2, math.max(14 * f.lod, 5)) end
	if t >= C.BULLE[1] and unique(f, "bulle", 1) then emettre(f.eBulle, 1) end
	if t >= C.BULLE[2] and unique(f, "eclate", 1) then
		local c = f.cercles[1]
		c.q.p.CFrame, c.t, c.d, c.r = CFrame.new(f.c2 + HAUT * 0.06), C.BULLE[2], 0.26, 0.30 * f.ronds[#f.ronds].r
		emettre(f.ePop, 4)
	end
	if not f.son and t >= C.JAILLIT - 0.05 and unique(f, "secours", 1) then B.jouer(O.PSE.WHOOSH, 0.45 * f.volume, 0.7, 1.2, f.dossier) end
end
local function maj(f, t, dt) O.image(f, dessiner, t, dt) end

---------------------------------------------------------------------------
-- DÉMARRAGE
---------------------------------------------------------------------------
local function preparerEau(f)
	local D = f.dossier
	local y = HAUT * 0.03
	f.ronds = { { q = plaque(f, f.c1 + y, "eau", EAU), r = f.r, T = f.vertical and { C.ROND_1[1], C.ROND_1[2], C.ROND_2[3], C.ROND_2[4] } or C.ROND_1, coup = C.JAILLIT } }
	if not f.vertical then f.ronds[2] = { q = plaque(f, f.c2 + y, "eau", EAU), r = f.r, T = C.ROND_2, coup = C.PLONGE } end
	f.cercles = {}
	for i, c in ipairs(C.CERCLES) do
		if f.lod >= 0.9 or i % 3 ~= 2 then
			table.insert(f.cercles, { q = plaque(f, (c[1] == 1 and f.c1 or f.c2) + HAUT * (0.05 + 0.006 * i), "cercle", EAU_CLAIRE), t = c[2], d = c[3], r = math.min(f.r * 1.12, c[1] == 1 and f.cote_1 or f.cote_2) })
		end
	end
	local k = f.k
	local clair = ColorSequence.new(EAU_CLAIRE)
	-- les gouttes partent en couronne du bord du trou qu'il fait dans l'eau, la pointe vers l'arrière
	local function couronne(c, force, vie)
		local h = O.hote(CFrame.new(c + HAUT * 0.15), Vector3.new(2.6 * k, 0.1, 2.6 * k), D)
		return O.emetteur(h, {
			Texture = image("goutte"), Color = clair, LightEmission = 0, LightInfluence = 0.6, Shape = Enum.ParticleEmitterShape.Cylinder,
			ShapeStyle = Enum.ParticleEmitterShapeStyle.Surface, ShapeInOut = Enum.ParticleEmitterShapeInOut.Outward, EmissionDirection = Enum.NormalId.Top,
			Orientation = Enum.ParticleOrientation.VelocityParallel, Speed = nombre(force * 0.75, force), SpreadAngle = Vector2.new(17, 17), Acceleration = Vector3.new(0, -52, 0),
			Lifetime = nombre(vie * 0.8, vie), Size = suite(0, 1.05 * k, 0.6, 0.92 * k, 1, 0.35 * k), Transparency = suite(0, 0.05, 0.8, 0.10, 1, 1),
		}), h
	end
	local monte = math.clamp(f.plafond / 7, 0.5, 1) * (0.5 + 0.5 * k)
	local h1, h2
	f.eau1, h1 = couronne(f.c1, 12 * monte, 0.38)
	f.eau2, h2 = couronne(f.c2, 15 * monte, 0.36)
	if f.lod >= 0.7 then
		local a = Instance.new("Attachment")
		a.Parent = h2
		f.eBulle = O.emetteur(a, {
			Texture = image("bulle"), Color = clair, LightEmission = 0.1, LightInfluence = 0.5, EmissionDirection = Enum.NormalId.Top, Speed = nombre(4.2, 4.2), SpreadAngle = Vector2.zero,
			Lifetime = nombre(0.20, 0.20), Size = suite(0, 0.45 * k, 0.5, 1.45 * k, 0.9, 1.7 * k, 1, 2.1 * k), Transparency = suite(0, 0.05, 0.9, 0.05, 1, 0.75), ZOffset = 0.3,
		})
		local b = Instance.new("Attachment")
		b.Position = HAUT * 0.7
		b.Parent = h2
		f.ePop = O.emetteur(b, {
			Texture = image("goutte"), Color = clair, LightEmission = 0, LightInfluence = 0.6, EmissionDirection = Enum.NormalId.Top, Orientation = Enum.ParticleOrientation.VelocityParallel,
			Speed = nombre(4, 6), SpreadAngle = Vector2.new(70, 70), Acceleration = Vector3.new(0, -30, 0), Lifetime = nombre(0.18, 0.24), Size = suite(0, 0.55 * k, 1, 0.22 * k), Transparency = suite(0, 0.05, 1, 0.6),
		})
	end
	if f.lod >= 0.9 and IMAGES.clac ~= AUCUNE then
		f.aClac = Instance.new("Attachment")
		f.aClac.Parent = h1
		f.eClac = O.emetteur(f.aClac, {
			Texture = IMAGES.clac, Color = ColorSequence.new(CREME), LightEmission = 0.2, LightInfluence = 0.3, EmissionDirection = Enum.NormalId.Front, Speed = nombre(f.vertical and 3 or 17 * k, f.vertical and 3 or 17 * k), SpreadAngle = Vector2.zero, Lifetime = nombre(0.15, 0.15), ZOffset = 1.5,
			Size = suite(0, 2.6 * k, 1, 5.0 * k), Transparency = suite(0, 0, 0.6, 0.05, 1, 1),
		})
	end
	O.retenir(f)
end

local function preparer(f, posTueur)
	f.maj = maj
	f.cam = workspace.CurrentCamera.CFrame.Position
	f.ventre, f.gorge, f.sensClac, f.agite = f.centre, f.centre, HAUT, 0
	f.tueur = typeof(posTueur) == "Vector3" and posTueur or f.centre - f.away * 20
	f.chantier, f.fait, f.leurre, f.tete = {}, 0, {}, 0
	f.squelette = squelette(f)

	-- LA SURFACE : le sol ; loin du sol (ou sans sol), les ronds flottent sous ses pieds
	local sol = workspace:Raycast(f.centre, Vector3.new(0, -14, 0), f.params)
	f.flottant = sol == nil or f.bas - sol.Position.Y > 3.2
	f.ySurface = f.flottant and f.bas - 0.5 or sol.Position.Y
	f.creux = not f.flottant and O.creux(f, Vector3.new(f.centre.X, f.ySurface, f.centre.Z)) or false
	f.rogne = f.flottant or f.creux ~= false
	f.plafond = f.centre.Y - f.ySurface + O.plafond(f, f.centre, 14)

	-- LA TAILLE : un peu plus petit quand le tueur est tout près, et sous un plafond bas
	local ecart = ((f.tueur - f.centre) * Vector3.new(1, 0, 1)).Magnitude
	f.kMax = math.min(PRES[3] + (TAILLE[1] - PRES[3]) * seg(ecart, PRES[1], PRES[2]), (f.plafond - 3.7) / DOS)

	-- LA VOIE. (équité) un mur entre cet écran et elle : il ne file pas au coin du mur, il reste à sa place à elle
	local enVue = (f.cam - f.tueur).Magnitude < 8 or O.libre(f, f.cam, f.centre) or O.libre(f, f.cam, Vector3.new(f.centre.X, f.haut - 0.6, f.centre.Z))
	local v = enVue and f.kMax >= TAILLE[2] and choisirVoie(f)
	if v then
		f.k, f.r, f.sens, f.R, f.cotes, f.cote_1, f.cote_2 = v.k, v.r, v.sens, v.R, v.cote, v.cote_1, v.cote_2
		f.c1, f.c2 = Vector3.new(v.c1.X, v.y1, v.c1.Z), Vector3.new(v.c2.X, v.y2, v.c2.Z)
		tendre(f, v)
		f.coule = C.COULE + 0.03
		f.milieu = f.courbe(f.sVictime) - HAUT * (0.35 * f.k)
		f.milieu = f.milieu + HAUT * math.max(0, math.min(f.ySurface + 2.5, f.centre.Y) - f.milieu.Y) -- (plafond bas : ses pieds ne passent pas sous le sol)
	else
		f.vertical = true
		local c, r = O.placerCercle(f, f.centre, 2.6, 0.8)
		f.r, f.cotes, f.cote_1, f.cote_2 = r, r, r, r
		f.k = math.clamp(math.min(f.kMax, 0.80, r / 2.12, (f.plafond - 1.2) / 4.4), 0.45, 0.80) -- (sa section, dorsale comprise : 4,24 studs à la taille 1)
		f.c1 = Vector3.new(c.X, f.ySurface, c.Z)
		f.c2 = f.c1
		f.sens = -f.cote
		f.R = f.sens:Cross(HAUT)
		dresser(f)
		f.coule = 1.25
		f.milieu = f.c1 + HAUT * f.gueule
	end
	preparerTemps(f.temps)
	f.gonfle = f.vertical and seg(f.cotes, 2.15 * f.k, 3.1 * f.k) or 1 -- (dans un placard, les bosses n'ont pas la place)
	f.aile = seg(f.cotes, 2.7 * f.k, 3.5 * f.k) -- (près d'un mur, ses nageoires restent couchées)
	f.penche = f.R:Dot(f.away) > 0 and 1 or -1

	-- près d'un mur, ses bras s'écartent moins ; elle tourne la tête vers le rond
	local cote = 4
	for i = 0, 7 do cote = math.min(cote, rayon(f, f.centre, Vector3.new(cos(i * PI / 4), 0, sin(i * PI / 4)), 4)) end
	f.ecarte, f.bras = seg(cote, 1.7, 2.6), seg(cote, 2.3, 3.0)
	f.leve = seg(f.plafond, 6.5, 9)
	local g = f.squelette.torse.w0:VectorToObjectSpace(f.vertical and -f.away or -f.sens)
	f.regard = math.clamp(math.atan2(-g.X, -g.Z), -1.15, 1.15)

	local cou, zero = Vector3.new(0, 0, COU), Vector3.zero
	commander(f, "Ombre", zero, EAU_SOMBRE)
	commander(f, "Leurre_Tete", cou)
	commander(f, "Leurre_Machoire", P.Machoire)
	commander(f, "Leurre_Avant", cou)
	commander(f, "Leurre_Arriere", Vector3.new(0, 0, JOINT))
	commander(f, "Leurre_Queue", Vector3.new(0, 0, QUEUE))
	for _, c in ipairs({ "G", "D" }) do
		commander(f, "Leurre_Oeil_" .. c, P["Oeil_" .. c])
		commander(f, "Leurre_Nageoire_" .. c, P["Nageoire_" .. c])
	end
	if f.lod >= 0.7 then
		commander(f, "Leurre_Bosse_1", cou)
		commander(f, "Leurre_Bosse_2", cou)
	end
	preparerEau(f)
end

function M.demarrer(modele, impact, posTueur, serie, dossierParent, charge)
	if not charger() then return nil end
	serie = math.max(1, math.floor(tonumber(serie) or 1))
	local f = O.finisher("FinisherSheriffBigCatch", C, modele, impact, posTueur, serie, dossierParent, charge)
	if not f then return nil end
	local ok, err = pcall(preparer, f, posTueur)
	if not ok then -- (rien ne reste derrière ; Finishers fait disparaître le corps à M.eclat)
		f.dossier:Destroy()
		error(err, 0)
	end
	jouerSon(f, 0)
	return f
end

return M
