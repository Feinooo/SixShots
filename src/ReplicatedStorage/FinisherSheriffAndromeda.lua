--[[
	SIX SHOTS — LES DEUX FINISHERS DU SHERIFF ANDROMEDA (MYTHIC, 2027-01-02). ModuleScript « FinisherSheriffAndromeda » dans ReplicatedStorage.
	Objets : ReplicatedStorage.SheriffAndromedaEffets (docs/skins_v2/finishers/constellation/objets.py). Images : textures.py.
	Moments (docs/skins_v2/DIRECTION_ARTISTIQUE.md §2, les sons sont calés dessus) :
	  « CONSTELLATION » (1 à 4 kills, 1,80 s) : neuf étoiles s'allument sur les articulations de la victime, de proche en proche depuis l'impact, des
	    traits d'or les relient, son corps devient un morceau de nuit. 0,55 : il s'affine jusqu'à n'être plus que ses traits. Il reste sa constellation,
	    exacte, dans sa pose. 0,80 à 1,15 : elle salue de la main. 1,27 : elle s'étire, file au ciel en étoile filante et s'y allume (1,67).
	  « NEW PLANET » (5 kills et plus, 3,80 s) : elle se roule en boule ; quatorze plaques de roche se referment sur elle (0,50) : une planète de lave. Elle
	    refroidit : 1,00 la croûte ; 1,50 les océans montent dans un nuage de vapeur ; 1,65 l'herbe ; 2,00 les nuages. 2,10 : la voilà, minuscule, debout au
	    pôle. 2,30 : ding, un anneau d'or. 2,50 : une lune. 2,90 : la planète s'en va vers le ciel, elle fait signe ; 3,58 : une étoile.
	TOUT EST EN VOLUMES PEINTS, sans texture sur la planète : ce qui change est un RAYON (l'océan monte et noie les creux, les nuages percent), pas un fondu.
	ÉQUITÉ : la planète passe au-dessus des têtes ; si un adversaire visible est quand même derrière, elle et la nuit deviennent translucides.
	NEW PLANET sans la place (couloir, placard) : c'est CONSTELLATION. Tout est local, sans collision ni ombre, et disparaît à la fin. Chiffres : NOTES.md.
]]
local M = {}
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local Color3 = require(ReplicatedStorage:WaitForChild("CouleursSkins")).pour(script) -- couleurs à 10 Robux : voir CouleursSkins
local O = require(ReplicatedStorage:WaitForChild("OutilsPremium"))
local seg, out3, in2, doux, outBack, pic = O.seg, O.out3, O.in2, O.doux, O.outBack, O.pic
local nombre, suite, emettre, unique, hasard = O.nombre, O.suite, O.emettre, O.unique, O.hasard

---------------------------------------------------------------------------
-- RÉGLAGES
---------------------------------------------------------------------------
local SON = {
	normal = "rbxassetid://88767563487853",  -- SA_Finisher.wav (à 0 : des bruits du jeu, aux mêmes moments)
	special = "rbxassetid://136411773668346", -- SA_Finisher_Special.wav
}
local VOLUME = { normal = 1.1, special = 1.2 }
local IMAGES = {
	nuit = "rbxassetid://110960265873470",      -- CO_Nuit.png (à 0 : pas de nuit derrière la planète)
	semis = "rbxassetid://78744343355894",     -- CO_Semis.png
	nebuleuse = "rbxassetid://89095262496036", -- CO_Nebuleuse.png
	ombre = "rbxassetid://137225523875815",     -- CO_Ombre.png (à 0 : pas d'ombre de nuit le long des traits)
	trainee = "rbxassetid://92921026298786",   -- CO_Trainee.png (à 0 : l'étoile filante n'a que sa poudre)
	eclat = "rbxassetid://95372433741366",     -- CO_Eclat.png (à 0 : l'étincelle de Roblox)
	lueur = "rbxassetid://114174299957639",     -- CO_Lueur.png (à 0 : celle du Dawnlotus, déjà en ligne)
	bouffee = "rbxassetid://124907795471858", -- LT_Bouffee.png : la vapeur du couteau LAST TRAIN, déjà en ligne
}
M.SERIE_SPECIAL = 5
local N = {
	FIN = 1.80, ECLAT = 0.55, SON = "normal",
	TICS = { 0.02, 0.08, 0.14, 0.19, 0.24, 0.285, 0.33, 0.37, 0.41 }, -- les neuf étoiles
	FIL = 0.075,                 -- un trait file jusqu'à l'étoile suivante
	AFFINE = { 0.42, 0.55 },     -- le corps s'affine
	LEVE = { 0.62, 0.79 }, VISAGE = 0.66, SALUE = { 0.78, 1.18 }, TOUR = 0.20, -- la main : elle se lève, puis un aller-retour toutes les 0,20 s
	PLIE = { 1.15, 1.27 }, PART = 1.27, VOL = 0.40, BRILLE = 1.67,
}
local P = {
	special = true,
	FIN = 3.80, ECLAT = 0.50, SON = "special",
	MONTE = { 0.04, 0.62 }, ROULE = { 0.06, 0.46 }, PLAQUES = { 0.20, 0.50 }, VOLE = 0.24,
	LAVE = { 0.42, 0.50 }, NUIT = { 0.30, 0.85 }, CROUTE = { 0.86, 1.16 }, ROCHE = { 1.14, 1.34 }, OCEAN = { 1.34, 1.58 }, VERT = { 1.60, 1.94 },
	ARBRE = 1.84, NUAGES = { 1.92, 2.18 }, SORT = 2.06, POSE = 2.27, ANNEAU = { 2.27, 2.50 }, LUNE = 2.44, SIGNE = 2.48,
	PART = 2.90, VOL = 0.68, BRILLE = 3.58,
}
M.NORMAL, M.SPECIAL, M.IMAGES = N, P, IMAGES

local RAYON = { pres = 1.35, normal = 2.00, loin = 2.60, D = { 4, 14, 22, 40 } } -- rayon de la planète adulte selon la distance du tueur
local NAIT = 0.76               -- elle naît plus petite (3 studs de large à 14 studs), et grandit à chaque étape
local R_MIN = 0.72               -- plus petite : CONSTELLATION
local DESSUS = 5.4               -- (studs) hauteur du bas de la planète : au-dessus des têtes
local LARGE = 2.06               -- (x rayon) la place de l'anneau
local ECART_MAX = 3.0            -- (studs) de combien la planète s'écarte d'un mur
local RECULE = 5.5               -- (studs) et du tueur, s'il est tout près (il la voit sans lever la tête)
local MINI = 0.90                -- (x rayon) sa taille, debout sur sa planète
local LOIN, LOIN_MIN = 46, 24    -- (studs) où s'allume l'étoile, et le moins qu'il faut de ciel libre
local SITES = { { 31, -15 }, { 31, 15 }, { 38, -28 }, { 38, 28 }, { 25, 4 }, { 40, 0 } } -- (degrés vus du tueur) hauteur, côté
local OPACITE = { ombre = 0.78, nuit = 0.98, nebuleuse = 0.80, derriere = 0.80 } -- derriere : transparence de la planète devant un adversaire

-- les teintes repères (CouleursSkins les remplace pour une couleur à 10 Robux)
local CIEL = Color3.fromRGB(22, 26, 70)       -- la nuit : le corps, l'ombre des traits, le coin de ciel
local BRAS = Color3.fromRGB(96, 168, 226)     -- l'océan, la nébuleuse
local ROSE = Color3.fromRGB(232, 118, 150)    -- la nébuleuse
local NOYAU = Color3.fromRGB(255, 226, 178)   -- les étoiles
local OR = Color3.fromRGB(212, 162, 74)       -- l'anneau ; les traits (plus sombre : le néon éclaircit)
local OR_CLAIR = Color3.fromRGB(244, 206, 128) -- les étincelles, la traîne
local LAVE = Color3.fromRGB(196, 62, 12)      -- la lave, entre les plaques
local VERT = Color3.fromRGB(112, 190, 84)     -- l'herbe
-- (pas reteintées : la pierre, le sable et les nuages sont les mêmes pour toutes les couleurs)
local function fixe(r, g, b) return Color3.new(r / 255, g / 255, b / 255) end
local NOIR, BASALTE, CROUTE, SABLE, CREME, BLANC = fixe(0, 0, 0), fixe(64, 52, 58), fixe(160, 134, 132), fixe(226, 202, 150), fixe(236, 224, 204), fixe(255, 255, 255)
local TRAIT = OR:Lerp(NOIR, 0.18) -- (vu en jeu : à 0,30 le néon ressort orange, à 0,18 il est vraiment or)
local BRAISE = LAVE:Lerp(NOIR, 0.72)
local HAUT = Vector3.yAxis
local PI = math.pi

local AUCUNE = "rbxassetid://0"
local SECOURS = { eclat = "rbxasset://textures/particles/sparkles_main.dds", lueur = "rbxassetid://113374688455200" }
local function image(nom) return IMAGES[nom] ~= AUCUNE and IMAGES[nom] or SECOURS[nom] end
local B = O.banque("SheriffAndromedaFinisher", SON, {}, {})

-- objets d'effets (lus une seule fois)
local PLAQUES = 14
local NOMS = { "Lave", "Roche", "Ocean", "Vert", "Nuages", "Anneau_Or", "Lune", "Arbre", "Astre", "Trait", "Anneau_Tete", "Visage" }
for i = 1, PLAQUES do table.insert(NOMS, "Plaque_" .. i) end
local gab
local function charger()
	if not gab then
		local g = O.gabarits(ReplicatedStorage:FindFirstChild("SheriffAndromedaEffets"))
		for _, nom in ipairs(g and NOMS or {}) do
			if not g[nom] then return nil end -- (modèle pas encore arrivé en entier : le corps s'efface seulement)
		end
		gab = g
	end
	return gab
end
task.spawn(function()
	if ReplicatedStorage:WaitForChild("SheriffAndromedaEffets", 20) then
		local images = {}
		for nom in pairs(IMAGES) do table.insert(images, image(nom)) end
		pcall(O.precharger, ReplicatedStorage.SheriffAndromedaEffets, images)
		pcall(charger)
	end
end)

---------------------------------------------------------------------------
-- LES OBJETS
---------------------------------------------------------------------------
local function cloner(f, nom, couleur, neon)
	local e = O.cloner(gab, nom, f.dossier, { Color = couleur, Material = neon and Enum.Material.Neon or Enum.Material.SmoothPlastic, Transparency = 1 })
	e.tr = 1
	return e
end
local function voir(e, tr)
	if e and e.tr ~= tr then
		e.tr = tr
		e.p.Transparency = tr
	end
end
local function mettre(f, p, c)
	table.insert(f.bulkP, p)
	table.insert(f.bulkC, c)
end
-- k : l'échelle (la place dans l'objet et la taille) ; ks : la taille seule, si elle est différente. La taille n'est réécrite que si elle change
local function poser(f, e, cf, k, ks)
	ks = math.max(ks or k, 0.012)
	if e.ks == nil or math.abs(e.ks - ks) > 0.006 * ks then
		e.ks = ks
		local v = e.g.taille * ks
		e.p.Size = Vector3.new(math.max(v.X, 0.002), math.max(v.Y, 0.002), math.max(v.Z, 0.002))
	end
	mettre(f, e.p, cf * CFrame.new(e.g.rel.Position * k) * e.g.rel.Rotation)
end
-- étirée de (kx, ky, kz) dans le repère de l'objet
local function etirer(f, e, cf, k)
	if e.kv == nil or (e.kv - k).Magnitude > 0.004 then
		e.kv = k
		local s, t = e.g.rel:VectorToObjectSpace(k), e.g.taille
		e.p.Size = Vector3.new(math.max(t.X * math.abs(s.X), 0.002), math.max(t.Y * math.abs(s.Y), 0.002), math.max(t.Z * math.abs(s.Z), 0.002))
	end
	mettre(f, e.p, cf * CFrame.new(e.g.rel.Position * k) * e.g.rel.Rotation)
end
local function rayon(f, p, d, portee) -- la place libre depuis p, dans la direction d
	if portee < 0.02 then return portee end
	local r = workspace:Raycast(p, d * portee, f.params)
	return r and r.Distance or portee
end
-- une direction vers une autre, sans jamais passer par zéro
local function virer(a, b, u)
	if u <= 0 then return a elseif u >= 1 then return b end
	local v = a:Lerp(b, u)
	if v.Magnitude < 0.05 then v = v + HAUT * 0.1 end
	return v.Unit
end
-- une image tenue face à la caméra (un Beam entre deux repères) : tout ce qui est large et flou
local function voilage(f, nom, teinte, emission, z)
	if not image(nom) then return nil end
	local b = Instance.new("Beam")
	b.FaceCamera, b.Segments, b.CurveSize0, b.CurveSize1 = true, 1, 0, 0
	b.Texture, b.TextureMode, b.TextureLength, b.TextureSpeed = image(nom), Enum.TextureMode.Stretch, 1, 0
	b.Color, b.LightEmission, b.LightInfluence, b.ZOffset = ColorSequence.new(teinte), emission, 0, z or 0
	b.Transparency, b.Enabled = NumberSequence.new(1), false
	b.Parent = f.hote
	return { b = b, op = 0 }
end
local function repere(f, p)
	local a = Instance.new("Attachment")
	a.Position = f.hote.CFrame:PointToObjectSpace(p)
	a.Parent = f.hote
	return a
end
local function placerRepere(f, a, p) a.Position = f.hote.CFrame:PointToObjectSpace(p) end
local function opacite(q, op)
	if not q then return end
	op = math.floor(math.clamp(op, 0, 1) * 50 + 0.5) / 50
	if q.op == op then return end
	q.op = op
	q.b.Enabled = op > 0
	if op > 0 then q.b.Transparency = NumberSequence.new(1 - op) end
end
local function grain(parent, nom, props) -- une particule
	local p = {
		Texture = image(nom), Color = ColorSequence.new(NOYAU), LightEmission = 1, Lifetime = nombre(0.2, 0.3), Speed = nombre(0, 0), Rotation = nombre(0, 0), RotSpeed = nombre(0, 0),
	}
	for c, v in pairs(props) do p[c] = v end
	return O.emetteur(parent, p)
end

---------------------------------------------------------------------------
-- LE CIEL : où s'allume l'étoile (vu du tueur, rien devant)
---------------------------------------------------------------------------
-- le chemin : il part vers le haut, puis file vers l'étoile
local function chemin(f, u)
	local a, c, b = f.depart, f.virage, f.etoile
	return a:Lerp(c, u):Lerp(c:Lerp(b, u), u)
end
local ESSAIS, ETAPES = { 0.3, 0.55, 0 }, { 0.2, 0.45, 0.7, 1 }
local function preparerChemin(f, depart, plafond)
	f.depart, f.court = depart, false
	local libre = rayon(f, depart, HAUT, 16) - 0.6
	for _, s in ipairs(SITES) do
		local h, a = math.rad(s[1]), math.rad(s[2])
		local d = (f.away * math.cos(a) + f.cote * math.sin(a)) * math.cos(h) + HAUT * math.sin(h)
		local l = rayon(f, f.oeil, d, LOIN + f.ecart)
		f.etoile = f.oeil + d * (l < LOIN + f.ecart and l - 3 or l)
		local portee = (f.etoile - depart).Magnitude
		for _, k in ipairs(portee >= LOIN_MIN and f.etoile.Y > depart.Y + 4 and ESSAIS or {}) do
			f.virage = k > 0 and depart + HAUT * math.clamp(k * portee, 0, math.max(libre, 0)) or depart:Lerp(f.etoile, 0.3)
			local p, passe = depart, true
			for _, u in ipairs(ETAPES) do
				local q = chemin(f, u)
				passe = passe and O.libre(f, p, q)
				p = q
			end
			if passe then
				f.eclatante = math.clamp((f.etoile - f.cam).Magnitude * 0.135, 1.0, 8) -- (la même taille à l'écran quelle que soit la distance)
				return
			end
		end
	end
	-- pas de ciel (plafond, mur tout près) : l'étoile s'allume juste au-dessus
	f.court = true
	f.etoile = depart + HAUT * math.clamp(plafond - 0.85, 0, 3.5)
	f.virage = depart:Lerp(f.etoile, 0.5)
	f.eclatante = math.clamp((f.etoile - f.cam).Magnitude * 0.072, 0.7, 1.15)
end
-- l'étoile de la fin
local function etoileFinale(f, t, C)
	local u = t - C.BRILLE
	if u < 0 then voir(f.astreFin, 1) return end
	local k = f.eclatante * (0.45 + 0.75 * pic(u, 0.04, 0.16) + 0.20 * pic(u - 0.13, 0.05, 0.10)) * (1 - 0.8 * in2(seg(t, C.FIN - 0.10, C.FIN)))
	poser(f, f.astreFin, CFrame.lookAt(f.etoile, f.cam) * CFrame.Angles(0, 0, 0.5 * u), k)
	voir(f.astreFin, t >= C.FIN - 0.005 and 1 or 0)
	if unique(f, "brille", 1) then
		placerRepere(f, f.aFin, f.etoile) -- (l'hôte a pu bouger)
		emettre(f.eFin, 1)
	end
end
local function preparerFin(f)
	if f.C.special and not f.court then f.eclatante = f.eclatante * 1.5 end -- (toute une planète)
	f.astreFin = cloner(f, "Astre", NOYAU, true)
	f.aFin = repere(f, f.etoile)
	f.eFin = grain(f.aFin, "eclat", {
		Lifetime = nombre(0.20, 0.20), Size = suite(0, f.eclatante * 0.8, 0.2, f.eclatante * 2.0, 1, f.eclatante * 0.9), Transparency = suite(0, 0.1, 0.4, 0.3, 1, 1),
	})
end

---------------------------------------------------------------------------
-- CONSTELLATION : les points
---------------------------------------------------------------------------
-- 1 tête, 2 cou, 3 et 4 épaules, 5 et 7 coudes, 6 et 8 mains, 9 taille, 10 et 12 genoux, 11 et 13 pieds (D puis G)
local TETE, COU, EPAULE, COUDE, MAIN, TAILLE, GENOU, PIED = 1, 2, { 3, 4 }, { 5, 7 }, { 6, 8 }, 9, { 10, 12 }, { 11, 13 }
local GRANDES = { [1] = 1.00, [5] = 0.72, [6] = 1.05, [7] = 0.72, [8] = 0.95, [10] = 0.72, [11] = 0.88, [12] = 0.72, [13] = 0.88 } -- les neuf étoiles
local PETITE = 0.40
local TRAITS = { { 1, 2 }, { 2, 3 }, { 2, 4 }, { 3, 9 }, { 4, 9 }, { 3, 5 }, { 5, 6 }, { 4, 7 }, { 7, 8 }, { 9, 10 }, { 10, 11 }, { 9, 12 }, { 12, 13 } }
local LARGEURS = { 1.2, 1.5, 1.5, 2.1, 2.1, 1.6, 1.5, 1.6, 1.5, 1.7, 1.6, 1.7, 1.6 } -- l'ombre de nuit le long de chacun
-- une silhouette debout, bras écartés (part de la largeur, part de la hauteur) : pour un corps sans membres connus
local DEBOUT = { { 0, 0.90 }, { 0, 0.77 }, { -0.25, 0.76 }, { 0.25, 0.76 }, { -0.38, 0.60 }, { -0.42, 0.42 }, { 0.38, 0.60 }, { 0.42, 0.42 }, { 0, 0.46 }, { -0.13, 0.25 }, { -0.14, 0.03 }, { 0.13, 0.25 }, { 0.14, 0.03 } }

-- les articulations de la victime, là où elles sont au moment du tir (R15 : ses vrais repères ; R6 : ses six blocs)
local function articulations(f)
	local L = {}
	for _, m in ipairs(f.corps.membres) do
		if m.p.Parent == f.modele then L[m.p.Name] = m end
	end
	local function joint(membre, nom)
		local m = L[membre]
		local a = m and m.p:FindFirstChild(nom .. "RigAttachment")
		return a and a:IsA("Attachment") and m.cf0 * a.Position or nil
	end
	local function bout(membre, x, y)
		local m = L[membre]
		return m and m.cf0 * (m.p.Size * Vector3.new(x, y, 0)) or nil
	end
	local p = {}
	p[TETE] = bout("Head", 0, 0)
	p[COU] = joint("UpperTorso", "Neck") or bout("UpperTorso", 0, 0.5) or bout("Torso", 0, 0.5)
	p[TAILLE] = joint("LowerTorso", "Waist") or bout("LowerTorso", 0, 0) or bout("Torso", 0, -0.45)
	for i, c in ipairs({ "Right", "Left" }) do
		local s = i == 1 and 1 or -1
		local bras, jambe = c .. " Arm", c .. " Leg"
		p[EPAULE[i]] = joint("UpperTorso", c .. "Shoulder") or bout("UpperTorso", 0.5 * s, 0.35) or bout("Torso", 0.5 * s, 0.4)
		p[COUDE[i]] = joint(c .. "UpperArm", c .. "Elbow") or bout(c .. "UpperArm", 0, -0.4) or bout(bras, 0, 0)
		p[MAIN[i]] = bout(c .. "Hand", 0, -0.2) or bout(c .. "LowerArm", 0, -0.5) or bout(bras, 0, -0.45)
		p[GENOU[i]] = joint(c .. "UpperLeg", c .. "Knee") or bout(c .. "UpperLeg", 0, -0.4) or bout(jambe, 0, 0)
		p[PIED[i]] = bout(c .. "Foot", 0, 0) or bout(c .. "LowerLeg", 0, -0.5) or bout(jambe, 0, -0.45)
	end
	local h = f.haut - f.bas
	for i, q in ipairs(DEBOUT) do
		p[i] = p[i] or Vector3.new(f.centre.X, f.bas, f.centre.Z) + f.cote * (q[1] * h) + HAUT * (q[2] * h)
	end
	return p
end

-- L'ORDRE : la lumière part du point touché et gagne le corps de proche en proche. Range l'heure de chaque étoile et de chaque trait
local function ordonner(f)
	local d, fait, p = {}, {}, f.p0
	local debut, dMin = TETE, math.huge
	for i in pairs(GRANDES) do
		local x = (p[i] - f.impact).Magnitude
		if x < dMin or (x == dMin and i < debut) then debut, dMin = i, x end
	end
	for i = 1, 13 do d[i] = math.huge end
	d[debut] = 0
	local file = {}
	for _ = 1, 13 do
		local i, m = nil, math.huge
		for j = 1, 13 do
			if not fait[j] and d[j] < m then i, m = j, d[j] end
		end
		fait[i] = true
		table.insert(file, i)
		for _, x in ipairs(TRAITS) do
			local a, b = x[1], x[2]
			if b == i then a, b = b, a end
			if a == i then d[b] = math.min(d[b], m + (p[a] - p[b]).Magnitude + 0.01) end
		end
	end
	f.heures = {}
	local rang, petites = 0, {}
	for _, i in ipairs(file) do
		if GRANDES[i] then
			rang = rang + 1
			f.heures[i] = N.TICS[rang]
			for k, j in ipairs(petites) do f.heures[j] = N.TICS[rang - 1] + (N.TICS[rang] - N.TICS[rang - 1]) * k / (#petites + 1) end
			petites = {}
		else
			table.insert(petites, i)
		end
	end
	for _, j in ipairs(petites) do f.heures[j] = N.TICS[9] end
end

---------------------------------------------------------------------------
-- CONSTELLATION : sa pose, puis le salut, puis le vol
---------------------------------------------------------------------------
local function base(droite, haut, p) -- un repère debout, `droite` d'abord
	local x = droite.Magnitude > 0.01 and droite.Unit or Vector3.xAxis
	local y = haut - x * haut:Dot(x)
	if y.Magnitude < 0.05 then y = math.abs(x.Y) < 0.9 and HAUT - x * x.Y or Vector3.zAxis - x * x.Z end
	y = y.Unit
	return CFrame.fromMatrix(p, x, y)
end
-- les treize points, v = 0 : sa pose exacte ; v = 1 : tournée vers le tueur, un bras levé ; w : l'angle de la main
local function saluer(f, v, w)
	local p, q = f.p0, f.q
	if v <= 0 then
		for i = 1, 13 do q[i] = p[i] end
		return q
	end
	local T = f.T0:Lerp(f.T1, v) + HAUT * (f.leve * v)
	for _, i in ipairs({ COU, EPAULE[1], EPAULE[2], TAILLE }) do q[i] = T * f.loc[i] end
	local tete = p[TETE] - p[COU]
	q[TETE] = q[COU] + virer(tete.Unit, (HAUT + f.droite * (f.bras == 1 and 0.22 or -0.22) * f.cotes[1]).Unit, 0.85 * v) * tete.Magnitude
	for i = 1, 2 do
		local s = f.cotes[i]
		local a, b = p[COUDE[i]] - p[EPAULE[i]], p[MAIN[i]] - p[COUDE[i]]
		local A, D, k = a.Unit, b.Unit, v
		if i == f.bras then
			A = virer(A, (f.droite * (s * f.ouvert) + HAUT * 0.62).Unit, v)
			local x = 0.26 * s + w
			D = virer(D, (f.droite * math.sin(x) + HAUT * math.cos(x)).Unit, v)
		else
			k = 0.75 * v
			A = virer(A, (f.droite * (s * 0.42) - HAUT).Unit, k)
			D = virer(D, (f.droite * (s * 0.20) - HAUT).Unit, k)
		end
		q[COUDE[i]] = q[EPAULE[i]] + A * a.Magnitude
		q[MAIN[i]] = q[COUDE[i]] + D * b.Magnitude
		a, b = p[GENOU[i]] - p[TAILLE], p[PIED[i]] - p[GENOU[i]]
		k = f.debout * v
		q[GENOU[i]] = q[TAILLE] + virer(a.Unit, (f.droite * (s * 0.34) - HAUT).Unit, k) * a.Magnitude
		q[PIED[i]] = q[GENOU[i]] + virer(b.Unit, (f.droite * (s * 0.10) - HAUT).Unit, k) * b.Magnitude
	end
	return q
end
local function preparerSalut(f)
	local p = f.p0
	f.q, f.droite, f.leve = {}, f.cote, 0
	-- elle se tourne vers le tueur par le plus court : sa droite reste du même côté de l'écran
	local epaules = p[EPAULE[1]] - p[EPAULE[2]]
	local sens = epaules:Dot(f.droite) >= 0 and 1 or -1
	f.cotes = { sens, -sens }
	f.T0 = base(epaules, p[COU] - p[TAILLE], p[TAILLE])
	f.T1 = base(f.droite * sens, HAUT, p[TAILLE])
	f.loc = {}
	for _, i in ipairs({ COU, EPAULE[1], EPAULE[2], TAILLE }) do f.loc[i] = f.T0:PointToObjectSpace(p[i]) end
	-- la main qui salue : à gauche de l'écran (à droite, il y a l'arme du tueur), sauf si un mur est là
	local d = f.centre + HAUT * 1.2
	local gauche, droite = rayon(f, d, -f.droite, 3), rayon(f, d, f.droite, 3)
	local cote = (gauche >= 2.6 or gauche >= droite) and -1 or 1
	f.bras = f.cotes[1] == cote and 1 or 2
	f.murs = {} -- les murs tout proches, des deux côtés, à hauteur de la main et du genou
	for _, h in ipairs({ 1.2, -1.2 }) do
		for c = -1, 1, 2 do
			local m = workspace:Raycast(f.centre + HAUT * h, f.droite * (3 * c), f.params)
			if m then table.insert(f.murs, { p = m.Position, n = m.Normal, h = h }) end
		end
	end
	f.ouvert = 0.72 * seg(math.max(gauche, droite), 1.1, 2.4)
	f.plat = math.min(gauche, droite) < 1.9
	-- une victime au sol (glissade) se remet debout ; en l'air, elle garde ses jambes
	local solide = f.bas - f.ySol < 2.5
	f.debout = solide and 0.55 or 0.25
	local q = saluer(f, 1, 0)
	local bas, haut = math.huge, -math.huge
	for i = 1, 13 do bas, haut = math.min(bas, q[i].Y), math.max(haut, q[i].Y) end
	f.leve = math.max(f.ySol + 0.15 - bas, 0)
	local trop = haut + f.leve + 0.4 - (f.centre.Y + f.plafond)
	if trop > 0 then f.leve = f.leve - trop end -- (plafond bas)
end

-- le vol : chaque point part un peu après celui d'au-dessus : elle s'étire, puis tout se ramasse en une seule étoile
local function envoler(f, t)
	local q, r = f.posee, f.r
	for i = 1, 13 do
		local u = (t - N.PART - f.retard[i]) / (N.VOL - 0.11)
		if u <= 0 then
			r[i] = q[i]
		else
			u = math.min(u, 1)
			local e = u ^ 1.7
			r[i] = chemin(f, e) + (q[i] - q[TETE]) * (1 - doux(seg(u, 0, 0.75)))
		end
	end
	return r
end

-- LE CORPS DEVIENT LA NUIT : un membre après l'autre, quand la lumière l'atteint
local function assombrir(f, m)
	m.nuit = true
	local p = m.p
	pcall(function()
		for _, x in ipairs(p:GetChildren()) do
			if x:IsA("SurfaceAppearance") then x:Destroy() end
		end
		if p:IsA("MeshPart") and p.TextureID ~= "" then p.TextureID = "" end
		local sm = p:FindFirstChildWhichIsA("SpecialMesh")
		if sm then sm.TextureId = "" end
		p.Material = Enum.Material.SmoothPlastic
		p.Reflectance = 0
	end)
	local nom = p.Name
	for _, x in ipairs(f.modele:GetChildren()) do
		if (x:IsA("Shirt") or x:IsA("ShirtGraphic")) and (string.find(nom, "Torso", 1, true) or string.find(nom, "Arm", 1, true)) then x:Destroy()
		elseif x:IsA("Pants") and string.find(nom, "Leg", 1, true) then x:Destroy() end
	end
	if m.semis then emettre(m.semis, 2) end
end
local function corpsDeNuit(f, t, D)
	if t >= N.ECLAT then
		if unique(f, "cache", 1) then O.cacherCorps(f.modele) end
		return
	end
	local a = in2(seg(t, N.AFFINE[1], N.AFFINE[2]))
	for _, m in ipairs(f.corps.membres) do
		if m.p.Parent then
			if t >= m.heure and not m.nuit then assombrir(f, m) end
			if m.nuit and not m.fini then
				local u = seg(t, m.heure, m.heure + 0.10)
				m.p.Color = m.c0:Lerp(CIEL, u)
				m.fini = u >= 1
			end
			local cf = D * m.cf0
			if a > 0 then
				-- il s'affine un peu et se fond dans son ombre de nuit
				local k = 1 - 0.4 * a
				m.p.Size = Vector3.new(math.max(m.taille.X * k, 0.05), m.taille.Y, math.max(m.taille.Z * k, 0.05))
				if m.sm and m.sm.Parent then m.sm.Scale = m.smTaille * Vector3.new(k, 1, k) end
				m.p.Transparency = m.t0 + (1 - m.t0) * (m.suit and seg(a, 0, 0.5) or seg(a, 0.1, 1))
			end
			mettre(f, m.p, cf)
		end
	end
	for _, d in ipairs(f.corps.decals) do
		if d.p.Parent then d.p.Transparency = d.t0 + (1 - d.t0) * seg(t, f.visage, f.visage + 0.10) end
	end
end

local function dessinerConstellation(f, t)
	f.cam = workspace.CurrentCamera.CFrame.Position
	if t >= 0.10 and unique(f, "fabrique2", 1) then f.fabriquer2(f) end
	-- le tir la repousse à peine
	local choc = out3(seg(t, 0, 0.12))
	local D = CFrame.new(f.centre + f.away * (0.14 * choc * f.recul)) * CFrame.fromAxisAngle(f.cote, -0.05 * choc * f.recul) * CFrame.new(-f.centre)
	corpsDeNuit(f, t, D)

	local r
	if t < N.PART then
		local v = doux(seg(t, N.LEVE[1], N.LEVE[2]))
		local w = 0.62 * math.sin((t - N.SALUE[1]) / N.TOUR * 2 * PI) * seg(t, N.SALUE[1], N.SALUE[1] + 0.05) * (1 - seg(t, N.SALUE[2] - 0.05, N.SALUE[2]))
		r = saluer(f, v, w * (f.plat and 0.6 or 1))
		if v < 1 then -- (elle garde le recul du tir, jusqu'au salut)
			for i = 1, 13 do r[i] = (D * r[i]):Lerp(r[i], v) end
		end
		local plie = doux(seg(t, N.PLIE[1], N.PLIE[2]))
		if plie > 0 then
			local y0 = math.min(r[PIED[1]].Y, r[PIED[2]].Y)
			for i = 1, 13 do r[i] = r[i] - HAUT * ((r[i].Y - y0) * 0.17 * plie) end
		end
		f.posee = r
	else
		r = envoler(f, t)
	end

	-- une étoile ne s'enterre pas, et ne rentre pas dans un mur tout proche
	if t < N.PART + 0.2 then
		for i = 1, 13 do
			local p = r[i]
			local taille = (GRANDES[i] or PETITE) * f.K
			local bas, marge = f.ySol + 0.42 * taille, math.max(0.4, 0.5 * taille)
			for _, m in ipairs(f.murs) do
				if (p.Y - f.centre.Y) * m.h > 0 or #f.murs > 2 then
					local trop = marge - (p - m.p):Dot(m.n)
					if trop > 0 then p = p + m.n * trop end
				end
			end
			r[i] = p.Y < bas and Vector3.new(p.X, bas, p.Z) or p
		end
	end

	-- les points avancent vers l'oeil tant que le corps est là (au milieu d'un membre, on ne les verrait pas)
	local avance = 1 - doux(seg(t, N.AFFINE[1] + 0.03, N.AFFINE[2] + 0.05))
	local pts = f.pts
	for i = 1, 13 do
		local v = f.cam - r[i]
		local d = v.Magnitude
		pts[i] = r[i] + v * (avance > 0 and math.min(f.devant[i] * avance, d * 0.4) / math.max(d, 0.1) or 0)
	end
	local vol = t < N.PART and 0 or seg(t, N.PART, N.BRILLE)
	local proche = seg((f.centre - f.cam).Magnitude, 1.2, 4)
	-- l'ombre de nuit
	local ombre = OPACITE.ombre * seg(t, N.AFFINE[1] - 0.06, N.AFFINE[2]) * (1 - seg(vol, 0.05, 0.45)) * proche
	if ombre > 0 then
		if t >= (f.verif or 0) then
			f.verif = t + 1 / 15
			f.garde = O.adversaireDerriere(f, function(p)
				local o, c = f.cam, f.centre
				local v = (p - o)
				local u = (c - o):Dot(v) / math.max(v:Dot(v), 0.01)
				return u > 0 and u < 1 and (o + v * u - c).Magnitude < 3.2
			end)
		end
		if f.garde then ombre = ombre * 0.2 end
		if t < N.PART + 0.2 or not unique(f, "ombreFinie", 1) then
			for i = 1, 13 do placerRepere(f, f.reperes[i], r[i]) end
			placerRepere(f, f.teteA, r[TETE] - HAUT * (1.15 * f.G))
			placerRepere(f, f.teteB, r[TETE] + HAUT * (1.15 * f.G))
		end
	end
	for _, b in ipairs(f.ombres) do opacite(b, ombre) end
	if vol > 0 then
		local u = vol < 1 and doux(seg(vol, 0.15, 0.5)) * 0.9 or 0
		for _, x in ipairs(u > 0 and { TETE, COU, TAILLE, PIED[1] } or {}) do placerRepere(f, f.reperes[x], r[x]) end
		for _, b in ipairs(f.queue) do opacite(b, u) end
	end

	-- les traits d'or
	local tr = 1 - proche * (1 - in2(seg(vol, 0.55, 1)))
	for i, x in ipairs(f.traits) do
		local a, b, h0, h1 = pts[x.a], pts[x.b], x.h0, x.h1
		if i == 1 and f.rond then -- (le cou s'arrête au rond de la tête)
			local q = (pts[COU] - pts[TETE])
			local bord = pts[TETE] + q * math.min(0.5 * f.tete * (1 - seg(vol, 0, 0.3)) / math.max(q.Magnitude, 0.05), 0.9)
			if x.a == TETE then a = bord else b = bord end
		end
		local u = seg(t, h0, h1)
		local c = a:Lerp(b, u)
		local v = c - a
		local l = v.Magnitude
		if u <= 0 or l < 0.06 or vol >= 1 then
			voir(x.e, 1)
		else
			local y = v / l
			local z = y:Cross((f.cam - a))
			z = z.Magnitude > 0.01 and z.Unit or Vector3.xAxis
			etirer(f, x.e, CFrame.fromMatrix(a:Lerp(c, 0.5), z, y), Vector3.new(f.trait, l, f.trait))
			voir(x.e, tr)
		end
	end
	-- les étoiles
	for i = 1, 13 do
		local e, h = f.astres[i], f.heures[i]
		if t < h or vol >= 1 then
			voir(e, 1)
		else
			local g = GRANDES[i]
			local k = (g or PETITE) * f.K * (outBack(seg(t, h, h + 0.10), 3.2) + 0.55 * pic(t - h, 0.03, 0.14))
			k = k * (1 + 0.13 * math.sin(t * 13 + i * 2.1))
			if i == TETE then k = k * (1 - 0.999 * seg(t, N.VISAGE - 0.04, N.VISAGE + 0.05) * (1 - seg(vol, 0.08, 0.22))) end -- (ses yeux la remplacent)
			if i == f.mainSalue then k = k * (1 + 0.35 * seg(t, N.LEVE[1], N.LEVE[2]) * (1 - seg(vol, 0, 0.3))) end
			if vol > 0 then k = k * (1 + (i == TETE and 0.9 or -0.35) * doux(vol)) end
			local p = pts[i]
			local v = f.cam - p
			if v.Magnitude > 0.3 then
				poser(f, e, CFrame.lookAt(p + v.Unit * (0.10 * f.K), f.cam) * CFrame.Angles(0, 0, 0.16 * math.sin(t * 5 + i)), k)
				voir(e, 1 - proche)
			end
			if g and unique(f, "tic" .. i, 1) then
				placerRepere(f, f.reperes[i], p)
				emettre(f.eTic[i], 1)
			end
		end
	end
	-- le rond de la tête, et son visage : deux yeux et un sourire, le temps du salut
	local hT = f.heures[TETE]
	if f.rond then
		local u = seg(t, hT + 0.02, hT + 0.20)
		if u <= 0 or vol > 0.35 then
			voir(f.rond, 1)
		else
			local p = pts[TETE]
			poser(f, f.rond, CFrame.lookAt(p, f.cam), f.tete * (0.6 + 0.4 * outBack(u, 1.6)) * (1 - doux(seg(vol, 0.05, 0.35))))
			voir(f.rond, tr)
		end
		local w = seg(t, N.VISAGE, N.VISAGE + 0.10)
		if w <= 0 or vol > 0.25 then
			voir(f.visageOr, 1)
		else
			local p = pts[TETE]
			poser(f, f.visageOr, CFrame.lookAt(p, f.cam) * CFrame.Angles(0, 0, f.penche * seg(t, N.LEVE[1], N.LEVE[2])), f.tete * outBack(w, 2.2) * (1 - seg(vol, 0.05, 0.25)))
			voir(f.visageOr, tr)
		end
	end
	if f.lum then f.lum.Brightness = 0.6 * seg(t, 0.05, 0.45) * (1 - seg(t, 1.2, 1.35)) end
	if vol > 0 and vol < 0.8 and unique(f, "file", math.floor((t - N.PART) / 0.03)) then
		placerRepere(f, f.aFin, r[TETE])
		emettre(f.ePoudre, f.lod >= 0.8 and 2 or 1)
	end
	etoileFinale(f, t, N)
end

local function preparerConstellation(f)
	f.plafond = O.plafond(f, f.centre, 14)
	f.G = math.clamp((f.haut - f.bas) / 5.4, 0.5, 1.7)
	f.p0 = articulations(f)
	local dist = (f.centre - f.cam).Magnitude
	f.K = math.clamp((dist / 14) ^ 0.5, 0.70, 1.55) * math.clamp(f.G, 0.8, 1.25)
	f.trait = 0.095 * f.K
	local derriere = rayon(f, f.centre, f.away, 3)
	f.recul = seg(derriere, 1.0, 2.0)
	ordonner(f)
	preparerSalut(f)
	f.mainSalue = MAIN[f.bras]
	local S = { { TETE, 0 } }
	f.retard, f.r, f.pts, f.devant = {}, {}, {}, {}
	local y0, y1 = math.huge, -math.huge
	for i = 1, 13 do y0, y1 = math.min(y0, f.p0[i].Y), math.max(y1, f.p0[i].Y) end
	for i = 1, 13 do
		f.retard[i] = 0.11 * (i == TETE and 0 or 0.15 + 0.85 * (y1 - f.p0[i].Y) / math.max(y1 - y0, 0.5))
		f.devant[i] = (i == TETE and 0.95 or 0.85) * f.G
	end
	-- chaque membre : sa taille, l'heure où la nuit le gagne (celle du point le plus proche)
	local poche = { Head = true, UpperTorso = true, Torso = true, LowerTorso = true }
	f.visage = 0.3
	for _, m in ipairs(f.corps.membres) do
		local h, dMin = 0.3, math.huge
		for i = 1, 13 do
			local d = (m.cf0.Position - f.p0[i]).Magnitude
			if d < dMin then h, dMin = f.heures[i], d end
		end
		m.heure, m.taille, m.suit = h, m.p.Size, m.p.Parent ~= f.modele
		m.sm = m.p:FindFirstChildWhichIsA("SpecialMesh")
		if m.sm then m.smTaille = m.sm.Scale end
		if m.p.Name == "Head" then f.visage = h end
	end
	f.hote = O.hote(CFrame.new(f.centre), nil, f.dossier)
	f.reperes, f.astres, f.traits, f.ombres, f.eTic = {}, {}, {}, {}, {}
	for i = 1, 13 do
		f.reperes[i] = repere(f, f.p0[i])
		f.astres[i] = cloner(f, "Astre", NOYAU, true)
		if GRANDES[i] then
			local k = GRANDES[i] * f.K
			f.eTic[i] = grain(f.reperes[i], "eclat", { Lifetime = nombre(0.22, 0.22), ZOffset = 0.5, Size = suite(0, 0.7 * k, 0.25, 2.3 * k, 1, 0.9 * k), Transparency = suite(0, 0.15, 0.4, 0.4, 1, 1) })
		end
	end
	for _, x in ipairs(TRAITS) do
		local a, b = x[1], x[2]
		if f.heures[b] < f.heures[a] then a, b = b, a end
		table.insert(f.traits, { e = cloner(f, "Trait", TRAIT, true), a = a, b = b, h0 = math.max(f.heures[a], f.heures[b] - N.FIL), h1 = math.max(f.heures[b], f.heures[a] + 0.03) })
	end
	-- (le reste n'est fabriqué que plus tard : le départ du kill reste léger)
	f.fabriquer2 = function()
		local tete = f.modele:FindFirstChild("Head")
		f.tete = (tete and tete:IsA("BasePart") and math.clamp(tete.Size.Y, 0.9, 2.2) or 1.2) * 1.22
		f.rond, f.visageOr = cloner(f, "Anneau_Tete", TRAIT, true), cloner(f, "Visage", NOYAU, true)
		f.penche = (f.bras == 1 and -0.2 or 0.2) * f.cotes[1]
		for i, x in ipairs(TRAITS) do
			local b = voilage(f, "ombre", CIEL, 0, -0.3)
			if b then
				b.b.Attachment0, b.b.Attachment1, b.b.Width0, b.b.Width1 = f.reperes[x[1]], f.reperes[x[2]], LARGEURS[i] * f.G, LARGEURS[i] * f.G
				table.insert(f.ombres, b)
			end
		end
		f.teteA, f.teteB = repere(f, f.p0[TETE]), repere(f, f.p0[TETE])
		local b = voilage(f, "ombre", CIEL, 0, -0.3)
		if b then
			b.b.Attachment0, b.b.Attachment1, b.b.Width0, b.b.Width1 = f.teteA, f.teteB, 2.3 * f.G, 2.3 * f.G
			table.insert(f.ombres, b)
		end
		f.queue = {}
		for i, x in ipairs({ { TETE, COU, 1.5, 1.1 }, { COU, TAILLE, 1.1, 0.6 }, { TAILLE, PIED[1], 0.6, 0.1 } }) do
			local q = voilage(f, "trainee", OR_CLAIR, 0.5, 0)
			if q then
				q.b.Attachment0, q.b.Attachment1, q.b.Width0, q.b.Width1 = f.reperes[x[1]], f.reperes[x[2]], x[3] * f.K, x[4] * f.K
				f.queue[i] = q
			end
		end
		local depart = saluer(f, 1, 0)[TETE]
		preparerChemin(f, depart, f.centre.Y + f.plafond - depart.Y)
		preparerFin(f)
		f.ePoudre = grain(f.aFin, "eclat", {
			Color = ColorSequence.new(NOYAU, OR_CLAIR), Lifetime = nombre(0.12, 0.20), Speed = nombre(0.5, 2.5), SpreadAngle = Vector2.new(180, 180), Drag = 3,
			Size = suite(0, 1.0 * f.K, 1, 0.1), Transparency = suite(0, 0, 0.6, 0.3, 1, 1),
		})
		if f.lod >= 0.9 then f.lum = O.lumiereFinisher(f, f.hote, NOYAU, 7) end
	end
	-- les petites étoiles du corps de nuit : un semis sur les gros membres
	local n = 0
	for _, m in ipairs(f.corps.membres) do
		local nom = m.p.Name
		if not m.suit and (poche[nom] or string.find(nom, "Upper", 1, true)) and n < (f.lod >= 0.8 and 7 or 3) then
			n = n + 1
			m.semis = grain(O.hote(m.cf0, Vector3.new(m.taille.X * 0.8, m.taille.Y * 0.8, 0.1), f.dossier), "lueur", {
				Lifetime = nombre(0.22, 0.34), ZOffset = 0.9 * f.G, Speed = nombre(0.01, 0.01), Size = suite(0, 0, 0.3, 0.22 * f.K, 1, 0.05), Transparency = suite(0, 0, 0.7, 0.1, 1, 1),
			})
		end
	end
end

---------------------------------------------------------------------------
-- NEW PLANET : la victime, ses membres posés un par un autour des articulations R15 (le squelette des finishers LAST TRAIN)
-- angles en radians : rx > 0 = le bras ou la cuisse vers l'avant, le torse et la tête vers l'arrière ; rz = le bras s'écarte
---------------------------------------------------------------------------
local BOULE = { -- roulée en boule, les bras autour des genoux
	Waist = { -0.75, 0, 0 }, Neck = { -0.55, 0, 0 }, RightShoulder = { 1.05, 0, -0.10 }, LeftShoulder = { 1.05, 0, 0.10 }, RightElbow = { 1.35, 0, 0 }, LeftElbow = { 1.35, 0, 0 },
	RightWrist = { 0.2, 0, 0 }, LeftWrist = { 0.2, 0, 0 }, RightHip = { 2.25, 0, 0.06 }, LeftHip = { 2.25, 0, -0.06 }, RightKnee = { -2.30, 0, 0 }, LeftKnee = { -2.30, 0, 0 },
	RightAnkle = { -0.3, 0, 0 }, LeftAnkle = { -0.3, 0, 0 },
}
local PLANTEE = { -- debout sur sa planète, les bras un peu écartés : « oh »
	Waist = { 0, 0, 0 }, Neck = { 0.05, 0, 0 }, RightShoulder = { 0.10, 0, 0.55 }, LeftShoulder = { 0.10, 0, -0.55 }, RightElbow = { 0.30, 0, 0 }, LeftElbow = { 0.30, 0, 0 },
	RightWrist = { 0, 0, 0 }, LeftWrist = { 0, 0, 0 }, RightHip = { 0.02, 0, 0.10 }, LeftHip = { 0.02, 0, -0.10 }, RightKnee = { -0.04, 0, 0 }, LeftKnee = { -0.04, 0, 0 },
	RightAnkle = { 0, 0, -0.10 }, LeftAnkle = { 0, 0, 0.10 },
}
local SAUTILLE = table.clone(PLANTEE) -- elle jaillit, bras en l'air
SAUTILLE.RightShoulder, SAUTILLE.LeftShoulder = { 0.20, 0, 2.55 }, { 0.20, 0, -2.55 }
SAUTILLE.RightHip, SAUTILLE.LeftHip, SAUTILLE.RightKnee, SAUTILLE.LeftKnee = { 0.70, 0, 0.10 }, { 0.30, 0, -0.10 }, { -1.2, 0, 0 }, { -0.9, 0, 0 }

local function squelette(f)
	local parPiece, liste, racine = {}, {}, nil
	for _, m in ipairs(f.corps.membres) do
		local e = { p = m.p, w0 = m.cf0, w = m.cf0, t0 = m.t0, taille = m.p.Size, decals = {} }
		local sm = m.p:FindFirstChildWhichIsA("SpecialMesh") -- (les chapeaux d'avant : c'est Scale qui compte)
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
			if d:IsA("Motor6D") and BOULE[d.Name] and parPiece[d.Part0] and parPiece[d.Part1] then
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
				table.insert(S.ordre, autre)
			end
		end
		i = i + 1
	end
	S.articules = #S.ordre
	for _, e in ipairs(liste) do -- cheveux, chapeau, vêtements 3D : avec le membre auquel ils sont attachés, sinon le plus proche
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
			e.parent, e.rel = q, q.w0:Inverse() * e.w0
			table.insert(S.ordre, e)
		end
	end
	return S
end
local function reduit(c, s) return s == 1 and c or CFrame.new(c.Position * s) * c.Rotation end
local function angle(e, A)
	local a = A and A[e.nom]
	return a and CFrame.Angles(a[1], a[2], a[3]) or e.T0
end
-- pose tout le corps : sa racine, sa taille, d'une pose A (nil : celle du tir) à une pose B
local function articuler(f, racine, s, A, Q, v)
	for _, e in ipairs(f.squelette.ordre) do
		if not e.parent then
			e.w = racine
		elseif e.c0 then
			local T = v < 1 and angle(e, A) or nil
			if v > 0 then T = T and T:Lerp(angle(e, Q), v) or angle(e, Q) end
			e.w = e.parent.w * reduit(e.c0, s) * T * reduit(e.c1inv, s)
		else
			e.w = e.parent.w * reduit(e.rel, s)
		end
	end
end
local function montrer(f, s, cache) -- (la taille des membres ne change que par crans : c'est ce qui coûte)
	local change = f.sCorps ~= s and (f.sCorps == nil or math.abs(f.sCorps - s) > 0.04 * s)
	if change then f.sCorps = s end
	for _, e in ipairs(f.squelette.ordre) do
		if e.p.Parent then
			if change then
				e.p.Size = e.taille * s
				if e.sm and e.sm.Parent then e.sm.Scale, e.sm.Offset = e.smTaille * s, e.smPlace * s end
			end
			mettre(f, e.p, e.w)
			if e.k ~= cache then
				e.k = cache
				e.p.Transparency = e.t0 + (1 - e.t0) * cache
				for _, x in ipairs(e.decals) do x.p.Transparency = x.t0 + (1 - x.t0) * cache end
			end
		end
	end
end
local function effacer(f)
	if f.efface then return end
	f.efface = true
	O.cacherCorps(f.modele)
	for _, e in ipairs(f.squelette.ordre) do e.k = 1 end
end

---------------------------------------------------------------------------
-- NEW PLANET : la planète
---------------------------------------------------------------------------
local function tourne(f, t) -- combien elle a tourné (vite quand elle est en fusion, puis lentement)
	return f.phase + 1.15 * t + 2.0 * (1 - math.exp(-2.2 * math.max(t - 0.2, 0))) + 2.2 * in2(seg(t, P.PART, P.BRILLE))
end
local function centrePlanete(f, t)
	if t < P.PART then
		local u = doux(seg(t, P.MONTE[1], P.MONTE[2]))
		local p = f.centre:Lerp(f.lieu, u) + f.degage * (doux(seg(t, 0.01, 0.12)) * (1 - doux(seg(t, 0.25, 0.60)))) + HAUT * (0.10 * f.R * math.sin((t - 0.62) * 2.3) * seg(t, 0.62, 1.0))
		return p - HAUT * (0.20 * f.R * f.creuxDepart * doux(seg(t, P.PART - 0.14, P.PART))), 1
	end
	local u = seg(t, P.PART, P.PART + P.VOL)
	local p = chemin(f, u ^ 2.1) - HAUT * (0.20 * f.R * f.creuxDepart * (1 - seg(u, 0, 0.25)))
	-- (l'éloignement la rapetisse déjà : on la voit, et elle avec, jusqu'à l'étoile)
	return p, (1 - (f.court and 0.90 or 0.45) * doux(u)) * (1 - 0.92 * in2(seg(t, P.BRILLE - 0.09, P.BRILLE)))
end

-- la victime : elle monte et se roule en boule ; puis, minuscule, au pôle
local function dessinerVictime(f, t, C, B_, s)
	local S = f.squelette
	if t < P.ECLAT then
		local v = doux(seg(t, 0.03, 0.30))
		local k = 1 - (1 - f.kBoule) * doux(seg(t, 0.10, 0.45))
		local tour = 2 * PI * doux(seg(t, P.ROULE[1], P.ROULE[2]))
		-- (elle tourne autour de son ventre, pas de ses pieds)
		local u = doux(seg(t, P.MONTE[1], 0.30))
		local r = S.racine.w0
		local coeur = f.centre:Lerp(C, 1)
		local plan = CFrame.new(coeur) * CFrame.fromAxisAngle(f.cote, tour)
		local depart = CFrame.new(f.centre):Inverse() * r
		local but = f.debout_ * CFrame.new(-f.milieu * k)
		articuler(f, plan * depart:Lerp(but, u), k, nil, BOULE, v)
		montrer(f, k, 0)
		local part = seg(t, 0.26, 0.38)
		for _, e in ipairs(part > 0 and f.squelette.ordre or {}) do
			if e.deborde and e.p.Parent then e.p.Transparency = e.t0 + (1 - e.t0) * part end
		end
		return
	end
	effacer(f)
	if t < P.SORT then return end
	-- elle sort du sol d'un bond, retombe, regarde, puis fait signe
	local k = f.kMini * s
	if k < 0.012 or t >= P.BRILLE then
		if not f.parti then f.parti = true montrer(f, math.max(k, 0.012), 1) end
		return
	end
	local axe = B_.UpVector
	local haut = axe:Lerp(HAUT, 0.40).Unit
	local u = seg(t, P.SORT, P.POSE)
	local y = 1.04 * f.R * s + (u < 1 and f.R * (-1.05 * (1 - out3(seg(u, 0, 0.55))) + f.saut * math.sin(PI * seg(u, 0.25, 1))) or 0)
	local z = -f.away
	z = (z - haut * z:Dot(haut)).Unit
	local pied = CFrame.fromMatrix(C + axe * y, haut:Cross(-z), haut, -z)
	local signe = doux(seg(t, P.SIGNE, P.SIGNE + 0.14))
	local w = math.sin((t - P.SIGNE) * 2 * PI / 0.30)
	local A = f.pose
	if u < 1 then
		for nom, a in pairs(SAUTILLE) do
			local b, q = PLANTEE[nom], A[nom]
			local m = doux(seg(u, 0.55, 1))
			for i = 1, 3 do q[i] = a[i] + (b[i] - a[i]) * m end
		end
	else
		for nom, b in pairs(PLANTEE) do
			local q = A[nom]
			for i = 1, 3 do q[i] = b[i] end
		end
		local ecrase = pic(t - P.POSE, 0.03, 0.12)
		A.RightHip[1], A.LeftHip[1], A.RightKnee[1], A.LeftKnee[1] = 0.55 * ecrase, 0.55 * ecrase, -1.1 * ecrase, -1.1 * ecrase
		-- elle regarde à gauche, à droite
		A.Neck[2] = 0.7 * math.sin(2 * PI * seg(t, P.POSE + 0.03, P.SIGNE + 0.05)) * (1 - signe)
		-- les deux bras en l'air, qui se croisent et s'écartent
		A.RightShoulder[1], A.LeftShoulder[1] = 0.10, 0.10
		A.RightShoulder[3], A.LeftShoulder[3] = 0.55 + signe * (2.05 + 0.42 * w), -0.55 - signe * (2.05 + 0.42 * w)
		A.RightElbow[1], A.LeftElbow[1] = 0.30 * (1 - signe), 0.30 * (1 - signe)
		A.Waist[3] = 0.10 * signe * math.sin((t - P.SIGNE) * 2 * PI / 0.60)
	end
	articuler(f, pied * CFrame.new(0, f.piedsMini * k, 0), k, A, nil, 0)
	montrer(f, k, 0)
end

-- un point gardé entre le sol et le plafond, et en deçà des murs autour d'elle (à la distance m)
local function contenir(f, p, m)
	local o = p - f.centre
	for i, v in ipairs(f.autour) do
		local trop = o:Dot(v) - math.max(f.libres[i] - m, 0)
		if trop > 0 then o = o - v * trop end
	end
	local y = math.max(math.min(f.centre.Y + o.Y, f.dessus - m), f.ySol + m)
	return Vector3.new(f.centre.X + o.X, y, f.centre.Z + o.Z)
end
-- une couche de la planète, à l'échelle k (elle n'est montrée que dans sa plage)
local function couche(f, e, cf, k, vue, tr)
	if vue then
		poser(f, e, cf, k)
		voir(e, tr)
	else
		voir(e, 1)
	end
end

local function derriere(f, c, r) -- un adversaire visible, derrière la boule (c, r)
	local o = f.cam
	return O.adversaireDerriere(f, function(p)
		local v = p - o
		local u = (c - o):Dot(v) / math.max(v:Dot(v), 0.01)
		return u > 0 and u < 1 and (o + v * u - c).Magnitude < r
	end)
end
local function vers(x, oui, dt) return oui and math.min(x + dt / 0.10, 1) or math.max(x - dt / 0.20, 0) end

local function orbiteLune(f, B_, R, t)
	local ang = PI * 0.92 + 4.3 * (t - P.LUNE)
	return B_ * CFrame.Angles(0, f.cadrage, 0) * CFrame.Angles(0, 0, 0.42) * CFrame.new(math.sin(ang) * 2.38 * R * f.orbite, 0, math.cos(ang) * 2.38 * R * f.orbite)
end
local function dessinerPlanete(f, t)
	f.cam = workspace.CurrentCamera.CFrame.Position
	for i, h in ipairs({ 0.02, 0.05, 0.08 }) do -- (le départ du kill reste léger : les pièces sont fabriquées en trois fois)
		if t >= h and unique(f, "fabrique" .. i, 1) then f.etapes[i](f) end
	end
	local C, s = centrePlanete(f, t)
	local age = NAIT + (1 - NAIT) * (0.3 * doux(seg(t, 1.0, 1.35)) + 0.3 * doux(seg(t, P.OCEAN[1], P.VERT[1])) + 0.4 * doux(seg(t, P.VERT[1], P.NUAGES[2])))
	local R = f.R * s * age * (1 + 0.07 * pic(t - P.ECLAT, 0.04, 0.18) + 0.03 * pic(t - P.ANNEAU[1] - 0.03, 0.04, 0.16))
	local B_ = f.axes + C
	local cf = B_ * CFrame.Angles(0, tourne(f, t), 0)
	dessinerVictime(f, t, C, B_, s)
	if not f.etapes.fini then return end

	-- ÉQUITÉ : un adversaire que cet écran verrait passe derrière la planète, ou derrière la nuit
	if t >= (f.verif or 0) and t < P.PART + 0.2 then
		f.verif = t + 1 / 15
		f.gene, f.geneNuit = derriere(f, C, 1.12 * R + 0.5), f.nuit ~= nil and derriere(f, f.hote.CFrame.Position, 0.42 * f.large + 0.3)
	end
	f.fantome = vers(f.fantome, f.gene and t < P.PART + 0.2, f.dt)
	f.voileNuit = vers(f.voileNuit, (f.gene or f.geneNuit) and t < P.PART + 0.2, f.dt)
	local seule = f.fantome > 0 -- (translucide : une seule couche à la fois)
	local proche = seg((C - f.cam).Magnitude - R, 0.3, 2.5)
	local tr = 1 - (1 - OPACITE.derriere * f.fantome) * (0.25 + 0.75 * proche)
	if t >= P.BRILLE then tr = 1 end
	local fin = tr >= 1

	-- LA LAVE et les plaques
	local chaud = 1 - seg(t, P.CROUTE[1], P.CROUTE[2] + 0.06)
	local enPlaques = t < P.ROCHE[2] + 0.02
	local kl = R * (0.45 + 0.52 * out3(seg(t, P.LAVE[1], P.LAVE[2]))) * (1 - 0.06 * seg(t, P.CROUTE[1], P.CROUTE[2]))
	couche(f, f.lave, cf, kl, t >= P.LAVE[1] and t < (seule and P.CROUTE[2] or P.ROCHE[2]), tr)
	if t < P.ROCHE[2] then f.lave.p.Color = BRAISE:Lerp(LAVE, chaud * (0.82 + 0.18 * math.sin(t * 17))) end
	local soude, froid = doux(seg(t, P.CROUTE[1] + 0.12, P.CROUTE[2])), doux(seg(t, P.CROUTE[1], P.CROUTE[2]))
	local teinte = t < P.ROCHE[2] and BASALTE:Lerp(CROUTE, froid)
	for _, q in ipairs(f.plaques) do
		local u = seg(t, q.t - P.VOLE, q.t)
		if u <= 0 or not enPlaques then
			voir(q.e, 1)
		else
			local e = u ^ 1.7
			local place = cf
			local k = R * (1 - 0.075 * doux(seg(t, P.ROCHE[1] + 0.06, P.ROCHE[2])))
			if u < 1 then
				place = CFrame.new(C) * CFrame.fromAxisAngle(HAUT, (1 - e) * q.tour) * cf.Rotation * CFrame.new(q.dir * (q.loin * (1 - e)))
				local p = place * (q.e.g.rel.Position * k)
				place = place + (contenir(f, p, 0.5 * k * (0.45 + 0.55 * e)) - p) * (1 - e ^ 6)
			end
			poser(f, q.e, place, k, k * (u < 1 and 0.45 + 0.55 * e or 1 + 0.15 * soude))
			voir(q.e, math.max(tr, 1 - seg(u, 0, 0.25)))
			if teinte and froid > 0 then q.e.p.Color = teinte end
		end
	end
	-- LA ROCHE, L'OCÉAN, L'HERBE, LES NUAGES : chacun monte à travers le précédent
	local r = seg(t, P.ROCHE[1], P.ROCHE[2])
	couche(f, f.roche, cf, R * (0.90 + 0.10 * doux(r)), r > 0 and not fin and not (seule and (t < P.ROCHE[2] or t > P.OCEAN[1] + 0.1)), tr)
	if r > 0 and t < 1.9 then f.roche.p.Color = CROUTE:Lerp(SABLE, doux(seg(t, P.OCEAN[1] - 0.05, P.OCEAN[2] + 0.1))) end
	local o = seg(t, P.OCEAN[1], P.OCEAN[2])
	couche(f, f.ocean, cf, R * (0.945 + 0.055 * out3(o)), o > 0 and not fin, tr)
	local v = seg(t, P.VERT[1], P.VERT[2])
	local clair = tr + (1 - tr) * 0.5 * f.fantome -- (par-dessus l'océan, déjà translucide)
	couche(f, f.vert, cf, R * (0.90 + 0.10 * outBack(v, 1.0)), v > 0 and not fin, clair)
	local n = seg(t, P.NUAGES[1], P.NUAGES[2])
	couche(f, f.nuages, cf * CFrame.Angles(0, 0.45 * (t - 2), 0), R * (0.84 + 0.16 * outBack(n, 2.0)), n > 0 and not fin, clair)
	if f.arbre then
		local a = seg(t, P.ARBRE, P.ARBRE + 0.16)
		local d = Vector3.new(0.36, 0.94, -0.08).Unit
		couche(f, f.arbre, cf * CFrame.Angles(0, f.cadrage, 0) * CFrame.new(d * (1.035 * R)) * CFrame.Angles(0, 0, -0.36), 0.50 * R * math.max(outBack(a, 2.4), 0.02), a > 0 and not fin, tr)
	end
	-- L'ANNEAU ET LA LUNE
	local a = seg(t, P.ANNEAU[1], P.ANNEAU[2])
	couche(f, f.anneau, B_ * CFrame.Angles(0, 0.9 * t + 4 * out3(a), 0), R * (0.55 + 0.45 * outBack(a, 1.5)), a > 0 and not fin, tr)
	if a > 0 and a < 1 or t < P.ANNEAU[2] + 0.1 then f.anneau.p.Color = BLANC:Lerp(OR, seg(t, P.ANNEAU[1] + 0.05, P.ANNEAU[2] + 0.05)) end
	if f.lune then
		local l = seg(t, P.LUNE, P.LUNE + 0.18)
		couche(f, f.lune, orbiteLune(f, B_, R, t) * CFrame.Angles(0, t, 0), 0.23 * R * math.max(outBack(l, 2), 0.02), l > 0 and not fin, tr)
	end

	-- LA NUIT : un coin de ciel s'ouvre derrière elle, il la suit
	if f.nuit then
		local ouvre = doux(seg(t, P.NUIT[1], P.NUIT[2]))
		local g = f.large * (0.35 + 0.65 * ouvre) * (1 - (f.court and 0.90 or 0.15) * doux(seg(t, P.PART, P.BRILLE - 0.1))) * (1 - 0.75 * in2(seg(t, P.BRILLE + 0.02, P.FIN)))
		local haut = workspace.CurrentCamera.CFrame.UpVector
		local d = (C - f.cam)
		if t >= P.PART and t < P.BRILLE then f.fond = math.clamp(math.min(rayon(f, C, d.Unit, f.fond + 4), rayon(f, C - HAUT * (0.42 * g), d.Unit, f.fond + 4)) - (0.42 * math.abs(d.Unit.Y) + 0.12) * g - 0.3, 0.1, f.fond) end -- (elle est penchée)
		local place = (t < P.PART and f.lieu or C) + d.Unit * f.fond + haut * (0.25 * R)
		f.hote.CFrame = CFrame.new(place)
		f.rA.Position, f.rB.Position = -haut * (g / 2), haut * (g / 2)
		local vue = ouvre * (1 - 0.85 * f.voileNuit) * (1 - seg(t, P.BRILLE - 0.02, P.BRILLE + 0.10)) * proche
		for _, q in ipairs(f.nuit) do
			local w = g * q.k
			if math.abs((q.w or 0) - w) > 0.01 * w then q.w = w q.b.Width0, q.b.Width1 = w, w end
			opacite(q, q.opm * vue * (q.scintille and 0.82 + 0.18 * math.sin(t * 9) or 1))
		end
	end

	-- LUMIÈRE, VAPEUR, ÉTINCELLES
	mettre(f, f.hP, CFrame.new(C))
	if f.lum then
		f.lum.Brightness = (1.5 * seg(t, P.LAVE[1], P.ECLAT) * chaud + 0.5 * pic(t - P.ANNEAU[1], 0.05, 0.4)) * (1 - f.fantome)
		if t >= P.OCEAN[1] and unique(f, "teinte", 1) then f.lum.Color = OR_CLAIR end
	end
	if t >= P.ECLAT and unique(f, "ferme", 1) then emettre(f.eBraises, 10 * f.lod) end
	if t >= P.OCEAN[1] + 0.04 and unique(f, "vapeur", 1) then emettre(f.eVapeur, 13 * f.lod * (1 - f.fantome)) end
	if t >= P.ANNEAU[1] + 0.03 and unique(f, "ding", 1) then
		emettre(f.eDing, 7 * f.lod)
		placerRepere(f, f.aEclat, C)
		emettre(f.eEclat, 1)
	end
	if t >= P.PART and t < P.BRILLE - 0.06 and unique(f, "file", math.floor((t - P.PART) / 0.04)) then
		placerRepere(f, f.aQueue, C)
		emettre(f.ePoudre, f.lod >= 0.8 and 2 or 1)
	end
	etoileFinale(f, t, P)
end

-- LA PLACE de la planète : son rayon, sa hauteur, et de combien elle s'écarte des murs. false : pas la place
local AUTOUR = {}
for i = 0, 23 do AUTOUR[i + 1] = Vector3.new(math.cos(i * PI / 12), 0, math.sin(i * PI / 12)) end
-- une boule de rayon r, partie de c, s'écarte des murs (L : la place libre dans chaque direction), de `portee` au plus
local function ecarter(L, r, c, portee)
	for _ = 1, 40 do
		local bouge = false
		for i, v in ipairs(AUTOUR) do
			local trop = r - (L[i] * 0.97 - c:Dot(v))
			if trop > 0.005 then c, bouge = c - v * (trop * 0.5), true end
		end
		if c.Magnitude > portee then c = c.Unit * portee end
		if not bouge then break end
	end
	return c
end
local function placerPlanete(f)
	local d = f.ecart
	local D = RAYON.D
	local voulu = (RAYON.pres + (RAYON.normal - RAYON.pres) * seg(d, D[1], D[2]) + (RAYON.loin - RAYON.normal) * seg(d, D[3], D[4])) * (1 + 0.02 * f.plus)
	local dessus = f.centre.Y + O.plafond(f, f.centre, 24) -- la hauteur du plafond
	local R = voulu
	while R >= R_MIN do
		local tete = R * (1.06 + 1.22 * MINI) + 0.2 -- (elle, debout, les bras levés)
		local y = math.min(math.max(f.ySol + DESSUS + 1.1 * R, f.centre.Y + 2.5), dessus - tete)
		if y - 1.32 * R > f.ySol + 0.1 then -- (l'anneau penche)
			local L = {}
			for i, v in ipairs(AUTOUR) do
				local l = LARGE * R + math.max(ECART_MAX, math.min(9 - d, RECULE)) + 0.5
				for _, h in ipairs({ y, y - 0.8 * R, y + 0.8 * R, f.centre.Y }) do l = math.min(l, rayon(f, Vector3.new(f.centre.X, h, f.centre.Z), v, l)) end
				L[i] = l
			end
			local recule = math.clamp(9 - d, 0, RECULE)
			local c = ecarter(L, LARGE * R + 0.1, f.away * recule, math.max(ECART_MAX, recule))
			local pire = 0
			for i, v in ipairs(AUTOUR) do pire = math.max(pire, LARGE * R - (L[i] * 0.97 - c:Dot(v))) end
			local lieu = Vector3.new(f.centre.X, y, f.centre.Z) + c
			if pire < 0.06 and O.libre(f, f.centre, lieu) then
				f.R, f.lieu, f.autour, f.libres, f.dessus = R, lieu, AUTOUR, L, dessus
				f.degage = ecarter(L, 2.3, Vector3.zero, 1.2) -- (elle roule : ses jambes ne passent pas dans le mur)
				f.saut = math.clamp((dessus - lieu.Y - tete) / R + 0.12, 0, 0.42) -- (de combien elle peut sauter)
				return dessus
			end
		end
		R = R > R_MIN + 0.01 and math.max(R * 0.84, R_MIN) or 0
	end
	return false
end

local function preparerPlanete(f)
	local dessus = placerPlanete(f)
	if not dessus then return false end
	local R = f.R
	f.G = math.clamp((f.haut - f.bas) / 5.4, 0.4, 2)
	f.fantome, f.voileNuit, f.dt = 0, 0, 0
	-- l'axe penche vers le tueur (il voit le dessus : elle y sera) et un peu de côté
	local axe = (HAUT - f.away * 0.70 + f.cote * 0.34).Unit
	f.axes = base(f.cote, axe, Vector3.zero).Rotation
	local devant = f.axes:VectorToObjectSpace(-f.away)
	f.cadrage = math.atan2(-devant.X, -devant.Z) -- (de quoi placer l'arbre et la lune par rapport au tueur)
	f.phase = f.cadrage + 1.0
	f.squelette = squelette(f)
	f.debout_ = CFrame.fromMatrix(Vector3.zero, f.away:Cross(HAUT), HAUT) -- (de profil : on voit la boule)
	f.debout_ = CFrame.fromMatrix(Vector3.zero, f.away, HAUT)
	-- en boule : son milieu et son rayon, pour qu'elle tienne dans la coque
	articuler(f, CFrame.new(), 1, BOULE, nil, 0)
	local lo, hi = Vector3.one * 1e6, Vector3.one * -1e6
	local function coins(e, fait)
		for i = 0, 7 do fait(e.w * (e.taille * Vector3.new(i % 2 - 0.5, math.floor(i / 2) % 2 - 0.5, math.floor(i / 4) - 0.5))) end
	end
	for i = 1, f.squelette.articules do
		coins(f.squelette.ordre[i], function(p)
			lo = Vector3.new(math.min(lo.X, p.X), math.min(lo.Y, p.Y), math.min(lo.Z, p.Z))
			hi = Vector3.new(math.max(hi.X, p.X), math.max(hi.Y, p.Y), math.max(hi.Z, p.Z))
		end)
	end
	local milieu, rayonBoule = (lo + hi) * 0.5, 0.5
	for i = 1, f.squelette.articules do
		coins(f.squelette.ordre[i], function(p) rayonBoule = math.max(rayonBoule, (p - milieu).Magnitude) end)
	end
	f.milieu, f.kBoule = milieu, math.clamp(0.93 * NAIT * R / rayonBoule, 0.12, 1)
	for i = f.squelette.articules + 1, #f.squelette.ordre do -- (des ailes, un grand chapeau : ils s'effacent avant que la coque se ferme)
		local e = f.squelette.ordre[i]
		coins(e, function(p) e.deborde = e.deborde or (p - milieu).Magnitude > 1.12 * rayonBoule end)
	end
	-- minuscule : la hauteur de ses pieds sous son bassin
	articuler(f, CFrame.new(), 1, PLANTEE, nil, 0)
	local bas, haut = math.huge, -math.huge
	for i = 1, f.squelette.articules do
		local e = f.squelette.ordre[i]
		local c = e.w
		local h = (math.abs(c.RightVector.Y) * e.taille.X + math.abs(c.UpVector.Y) * e.taille.Y + math.abs(c.LookVector.Y) * e.taille.Z) / 2
		bas, haut = math.min(bas, c.Y - h), math.max(haut, c.Y + h)
	end
	f.piedsMini = -bas
	f.kMini = MINI * R / math.max(haut - bas, 1)
	f.pose = {}
	for nom in pairs(PLANTEE) do f.pose[nom] = { 0, 0, 0 } end
	f.creuxDepart = f.lieu.Y - 1.35 * R > f.ySol and 1 or 0
	-- la place pour les plaques qui arrivent, et pour la lune
	local autour = 9
	for i = 1, 24, 4 do autour = math.min(autour, rayon(f, f.centre:Lerp(f.lieu, 0.6), AUTOUR[i], 5)) end
	f.orbite = 1
	for i = 1, 24 do f.orbite = math.min(f.orbite, (rayon(f, f.lieu, AUTOUR[i], 2.75 * R) / R - 0.33) / 2.38) end
	local orbite = f.axes * CFrame.Angles(0, f.cadrage, 0) * CFrame.Angles(0, 0, 0.42)
	f.etapes = {}
	f.etapes[1] = function()
		f.lave = cloner(f, "Lave", LAVE, true)
		f.plaques = {}
		for i = 1, PLAQUES do
			local e = cloner(f, "Plaque_" .. i, BASALTE)
			local d = e.g.rel.Position.Unit
			table.insert(f.plaques, { e = e, dir = d, loin = math.clamp(hasard(3.0, 4.6), 0.5, math.max(autour - R, 0.5)), tour = hasard(1.6, 2.6) * (i % 2 == 0 and 1 or -1) })
		end
		-- (elles se ferment du dessous vers le dessus, de plus en plus vite)
		local L = table.clone(f.plaques)
		table.sort(L, function(a, b) return a.dir.Y < b.dir.Y end)
		for i, q in ipairs(L) do
			q.t = P.PLAQUES[1] + (P.PLAQUES[2] - P.PLAQUES[1]) * ((i - 1) / (PLAQUES - 1)) ^ 0.75
			local t = math.max(q.t - P.VOLE, 0) -- (une caisse là d'où elle vient : elle part de plus près)
			local v = CFrame.fromAxisAngle(HAUT, q.tour) * f.axes * CFrame.Angles(0, tourne(f, t), 0) * q.dir
			q.loin = math.clamp(rayon(f, centrePlanete(f, t), v, q.loin + 0.7 * R) - 0.7 * R, 0.5, q.loin)
		end
	end
	f.etapes[2] = function()
		f.roche, f.ocean, f.vert, f.nuages = cloner(f, "Roche", CROUTE), cloner(f, "Ocean", BRAS), cloner(f, "Vert", VERT), cloner(f, "Nuages", BLANC)
		f.anneau = cloner(f, "Anneau_Or", OR)
		if f.lod >= 0.7 then f.arbre = cloner(f, "Arbre", BLANC) end
		local monte = 2.38 * R * math.sqrt(math.max(1 - orbite.UpVector.Y ^ 2, 0)) + 0.3 * R
		if f.lod >= 0.7 and f.orbite > 0.92 and f.lieu.Y - monte > f.ySol and f.lieu.Y + monte < dessus then 
			local passe = true -- (une caisse sur son chemin : pas de lune)
			for t = P.LUNE, P.PART + 0.1, 0.07 do
				local v = orbiteLune(f, f.axes + f.lieu, f.R, t).Position - f.lieu
				passe = passe and O.libre(f, f.lieu, f.lieu + v * 1.12)
			end
			if passe then f.lune = cloner(f, "Lune", CREME) end
		end -- (elle passe au large de l'anneau, ou elle n'est pas là)
	end
	f.etapes[3] = function()
		local D = f.dossier
		f.hote = O.hote(CFrame.new(f.lieu), nil, D)
		f.hP = O.hote(CFrame.new(f.lieu), Vector3.one * (1.5 * R), D)
		-- la nuit, derrière elle
		f.fond = math.clamp(rayon(f, f.lieu, (f.lieu - f.cam).Unit, 3.4 * R) - 1.75 * R, 0.1, 1.6 * R) -- (loin du mur : elle est grande, et penchée)
		f.large = 6.4 * R
		local cam = workspace.CurrentCamera.CFrame
		local p = f.lieu + (f.lieu - f.cam).Unit * f.fond
		for i = 0, 7 do
			local a = i * PI / 4
			f.large = math.min(f.large, 2 * rayon(f, p, cam.RightVector * math.cos(a) + cam.UpVector * math.sin(a), 3.0 * R))
		end
		if image("nuit") and f.large > 2.2 * R then
			f.rA, f.rB = repere(f, f.lieu), repere(f, f.lieu)
			f.nuit = {}
			local function pan(nom, teinte, emission, op, k, z, scintille)
				local q = voilage(f, nom, teinte, emission, z)
				if q then
					q.b.Attachment0, q.b.Attachment1, q.opm, q.k, q.scintille = f.rA, f.rB, op, k, scintille
					table.insert(f.nuit, q)
				end
			end
			pan("nuit", CIEL, 0, OPACITE.nuit, 1, -0.3)
			if f.lod >= 0.8 then pan("nebuleuse", BRAS:Lerp(ROSE, 0.60), 0.6, OPACITE.nebuleuse, 0.94, -0.2) end
			pan("semis", NOYAU:Lerp(BLANC, 0.4), 1, 0.95, 0.96, -0.1, true)
		end
		preparerChemin(f, f.lieu, dessus - f.lieu.Y - R)
		preparerFin(f)
		local place = math.clamp((autour - R) / 2, 0.25, 1)
		f.eBraises = grain(f.hP, "lueur", {
			Color = ColorSequence.new(NOYAU, LAVE), Lifetime = nombre(0.25, 0.50), Speed = nombre(3 * place, 8 * place), SpreadAngle = Vector2.new(180, 180), Drag = 4, Acceleration = Vector3.new(0, 2, 0),
			Size = suite(0, 0.34, 1, 0.05), Transparency = suite(0, 0, 0.7, 0.2, 1, 1),
		})
		f.eVapeur = O.emetteur(f.hP, {
			Texture = image("bouffee"), Color = ColorSequence.new(BLANC), LightEmission = 0, LightInfluence = 0.6, Lifetime = nombre(0.28, 0.46), Speed = nombre(1.8 * place, 3.8 * place),
			SpreadAngle = Vector2.new(180, 180), Drag = 3, Acceleration = Vector3.new(0, 1.5, 0), Rotation = nombre(-20, 20), RotSpeed = nombre(-30, 30), ZOffset = 0.8 * R,
			Size = suite(0, 0.5 * R, 0.4, 1.15 * R, 1, 1.5 * R), Transparency = suite(0, 0.25, 0.4, 0.45, 1, 1),
		})
		local hA = O.hote(CFrame.new(f.lieu) * f.axes, Vector3.new(3.6 * R, 0.1, 3.6 * R), D)
		f.eDing = grain(hA, "eclat", {
			Color = ColorSequence.new(NOYAU, OR_CLAIR), EmissionDirection = Enum.NormalId.Top, SpreadAngle = Vector2.new(20, 20), Speed = nombre(0.3, 1.2), Lifetime = nombre(0.30, 0.55),
			ZOffset = 0.3, Size = suite(0, 0.1, 0.3, 0.85 * R, 1, 0.1), Transparency = suite(0, 0, 0.6, 0.2, 1, 1), Shape = Enum.ParticleEmitterShape.Disc, ShapeStyle = Enum.ParticleEmitterShapeStyle.Surface,
		})
		f.aEclat = repere(f, f.lieu)
		f.eEclat = grain(f.aEclat, "eclat", { Lifetime = nombre(0.30, 0.30), ZOffset = 2.0 * R, Size = suite(0, 1.2 * R, 0.25, 3.6 * R, 1, 1.2 * R), Transparency = suite(0, 0.3, 0.4, 0.55, 1, 1) })
		f.aQueue = repere(f, f.lieu)
		f.ePoudre = grain(f.aQueue, "eclat", {
			Color = ColorSequence.new(NOYAU, OR_CLAIR), Lifetime = nombre(0.16, 0.28), Speed = nombre(0.3, 1.5), SpreadAngle = Vector2.new(180, 180), Drag = 2,
			Size = suite(0, 1.1 * f.K, 1, 0.1), Transparency = suite(0, 0, 0.6, 0.3, 1, 1),
		})
		if f.lod >= 0.9 then f.lum = O.lumiereFinisher(f, f.hP, LAVE, 13) end
		f.etapes.fini = true
	end
	return true
end

---------------------------------------------------------------------------
-- SONS, IMAGE PAR IMAGE, DÉMARRAGE
---------------------------------------------------------------------------
local BRUITS = { -- (tant que nos sons ne sont pas en ligne) moment, bruit, volume, hauteur
	normal = { { 0.02, "CLIC", 0.45, 0.9 }, { 0.14, "CLIC", 0.45, 1.1 }, { 0.24, "CLIC", 0.45, 1.3 }, { 0.33, "CLIC", 0.45, 1.5 }, { 0.41, "CLIC", 0.5, 1.8 }, { 1.27, "WHOOSH", 0.55, 1.3 } },
	special = { { 0.20, "CLUNK", 0.35, 1.3 }, { 0.33, "CLUNK", 0.4, 1.1 }, { 0.50, "CLUNK", 0.8, 0.7 }, { 1.46, "WHOOSH", 0.5, 0.8 }, { 2.30, "CLAC", 0.5, 1.9 }, { 2.90, "WHOOSH", 0.6, 1.0 } },
}
local function jouerSon(f, t)
	local cle = f.C.SON
	if not f.son and t <= 0.12 and B.pret(SON[cle]) then
		f.son = B.jouer(SON[cle], VOLUME[cle] * f.volume, f.vitesse, f.C.FIN / f.vitesse + 0.5, f.dossier)
		if t > 0.02 then f.son.TimePosition = t end
	end
	local L = BRUITS[cle]
	while not f.son and L[f.bruit] and t >= L[f.bruit][1] do
		local s = L[f.bruit]
		f.bruit = f.bruit + 1
		B.jouer(O.PSE[s[2]], s[3] * f.volume, s[4], 1.5, f.dossier)
	end
end
local function maj(f, t, dt)
	f.dt = dt or 0
	jouerSon(f, t)
	O.image(f, f.dessin, t, dt)
end

local function commencer(C, preparer, dessin, modele, impact, posTueur, serie, dossierParent, charge)
	local f = O.finisher(C.special and "FinisherNewPlanet" or "FinisherConstellation", C, modele, impact, posTueur, serie, dossierParent, charge)
	if not f then return nil end
	f.maj, f.dessin, f.bruit = maj, dessin, 1
	f.cam = workspace.CurrentCamera.CFrame.Position
	f.oeil = typeof(posTueur) == "Vector3" and posTueur + HAUT * 1.6 or f.cam
	f.ecart = ((f.centre - f.oeil) * Vector3.new(1, 0, 1)).Magnitude
	f.K = 1
	local ok, place = pcall(preparer, f)
	if not ok or place == false then -- (rien ne reste derrière ; en erreur, Finishers fait disparaître le corps à M.eclat)
		f.dossier:Destroy()
		if not ok then error(place, 0) end
		return nil
	end
	jouerSon(f, 0)
	return f
end

function M.estSpecial(serie) return (tonumber(serie) or 0) >= M.SERIE_SPECIAL end
function M.eclat(serie) return M.estSpecial(serie) and P.ECLAT or N.ECLAT end

-- CONSTELLATION, quelle que soit la série
function M.constellation(modele, impact, posTueur, serie, dossierParent, charge)
	if not charger() then return nil end
	return commencer(N, preparerConstellation, dessinerConstellation, modele, impact, posTueur, math.max(1, math.floor(tonumber(serie) or 1)), dossierParent, charge)
end
function M.demarrer(modele, impact, posTueur, serie, dossierParent, charge)
	if not charger() then return nil end
	if M.estSpecial(serie) then
		local f = commencer(P, preparerPlanete, dessinerPlanete, modele, impact, posTueur, math.floor(tonumber(serie)), dossierParent, charge)
		if f then return f end -- (sinon : pas la place d'une planète)
	end
	return M.constellation(modele, impact, posTueur, serie, dossierParent, charge)
end

return M
