--[[
	SIX SHOTS — « ONE WAY TICKET », LE FINISHER DU SHERIFF LAST TRAIN (MYTHIC, 2027-01-01). ModuleScript « FinisherSheriffLastTrain » dans
	ReplicatedStorage. À 5 kills d'affilée et plus, il passe la main à « FinisherSheriffLastTrainNuit » (NIGHT EXPRESS) ; si ce module n'est pas
	là, ou s'il n'a pas la place (il rend nil), c'est le billet.
	Objets : ReplicatedStorage.SheriffLastTrainEffets (docs/bundles/finishers/one_way_ticket/objets.py). Images : billet.py, textures.py.
	Moments (docs/bundles/DIRECTION_ARTISTIQUE.md §3.6, le son est calé dessus) :
	  0,00 elle se fige. 0,18 0,32 0,46 un billet de train géant sort du sol derrière elle, trois « tac ». 0,62 elle est plaquée dessus : une
	  gravure à l'encre brune. 1,05 une pince de contrôleur arrive. 1,25 CLAC : elle poinçonne le COIN, une roue, huit confettis. 1,40 la cloche.
	  1,45 à 1,95 le souffle d'un train qu'on ne voit pas : le billet se plie, s'envole, tourne deux fois, se défait en vapeur. 2,30 plus rien.
	LE BILLET est une chaîne de 9 bandes rigides : il sort de sa fente sans jamais passer sous le sol (la bande du bas est raccourcie), il se
	courbe, il ondule. LA GRAVURE est son vrai corps : articulé à plat, réduit, écrasé sur le papier, teint à l'encre ; chaque membre suit sa bande.
	ÉQUITÉ : un adversaire que CET écran pourrait voir passe derrière le billet : il devient translucide en 0,1 s (voir `derriere`).
	Tout est local, sans collision ni ombre, et disparaît à la fin. Chiffres et essais : NOTES.md.
]]
local M = {}
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local COULEURS = require(ReplicatedStorage:WaitForChild("CouleursSkins"))
local Color3 = COULEURS.pour(script) -- couleurs à 10 Robux : voir CouleursSkins
local Players = game:GetService("Players")
local O = require(ReplicatedStorage:WaitForChild("OutilsPremium"))
local seg, out3, in2, doux, outBack = O.seg, O.out3, O.in2, O.doux, O.outBack
local nombre, suite, emettre, unique, hasard = O.nombre, O.suite, O.emettre, O.unique, O.hasard

