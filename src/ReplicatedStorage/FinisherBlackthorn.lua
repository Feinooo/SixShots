--[[
	SIX SHOTS — « PLANTED », LE FINISHER DU COUTEAU BLACKTHORN (EPIC, 2027-01-02). ModuleScript « FinisherBlackthorn » dans ReplicatedStorage,
	lancé par Finishers via le registre Couteaux (nom « CouteauBlackthorn »). Objets : ReplicatedStorage.BlackthornEffets (docs/skins_v3/finishers/
	planted/objets.py). Moments : docs/skins_v3/DIRECTION_ARTISTIQUE.md §2, le son KT_Finisher est calé dessus (fiche.json, « instants »).
	  IL TOMBE DU CIEL (1,50 s). 0,00 une ombre grandit derrière elle, elle lève la tête. 0,22 BAM : un Bowie géant se plante dans le sol, juste
	  derrière elle ; les dalles sautent, le souffle la soulève et la fait tourner, bras et jambes en étoile. 0,40 elle disparaît dans un nuage de
	  poussière et de copeaux. Le couteau vibre (une note d'acier qui bat), un reflet court sur son fil. 1,04 à 1,42 il s'enfonce et s'efface.
	Un seul finisher (EPIC). Il tombe DERRIÈRE elle : elle n'est ni touchée, ni coupée, ni percée, ni écrasée ; c'est le sol qui la fait sauter.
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
local SON = { normal = "rbxassetid://112958649108831" } -- KT_Finisher.wav (à 0 : des bruits du jeu, aux mêmes moments)
local VOLUME = 1.00
local IMAGES = { -- (toutes déjà en ligne : rien à envoyer)
	poussiere = "rbxassetid://124907795471858", -- LT_Bouffee.png : un petit nuage rond
	eclat = "rbxassetid://112009485306965",     -- SB_Eclat.png : le reflet d'une arête d'acier
}
local C = {
	FIN = 1.50, ECLAT = 0.40,
	CHUTE = { 0.00, 0.22 }, IMPACT = 0.22, NUAGE = 0.33, BAT = 0.26, REFLET = { 0.58, 0.70 }, PART = { 1.04, 1.42 }, FOND = { 1.28, 1.42 },
}
M.SERIE_SPECIAL = nil -- (EPIC : une seule version)
M.NORMAL, M.IMAGES = C, IMAGES
function M.eclat() return C.ECLAT end

local PRES = { 5, 12, 0.90, 1.16 } -- tueur à moins de 5 studs (c'est un couteau : presque toujours) : l'échelle 0,90 ; à 12 studs et plus : 1,16 (7 studs hors du sol)
local ELOIGNE = 5.2               -- (studs) ... et jamais plus près du tueur que ça, s'il y a la place derrière elle
local DERRIERE = 1.55             -- (studs) il se plante à cette distance derrière elle
local K_MIN = 0.42                -- plus petit que ça, il ne se joue pas : elle part dans la poussière, au même moment
local CHUTE = 13                  -- (studs) d'où il tombe, moins s'il y a un plafond
local CACHEE = { 0.72, 1.2 }      -- un écran qui ne la voit pas (un mur entre eux) : taille et hauteur de chute au plus, rien ne dépasse du mur
local LACET, PENCHE, RECUL = 0.26, -0.15, 0.07 -- (rad) planté de biais : on voit l'épaisseur de la lame ; le manche penche à droite et vers le fond
local TREMBLE = { 0.155, 69, 3.6 } -- la note : amplitude (rad), pulsation, amorti
local SAUT = 2.5                  -- (studs) de combien le souffle la soulève
local TOUR = 5.0                  -- (rad) de combien elle tourne avant le nuage
local ECART = 1.7                 -- (studs) ... et de combien il la pousse à gauche : la lame plantée se voit tout de suite
local OPACITE = { derriere = 0.62, pres = 0.6 } -- transparence devant un adversaire, et tout contre l'oeil

-- MATIÈRES, posées par le code (à juger dans le jeu : Metal noircit vite, SmoothPlastic garde la teinte)
local MAT = { Lame = { "SmoothPlastic", 0.10 }, Biseau = { "Metal", 0.10 }, Garde = { "SmoothPlastic", 0.04 }, Manche = { "SmoothPlastic", 0 }, Boulons = { "Metal", 0.06 } }

-- les teintes repères (la liste et leur rôle : NOTES.md). Les sommets sont peints en gris : ces teintes sont celles des arêtes, les creux sont plus sombres
local NOIRCI = Color3.fromRGB(104, 108, 112)    -- l'acier noirci du plat
local ACIER = Color3.fromRGB(212, 216, 220)     -- le biseau, les dents, la marque, les copeaux
local GARDE = Color3.fromRGB(58, 60, 62)        -- la garde et le pommeau
local MICARTA = Color3.fromRGB(158, 166, 146)   -- les plaquettes vert-de-gris
local BOULON = Color3.fromRGB(150, 154, 158)    -- les boulons, la soie, le téton
local ECLAIR = Color3.fromRGB(236, 240, 244)    -- les reflets, le trait de la chute, la petite lumière
local SOL = Color3.fromRGB(152, 150, 148)       -- les éclats de sol, quand on ne peut pas lire la couleur du vrai
local POUSSIERE = Color3.fromRGB(206, 200, 188) -- la poussière (mêlée à la couleur du sol)
local FENTE = GARDE:Lerp(Color3.new(0, 0, 0), 0.42) -- les fissures, l'ombre (tirée de la garde : huit teintes repères, pas une de plus)
local HAUT = Vector3.yAxis
local PI = math.pi

-- le modèle (forme.py), en studs ; repère de l'objet : la pointe en 0, Y = vers le manche, X = le fil (à la droite du tueur), l'avant (-Z) = loin du tueur
local TOTAL = 7.58                -- de la pointe au téton
local ENTERRE = 1.45              -- ce qui s'enfonce dans le sol
local HORS = TOTAL - ENTERRE
local PIVOT = Vector3.new(-0.10, 4.38, 0) -- le milieu de la garde : le manche y fouette un peu
local LARGE = 1.30                -- sa demi-largeur, aux quillons
local EPAIS = 0.46                -- sa demi-épaisseur, à la garde
local LAME_Z = 0.12               -- ... et à la lame

local AUCUNE = "rbxassetid://0"
local function image(nom) return IMAGES[nom] ~= AUCUNE and IMAGES[nom] or "rbxasset://textures/particles/smoke_main.dds" end
local B = O.banque("BlackthornFinisher", SON, {}, {})

-- objets d'effets (lus une seule fois)
local NOMS = { "Lame", "Biseau", "Garde", "Manche", "Boulons", "Fantome", "Dalle", "Caillou", "Fissure", "Ombre", "Copeau" }
local gab
local function charger()
	if not gab then
		local g = O.gabarits(ReplicatedStorage:FindFirstChild("BlackthornEffets"))
		for _, nom in ipairs(g and NOMS or {}) do
			if not g[nom] then return nil end -- (modèle pas encore arrivé en entier : ce kill se fera sans couteau géant)
		end
		gab = g
	end
	return gab
end
task.spawn(function()
	if ReplicatedStorage:WaitForChild("BlackthornEffets", 20) then
		pcall(O.precharger, ReplicatedStorage.BlackthornEffets, IMAGES)
		pcall(charger)
	end
end)

---------------------------------------------------------------------------
-- LA VICTIME : ses membres, posés un par un autour des articulations R15 (le squelette des autres finishers de bundle)
---------------------------------------------------------------------------
-- soufflée : bras et jambes en étoile (radians ; { à plat face au tueur, vers l'avant ou l'arrière })
local EN_VOL = {
	Waist = { 0, 0.18 }, Neck = { 0, 0.30 }, RightShoulder = { 2.15, 0 }, LeftShoulder = { -2.15, 0 }, RightElbow = { 0.35, 0 }, LeftElbow = { -0.35, 0 }, RightWrist = { 0, 0 }, LeftWrist = { 0, 0 },
	RightHip = { 0.62, 0 }, LeftHip = { -0.62, 0 }, RightKnee = { 0, -0.35 }, LeftKnee = { 0, -0.55 }, RightAnkle = { 0, 0 }, LeftAnkle = { 0, 0 },
}
-- ... et serrée entre des murs : les bras montent devant elle, au lieu de passer par l'horizontale
local SERREE = {
	Waist = { 0, -0.10 }, Neck = { 0, 0.30 }, RightShoulder = { 0.10, 1.75 }, LeftShoulder = { -0.10, 1.75 }, RightElbow = { 0, 0.4 }, LeftElbow = { 0, 0.4 }, RightWrist = { 0, 0 }, LeftWrist = { 0, 0 },
	RightHip = { 0.08, 0.35 }, LeftHip = { -0.08, -0.25 }, RightKnee = { 0, -0.7 }, LeftKnee = { 0, -0.5 }, RightAnkle = { 0, 0 }, LeftAnkle = { 0, 0 },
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
			if d:IsA("Motor6D") and EN_VOL[d.Name] and parPiece[d.Part0] and parPiece[d.Part1] then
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
				local b = EN_VOL[j.nom] or { 0, 0 }
				autre.but = CFrame.Angles(b[2], 0, b[1])
				b = SERREE[j.nom] or { 0, 0 }
				autre.serre = CFrame.Angles(b[2], 0, b[1])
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
-- pose tout le corps (e.w) : sa racine, à quel point elle est en étoile (0 à 1), et de combien ses bras s'ouvrent (1 : en grand ; un mur : moins)
local function articuler(f, racine, v)
	for _, e in ipairs(f.squelette.ordre) do
		if not e.parent then
			e.w = racine
		elseif e.c0 then
			e.w = e.parent.w * e.c0 * (v <= 0 and e.T0 or e.T0:Lerp(f.serree and e.serre or e.but, v)) * e.c1inv
		else
			e.w = e.parent.w * e.rel
		end
	end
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
-- LE COUTEAU : des fonctions du temps seul
---------------------------------------------------------------------------
-- la note : elle bat (toutes les C.BAT secondes) et s'éteint ; renvoie l'angle, et son amplitude du moment (pour les fantômes)
local function note(f, t)
	local x = t - C.IMPACT
	if x <= 0 then return 0, 0 end
	local a = TREMBLE[1] * f.tremble * math.exp(-x * TREMBLE[3]) * (0.72 + 0.28 * math.cos(2 * PI * x / C.BAT)) * (1 - seg(t, C.PART[1] - 0.05, C.PART[1] + 0.05))
	return a * math.sin(x * TREMBLE[2]), a
end
-- de combien il est au-dessus de sa place (chute), ou en dessous (quand il part)
local function hauteur(f, t)
	if t < C.IMPACT then return f.chute * (1 - seg(t, C.CHUTE[1], C.CHUTE[2]) ^ 1.75) end
	local x = t - C.IMPACT
	local y = -0.22 * f.k * math.sin(math.min(x / 0.05, PI)) * f.fondLibre -- (il s'enfonce un rien de trop, et remonte)
	local u = seg(t, C.PART[1], C.PART[2])
	return y + 0.14 * f.k * O.cloche(u, 0, 0.30) - f.descente * seg(u, 0.16, 1) ^ 1.9
end
-- le repère de la pointe, à une rotation près autour de l'entrée dans le sol
local function couteau(f, t, a)
	return f.place * CFrame.Angles(0, 0, a) * CFrame.new(0, hauteur(f, t) - f.enterre, 0)
end

---------------------------------------------------------------------------
-- LE TRAIT DE LA CHUTE : un Beam droit, derrière le couteau
---------------------------------------------------------------------------
local function trait(f, couleur, emission, influence, large, z)
	local b = Instance.new("Beam")
	local a0, a1 = Instance.new("Attachment"), Instance.new("Attachment")
	a0.Parent, a1.Parent = f.hA, f.hA
	b.Attachment0, b.Attachment1 = a0, a1
	b.FaceCamera, b.Segments = true, 2
	b.Color = ColorSequence.new(couleur)
	b.LightEmission, b.LightInfluence, b.ZOffset = emission, influence, z
	b.Width0, b.Width1 = large, large * 0.35
	b.Enabled = false
	b.Parent = f.hA
	return { b = b, a0 = a0, a1 = a1, lus = false }
end
local function tendre(f, r, p0, p1, o)
	local actif = o > 0.02 and (p1 - p0).Magnitude > 0.1
	if r.lus ~= actif then
		r.lus = actif
		r.b.Enabled = actif
	end
	if not actif then return end
	local c = f.hA.Position
	r.a0.CFrame, r.a1.CFrame = CFrame.new(p0 - c), CFrame.new(p1 - c)
	r.b.Transparency = NumberSequence.new(1 - o, 1)
end

---------------------------------------------------------------------------
-- ÉQUITÉ
---------------------------------------------------------------------------
-- un adversaire que cet écran verrait, sans le couteau, est-il derrière lui ?
local function plein(f, t, dt)
	local milieu = f.place * Vector3.new(0, HORS * 0.5 * f.k, 0)
	if t >= (f.verif or 0) then
		f.verif = t + 1 / 15
		local axe = (milieu - f.cam) * Vector3.new(1, 0, 1)
		if axe.Magnitude > 0.5 and O.adversaireDerriere(f, function(p)
			local d = p - f.cam
			if d:Dot(axe) <= axe:Dot(axe) then return false end
			local q = f.place:PointToObjectSpace(f.cam + d * (axe:Dot(axe) / d:Dot(axe)))
			return math.abs(q.X) < 1.0 * f.k + 0.7 and q.Y > -1 and q.Y < HORS * f.k + math.max(hauteur(f, t), 0) + 0.6
		end) then f.libreA = t + 0.25 end
	end
	local but = t < (f.libreA or 0) and 1 or 0
	f.fantome = but > f.fantome and math.min(f.fantome + dt / 0.09, 1) or math.max(f.fantome - dt / 0.20, but)
	return (1 - OPACITE.derriere * f.fantome) * (1 - OPACITE.pres * (1 - seg(((milieu - f.cam) * Vector3.new(1, 0, 1)).Magnitude, 1.4, 2.8)))
end

---------------------------------------------------------------------------
-- LE DESSIN
---------------------------------------------------------------------------
local SECOURS = { -- (tant que KT_Finisher n'est pas en ligne) moment, bruit, volume, hauteur
	{ 0.02, "WHOOSH", 0.55, 1.10 }, { 0.22, "CLUNK", 1.00, 0.62 }, { 0.22, "CLAC", 0.60, 0.70 }, { 0.25, "WHOOSH", 0.40, 0.80 }, { 0.40, "WHOOSH", 0.45, 1.50 },
	{ 0.58, "CLIC", 0.30, 1.70 }, { 1.10, "WHOOSH", 0.35, 0.75 }, { 1.38, "CLUNK", 0.35, 0.90 },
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

-- où est son centre, et comment elle tourne
local function vol(f, t)
	local u = seg(t, C.IMPACT, C.ECLAT + 0.03)
	local w = seg(t, C.IMPACT + 0.03, C.ECLAT + 0.03) -- (elle quitte le sol, puis elle tourne)
	return f.saut * out3(u), TOUR * f.roue * (0.65 * w + 0.35 * out3(w)), 2.4 * (1 - f.roue) * f.pivot * u
end
local function ou(f, t) return f.centre + HAUT * vol(f, t) - f.cote * f.ecart * out3(seg(t, C.IMPACT, C.ECLAT + 0.03)) end
local function dessinerVictime(f, t)
	if t >= C.ECLAT then effacer(f) return end
	local S = f.squelette
	-- elle sent venir quelque chose (0,04 à 0,20), puis le sol saute
	local v = 0.30 * f.debout * doux(seg(t, 0.03, 0.18)) + (1 - 0.30 * f.debout) * out3(seg(t, C.IMPACT, C.IMPACT + 0.10))
	local _, roule, vrille = vol(f, t)
	local p = ou(f, t)
	local c = CFrame.new(p) * f.axes
	local r = c * CFrame.Angles(0, vrille, 0) * CFrame.Angles(0, 0, roule) * c:Inverse() * (S.racine.w0 + (p - f.centre))
	articuler(f, r, v * f.etoile)
	local k = seg(t, C.ECLAT - 0.045, C.ECLAT - 0.005)
	for _, e in ipairs(S.ordre) do
		if e.p.Parent then
			table.insert(f.bulkP, e.p)
			table.insert(f.bulkC, e.w)
			opacite(e, k)
		end
	end
end

local function dessiner(f, t, dt)
	f.cam = workspace.CurrentCamera.CFrame.Position
	jouerSon(f, t)
	dessinerVictime(f, t)
	-- LE NUAGE OÙ ELLE DISPARAÎT
	if t >= C.NUAGE and unique(f, "nuage", 1) then
		f.hN.CFrame = CFrame.new(ou(f, C.NUAGE + 0.02) + f.devant) * f.axes
		emettre(f.eNuage, 7 * f.lod)
	end
	if t >= C.ECLAT - 0.01 and unique(f, "pouf", 1) then
		f.hN.CFrame = CFrame.new(ou(f, C.ECLAT) + f.devant) * f.axes
		emettre(f.eNuage, 5 * f.lod)
		emettre(f.ePaillettes, 9 * f.lod)
	end
	for _, e in ipairs(f.copeaux) do
		local x = t - (C.ECLAT - 0.03)
		local s = f.kCopeau * math.min(seg(x, 0, 0.05), 1 - seg(x, e.vie - 0.16, e.vie))
		if x > 0 and s > 0.01 then
			local q = e.p + e.v * (1 - math.exp(-2.6 * x)) / 2.6 - HAUT * 11 * x * x
			q = Vector3.new(q.X, math.max(q.Y, f.ySol + 0.35), q.Z)
			O.voir(e.o, OPACITE.pres * (1 - seg((q - f.cam).Magnitude, 1.5, 3)))
			O.pose(f, e.o, CFrame.new(q) * CFrame.Angles(e.r.X * x, e.r.Y * x, e.r.Z + 3 * x), s)
		else
			O.voir(e.o, 1)
		end
	end
	if f.bouche then return end -- (pas la place d'un couteau géant : elle part dans la poussière, au même moment)

	local k = f.k
	local op = plein(f, t, dt)
	local reste = 1 - seg(t, C.FOND[1], C.FOND[2])
	local tr = math.clamp(1 - op * seg(t, 0.00, 0.04) * reste, 0, 1)
	local a, force = note(f, t)

	-- L'OMBRE, puis LE COUTEAU
	if t < C.IMPACT + 0.05 then
		local u = seg(t, 0, C.IMPACT)
		O.voir(f.ombre, 1 - 0.50 * u * (1 - seg(t, C.IMPACT, C.IMPACT + 0.05)))
		O.pose(f, f.ombre, f.sol * CFrame.new(0, 0.03, 0), (1.7 - 0.9 * u) * k * f.aise)
	else
		O.voir(f.ombre, 1)
	end
	local K = couteau(f, t, a)
	local G = K * CFrame.new(PIVOT * k) * CFrame.Angles(0, 0, 0.30 * a * math.cos((t - C.IMPACT) * 23)) * CFrame.new(-PIVOT * k)
	for _, e in ipairs(f.lame) do O.pose(f, e, K, k) end
	for _, e in ipairs(f.poignee) do O.pose(f, e, G, k) end
	if math.abs(tr - f.tr) > 0.004 or (tr == 1 or tr == 0) and tr ~= f.tr then
		f.tr = tr
		for _, e in ipairs(f.lame) do O.voir(e, tr) end
		for _, e in ipairs(f.poignee) do O.voir(e, tr) end
	end
	-- LES FANTÔMES : les deux bouts de la vibration
	local o = 0.34 * op * seg(force, 0.020, 0.10)
	for i, e in ipairs(f.fantomes) do
		O.voir(e, 1 - o)
		if o > 0 then O.pose(f, e, couteau(f, t, i == 1 and force or -force) * CFrame.new(0, 0, -0.02), k) end
	end
	-- LE TRAIT DE LA CHUTE
	local haut = couteau(f, t, 0) * Vector3.new(-0.2 * k, 7.0 * k, 0)
	local loin = couteau(f, math.max(t - 0.10, 0), 0) * Vector3.new(-0.2 * k, 7.0 * k, 0)
	local x = op * seg(t, 0.02, 0.08) * (1 - seg(t, C.IMPACT, C.IMPACT + 0.10))
	if t > C.IMPACT then loin = f.place * Vector3.new(-0.2 * k, 5.5 * k + f.chute * 0.7 * (1 - seg(t, C.IMPACT, C.IMPACT + 0.10)), 0) end
	tendre(f, f.fil, haut, loin, x * 0.9)
	tendre(f, f.voileFil, haut, loin, x * 0.35)

	-- LE SOL QUI ÉCLATE
	if t >= C.IMPACT then
		if unique(f, "bam", 1) then
			emettre(f.eGauche, 5 * f.lod)
			emettre(f.eDroite, 5 * f.lod)
			emettre(f.eColonne, 4 * f.lod)
			emettre(f.eEtincelles, 8 * f.lod)
		end
		local d = t - C.IMPACT
		local fin = 1 - seg(t, 1.14, 1.34)
		O.voir(f.fissure, 1 - 0.85 * fin)
		O.pose(f, f.fissure, f.sol * CFrame.new(0, 0.025, 0), (0.25 + 0.75 * out3(seg(d, 0, 0.07))) * (0.55 + 0.45 * fin) * f.rayon)
		for _, e in ipairs(f.dalles) do
			local u = outBack(seg(d, e.a, e.a + 0.11), 2.6) * (1 - doux(seg(t, 1.06 + e.a, 1.30 + e.a)))
			local s = e.k * (0.6 + 0.4 * seg(d, 0, 0.05)) * (1 - 0.5 * seg(t, 1.20, 1.36))
			-- (elle se soulève du côté de la lame, et tressaute avec la note)
			O.voir(e.o, seg(t, 1.22, 1.36))
			O.pose(f, e.o, f.sol * CFrame.Angles(0, e.angle, 0) * CFrame.new(e.r + 0.45 * s, -0.10 + 0.13 * u, 0) * CFrame.Angles(0, e.biais, -(e.pente + 0.25 * force) * u) * CFrame.new(-0.0, 0.12 * u, 0), s)
		end
		for _, e in ipairs(f.cailloux) do
			local z = math.min(d, e.vol)
			local y = e.v.Y * z - 24 * z * z
			local s = e.k * (1 - seg(d, e.vol + 0.05, e.vol + 0.22))
			if s > 0.02 then
				O.voir(e.o, 0)
				O.pose(f, e.o, CFrame.new(e.p + Vector3.new(e.v.X * z, math.max(y, 0) + 0.10, e.v.Z * z)) * CFrame.Angles(e.r.X * z, e.r.Y * z, e.r.Z * z), s)
			else
				O.voir(e.o, 1)
			end
		end
	end
	-- LE REFLET : il court sur le fil, de la garde au sol
	for i = 0, 2 do
		local tt = C.REFLET[1] + i * (C.REFLET[2] - C.REFLET[1]) / 2
		if t >= tt and t < C.PART[1] and unique(f, "reflet" .. i, 1) then
			f.hE.CFrame = CFrame.new(K * (Vector3.new(({ 0.36, 0.42, 0.60 })[i + 1], ({ 3.6, 2.7, 1.9 })[i + 1], 0.25) * k))
			emettre(i == 2 and f.eReflet or f.ePetit, 1)
		end
	end
	if t >= C.PART[1] - 0.04 and unique(f, "part", 1) then emettre(f.eColonne, 2 * f.lod) end
	if t >= C.PART[2] - 0.15 and t < C.PART[2] - 0.10 and f.descente > HORS * k * 0.8 and unique(f, "bouchon", 1) then emettre(f.eBouchon, 3 * f.lod) end
	if f.lum then f.lum.Brightness = 1.1 * O.pic(t - C.IMPACT, 0.02, 0.20) + 0.5 * O.pic(t - C.REFLET[2], 0.03, 0.18) end
end
local function maj(f, t, dt) O.image(f, dessiner, t, dt) end

---------------------------------------------------------------------------
-- DÉMARRAGE
---------------------------------------------------------------------------
local function course(f, c, taille, d) -- (jusqu'où cette boîte peut glisser)
	local r = workspace:Blockcast(c, taille, d, f.params)
	return r and r.Distance or d.Magnitude
end
-- la couleur du vrai sol, pour que les éclats aient l'air d'en sortir (nil : une texture, on ne sait pas)
local function couleurDuSol(r)
	local ok, c = pcall(function()
		local p = r.Instance
		if not p then return nil end
		if p:IsA("Terrain") then return p:GetMaterialColor(r.Material) end
		if p:IsA("MeshPart") and (p.TextureID ~= "" or p:FindFirstChildWhichIsA("SurfaceAppearance")) then return nil end
		if p.Transparency > 0.5 or p:FindFirstChildWhichIsA("Texture") or p:FindFirstChildWhichIsA("Decal") then return nil end
		return p.Color
	end)
	return ok and c or nil
end

-- où il se plante : juste derrière elle si on peut, sinon de biais, sinon à côté ; et à quelle échelle
local function placer(f, posTueur)
	f.bouche = true
	local ecart = typeof(posTueur) == "Vector3" and ((posTueur - f.centre) * Vector3.new(1, 0, 1)).Magnitude or PRES[2]
	local kVoulu = PRES[3] + (PRES[4] - PRES[3]) * seg(ecart, PRES[1], PRES[2])
	local cachee = not O.libre(f, f.cam, f.centre)
	if cachee then kVoulu = math.min(kVoulu, CACHEE[1]) end
	local loin = DERRIERE + math.clamp(ELOIGNE - ecart - DERRIERE, 0, 1.6)
	local meilleur
	for i, a in ipairs({ 0, 0.55, -0.55, 1.05, -1.05, 1.57, -1.57 }) do
		if meilleur and meilleur.note >= kVoulu - 0.10 then break end
		local d = f.away * math.cos(a) + f.cote * math.sin(a)
		local sec = i > 5 and 1.95 or 1.02 -- (de côté, il y a ses bras)
		local libre = course(f, CFrame.new(f.centre + HAUT * 0.1), Vector3.new(0.3, math.max(2 * (f.centre.Y - f.ySol) - 0.9, 1), 0.3), d * (loin + 1.2))
		local D = math.min(i > 5 and math.max(loin, 2.1) or loin, libre - 0.20)
		if D >= sec then
			local p = f.centre + d * D
			local r = workspace:Raycast(p, Vector3.new(0, -14, 0), f.params)
			if r and math.abs(r.Position.Y - f.ySol) < 0.7 then
				local P = r.Position
				local creux = O.creux(f, P)
				local plafond = O.plafond(f, P + HAUT * 0.5, 22) + 0.5
				local axes = CFrame.fromMatrix(Vector3.zero, f.cote, HAUT, -f.away) * CFrame.Angles(0, LACET, 0)
				local k = math.min(kVoulu, (plafond - 0.6) / (HORS + 0.25))
				if k >= K_MIN then
					-- la place de chaque côté (les quillons), devant et derrière (la garde)
					local h = HORS * k
					local c = CFrame.new(P + HAUT * (0.15 + h / 2)) * axes
					local g, dr = course(f, c, Vector3.new(0.1, h, 0.3), axes.RightVector * -3), course(f, c, Vector3.new(0.1, h, 0.3), axes.RightVector * 3)
					local fond, devant = course(f, c, Vector3.new(0.4, h, 0.1), axes.LookVector * 3), course(f, c, Vector3.new(0.4, h, 0.1), axes.LookVector * -3)
					-- ... et là où le manche penche (à droite, au fond), jusqu'en haut de la chute
					local cHaut = CFrame.new(P + HAUT * (0.15 + math.min(HORS * k + CHUTE, plafond - 0.3) / 2)) * axes
					local hHaut = math.max(math.min(HORS * k + CHUTE, plafond - 0.3) - 0.3, 0.5)
					local loinCote, loinProf = course(f, cHaut, Vector3.new(0.1, hHaut, 0.3), axes.RightVector * 4), course(f, cHaut, Vector3.new(0.4, hHaut, 0.1), axes.LookVector * 3)
					k = math.min(k, math.min(g, dr) / (LARGE + 0.05), math.min(fond, devant) / (EPAIS + 0.05))
					local n = k * (1 - 0.10 * math.abs(a)) * (1 - 0.15 * seg(D, 1.5, 1.0))
					if k >= K_MIN and (not meilleur or n > meilleur.note + 0.02) then
						meilleur = { k = k, note = n, P = P, axes = axes, plafond = plafond, creux = creux, cote = math.min(g, dr), prof = math.min(fond, devant), loinCote = loinCote, loinProf = loinProf, r = r }
					end
				end
			end
		end
	end
	local Q = meilleur
	if not Q then return end
	f.bouche = false
	local k = Q.k
	f.k, f.sol = k, CFrame.new(Q.P) * Q.axes
	-- planté de biais, sans que le manche touche un mur
	local function pente(libre, demi, long, voulu) return math.min(voulu, math.asin(math.clamp((libre - demi * k - 0.05) / long, 0, 1))) end
	local z = pente(Q.cote, LARGE, HORS * k, math.abs(PENCHE) + TREMBLE[1])
	local colonne = HORS * k + (cachee and CACHEE[2] or CHUTE) -- (il tombe dans son axe : c'est la colonne entière qui doit passer)
	local penche = math.min(pente(Q.loinCote, LARGE, colonne, math.abs(PENCHE)), z * 0.5)
	f.place = f.sol * CFrame.Angles(-pente(Q.loinProf, EPAIS, colonne, RECUL), 0, penche * math.sign(PENCHE))
	f.tremble = math.clamp((z - penche) / TREMBLE[1], 0.12, 1)
	-- sous le sol : il s'enfonce, sauf s'il y a un étage vide dessous
	local epaisseur = Q.creux and math.max(Q.P.Y - Q.creux - 0.15, 0) or 60
	f.enterre = math.min(ENTERRE * k, epaisseur)
	f.fondLibre = epaisseur > ENTERRE * k + 0.3 and 1 or 0
	f.descente = math.clamp(epaisseur - f.enterre, 0, (HORS + 0.4) * k)
	f.chute = math.clamp(Q.plafond - HORS * k - (ENTERRE * k - f.enterre) - 0.35, 0.05, cachee and CACHEE[2] or CHUTE)
	f.rayon = math.min(1.75 * k, Q.cote + 0.3, Q.prof + 0.6)
	f.profondeur = Q.prof
	f.gauche, f.droite = course(f, f.sol * CFrame.new(0, 0.8, 0), Vector3.new(0.1, 0.8, 0.5), f.sol.RightVector * -6), course(f, f.sol * CFrame.new(0, 0.8, 0), Vector3.new(0.1, 0.8, 0.5), f.sol.RightVector * 6)
	f.aise = math.clamp(f.rayon / (1.5 * k), 0.3, 1)
	local c = couleurDuSol(Q.r)
	f.teinteSol = c or SOL
	f.P = Q.P
	f.cachee = cachee
end

local function preparer(f, modele, posTueur)
	f.maj = maj
	f.cam = workspace.CurrentCamera.CFrame.Position
	f.fantome, f.bruit, f.tr = 0, 1, 1
	local D = f.dossier
	f.creux = O.creux(f, Vector3.new(f.centre.X, f.ySol, f.centre.Z)) -- (un étage vide dessous : rien ne doit s'y voir)
	f.squelette = squelette(f)
	f.axes = CFrame.fromMatrix(Vector3.zero, f.cote, HAUT, -f.away)
	placer(f, posTueur)
	-- là où la lame du tueur passe (ArenaJeu cale sa coupe sur cet attribut) : la taille, un peu devant. Elle ne coupe rien
	pcall(function() modele:SetAttribute("CoupeCouteau", f.centre - f.away * 0.35) end)

	-- ELLE : de combien elle peut monter et tourner sans toucher un mur
	local demi = (f.haut - f.bas) / 2
	f.debout = seg(f.haut - f.bas, 3.4, 4.6) -- (en pleine glissade, elle ne se redresse pas avant le choc : ses pieds entreraient dans le sol)
	local plafond = O.plafond(f, f.centre, 12)
	local boite = Vector3.new(0.2, math.max(demi * 1.4, 1), 0.6)
	local g, d = course(f, CFrame.new(f.centre + HAUT * 0.4) * f.axes, boite, f.cote * -5), course(f, CFrame.new(f.centre + HAUT * 0.4) * f.axes, boite, f.cote * 5)
	local cote = math.min(g, d)
	local R = f.squelette.racine.w0
	local d1, d2 = (R.RightVector * Vector3.new(1, 0, 1)).Unit, (R.LookVector * Vector3.new(1, 0, 1)).Unit
	if d1 ~= d1 or d2 ~= d2 then d1, d2 = f.cote, -f.away end -- (couchée : pas de côté lisible)
	local bras = math.min(course(f, CFrame.new(f.centre + HAUT * 0.5), Vector3.one * 0.3, d1 * 4), course(f, CFrame.new(f.centre + HAUT * 0.5), Vector3.one * 0.3, d1 * -4))
	local face = course(f, CFrame.new(f.centre + HAUT * 0.5), Vector3.one * 0.3, d2 * 4)
	f.serree = bras < 3.1 or plafond < demi + 0.9 -- (bras en étoile : ils passent par l'horizontale, puis au-dessus de la tête)
	f.roue = cote >= demi + 0.75 and plafond >= demi + 1.0 and not f.serree and 1 or 0 -- (la roue, s'il y a la place ; sinon elle pivote debout)
	f.saut = math.clamp(plafond - demi - (f.roue == 1 and 0.75 or 0.35), 0, f.bouche and 1 or f.cachee and 0.8 or SAUT)
	local pres = 0.55 + 0.45 * seg(((typeof(posTueur) == "Vector3" and posTueur or f.cam) - f.centre).Magnitude, 3, 7) -- (tout près du tueur, elle sortirait de son écran)
	f.saut = f.saut * pres
	if f.saut < 1 then f.roue = 0 end -- (trop bas pour faire la roue : sa tête entrerait dans le sol)
	f.ecart = f.roue == 1 and math.clamp(g - demi - 0.6, 0, ECART) * pres or 0
	f.etoile = (not f.serree or face >= 2.6) and 1 or 0
	f.pivot = (f.roue == 1 or f.serree) and 0 or math.clamp((cote - 2.4) / 0.8, 0, 1)

	local function objet(nom, couleur, matiere, reflet)
		return O.cloner(gab, nom, D, { Color = couleur, Material = Enum.Material[matiere or "SmoothPlastic"], Reflectance = reflet or 0, Transparency = 1 })
	end
	-- LES COPEAUX : ils partent de là où elle était
	local k = f.k or 0.6
	local fond = course(f, CFrame.new(f.centre), Vector3.new(1, 2, 0.2), f.away * 5)
	local aise = math.clamp((math.min(cote, fond + 1.1) - 0.6) / 2.6, 0.2, 1)
	f.devant = f.away * -math.clamp(3.2 - fond, 0, 1.6) -- (un mur dans son dos : le nuage se fait devant elle)
	-- le tueur est tout contre elle : copeaux et nuage plus petits, et ils partent vers le fond (sinon ils lui bouchent l'écran)
	local loin = seg(((f.cam - f.centre) * Vector3.new(1, 0, 1)).Magnitude, 2.5, 6)
	local taille = aise * (0.5 + 0.5 * loin)
	local fuite = f.away * (1 - loin) * math.clamp(fond - 0.6, 0, 2.4) * 2.6
	f.copeaux, f.kCopeau = {}, 1.45 * (0.5 + 0.5 * loin)
	local la = ou(f, C.ECLAT)
	for i = 1, f.lod >= 0.8 and 5 or 3 do
		local a = 2 * PI * (i + 0.3) / 5
		local v = f.cote * math.cos(a) * 9 * aise + HAUT * (math.sin(a) * 6 + 5) * math.clamp(plafond / 8, 0.2, 1) - f.away * 1.5 * (i % 2) * aise * loin + fuite
		table.insert(f.copeaux, { o = objet("Copeau", i % 3 == 0 and MICARTA or ACIER, "SmoothPlastic", i % 3 == 0 and 0 or 0.12), p = la, v = v, r = Vector3.new(9 + i, 7 - 3 * i, i), vie = 0.52 + 0.05 * (i % 3) })
	end

	local teinte = POUSSIERE:Lerp(f.teinteSol or SOL, 0.35)
	if not f.bouche then
		-- LES PIÈCES DU COUTEAU
		local function acier(nom, couleur) return objet(nom, couleur, MAT[nom][1], MAT[nom][2]) end
		f.lame = { acier("Lame", NOIRCI), acier("Biseau", ACIER) }
		f.poignee = { acier("Garde", GARDE), acier("Manche", MICARTA), acier("Boulons", BOULON) }
		f.fantomes = f.lod >= 0.8 and { objet("Fantome", ACIER), objet("Fantome", ACIER) } or {}
		f.ombre, f.fissure = objet("Ombre", FENTE), objet("Fissure", FENTE)
		-- LES DALLES, en cercle autour de la lame ; aucune dans un mur, ni au-dessus du vide
		f.dalles, f.cailloux = {}, {}
		local n = f.lod >= 0.8 and 6 or 4
		for i = 1, n do
			local a = 2 * PI * (i + 0.25) / n
			local dir = (f.sol * CFrame.Angles(0, a, 0)).RightVector
			local s = k * (1.02 + 0.24 * math.sin(i * 2.4)) * (0.55 + 0.45 * f.aise)
			local r0 = (0.20 + 0.34 * math.abs(math.cos(a))) * k
			local q = f.P + dir * (r0 + s)
			local sol = workspace:Raycast(q + HAUT * 0.5, Vector3.new(0, -0.9, 0), f.params)
			if O.libre(f, f.P + HAUT * 0.4, q + dir * 0.15 + HAUT * 0.4) and sol and math.abs(sol.Position.Y - f.P.Y) < 0.12 then
				table.insert(f.dalles, { o = objet("Dalle", f.teinteSol), angle = a, r = r0, k = s, a = 0.012 * (i % 3), pente = 0.55 + 0.20 * (i % 2), biais = 0.25 * math.sin(i * 1.7) })
			end
		end
		for i = 1, f.lod >= 0.8 and 5 or 2 do
			local a = 2 * PI * (i * 0.382 + 0.07)
			local dir = f.cote * math.cos(a) + f.away * math.sin(a) * 0.7
			local portee = course(f, CFrame.new(f.P + HAUT * 1.2), Vector3.one * 0.3, dir.Unit * 4)
			local vy = math.min(10 + 3 * (i % 3), math.sqrt(96 * math.max(f.chute + HORS * k - 1.5, 0.3)))
			local volee = vy / 24
			table.insert(f.cailloux, { o = objet("Caillou", f.teinteSol), p = f.P, v = dir.Unit * math.min((4 + 1.5 * (i % 2)), math.max(portee - 0.5, 0.1) / volee) + HAUT * vy, vol = volee, k = (0.60 + 0.22 * (i % 3)) * k, r = Vector3.new(7 + i, 5, 9 - 2 * i) })
		end
		-- LE TRAIT DE LA CHUTE
		f.hA = O.hote(CFrame.new(f.P), nil, D)
		f.fil, f.voileFil = trait(f, ECLAIR, 0.45, 0.2, 0.30 * k, 0), trait(f, NOIRCI, 0.0, 0.7, 1.05 * k, -0.1)
	end

	-- LA POUSSIÈRE, LES ÉTINCELLES
	local function nuage(hote, direction, props)
		local p = { Texture = image("poussiere"), Color = ColorSequence.new(teinte), LightEmission = 0, LightInfluence = 0.8, Rotation = nombre(0, 360), RotSpeed = nombre(-60, 60), EmissionDirection = Enum.NormalId[direction], ZOffset = 0.2 }
		for c, v in pairs(props) do p[c] = v end
		return O.emetteur(hote, p)
	end
	f.hN = O.hote(CFrame.new(f.centre) * f.axes, Vector3.new(2.4, 2.4, 0.8) * aise, D)
	f.eNuage = nuage(f.hN, "Top", { Lifetime = nombre(0.17, 0.25), Speed = nombre(1.5 * aise, 5 * aise), SpreadAngle = Vector2.new(180, 180), Drag = 5, Size = suite(0, 1.3 * taille, 0.2, 2.4 * taille, 1, 2.8 * taille), Transparency = suite(0, 0.10, 0.30, 0.36, 0.6, 0.80, 1, 1) })
	f.ePaillettes = O.emetteur(f.hN, {
		Texture = image("eclat"), Color = ColorSequence.new(ECLAIR), LightEmission = 0.7, Lifetime = nombre(0.16, 0.34), Speed = nombre(4 * aise, 11 * aise), SpreadAngle = Vector2.new(180, 180),
		Drag = 4, Acceleration = Vector3.new(0, -14, 0), ZOffset = 0.5, Rotation = nombre(0, 90), Size = suite(0, 0.42, 1, 0.10), Transparency = suite(0, 0.05, 0.6, 0.2, 1, 1),
	})
	if not f.bouche then
		local s = k * math.min(f.aise, math.clamp((math.min(f.gauche, f.droite, f.profondeur) - 0.15) / (1.5 * k), 0.2, 1))
		local etale = math.clamp((math.min(f.gauche, f.droite, f.profondeur) - 1) / 3.5, 0, 1)
		f.hP = O.hote(f.sol * CFrame.new(0, 0.35, 0), Vector3.new(0.8 * s, 0.2, 0.8 * s), D)
		local rase = { Lifetime = nombre(0.28, 0.44), Speed = nombre(6 * s, 15 * s), SpreadAngle = Vector2.new(20, 20), Drag = 5, Acceleration = Vector3.new(0, 1.5, 0), Size = suite(0, 0.7 * s, 0.3, 1.5 * s, 1, 2.3 * s), Transparency = suite(0, 0.20, 0.35, 0.45, 1, 1) }
		local function rasante(cote, libre)
			local q = math.clamp((libre - 0.3) / 5.2, 0.10, 1)
			local p = {}
			for c, v in pairs(rase) do p[c] = v end
			p.Speed, p.Size = nombre(9 * s * q, 24 * s * q), suite(0, 1.3 * s * q, 0.2, 2.1 * s * q, 1, 2.8 * s * q)
			return nuage(f.hP, cote, p)
		end
		f.eGauche, f.eDroite = rasante("Left", f.gauche), rasante("Right", f.droite)
		f.eBouchon = nuage(f.hP, "Top", { Lifetime = nombre(0.12, 0.17), Speed = nombre(2 * s, 6 * s), SpreadAngle = Vector2.new(50, 50), Drag = 5, Size = suite(0, 0.6 * s, 0.3, 1.1 * s, 1, 1.5 * s), Transparency = suite(0, 0.30, 0.4, 0.5, 1, 1) })
		f.eColonne = nuage(f.hP, "Top", { Lifetime = nombre(0.18, 0.28), Speed = nombre(4 * s, 13 * s), SpreadAngle = Vector2.new(34, 34), Drag = 6, Size = suite(0, 1.0 * s, 0.25, 1.7 * s, 1, 2.3 * s), Transparency = suite(0, 0.20, 0.35, 0.55, 0.6, 0.82, 1, 1) })
		f.hE = O.hote(f.sol * CFrame.new(0, 0.3, 0), nil, D)
		f.eEtincelles = O.emetteur(f.hP, {
			Texture = image("eclat"), Color = ColorSequence.new(ECLAIR), LightEmission = 0.8, Lifetime = nombre(0.14, 0.30), Speed = nombre(7 * s, 17 * s), SpreadAngle = Vector2.new(15 + 50 * etale, 15 + 50 * etale), EmissionDirection = Enum.NormalId.Top,
			Drag = 3, Acceleration = Vector3.new(0, -30, 0), ZOffset = 0.5, Rotation = nombre(0, 90), Size = suite(0, 0.46, 1, 0.10), Transparency = suite(0, 0.05, 0.6, 0.2, 1, 1),
		})
		local function glint(taille, vie)
			return O.emetteur(f.hE, {
				Texture = image("eclat"), Color = ColorSequence.new(ECLAIR), LightEmission = 0.8, Lifetime = nombre(vie, vie), Speed = nombre(0, 0), ZOffset = 0.8, Rotation = nombre(8, 8), RotSpeed = nombre(60, 60),
				Size = suite(0, taille * 0.35, 0.25, taille, 1, taille * 0.15), Transparency = suite(0, 0.05, 0.4, 0.15, 1, 1),
			})
		end
		f.ePetit, f.eReflet = glint(1.7 * k, 0.12), glint(3.4 * k, 0.20)
		if f.lod >= 0.9 then
			f.hL = O.hote(f.sol * CFrame.new(0, 1.6, 0), nil, D)
			f.lum = O.lumiereFinisher(f, f.hL, ECLAIR, 11)
		end
	end
	O.retenir(f)
end

function M.demarrer(modele, impact, posTueur, serie, dossierParent, charge)
	if not charger() then return nil end
	serie = math.max(1, math.floor(tonumber(serie) or 1))
	local f = O.finisher("FinisherBlackthorn", C, modele, impact, posTueur, serie, dossierParent, charge)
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