---------------------------------------------------------------------------
-- RÉGLAGES
---------------------------------------------------------------------------
local SON = { normal = "rbxassetid://127968174695742" } -- SL_Finisher.wav (à 0 : des bruits du jeu, aux mêmes moments)
local VOLUME = 1.1
local IMAGES = {
	billet = "rbxassetid://140214865763515",  -- OW_Billet.png (à 0 : un carton crème, sans dessin)
	visage = "rbxassetid://73529635219145",  -- OW_Visage.png (à 0 : elle garde son visage, à l'encre)
	souffle = "rbxassetid://71804300757884", -- OW_Souffle.png (à 0 : pas de traînées d'air)
	bouffee = "rbxassetid://124907795471858", -- LT_Bouffee.png : la vapeur du couteau, déjà en ligne
}
local BILLETS = { -- le même billet, imprimé pour chaque couleur à 10 Robux (à 0 : celui de base)
	GoldenSpike = "rbxassetid://116310179176919", -- OW_Billet_GoldenSpike.png
	Snowplow = "rbxassetid://118875567964640",    -- OW_Billet_Snowplow.png
	Turquoise = "rbxassetid://112655065148571",   -- OW_Billet_Turquoise.png
	NightOwl = "rbxassetid://91599851030095",    -- OW_Billet_NightOwl.png
}
M.SERIE_SPECIAL = 5
local C = {
	FIN = 2.30, ECLAT = 0.62,
	TACS = { 0.18, 0.32, 0.46 }, HAPPE = { 0.45, 0.60 }, APLATIT = { 0.585, 0.625 },
	PINCE = { 1.02, 1.17 }, CLAC = 1.25, ROUVRE = { 1.32, 1.42 }, REPART = { 1.37, 1.53 },
	CLOCHE = 1.40, VENT = 1.43, PLIE = { 1.43, 1.60 }, VOL = { 1.50, 1.97 }, FOND = { 1.83, 1.97 },
}
M.NORMAL, M.IMAGES = C, IMAGES

local PRES = { 5, 12, 0.66 }      -- tueur à moins de 5 studs : le billet à 66 % ; pleine taille à 12
local K_MIN = 0.33                -- (une place de 2,3 studs de large) en dessous : pas de billet, elle part dans une bouffée
local RECUL = { 0.50, 1.35 }      -- (studs) le billet passe à cette distance derrière elle
local SAUT = 3                    -- (studs) plus près du sol que ça, le billet sort du sol ; plus haut, il sort de l'air, sous ses pieds
local PLAT = 0.07                 -- épaisseur de la gravure (1 = son corps)
local ECHELLE = 0.80              -- sa taille sur le papier, au plus
local OPACITE = { derriere = 0.70, pres = 0.75 } -- transparence du billet devant un adversaire, et tout contre l'oeil

-- les teintes repères. L'encre, le papier et le rouge suivent l'image de chaque couleur (les PALETTES de billet.py) : Color3.new n'est pas
-- reteinté par CouleursSkins ; les quatre autres passent par lui
local ENCRES = {
	base = { papier = { 245, 229, 191 }, encre = { 66, 38, 26 }, rouge = { 158, 32, 20 } },
	GoldenSpike = { papier = { 243, 230, 194 }, encre = { 84, 56, 20 }, rouge = { 186, 118, 14 } },
	Snowplow = { papier = { 224, 232, 238 }, encre = { 22, 46, 92 }, rouge = { 206, 92, 18 } },
	Turquoise = { papier = { 243, 233, 210 }, encre = { 14, 66, 70 }, rouge = { 200, 82, 62 } },
	NightOwl = { papier = { 226, 216, 236 }, encre = { 48, 28, 92 }, rouge = { 176, 118, 10 } },
}
local AUCUNE = "rbxassetid://0"
local COULEUR = string.match(script:GetAttribute("Variante") or "", "_(%a+)$")
local BILLET = BILLETS[COULEUR] and BILLETS[COULEUR] ~= AUCUNE and BILLETS[COULEUR] or IMAGES.billet
local function encre(nom)
	local c = (BILLET ~= IMAGES.billet and ENCRES[COULEUR] or ENCRES.base)[nom]
	return Color3.new(c[1] / 255, c[2] / 255, c[3] / 255)
end
local PAPIER, ENCRE, ROUGE = encre("papier"), encre("encre"), encre("rouge")
local LAITON = Color3.fromRGB(216, 160, 70)   -- la pince, la fente
local ACIER = Color3.fromRGB(186, 192, 201)   -- le poinçon, le ressort
local VAPEUR = Color3.fromRGB(246, 249, 255)  -- la vapeur, le souffle
local LUEUR = Color3.fromRGB(200, 118, 44)    -- la petite lumière chaude
local BLANC = Color3.new(1, 1, 1)
local HAUT = Vector3.yAxis
local PI = math.pi

-- le modèle (objets.py), en studs
local COUPES = { 0, 1, 2, 3, 4, 5, 6, 6.85, 7.70, 9 } -- les bords des bandes
local NB, H, L, EP = 9, 9, 5.4, 0.08
local MILIEU = 4.5                -- le billet tourne autour de là
local SOCLE = 0.17                -- le bas du billet est dans la fente, à cette hauteur
local FENTE = { 3.15, 0.66 }      -- demi-largeur, demi-profondeur de la fente
local QUAI, CIEL, BORD = 2.38, 6.42, 1.92 -- la fenêtre du billet : le quai, le filet sous ONE WAY, les côtés
local ROUE = Vector3.new(1.94, 8.22, 0)   -- centre de la roue à poinçonner (x : vers la droite du lecteur)
local PIVOT, LONG = 1.30, 4.35    -- la pince : sa vis, sa longueur depuis le bec

local function image(nom) return IMAGES[nom] ~= AUCUNE and IMAGES[nom] or nil end
local B = O.banque("SheriffLastTrainFinisher", SON, {}, {})

-- objets d'effets (lus une seule fois)
local NOMS = { "Billet_9G", "Billet_9D", "Fente", "Pince_Haut_Laiton", "Pince_Haut_Acier", "Pince_Bas_Laiton", "Pince_Bas_Acier", "Confetti", "Hachures", "Tampon" }
for i = 1, NB do table.insert(NOMS, "Billet_" .. i) end
local gab
local function charger()
	if not gab then
		local g = O.gabarits(ReplicatedStorage:FindFirstChild("SheriffLastTrainEffets"))
		for _, nom in ipairs(g and NOMS or {}) do
			if not g[nom] then return nil end -- (modèle pas encore arrivé en entier : ce kill se fera sans billet)
		end
		gab = g
	end
	return gab
end

-- (PretChargement la garde dessinée avec l'arme, sinon le billet sortait gris au premier kill) l'image des bandes, pour cette couleur
-- du skin (nil : celle d'origine), et une pièce qui la porte : dossier, nom
function M.peinture(couleur)
	local c = BILLETS[string.match(couleur or "", "_(%a+)$") or ""]
	return c and c ~= AUCUNE and c or IMAGES.billet, "SheriffLastTrainEffets", "Billet_1"
end

-- NIGHT EXPRESS, dans la même couleur ; nil tant que son module n'est pas dans le jeu
local NUIT = "FinisherSheriffLastTrainNuit"
local nuit
local function expressDeNuit()
	if nuit == nil then
		local source = ReplicatedStorage:FindFirstChild(NUIT)
		if not source then return nil end
		local ok, mod = pcall(require, source)
		if ok then ok, mod = pcall(COULEURS.choisir, mod, NUIT, script:GetAttribute("Variante")) end
		nuit = ok and type(mod) == "table" and type(mod.demarrer) == "function" and mod or false
		if not nuit then warn("[SIX SHOTS] " .. NUIT .. " : " .. tostring(mod)) end
	end
	return nuit or nil
end

task.spawn(function()
	if ReplicatedStorage:WaitForChild("SheriffLastTrainEffets", 20) then
		pcall(O.precharger, ReplicatedStorage.SheriffLastTrainEffets, { BILLET ~= AUCUNE and BILLET or nil, image("bouffee"), image("visage"), image("souffle") })
		pcall(charger)
	end
	if ReplicatedStorage:WaitForChild(NUIT, 20) then expressDeNuit() end
end)

---------------------------------------------------------------------------
-- LA VICTIME : ses membres, posés un par un autour des articulations R15 (le squelette du LAST TRAIN du couteau)
-- angles en radians : rx > 0 = le bras vers l'avant ; rz = dans le plan du papier
---------------------------------------------------------------------------
-- figée : elle se redresse, les bras s'écartent (s'ajoute à sa pose du moment)
local FIGEE = {
	Waist = { 0.10, 0, 0 }, Neck = { 0.10, 0, 0 }, RightShoulder = { 0.30, 0, 0.35 }, LeftShoulder = { 0.30, 0, -0.35 },
	RightElbow = { 0.55, 0, 0 }, LeftElbow = { 0.55, 0, 0 }, RightHip = { 0.06, 0, 0.04 }, LeftHip = { 0.06, 0, -0.04 }, RightKnee = { -0.12, 0, 0 }, LeftKnee = { -0.12, 0, 0 },
}
-- gravée : debout sur le quai, une main levée (« oh ! »), l'autre le long du corps, la tête un peu penchée. Tout est dans le plan du papier (rz seul)
local GRAVEE = {
	Waist = 0.03, Neck = -0.12, RightShoulder = 2.15, RightElbow = 0.62, RightWrist = 0.10, LeftShoulder = -0.40, LeftElbow = 0.26, LeftWrist = 0.05,
	RightHip = 0.10, LeftHip = -0.15, RightKnee = -0.05, LeftKnee = 0.08, RightAnkle = -0.05, LeftAnkle = 0.07,
}

-- { ordre = { membre... } parents d'abord, racine, articules } ; chaque membre : p, w0 (place au kill), w (place du moment),
-- c0 / c1inv (l'articulation chez le parent, chez lui), T0 (son angle au kill), suit (cheveux, chapeau, vêtement 3D)
local function squelette(f)
	local parPiece, liste, racine = {}, {}, nil
	for _, m in ipairs(f.corps.membres) do
		local e = { p = m.p, w0 = m.cf0, w = m.cf0, t0 = m.t0, c0c = m.c0, taille = m.p.Size, decals = {} }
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
			if d:IsA("Motor6D") and GRAVEE[d.Name] and parPiece[d.Part0] and parPiece[d.Part1] then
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
				autre.but = CFrame.Angles(0, 0, GRAVEE[j.nom] or 0)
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

local function reduit(c, s) return s == 1 and c or CFrame.new(c.Position * s) * c.Rotation end
-- pose tout le corps (e.w) : sa racine, sa taille, à quel point elle est figée, puis gravée (0 à 1)
local function articuler(f, racine, s, pr, v)
	for _, e in ipairs(f.squelette.ordre) do
		if not e.parent then
			e.w = racine
		elseif e.c0 then
			local T, a = e.T0, FIGEE[e.nom]
			if a and pr > 0 and v < 1 then T = CFrame.Angles(a[1] * pr * f.tendus, 0, a[3] * pr * f.ecarte) * T end
			if v >= 1 then T = e.but elseif v > 0 then T = T:Lerp(e.but, v) end
			e.w = e.parent.w * reduit(e.c0, s) * T * reduit(e.c1inv, s)
		else
			e.w = e.parent.w * reduit(e.rel, s)
		end
	end
end
local AXES = { "RightVector", "UpVector", "LookVector" }
-- l'axe de la pièce le plus proche de la normale du papier (1, 2, 3) ; et la pièce redressée pour qu'il le soit exactement
local function redresser(c, n)
	local meilleur, axe, d = 0, 1, 0
	for i, nom in ipairs(AXES) do
		local x = c[nom]:Dot(n)
		if math.abs(x) > meilleur then meilleur, axe, d = math.abs(x), i, x end
	end
	local a = c[AXES[axe]] * (d < 0 and -1 or 1)
	local x = a:Cross(n)
	if x.Magnitude < 1e-4 then return c, axe end
	return CFrame.new(c.Position) * CFrame.fromAxisAngle(x.Unit, math.atan2(x.Magnitude, a:Dot(n))) * c.Rotation, axe
end
-- un membre à la taille s, écrasé de k le long d'un de ses axes
local function ecraser(e, s, axe, k)
	local v = Vector3.new(s * (axe == 1 and k or 1), s * (axe == 2 and k or 1), s * (axe == 3 and k or 1))
	local t = e.taille * v
	e.p.Size = Vector3.new(math.max(t.X, 0.002), math.max(t.Y, 0.002), math.max(t.Z, 0.002))
	if e.sm and e.sm.Parent then e.sm.Scale, e.sm.Offset = e.smTaille * v, e.smPlace * v end
end
local function mettre(f, p, c)
	table.insert(f.bulkP, p)
	table.insert(f.bulkC, c)
end
local function opacite(e, k) -- (k : 0 visible, 1 disparue)
	if e.k == k then return end
	e.k = k
	e.p.Transparency = e.t0 + (1 - e.t0) * k
	for _, x in ipairs(e.decals) do x.p.Transparency = e.sansVisage and 1 or x.t0 + (1 - x.t0) * k end
end
local function effacer(f)
	if not unique(f, "cache", 1) then return end
	O.cacherCorps(f.modele)
	for _, e in ipairs(f.squelette.ordre) do e.k = 1 end
end

-- À L'ENCRE : plus de texture ni de vêtement ; clair ou foncé comme avant, mais entre le papier et l'encre. Elle reste reconnaissable
local function encrer(f)
	local habits = { Shirt = false, Pants = false }
	for _, x in ipairs(f.modele:GetChildren()) do
		for nom in pairs(habits) do
			if x:IsA(nom) then habits[nom] = true end
		end
		if x:IsA("Shirt") or x:IsA("Pants") or x:IsA("ShirtGraphic") then x:Destroy() end
	end
	for _, e in ipairs(f.squelette.ordre) do
		local p, c, nom = e.p, e.c0c, e.p.Name
		local ton = 0.20 + 0.78 * (0.30 * c.R + 0.59 * c.G + 0.11 * c.B)
		local habille = false
		pcall(function()
			for _, x in ipairs(p:GetChildren()) do
				if x:IsA("SurfaceAppearance") then habille = true x:Destroy() end
			end
			if p:IsA("MeshPart") and p.TextureID ~= "" then habille = true p.TextureID = "" end
			local sm = p:FindFirstChildWhichIsA("SpecialMesh")
			if sm and sm.TextureId ~= "" then habille = true sm.TextureId = "" end
			p.Material = Enum.Material.SmoothPlastic
			p.Reflectance = 0
		end)
		if habits.Shirt and (string.find(nom, "Torso", 1, true) or string.find(nom, "UpperArm", 1, true)) then ton = 0.66
		elseif habits.Pants and string.find(nom, "Leg", 1, true) then ton = 0.46
		elseif nom == "Head" then ton = math.max(ton, 0.90)
		elseif habille then ton = e.suit and 0.24 or ton end
		p.Color = ENCRE:Lerp(PAPIER, ton)
		for _, x in ipairs(e.decals) do
			if nom == "Head" and f.visage then e.sansVisage = true x.p.Transparency = 1 else pcall(function() x.p.Color3 = ENCRE:Lerp(PAPIER, 0.35) end) end
		end
	end
end

---------------------------------------------------------------------------
-- LES OBJETS
---------------------------------------------------------------------------
-- une pièce du modèle, étirée de (kx, ky, kz) dans le repère de l'objet ; sa taille n'est réécrite que si elle change
local function poser(f, e, cf, k)
	if typeof(k) == "number" then k = Vector3.new(k, k, k) end
	if e.kv == nil or (e.kv - k).Magnitude > 0.002 then
		e.kv = k
		local s, t = e.g.rel:VectorToObjectSpace(k), e.g.taille
		e.p.Size = Vector3.new(math.max(t.X * math.abs(s.X), 0.002), math.max(t.Y * math.abs(s.Y), 0.002), math.max(t.Z * math.abs(s.Z), 0.002))
	end
	mettre(f, e.p, cf * CFrame.new(e.g.rel.Position * k) * e.g.rel.Rotation)
end
local function voir(e, tr)
	if e and e.tr ~= tr then
		e.tr = tr
		e.p.Transparency = tr
	end
end
local function cloner(f, nom, couleur, matiere)
	local e = O.cloner(gab, nom, f.dossier, { Color = couleur, Material = matiere or Enum.Material.SmoothPlastic, Transparency = 1 })
	e.tr = 1
	return e
end

-- LE BILLET : `base` = le milieu de son bord du bas ; `sorti` = combien de studs (du modèle) sont dehors ; angle(i) = le pli au bas de la bande i
-- (en positif, le haut part vers l'arrière) ; k = son échelle. Range la place de chaque bande : la gravure s'y accroche
local function poserBillet(f, base, sorti, angle, k, tr)
	local r, dehors = base, sorti - H
	for i = 1, NB do
		local e = f.bandes[i]
		local b0, b1 = COUPES[i], COUPES[i + 1]
		local bas, haut = math.max(b0 + dehors, 0), b1 + dehors
		if i == 1 then r = r * CFrame.new(0, bas * k, 0) end
		local visible = haut > 0.03
		if visible then
			r = r * CFrame.Angles(angle(i), 0, 0)
			local y = (haut - bas) / (b1 - b0)
			poser(f, e, r * CFrame.new(0, -b0 * y * k, 0), Vector3.new(k, k * y, k))
			e.cf = r
			r = r * CFrame.new(0, (haut - bas) * k, 0)
		end
		voir(e, visible and tr or 1)
	end
end
local function surBillet(f, p) -- (un point du billet, en studs du modèle) -> la bande, et sa place au-dessus du bas de celle-ci
	local i = 1
	while i < NB and p.Y >= COUPES[i + 1] do i = i + 1 end
	return f.bandes[i], Vector3.new(p.X, p.Y - COUPES[i], p.Z)
end
local function lieuRoue(f, k) -- le centre de la roue à poinçonner, sur la face
	local e, p = surBillet(f, Vector3.new(-ROUE.X * f.sens, ROUE.Y, -EP / 2))
	return e.cf * CFrame.new(p * k)
end

---------------------------------------------------------------------------
-- ÉQUITÉ
---------------------------------------------------------------------------
-- un adversaire que cet écran verrait, sans le billet, est-il derrière lui ? (un rayon contre la map seulement si la ligne de vue traverse le
-- billet : celui qui est caché par un mur ne change rien, le billet ne trahit donc personne)
local function derriere(f)
	local base, k = f.place, f.k
	local o = base:PointToObjectSpace(f.cam)
	local function cache(perso)
		if perso == f.modele or not perso then return false end
		local h, racine = perso:FindFirstChildWhichIsA("Humanoid"), perso:FindFirstChild("HumanoidRootPart")
		if not racine or (h and h.Health <= 0) then return false end
		for _, y in ipairs({ 1.5, -0.5 }) do
			local p = racine.Position + HAUT * y
			local q = base:PointToObjectSpace(p)
			if q.Z * o.Z < 0 then
				local x = o:Lerp(q, o.Z / (o.Z - q.Z))
				if math.abs(x.X) < (L / 2 + 0.6) * k + 0.8 and x.Y > -1 and x.Y < H * k + 1 and O.libre(f, f.cam, p) then return true end
			end
		end
		return false
	end
	for _, j in ipairs(Players:GetPlayers()) do
		if j ~= Players.LocalPlayer and cache(j.Character) then return true end
	end
	local bots = workspace:FindFirstChild("ArenaBots")
	for _, b in ipairs(bots and bots:GetChildren() or {}) do
		if b:IsA("Model") and cache(b) then return true end
	end
	return false
end
-- à quel point le billet se voit (1 = plein)
local function plein(f, t, dt)
	if t >= (f.verif or 0) then
		f.verif = t + 1 / 15
		if derriere(f) then f.libreA = t + 0.25 end
	end
	local but = t < (f.libreA or 0) and 1 or 0
	f.fantome = but > f.fantome and math.min(f.fantome + dt / 0.09, 1) or math.max(f.fantome - dt / 0.20, but)
	local q = f.place:PointToObjectSpace(f.cam)
	local x = Vector3.new(math.max(math.abs(q.X) - L / 2 * f.k, 0), math.max(-q.Y, q.Y - H * f.k, 0), q.Z).Magnitude
	return (1 - OPACITE.derriere * f.fantome) * (1 - OPACITE.pres * (1 - seg(x, 1.5, 4.0)))
end

---------------------------------------------------------------------------
-- LE DESSIN
---------------------------------------------------------------------------
local SECOURS = { -- (tant que SL_Finisher n'est pas en ligne) moment, bruit, volume, hauteur
	{ 0.18, "CLIC", 0.55, 0.80 }, { 0.32, "CLIC", 0.60, 0.95 }, { 0.46, "CLIC", 0.65, 1.12 }, { 0.62, "CLUNK", 0.85, 0.70 }, { 1.25, "CLAC", 0.80, 1.15 }, { 1.45, "WHOOSH", 0.60, 0.80 },
}
local function jouerSon(f, t)
	if not f.son and t <= 0.16 and B.pret(SON.normal) then
		f.son = B.jouer(SON.normal, VOLUME * f.volume, f.vitesse, C.FIN / f.vitesse + 0.5, f.dossier)
		if t > 0.02 then f.son.TimePosition = t end
	end
	while not f.son and SECOURS[f.bruit] and t >= SECOURS[f.bruit][1] do
		local s = SECOURS[f.bruit]
		f.bruit = f.bruit + 1
		if B.pret(O.PSE[s[2]]) then B.jouer(O.PSE[s[2]], s[3] * f.volume, s[4] * f.vitesse, 1.5, f.dossier) end
	end
end

-- combien de studs sont sortis : trois coups de distributeur, secs, avec un petit dépassement
local function sortie(t)
	local s = 0
	for _, a in ipairs(C.TACS) do s = s + 3 * outBack(seg(t, a - 0.02, a + 0.065), 1.1) end
	return s
end
local function ressort(t, a, freq, amorti) -- une vibration qui part de a et s'éteint
	local x = t - a
	return x > 0 and math.sin(x * freq) * math.exp(-x * amorti) or 0
end
-- le pli au bas de la bande i, tant que le billet est dans sa fente : il tremble à chaque « tac », cède quand elle arrive, sursaute au CLAC
local function pliFente(f, t)
	local a = 0
	for _, x in ipairs(C.TACS) do a = a + 0.55 * ressort(t, x, 42, 13) end
	a = a + 1.5 * ressort(t, C.ECLAT - 0.01, 30, 9) + 0.8 * ressort(t, C.CLAC, 46, 12)
	local v = doux(seg(t, C.PLIE[1], C.PLIE[2]))
	local flexion = math.clamp(a, -1.5, 1) * f.souple
	return function(i)
		if i == 1 then return 0 end
		return flexion * (0.5 + 0.11 * i) * (1 - v) + v * f.onde * math.sin(i * 0.72 - (t - C.PLIE[1]) * 15 + 0.6)
	end
end

-- où est le milieu de son bord du bas, et sa taille (1 = entière), quand le vent le prend : il s'avance s'il y a un mur derrière, s'arrache,
-- monte, file à droite, tourne deux fois sur lui-même en penchant, comme une feuille
local function envol(f, t)
	local r = 1 + (f.petit - 1) * doux(seg(t, C.VENT, C.VOL[1] + 0.07))
	local x = seg(t, C.VOL[1], C.VOL[2])
	local y = seg(t, C.VOL[1] + 0.03, C.VOL[2])
	local p = f.place * Vector3.new(0, MILIEU * f.k, 0) + f.droite * (f.vol.X * x ^ 1.5) + HAUT * (f.vol.Y * (0.5 * out3(x) + 0.5 * x)) + f.normale * (f.vol.Z * doux(seg(t, C.VENT, C.VOL[1] + 0.07)))
	return CFrame.new(p) * CFrame.fromAxisAngle(f.normale, -f.penche * doux(seg(x, 0, 0.6))) * CFrame.fromAxisAngle(HAUT, -4 * PI * (0.55 * doux(y) + 0.45 * y)) * f.place.Rotation
		* CFrame.new(0, -MILIEU * f.k * r, 0), r, p
end

local function dessinerVictime(f, t, op)
	local S = f.squelette
	if t >= C.FOND[2] or f.bouche and t >= C.ECLAT + 0.05 then effacer(f) return end
	local pr = out3(seg(t, 0, 0.10))
	if t < C.APLATIT[2] or f.bouche then
		local v = doux(seg(t, C.HAPPE[1], C.HAPPE[2]))
		if f.bouche then v = 0 end
		local s = 1 + (f.echelle - 1) * v
		local saut = 0
		for _, a in ipairs(C.TACS) do saut = saut + 0.10 * O.cloche(t, a, a + 0.10) end -- (chaque « tac » la fait sursauter)
		local depart = CFrame.new(HAUT * (0.06 * pr + saut)) * S.racine.w0
		local racine = v <= 0 and depart or v >= 1 and f.racine or depart:Lerp(f.racine, v)
		articuler(f, racine, s, pr, v)
		local plat = 1 - (1 - PLAT) * seg(t, C.APLATIT[1], C.APLATIT[2])
		if f.bouche then plat = 1 end
		local q = f.bouche and 0 or seg(t, C.HAPPE[2] - 0.05, C.HAPPE[2] - 0.005)
		for _, e in ipairs(S.ordre) do
			local w, axe = e.w, 3
			if q > 0 then
				local droit
				droit, axe = redresser(w, f.normale)
				w = q >= 1 and droit or w:Lerp(droit, q)
			end
			if v > 0 and f.etroit then -- (elle se retourne contre un mur : une main qui y entrerait glisse le long)
				local p = f.sol:PointToObjectSpace(w.Position)
				local r = math.max(e.taille.X, e.taille.Y, e.taille.Z) * s * 0.45
				local x = math.clamp(p.X, math.min(r - f.libreD, 0), math.max(f.gauche - r, 0))
				w = w + f.sol:VectorToWorldSpace(Vector3.new(x - p.X, 0, math.min(p.Z, f.fond - r) - p.Z) * math.min(v * 6, 1))
			end
			if q > 0 then
				if plat < 1 then w = w - f.normale * ((w.Position - f.face):Dot(f.normale) * (1 - plat)) end
			end
			if v > 0 and e.p.Parent then ecraser(e, s, axe, plat) end
			if e.p.Parent then mettre(f, e.p, w) end
			opacite(e, f.bouche and seg(t, C.ECLAT - 0.06, C.ECLAT + 0.02) or 0)
		end
		return
	end
	-- la gravure : chaque membre est collé à sa bande
	if unique(f, "gravure", 1) then
		for _, e in ipairs(S.ordre) do
			ecraser(e, f.echelle, e.axe, PLAT)
			e.sizeR = 1
		end
		encrer(f)
	end
	local r = f.retrait
	local fondu = math.max(seg(t, C.FOND[1], C.FOND[2]), 1 - op)
	f.dos = t >= C.VENT and (f.cam - f.bandes[5].cf.Position):Dot(f.bandes[5].cf.LookVector) < 0 -- (l'encre ne traverse pas le papier)
	if f.dos then fondu = 1 end
	for _, e in ipairs(S.ordre) do
		if e.p.Parent then
			if math.abs(e.sizeR - r) > 0.01 then
				e.sizeR = r
				ecraser(e, f.echelle * r, e.axe, PLAT)
			end
			mettre(f, e.p, e.bande.cf * CFrame.new(e.colle.Position * r) * e.colle.Rotation)
			opacite(e, e.deborde and 1 or fondu)
		end
	end
	for _, h in ipairs(f.hachures) do
		poser(f, h, h.bande.cf * reduit(h.colle, r), h.k * r)
		voir(h, 1 - (1 - 0.22) * seg(t, C.ECLAT, C.ECLAT + 0.05) * (1 - fondu))
	end
	if f.visage then
		mettre(f, f.visage.p, f.visage.bande.cf * reduit(f.visage.colle, r))
		if math.abs(f.visage.r - r) > 0.01 then f.visage.r = r f.visage.p.Size = f.visage.taille * r end
		local tr = math.clamp(fondu, 0, 1)
		if f.visage.tr ~= tr then f.visage.tr = tr f.visage.image.Transparency = tr end
	end
	if f.contour then
		local tr = 1 - 0.9 * seg(t, C.ECLAT, C.ECLAT + 0.05) * (1 - seg(t, C.VOL[1], C.FOND[1])) * (1 - math.min(fondu * 1.3, 1))
		f.contour.OutlineTransparency = math.clamp(tr, 0, 1)
	end
end

local function dessinerPince(f, t)
	local P = f.pince
	if not P then return end
	if t < C.PINCE[1] or t >= C.REPART[2] then
		for _, e in ipairs(P.pieces) do voir(e, 1) end
		return
	end
	local k = P.k
	local arrive, repart = outBack(seg(t, C.PINCE[1], C.PINCE[2]), 1.0), in2(seg(t, C.REPART[1], C.REPART[2]))
	local serre = in2(seg(t, C.PINCE[2] - 0.01, C.CLAC))
	local ouvre = doux(seg(t, C.ROUVRE[1], C.ROUVRE[2]))
	-- ouverte en grand, elle se ferme d'un coup sec, rebondit à peine, se rouvre
	local a = P.ouverture * (1 - serre) + 0.05 * math.abs(ressort(t, C.CLAC, 60, 22)) + 0.7 * P.ouverture * ouvre
	local u, n = P.u, f.normale
	local roule = P.roulis * (1 - 0.72 * seg(t, C.PINCE[1], C.CLAC)) + 0.5 * P.roulis * repart
	local u2 = u * math.cos(P.pique) + n * math.sin(P.pique)
	local n2 = n * math.cos(P.pique) - u * math.sin(P.pique)
	n2 = n2 * math.cos(roule) + u2:Cross(n2) * math.sin(roule)
	local c = lieuRoue(f, f.k * f.retrait).Position + u * (P.recul * ((1 - arrive) + 0.8 * repart)) + n * (0.25 * k * (1 - serre) + 0.5 * k * repart)
	local cf = CFrame.fromMatrix(c, -u2, n2, (-u2):Cross(n2))
	local tr = 1 - seg(t, C.PINCE[1], C.PINCE[1] + 0.05) * (1 - seg(t, C.REPART[2] - 0.05, C.REPART[2]))
	for i, e in ipairs(P.pieces) do
		local s = i <= 2 and 1 or -1
		poser(f, e, cf * CFrame.new(-PIVOT * k, 0, 0) * CFrame.Angles(0, 0, s * a) * CFrame.new(PIVOT * k, 0, 0), k)
		voir(e, tr)
	end
end

local function dessinerConfettis(f, t)
	if t < C.CLAC then return end
	local x = t - C.CLAC
	for i, e in ipairs(f.confettis) do
		if x > e.vie then
			voir(e, 1)
		else
			if not e.p0 then -- il part du trou qu'il laisse
				local c = lieuRoue(f, f.k) * CFrame.Angles(0, 0, 2 * PI / 5 * i) * CFrame.new(0, 0, EP / 2 * f.k)
				e.p0 = c * CFrame.new(e.g.rel.Position * f.k)
				local d = e.p0.Position - lieuRoue(f, f.k).Position
				if f.pince then e.p0 = e.p0 + d.Unit * (0.34 * f.k) + f.normale * (0.30 * f.k) end -- (il jaillit du bord du bec, pas au travers)
				e.v = f.normale * (hasard(3.2, 6.5) * f.air) + d.Unit * hasard(3.0, 5.5) * f.air + HAUT * hasard(1.5, 4.5) * f.air
			end
			local p = e.p0.Position + e.v * ((1 - math.exp(-2.2 * x)) / 2.2) - HAUT * (6.5 * x * x)
			local vent = in2(seg(t, C.VENT, C.VENT + 0.45)) * math.min(f.libreD, 3)
			local q = f.sol:PointToObjectSpace(p + f.droite * vent) -- (entre les murs, au-dessus du sol)
			p = f.sol * Vector3.new(math.clamp(q.X, -f.libreD + 0.45, f.gauche - 0.45), math.clamp(q.Y, 0.06, f.plafond - 0.3), math.clamp(q.Z, math.min(-f.devant + 0.3, 0), math.max(f.fond - 0.2, 0)))
			local r = e.p0.Rotation * CFrame.fromAxisAngle(e.axe, e.tour * x)
			poser(f, e, CFrame.new(p) * r * CFrame.new(-e.g.rel.Position * f.k), f.k)
			voir(e, seg(x, e.vie - 0.10, e.vie))
		end
	end
end

local function dessiner(f, t, dt)
	f.cam = workspace.CurrentCamera.CFrame.Position
	jouerSon(f, t)
	if f.bouche then -- (pas la place d'un billet : elle part dans une bouffée, au même moment)
		if t >= C.ECLAT - 0.08 and unique(f, "bouffee", 1) then emettre(f.eSaut, 10 * f.lod) end
		dessinerVictime(f, t, 1)
		return
	end
	local op = plein(f, t, dt)
	local k = f.k

	-- LA FENTE : elle pousse du sol, se rétracte quand le billet est parti
	local u = outBack(seg(t, 0.06, 0.17), 1.4) * (1 - in2(seg(t, 1.56, 1.70)))
	if u > 0.02 then poser(f, f.fente, f.sol, Vector3.new(k * (0.86 + 0.14 * math.min(u, 1)), k * u, f.kFente)) end
	voir(f.fente, u > 0.02 and 1 - op * seg(t, 0.06, 0.10) or 1)

	-- LE BILLET
	local parti = t >= C.VENT
	local fondu = seg(t, C.FOND[1], C.FOND[2])
	local tr = 1 - op * (1 - fondu)
	if t >= C.CLAC and unique(f, "trou", 1) then -- (la bande du haut, avec la roue vraiment découpée)
		f.bandes[NB].p:Destroy()
		f.bandes[NB] = f.trouee
		emettre(f.eEclat, 5 * f.lod)
	end
	f.retrait = 1
	local plis = pliFente(f, t)
	if t < C.FOND[2] then
		if not parti then
			poserBillet(f, f.place, sortie(t), plis, k, t < C.TACS[1] - 0.02 and 1 or tr)
		else
			local base, r, p = envol(f, t)
			f.retrait = r
			poserBillet(f, base, H, plis, k * r, tr)
			f.hV.CFrame = CFrame.new(p) * f.place.Rotation
		end
	elseif unique(f, "fini", 1) then
		for _, e in ipairs(f.bandes) do voir(e, 1) end
		voir(f.tampon, 1)
		for _, h in ipairs(f.hachures) do voir(h, 1) end
		if f.visage then f.visage.image.Transparency = 1 end
		if f.contour then f.contour.OutlineTransparency = 1 end
	end

	-- L'OBLITÉRATION : elle claque avec le coup de tampon
	if t >= C.ECLAT and t < C.FOND[2] then
		local e, p = surBillet(f, f.cachet)
		local s = 1 + 0.35 * (1 - out3(seg(t, C.ECLAT, C.ECLAT + 0.06)))
		poser(f, f.tampon, e.cf * CFrame.new(p * k * f.retrait) * CFrame.Angles(0, 0, PI - 0.20), Vector3.new(k * f.retrait * s, k * f.retrait * s, 1))
		voir(f.tampon, 1 - 0.80 * op * (1 - fondu))
	end

	dessinerVictime(f, t, op)
	if f.dos and t < C.FOND[2] then voir(f.tampon, 1) end
	dessinerPince(f, t)
	dessinerConfettis(f, t)

	-- LA VAPEUR ET L'AIR
	for i, a in ipairs(C.TACS) do
		if t >= a and unique(f, "tac" .. i, 1) then emettre(f.ePied, 3 * f.lod) end
	end
	if t >= C.ECLAT and unique(f, "choc", 1) then emettre(f.eChoc, 9 * f.lod) end
	if f.eSouffle and t >= C.VENT and t < C.VOL[2] - 0.08 then
		local n = math.floor((t - C.VENT) / 0.028) + 1
		if unique(f, "souffle", n) then emettre(f.eSouffle, f.lod >= 0.7 and 2 or 1) end
	end
	if t >= C.VOL[1] and unique(f, "arrache", 1) then emettre(f.ePied, 5 * f.lod) end
	if t >= C.FOND[1] - 0.05 and t < C.FOND[2] then
		local n = math.floor((t - C.FOND[1] + 0.05) / 0.035) + 1
		if unique(f, "defait", n) then emettre(f.eVapeur, 4 * f.lod) end
	end
	if f.lum then
		f.lum.Brightness = 0.5 * O.pic(t - C.ECLAT, 0.03, 0.35) + 0.5 * O.pic(t - C.CLAC, 0.02, 0.25)
	end
end
-- le départ est étalé : à l'image du kill, juste la place et le billet rangé dans sa fente ; le reste une étape par image, avant le premier « tac »
-- (si le jeu rame, toutes celles qui restent d'un coup)
local function maj(f, t, dt)
	while f.etapes[1] do
		table.remove(f.etapes, 1)(f)
		if t < 0.10 then break end
	end
	O.image(f, dessiner, t, dt)
end

---------------------------------------------------------------------------
-- DÉMARRAGE
---------------------------------------------------------------------------
local function course(f, c, taille, d) -- (jusqu'où cette boîte peut glisser)
	local r = workspace:Blockcast(c, taille, d, f.params)
	return r and r.Distance or d.Magnitude
end
local function rayon(f, p, d)
	local r = workspace:Raycast(p, d, f.params)
	return r and r.Distance or d.Magnitude
end

-- où est le billet, à quelle échelle : derrière elle, entre les murs, sous le plafond ; il se décale avant de rapetisser
local function boite(f, p, x, z, h) return CFrame.new(p + HAUT * (0.15 + h / 2)) * f.axes, Vector3.new(x, h, z) end
local function placer(f, posTueur)
	local d = f.away
	f.normale, f.droite = -d, f.cote
	f.pieds = math.max(f.bas, f.ySol)
	if f.pieds - f.ySol < SAUT then f.pieds = f.ySol end -- (en courant ou en sautant, ses pieds ne touchent pas le sol ; plus haut, la fente flotte sous ses pieds)
	local pied = Vector3.new(f.centre.X, f.pieds, f.centre.Z)
	f.axes = CFrame.fromMatrix(Vector3.zero, -f.droite, HAUT, d) -- (devant = le tueur)
	local plafond = f.centre.Y - f.pieds + O.plafond(f, f.centre, 16)
	local ecart = typeof(posTueur) == "Vector3" and ((posTueur - f.centre) * Vector3.new(1, 0, 1)).Magnitude or PRES[2]
	local k = PRES[3] + (1 - PRES[3]) * seg(ecart, PRES[1], PRES[2])
	k = math.min(k, (plafond - 0.45) / (H + SOCLE + 0.1))
	if k < K_MIN then f.bouche = true return end
	for _ = 1, 3 do -- (il rapetisse : la boîte aussi, et il peut trouver plus de place)
		local h = (H + SOCLE) * k
		local c, t = boite(f, pied, 1.0, 0.2, h)
		local fond = course(f, c, t, d * 4)
		f.recul = math.clamp(fond - FENTE[2] * k - 0.08, RECUL[1], RECUL[2])
		local prof = math.max(math.min(FENTE[2] * 2 * k, 2 * (fond - f.recul) - 0.1), 0.16)
		c, t = boite(f, pied + d * f.recul, 0.2, prof, h)
		local g, dr = course(f, c, t, -f.droite * 9), course(f, c, t, f.droite * 9)
		f.gauche, f.libreD, f.fond, f.prof = g, dr, fond - f.recul, prof
		local k2 = math.min(k, (g + dr - 0.25) / (2 * FENTE[1]))
		if fond - f.recul < 0.14 or k2 < K_MIN then f.bouche = true return end
		if k2 > k - 0.005 then break end
		k = k2
	end
	local demi = FENTE[1] * k + 0.1
	local x = (f.gauche < demi and demi - f.gauche or 0) - (f.libreD < demi and demi - f.libreD or 0)
	f.gauche, f.libreD = f.gauche + x, f.libreD - x
	f.k, f.h, f.plafond = k, H * k, plafond
	f.kFente = math.min(k, (f.prof / 2) / FENTE[2])
	local p = pied + d * f.recul + f.droite * x
	f.sol = CFrame.new(p + HAUT * 0.01) * f.axes
	f.place = f.sol * CFrame.new(0, SOCLE * k, 0)
	f.face = f.place.Position + f.normale * (EP / 2 * k)
	-- ce qui reste derrière, devant, au-dessus, sur toute la largeur du billet
	local c, t = boite(f, p, L * k, 0.1, f.h)
	f.fond, f.devant = course(f, c, t, d * 4), course(f, c, t, -d * 6)
	f.souple = math.clamp((f.fond - 0.16) / (52 * k), 0, 0.016) -- (rad par bande) de combien il peut céder en arrière
	f.etroit = f.fond < 2 or math.min(f.gauche, f.libreD) < 3.2
	f.air = math.clamp(math.min(f.devant, 4) / 4, 0.25, 1) * math.max(k, 0.5)
end

local function preparerEnvol(f)
	local d, k, p, devant = f.away, f.k, f.sol.Position, f.devant
	-- L'ENVOL : il tourne autour d'un axe debout, il lui faut un rond de 2,7 k ; on avance l'axe vers le tueur, puis on le réduit
	local rond = (L / 2 + 0.12) * k
	local avance = math.clamp(rond + 0.1 - f.fond, 0, math.max(math.min(devant - rond - 0.1, 1.9), 0))
	f.petit = math.clamp((f.fond + avance - 0.1) / rond, 0.30, 1)
	local r = rond * f.petit
	f.vol = Vector3.new(math.clamp(f.libreD - r - 0.9 * k, 0, 4.2), math.clamp(f.plafond - SOCLE * k - f.h - 0.5 * k, 0, 3.2), avance)
	-- (une caisse sur son passage, plus loin : il va moins à droite)
	local c, t = boite(f, p + d * math.min(f.fond - r - 0.1, 0), 0.2, 2 * r, f.h)
	f.vol = Vector3.new(math.min(f.vol.X, math.max(course(f, c, t, f.droite * (f.vol.X + r + 0.6)) - r - 0.5, 0)), f.vol.Y, f.vol.Z)
	f.penche = 0.42 * math.min(seg(f.vol.X, 0, 1.5), seg(f.vol.Y, 0, 0.8))
	f.onde = 0.26 * seg(math.min(f.fond + avance, devant), 0.25, 2.2)
	-- ... et on le vérifie : tout le vol est joué d'avance, grossièrement ; s'il toucherait un mur, il ondule et penche moins, puis il rapetisse
	c, t = boite(f, p + f.droite * f.vol.X, L * k, 0.1, f.h) -- (le mur peut être de biais : le fond là où il arrive)
	local pente = (course(f, c, t, d * 4) - f.fond) / math.max(f.vol.X, 1)
	local dehors, jeu = f.plafond + f.pieds - 0.06, math.min(0.42, 0.25 * f.fond)
	for essai = 1, 9 do
		local touche = false
		for i = 0, 36 do
			local t = C.VENT + (C.VOL[2] - C.VENT) * i / 36
			local b, r = envol(f, t)
			local plis = f.plis(f, t)
			for j = 1, NB do
				b = b * CFrame.Angles(plis(j), 0, 0) * CFrame.new(0, (COUPES[j + 1] - COUPES[j]) * k * r, 0)
				for _, s in ipairs({ -1, 1 }) do
					local m = b * Vector3.new(s * L / 2 * k * r, 0, 0)
					local q = f.sol:PointToObjectSpace(m)
					if q.Z > f.fond + math.min(pente * math.max(-q.X, 0), 0) - jeu or q.Z < -devant + 0.12 or q.X > f.gauche - 0.07 or q.X < -f.libreD + 0.07 or m.Y > dehors then touche = true break end
				end
				if touche then break end
			end
			if touche then break end
		end
		if not touche then break end
		f.onde, f.penche = f.onde * 0.6, f.penche * 0.5
		if essai > 1 then
			f.petit = math.max(f.petit * 0.84, 0.25)
			f.vol = Vector3.new(f.vol.X * 0.8, f.vol.Y * 0.85, f.vol.Z)
		end
	end
end

-- la pince : le coin de droite, ou celui de gauche si un mur gêne ; puis plus debout ; puis plus petite
local function placerPince(f)
	local kVoulu = math.max((0.94 + 0.14 * seg(f.fond, 0.6, 1.0)) * f.k, 0.50)
	local meilleur
	for _, s in ipairs({ 1, -1 }) do
		for _, a in ipairs({ 26, 6, -14, 52, 78, 92 }) do
			if meilleur and meilleur.k >= kVoulu - 0.01 then break end -- (elle tient en entier : inutile de chercher mieux)
			local u = f.droite * (s * math.cos(math.rad(a))) + HAUT * math.sin(math.rad(a))
			local c = f.place.Position + f.place.Rotation * (Vector3.new(-ROUE.X * s, ROUE.Y, 0) * f.k)
			local travers = u:Cross(f.normale)
			local long = math.huge
			for _, q in ipairs({ f.normale * 1.5, f.normale * 0.1, f.normale * 0.5 + travers * 1.25, f.normale * 0.5 - travers * 1.25 }) do
				long = math.min(long, O.libre(f, c, c + q * kVoulu) and rayon(f, c + q * kVoulu, u * 8) or 0)
			end
			local k = math.min(kVoulu, (long - 0.25) / (LONG + 0.15))
			if not meilleur or k > meilleur.k + 0.01 then meilleur = { k = k, u = u, s = s, libre = long - LONG * k - 1.05 } end
		end
	end
	f.sens = meilleur.s
	if meilleur.k < 0.90 * f.k then return end -- (trop petite pour couvrir la roue : le trou se fait tout seul, au même moment)
	local P = meilleur
	P.recul = math.clamp(P.libre, 0, 2.4 * P.k)
	P.ouverture, P.roulis = 0.40 * (0.5 + 0.5 * seg(f.fond, 0.4, 1.2)), 0.80 * P.s
	-- (un mur juste derrière : les branches viennent vers le tueur)
	local arriere = (0.56 + 2.6 * math.sin(P.ouverture)) * P.k
	P.pique = math.max(0.16, math.asin(math.clamp((arriere - math.min(f.fond, 3) + 0.30) / (3.6 * P.k), 0, 0.50)))
	P.pieces = { cloner(f, "Pince_Haut_Laiton", LAITON), cloner(f, "Pince_Haut_Acier", ACIER), cloner(f, "Pince_Bas_Laiton", LAITON), cloner(f, "Pince_Bas_Acier", ACIER) }
	f.pince = P
end

-- la gravure : la pose à plat, sa taille dans la fenêtre du billet, la bande de chaque membre ; les tailles du burin ; le visage
local function preparerGravure(f)
	local S, k = f.squelette, f.k
	local demi = function(c, t, d) return (math.abs(c.RightVector:Dot(d)) * t.X + math.abs(c.UpVector:Dot(d)) * t.Y + math.abs(c.LookVector:Dot(d)) * t.Z) / 2 end
	-- (sans articulations : tout le corps d'un bloc, redressé face au tueur)
	local a = S.articules >= 10 and CFrame.new() or CFrame.new(0, 0, 0)
	articuler(f, a, 1, 0, 1)
	local x0, x1, y0, y1 = math.huge, -math.huge, math.huge, -math.huge
	for _, e in ipairs(S.ordre) do
		if not e.suit or (e.parent.p.Name == "Head" and math.max(e.taille.X, e.taille.Y, e.taille.Z) < 3.2) then
			local c, p = redresser(e.w, Vector3.zAxis), e.w.Position
			local hx, hy = demi(c, e.taille, Vector3.xAxis), demi(c, e.taille, HAUT)
			x0, x1, y0, y1 = math.min(x0, p.X - hx), math.max(x1, p.X + hx), math.min(y0, p.Y - hy), math.max(y1, p.Y + hy)
		end
	end
	f.echelle = math.min(ECHELLE, (CIEL - QUAI) / (y1 - y0), 2 * BORD / (x1 - x0)) * k
	local s = f.echelle
	f.racine = f.place * CFrame.new(-(x0 + x1) / 2 * s, QUAI * k - y0 * s, -EP / 2 * k - 0.62 * s)
	articuler(f, f.racine, s, 0, 1)
	f.hachures = {}
	local plat = f.place
	for _, e in ipairs(S.ordre) do
		local w, axe = redresser(e.w, f.normale)
		w = w - f.normale * ((w.Position - f.face):Dot(f.normale) * (1 - PLAT))
		if e.nom and (string.find(e.nom, "Elbow", 1, true) or string.find(e.nom, "Wrist", 1, true)) then w = w + f.normale * (0.012 * k) end -- (l'avant-bras passe devant)
		e.axe = axe
		local q = plat:PointToObjectSpace(w.Position) / k
		local bande = 1
		while bande < NB and q.Y >= COUPES[bande + 1] do bande = bande + 1 end
		e.bande = f.bandes[bande]
		local bas = plat * CFrame.new(0, COUPES[bande] * k, 0)
		e.colle = bas:Inverse() * w
		-- (des ailes, une cape : ce qui sortirait de l'image n'est pas gravé ; un vêtement en couches non plus, il se moule sur un corps entier)
		local hx, hy = demi(w, e.taille * s, f.droite) / k, demi(w, e.taille * s, HAUT) / k
		e.deborde = e.suit and (math.abs(q.X) + hx > 2.45 or q.Y + hy > 6.9 or q.Y - hy < 1.6 or e.p:FindFirstChildWhichIsA("WrapLayer") ~= nil)
		local tete = e.p.Name == "Head"
		local gros = not e.suit and not string.find(e.p.Name, "Hand", 1, true) and not string.find(e.p.Name, "Foot", 1, true)
		if gros and (f.lod >= 0.8 or tete or string.find(e.p.Name, "Torso", 1, true) or string.find(e.p.Name, "UpperLeg", 1, true)) then
			local h = cloner(f, "Hachures", ENCRE)
			-- dans le sens du membre, l'ombre toujours à droite
			local X, Y = w[AXES[axe == 1 and 3 or 1]], w[AXES[axe == 2 and 3 or 2]]
			local tx, ty = axe == 1 and e.taille.Z or e.taille.X, axe == 2 and e.taille.Z or e.taille.Y
			if math.abs(X:Dot(f.droite)) < math.abs(Y:Dot(f.droite)) and tx > ty then X, Y, tx, ty = Y, X, ty, tx end
			if X:Dot(f.droite) < 0 then X = -X end
			Y = (-f.normale):Cross(-X)
			local ep = (axe == 1 and e.taille.X or axe == 2 and e.taille.Y or e.taille.Z) * s * PLAT / 2
			h.bande, h.colle = e.bande, bas:Inverse() * CFrame.fromMatrix(w.Position + f.normale * (ep + 0.006) + X * (tete and 0.22 * tx * s or 0), -X, Y) -- (visage : l'ombre sur la joue, pas sur les yeux)
			h.k = Vector3.new(tx * s * (tete and 0.50 or 0.90), ty * s * (tete and 0.62 or 0.92), 1)
			table.insert(f.hachures, h)
		end
		if tete and image("visage") then
			local ep = e.taille.Z * s * PLAT / 2
			local v = { bande = e.bande, r = 1, tr = 1, colle = bas:Inverse() * CFrame.fromMatrix(w.Position + f.normale * (ep + 0.012), w.RightVector, w.UpVector), taille = Vector3.new(e.taille.X * s * 0.80, e.taille.Y * s * 0.80, 0.01) }
			v.p = O.hote(f.place, v.taille, f.dossier)
			v.image = Instance.new("Decal")
			v.image.Face, v.image.Texture, v.image.Color3, v.image.Transparency = Enum.NormalId.Front, image("visage"), ENCRE, 1
			v.image.Parent = v.p
			f.visage = v
		end
	end
	if f.lod >= 0.8 then
		f.contour = O.voile(f, ENCRE, ENCRE)
	end
end

local function preparerAir(f)
	local D, k = f.dossier, f.k or 0.5
	local function vapeur(parent, props)
		local p = {
			Texture = image("bouffee"), Color = ColorSequence.new(VAPEUR), LightEmission = 0, LightInfluence = 0.7, Drag = 3,
			EmissionDirection = Enum.NormalId.Top, Rotation = nombre(-14, 14), RotSpeed = nombre(-20, 20),
			Shape = Enum.ParticleEmitterShape.Box, ShapeStyle = Enum.ParticleEmitterShapeStyle.Volume, ShapeInOut = Enum.ParticleEmitterShapeInOut.Outward,
		}
		for c, v in pairs(props) do p[c] = v end
		return O.emetteur(parent, p)
	end
	if f.bouche then
		local g = math.clamp(math.min(f.serre, (f.haut - f.bas)) / 2.4, 0.35, 1)
		f.eSaut = vapeur(O.hote(CFrame.new(f.centre), Vector3.new(1.2, 2.6, 1.2) * g, D), {
			Lifetime = nombre(0.24, 0.36), Speed = nombre(0.8 * g, 2 * g), SpreadAngle = Vector2.new(70, 70), Drag = 5, ZOffset = 1,
			Size = suite(0, 1.2 * g, 0.3, 2.0 * g, 1, 2.4 * g), Transparency = suite(0, 0.35, 0.4, 0.42, 1, 1),
		})
		O.retenir(f)
		return
	end
	local serre = math.clamp(f.fond / 1.2, 0.4, 1)
	f.hP = O.hote(f.sol * CFrame.new(0, 0.35 * k, -0.35 * k), Vector3.new(4.6 * k, 0.1, 0.2), D)
	f.ePied = vapeur(f.hP, {
		Lifetime = nombre(0.24, 0.36), Speed = nombre(1, 2.2), SpreadAngle = Vector2.new(30, 30), Size = suite(0, 0.35 * k, 0.4, 0.95 * k * serre, 1, 1.25 * k * serre), Transparency = suite(0, 0.45, 0.5, 0.60, 1, 1),
	})
	-- le coup de tampon : un peu de poussière chassée de derrière le papier (jamais sur elle)
	local a = math.clamp((math.min(f.fond, f.gauche - 2.7 * k, f.libreD - 2.7 * k, f.plafond - f.h) - 0.1) / 1.6, 0.2, 1)
	f.hC = O.hote(f.place * CFrame.new(0, 4.6 * k, math.min(0.25, f.fond * 0.4)), Vector3.new(4.9 * k, 6.6 * k, 0.05), D)
	f.eChoc = vapeur(f.hC, {
		Color = ColorSequence.new(PAPIER), EmissionDirection = Enum.NormalId.Top, Lifetime = nombre(0.26, 0.40), Speed = nombre(2 * a, 5 * a), SpreadAngle = Vector2.new(180, 0), Drag = 4,
		Size = suite(0, 0.4 * k * a, 0.4, 1.1 * k * a, 1, 1.5 * k * a), Transparency = suite(0, 0.50, 0.5, 0.68, 1, 1),
	})
	f.hV = O.hote(f.place * CFrame.new(0, MILIEU * k, 0), Vector3.new(3.0, 5.2, 0.6) * (k * f.petit), D)
	local g = k * math.max(f.petit, 0.5)
	f.eVapeur = vapeur(f.hV, {
		Lifetime = nombre(0.24, 0.31), Speed = nombre(0.5, 1.6), SpreadAngle = Vector2.new(40, 40), ZOffset = 0.6,
		Size = suite(0, 1.3 * g, 0.35, 2.2 * g, 1, 2.7 * g), Transparency = suite(0, 0.42, 0.45, 0.50, 1, 1),
	})
	-- l'éclat du poinçon : la même bouffée, minuscule
	f.hR = O.hote(lieuRoue(f, k), Vector3.new(0.2, 0.2, 0.1), D)
	f.eEclat = vapeur(f.hR, {
		Color = ColorSequence.new(PAPIER), EmissionDirection = Enum.NormalId.Front, Lifetime = nombre(0.14, 0.24), Speed = nombre(2 * f.air, 5 * f.air), SpreadAngle = Vector2.new(60, 60), Drag = 4,
		Size = suite(0, 0.15 * k, 1, 0.5 * k), Transparency = suite(0, 0.35, 1, 1),
	})
	-- le train qu'on ne voit pas : des traînées d'air, de gauche à droite, devant le billet
	if image("souffle") then
		local g0, d0 = math.min(f.gauche, 6 * k), math.min(f.libreD, 6 * k)
		local v = (g0 + d0) * 0.62 / 0.24
		f.eSouffle = O.emetteur(O.hote(f.place * CFrame.new(g0 - 0.5, 4.2 * k, -0.7 * f.air), Vector3.new(0.3, 7 * k, 0.6 * f.air), D), {
			Texture = image("souffle"), Color = ColorSequence.new(VAPEUR), LightEmission = 0, LightInfluence = 0.5, EmissionDirection = Enum.NormalId.Left,
			Orientation = Enum.ParticleOrientation.VelocityParallel, Lifetime = nombre(0.18, 0.24), Speed = nombre(v * 0.85, v), SpreadAngle = Vector2.new(0, 0), Rotation = nombre(0, 0),
			Size = suite(0, 1.2 * k, 0.5, 3.0 * k, 1, 2.2 * k), Transparency = suite(0, 1, 0.25, 0.30, 0.7, 0.45, 1, 1),
		})
	end
	if f.lod >= 0.9 then
		f.hL = O.hote(f.place * CFrame.new(-1.2 * f.sens * k, 7.4 * k, -2.2 * f.air), nil, D)
		f.lum = O.lumiereFinisher(f, f.hL, LUEUR, 11)
	end
	O.retenir(f)
end

local function preparer(f, posTueur)
	f.maj = maj
	f.cam = workspace.CurrentCamera.CFrame.Position
	f.fantome, f.retrait, f.bruit, f.plis, f.echelle = 0, 1, 1, pliFente, 1
	f.creux = O.creux(f, Vector3.new(f.centre.X, f.ySol, f.centre.Z)) -- (un étage vide dessous : rien ne doit s'y voir)
	-- la place autour d'elle : en se figeant, ses bras ne traversent pas un mur
	f.serre = 3
	for i = 0, 7 do
		local a = i / 8 * 2 * PI
		f.serre = math.min(f.serre, rayon(f, f.centre + HAUT * 0.4, Vector3.new(math.cos(a), 0, math.sin(a)) * 3))
	end
	f.ecarte, f.tendus = seg(f.serre, 1.6, 2.4), seg(f.serre, 1.2, 2.2)
	f.squelette = squelette(f)
	placer(f, posTueur)
	f.etapes = {}
	if f.bouche then preparerAir(f) return end
	f.bandes = {}
	local avec = BILLET ~= AUCUNE and O.prete(BILLET) -- (image pas encore arrivée : un billet de carton crème, jamais gris)
	local function bande(nom)
		local e = cloner(f, nom, avec and BLANC or PAPIER)
		if avec then e.p.TextureID = BILLET end
		return e
	end
	for i = 1, NB do f.bandes[i] = bande("Billet_" .. i) f.bandes[i].cf = f.place * CFrame.new(0, COUPES[i] * f.k, 0) end
	f.fente = cloner(f, "Fente", LAITON)
	table.insert(f.etapes, preparerGravure)
	table.insert(f.etapes, preparerEnvol)
	table.insert(f.etapes, placerPince)
	table.insert(f.etapes, function()
		f.trouee = bande(f.sens > 0 and "Billet_9D" or "Billet_9G")
		f.trouee.cf = f.bandes[NB].cf
		f.tampon = cloner(f, "Tampon", ROUGE)
		f.cachet = Vector3.new(-1.22, 5.55, -EP / 2 - 0.008 / f.k)
		f.confettis = {}
		for i = 1, f.lod >= 0.7 and 8 or 5 do
			local e = cloner(f, "Confetti", avec and BLANC or ROUGE)
			if avec then e.p.TextureID = BILLET end
			e.vie, e.tour, e.axe = hasard(0.52, 0.68), hasard(9, 17) * (i % 2 == 0 and 1 or -1), Vector3.new(hasard(-1, 1), hasard(-1, 1), 0.4).Unit
			table.insert(f.confettis, e)
		end
		preparerAir(f)
	end)
end

-- ONE WAY TICKET, quelle que soit la série (NIGHT EXPRESS peut l'appeler sans risque de tourner en rond). nil : modèle absent
function M.billet(modele, impact, posTueur, serie, dossierParent, charge)
	if not charger() then return nil end
	serie = math.max(1, math.floor(tonumber(serie) or 1))
	local f = O.finisher("FinisherOneWayTicket", C, modele, impact, posTueur, serie, dossierParent, charge)
	if not f then return nil end
	local ok, err = pcall(preparer, f, posTueur)
	if not ok then -- (rien ne reste derrière ; Finishers fait disparaître le corps à M.eclat)
		f.dossier:Destroy()
		error(err, 0)
	end
	jouerSon(f, 0)
	return f
end

function M.eclat(serie)
	local n = (tonumber(serie) or 1) >= M.SERIE_SPECIAL and expressDeNuit()
	return n and n.eclat and n.eclat(serie) or C.ECLAT
end

function M.demarrer(modele, impact, posTueur, serie, dossierParent, charge)
	if (tonumber(serie) or 1) >= M.SERIE_SPECIAL then
		local n = expressDeNuit()
		if n then
			local ok, f = pcall(n.demarrer, modele, impact, posTueur, serie, dossierParent, charge)
			if ok and f then return f end
			if not ok then warn("[SIX SHOTS] " .. NUIT .. " : " .. tostring(f)) end
		end
	end
	return M.billet(modele, impact, posTueur, serie, dossierParent, charge)
end

return M
