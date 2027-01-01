--[[
	SIX SHOTS — LE FINISHER DU « WINGBEAT » (Sheriff papillon, 2027-01-01). ModuleScript « FinisherSheriffWingbeat » dans
	ReplicatedStorage, lancé par Finishers via SkinsPremium. Objets : ReplicatedStorage.SheriffWingbeatEffets
	(docs/bundles/finishers/metamorphosis/effets.py) ; moments : docs/bundles/DIRECTION_ARTISTIQUE.md §1.6, le son SW_Finisher est
	calé dessus. À ne pas confondre avec FinisherMonarch, le finisher du COUTEAU jumeau.
	  « METAMORPHOSIS » (2,80 s) : la victime est la chenille. Un ruban de soie la serre (0,08 -> 0,50), une chrysalide d'émail se
	    ferme en trois crans, comme un barillet (0,30 / 0,42 / 0,54). Silence. Ça toque de dedans (0,80 / 0,92). Elle se fend (1,05) :
	    la victime est là, entière, avec deux grandes ailes dans le dos. FLAP (1,38). Elle regarde la gauche, puis la droite, bat n'importe
	    comment (1,80 / 1,97), puis une bonne fois (2,12), file au ciel et se change en écailles de lumière (2,40).
	Un seul finisher : skin LEGENDARY. Aucun animal, aucun choc, aucun sang : c'est la victime qui s'envole.
	Tout est local, sans collision, borné par les murs et le plafond, translucide près de la caméra, et disparaît à la fin.
	ÉQUITÉ : un adversaire que CET écran pourrait voir passe derrière la chrysalide : elle devient translucide en 0,1 s (voir `derriere`).
	Coût mesuré : 34 pièces, 5 554 triangles affichés au plus, 58 particules au plus, 2 traînées, 1 lumière, 1 voile ; aucune connexion à lui.
]]
local M = {}
local Color3 = require(game:GetService("ReplicatedStorage"):WaitForChild("CouleursSkins")).pour(script) -- couleurs à 10 Robux : voir CouleursSkins

local ReplicatedStorage = game:GetService("ReplicatedStorage")
local O = require(ReplicatedStorage:WaitForChild("OutilsPremium"))
local seg, out3, in2, doux, pic = O.seg, O.out3, O.in2, O.doux, O.pic
local nombre, suite, emettre, unique = O.nombre, O.suite, O.emettre, O.unique

---------------------------------------------------------------------------
-- RÉGLAGES
---------------------------------------------------------------------------
local SON = { normal = "rbxassetid://126499141589020" } -- SW_Finisher (0 : pas encore en ligne, des bruits du jeu le remplacent)
local IMAGES = {
	ecaille = "rbxassetid://71157572792722", -- (MN_Ecaille, celle du couteau jumeau, déjà en ligne)
	eclat = "rbxassetid://126270220937612", -- SW_Eclat.png, planche 4 x 4 (0 : pas encore en ligne, la lueur la remplace)
	lueur = "rbxassetid://113374688455200", -- (celle du Dawnlotus et du Reckoning, déjà en ligne)
}
local SECOURS = { eclat = IMAGES.lueur }
local C = {
	FIN = 2.80, SOIE = { 0.08, 0.50 }, CRANS = { 0.30, 0.42, 0.54 }, TOCS = { 0.80, 0.92 }, FEND = 1.05, POUSSIERE = 1.60,
	FLAP = 1.38, BATS = { 1.80, 1.97 }, ENVOL = 2.12, ECLAT = 2.40,
}
local ENVERGURE, MINI = 8, 4     -- (studs) bout à bout ; au plus serré
local MONTEE, HOP = 12, 1.5      -- (studs) l'envol, au plus (moins si le tueur est près : tout se passe dans son écran) ; les deux battements maladroits
local RAYON = 1.62               -- (studs) la chrysalide, à l'anneau (le modèle fait 6,7 de haut)
local RETARD = 0.055             -- (s) les ailes arrière suivent les ailes avant
local PLEIN, VERRE = 0.06, 0.28  -- transparence des vitraux : quand l'aile joue (voir FEUX), et entre-temps (équité : ne pas baisser)
local LACET = 9                  -- (degrés) de trois quarts, à peine : on lit mieux le relief
local ANTENNES = true            -- deux antennes dans les cheveux
local DERRIERE = 0.75            -- transparence de la chrysalide quand un adversaire est derrière (il y a deux parois à traverser)

M.SERIE_SPECIAL = nil -- (skin LEGENDARY : une seule version)
M.NORMAL, M.IMAGES = C, IMAGES
function M.eclat() return C.ECLAT end

local ORANGE = Color3.fromRGB(235, 118, 20)  -- les vitraux des ailes
local ECAILLE = Color3.fromRGB(235, 104, 14) -- la fin des écailles de lumière
local AMBRE = Color3.fromRGB(235, 166, 84)   -- la lumière du dedans, le voile sur la victime, les traînées
local JADE = Color3.fromRGB(42, 166, 124)    -- l'émail de la chrysalide
local JADE_F = Color3.fromRGB(18, 104, 80)   -- sa poussière
local OR = Color3.fromRGB(216, 166, 72)      -- anneau, fils, perles, vis, bout des antennes
local SOIE = Color3.fromRGB(235, 232, 222)   -- le ruban de soie
local BLANC = Color3.new(1, 1, 1)
local function part(c, k) return Color3.new(c.R * k, c.G * k, c.B * k) end -- (le néon du jeu triple la lumière : on lui donne des teintes sombres)
local VITRAIL = script:GetAttribute("Variante") and ORANGE or Color3.new(ORANGE.R, math.min(ORANGE.G + 0.17, 1), ORANGE.B * 0.4) -- (un vitrail qu'on voit au travers : plus doré, sinon un mur bleu derrière le rend rose)
local BRAISE, VIF, NUIT, FIL = part(ORANGE, 0.60), part(ORANGE, 0.86), part(JADE_F, 0.34), part(SOIE, 0.66)
local HAUT = Vector3.yAxis
local PI, rad = math.pi, math.rad
local V3 = Vector3.new

local AUCUNE = "rbxassetid://0"
local function image(nom) return IMAGES[nom] ~= AUCUNE and IMAGES[nom] or SECOURS[nom] end
local B = O.banque("SheriffWingbeatFinisher", SON, {}, {})

local gab -- objets d'effets (lus une seule fois, et seulement s'ils sont TOUS arrivés : un modèle incomplet n'est jamais gardé)
local OBJETS = {
	"Soie", "Coque_Bas", "Or_Bas", "Vitrail_Bas", "Coque_Haut", "Or_Haut", "Aile_Av_G", "Aile_Av_D", "Vitrail_Av_G", "Vitrail_Av_D", "Aile_Ar_G", "Aile_Ar_D",
	"Vitrail_Ar_G", "Vitrail_Ar_D", "Attache", "Antennes",
}
local function charger()
	if not gab then
		local g = O.gabarits(ReplicatedStorage:FindFirstChild("SheriffWingbeatEffets"))
		if not g then return nil end
		for _, nom in ipairs(OBJETS) do
			if not g[nom] then return nil end
		end
		gab = g
	end
	return gab
end
task.spawn(function()
	if ReplicatedStorage:WaitForChild("SheriffWingbeatEffets", 20) then
		pcall(charger)
		pcall(O.precharger, ReplicatedStorage.SheriffWingbeatEffets, { image("ecaille"), image("eclat"), image("lueur") })
	end
end)

---------------------------------------------------------------------------
-- LES POSES (degrés) : { avant/arrière, lacet, côté }. Bras et cuisses : + = vers l'avant ; torse et tête : + = vers l'arrière ;
-- lacet + = vers SA gauche ; côté : le bras droit s'écarte en +, le gauche en -. Les chevilles suivent toutes seules.
---------------------------------------------------------------------------
local ARTICULATIONS = {
	"Waist", "Neck", "RightShoulder", "LeftShoulder", "RightElbow", "LeftElbow", "RightWrist", "LeftWrist", "RightHip", "LeftHip", "RightKnee", "LeftKnee",
	"RightAnkle", "LeftAnkle",
}
local function pose(w, n, bd, bg, cd, cg, hd, hg, gd, gg)
	local z = { 0, 0, 0 }
	return {
		Waist = w, Neck = n, RightShoulder = bd, LeftShoulder = bg, RightElbow = { cd, 0, 0 }, LeftElbow = { cg, 0, 0 }, RightWrist = z, LeftWrist = z,
		RightHip = hd, LeftHip = hg, RightKnee = { gd, 0, 0 }, LeftKnee = { gg, 0, 0 }, RightAnkle = { -(hd[1] + gd) * 0.8, 0, 0 }, LeftAnkle = { -(hg[1] + gg) * 0.8, 0, 0 },
	}
end
local FIGEE = pose({ 8, 0, 3 }, { 7, -6, 5 }, { 22, 0, 34 }, { 14, 0, -38 }, 35, 30, { 10, 0, 4 }, { 3, 0, -6 }, -18, -12)
local SERREE = pose({ 0, 0, 0 }, { -6, 0, 0 }, { 24, 0, -6 }, { 24, 0, 6 }, 70, 70, { 0, 0, 0 }, { 0, 0, 0 }, -4, -4)
local BLOTTIE = pose({ -20, 0, 0 }, { -24, 0, 0 }, { 24, 0, -12 }, { 24, 0, 12 }, 118, 118, { 40, 0, 3 }, { 36, 0, -3 }, -72, -68)
local OUVERTE = pose({ 14, 0, 0 }, { 10, 0, 0 }, { -18, 0, 58 }, { -18, 0, -58 }, 34, 34, { 5, 0, 8 }, { 5, 0, -8 }, -10, -10)
local VOIT_G = pose({ 2, 16, 3 }, { 4, 44, -6 }, { 16, 0, 22 }, { 12, 0, -40 }, 40, 55, { 5, 0, 7 }, { 5, 0, -7 }, -10, -10)
local VOIT_D = pose({ 2, -18, -3 }, { 4, -46, 6 }, { 12, 0, 40 }, { 16, 0, -22 }, 55, 40, { 5, 0, 7 }, { 5, 0, -7 }, -10, -10)
local ALERTE = pose({ -5, 0, 0 }, { 10, 0, 0 }, { 24, 0, 72 }, { 24, 0, -72 }, 62, 62, { 20, 0, 8 }, { 20, 0, -8 }, -40, -40)
local GIGOTE = pose({ 3, 0, 0 }, { 4, 0, 0 }, { 10, 0, 96 }, { 10, 0, -96 }, 34, 34, { 16, 0, 12 }, { 16, 0, -12 }, -46, -46)
local RAMASSE = pose({ -18, 0, 0 }, { 14, 0, 0 }, { 6, 0, 142 }, { 6, 0, -142 }, 20, 20, { 62, 0, 8 }, { 58, 0, -8 }, -92, -88)
local FILE = pose({ 8, 0, 0 }, { -30, 0, 0 }, { -14, 0, 26 }, { -14, 0, -26 }, 12, 12, { -10, 0, 5 }, { 6, 0, -5 }, -14, -34)
local function out2(x) return 1 - (1 - x) * (1 - x) end
-- { moment, pose, courbe pour y arriver }
local POSES = {
	{ 0, FIGEE }, { 0.16, FIGEE }, { 0.40, SERREE, doux }, { 1.10, BLOTTIE }, { 1.30, BLOTTIE }, { 1.40, OUVERTE, out3 }, { 1.44, OUVERTE }, { 1.52, VOIT_G, doux }, { 1.58, VOIT_G },
	{ 1.66, VOIT_D, doux }, { 1.72, VOIT_D }, { 1.785, ALERTE, doux }, { 1.85, GIGOTE, out2 }, { 2.03, GIGOTE }, { 2.10, RAMASSE, doux }, { 2.17, FILE, out3 }, { 9, FILE },
}
-- LES AILES (degrés) : { moment, repli vers l'arrière (0 = à plat, 90 = jointes dans le dos), levée, courbe }. Premier battement : la gauche
-- part seule ; second : c'est la droite ; le troisième est le bon.
-- Celle qu'il ne regarde pas se replie.
local AILES = {
	G = {
		{ 1.05, 84, -8 }, { 1.14, 84, -6 }, { 1.33, 66, 12, doux }, { 1.385, -12, 11, out2 }, { 1.45, 6, 2, doux }, { 1.53, -10, 17, doux }, { 1.575, -2, 10, doux },
		{ 1.655, 52, 4, doux }, { 1.745, 46, 8, doux }, { 1.795, 50, 38, doux }, { 1.845, -22, -32, out3 }, { 1.905, 18, -4, doux }, { 1.96, 34, 20, doux },
		{ 2.02, -10, -14, out3 }, { 2.055, 16, 4, doux }, { 2.115, 62, 46, doux }, { 2.165, -28, -50, out3 }, { 2.235, 40, -36, doux }, { 2.325, 58, 22, doux }, { 2.395, -4, 9, out2 },
	},
	D = {
		{ 1.05, 84, -8 }, { 1.14, 84, -6 }, { 1.33, 66, 12, doux }, { 1.385, -12, 11, out2 }, { 1.43, 6, 2, doux }, { 1.51, 52, 4, doux }, { 1.585, 46, 6, doux },
		{ 1.665, -10, 17, doux }, { 1.72, -2, 10, doux }, { 1.765, 12, 4, doux }, { 1.825, 30, 16, doux }, { 1.88, -6, -12, out3 }, { 1.915, 20, 8, doux },
		{ 1.965, 52, 42, doux }, { 2.015, -24, -36, out3 }, { 2.055, 16, 0, doux }, { 2.115, 62, 46, doux }, { 2.165, -28, -50, out3 }, { 2.235, 40, -36, doux },
		{ 2.325, 58, 22, doux }, { 2.395, -4, 9, out2 },
	},
}
-- LES VITRAUX. Équité : rien ne cache un adversaire plus d'un quart de seconde. Une aile est donc pleine de couleur quand elle claque, quand il la
-- regarde et quand elle bat ; entre-temps, on voit à travers. { début, plein, plein, fin }
local FEUX = {
	G = { { 1.29, 1.35, 1.55, 1.59 }, { 1.78, 1.81, 1.94, 1.97 }, { 2.05, 2.08, 9, 10 } },
	D = { { 1.29, 1.35, 1.44, 1.48 }, { 1.60, 1.63, 1.76, 1.79 }, { 1.92, 1.95, 9, 10 } },
}
-- LA VICTIME DEBOUT PUIS EN L'AIR : { moment, hauteur (1 = HOP), roulis, tangage (degrés), écart de côté, courbe }
local VOL = {
	{ 1.05, 0, 0, 0, 0 }, { 1.36, 0, 0, 0, 0 }, { 1.42, 0, 0, -7, 0, out3 }, { 1.52, 0, 0, 0, 0, doux }, { 1.80, 0, 0, 0, 0 }, { 1.90, 0.62, -17, 4, 0.34, out2 }, { 1.97, 0.46, -12, 2, 0.20, in2 },
	{ 2.06, 1, 19, -4, -0.42, out2 }, { 2.12, 0.667, 3, -2, -0.1, in2 }, { 2.18, 0.667, 0, 7, 0, out2 }, { 9, 0.667, 0, 7, 0 },
}
local function cle(l, t, n) -- valeurs (colonnes 2 à n) au temps t
	if t <= l[1][1] then return l[1][2], l[1][3], l[1][4], l[1][5] end
	for i = 2, #l do
		local b = l[i]
		if t < b[1] then
			local a = l[i - 1]
			local u = (t - a[1]) / (b[1] - a[1])
			local f = b[n + 1]
			if f then u = f(u) end
			return a[2] + (b[2] - a[2]) * u, a[3] + (b[3] - a[3]) * u, n > 3 and a[4] + (b[4] - a[4]) * u or 0, n > 4 and a[5] + (b[5] - a[5]) * u or 0
		end
	end
	local z = l[#l]
	return z[2], z[3], z[4], z[5]
end

---------------------------------------------------------------------------
-- LE CORPS : ses membres, posés un par un autour des articulations R15 (lues sur les repères « ...RigAttachment » : la copie figée
-- de la mort prédite n'a plus forcément ses joints). Les cheveux, chapeaux et vêtements 3D suivent leur membre.
---------------------------------------------------------------------------
local function squelette(f)
	local parPiece, liste, racine = {}, {}, nil
	for _, m in ipairs(f.corps.membres) do
		local e = { p = m.p, w0 = m.cf0, w = m.cf0, t0 = m.t0, demi = m.p.Size / 2, decals = {} }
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
			if d:IsA("Motor6D") and FIGEE[d.Name] and parPiece[d.Part0] and parPiece[d.Part1] then
				table.insert(joints, { nom = d.Name, a = parPiece[d.Part0], b = parPiece[d.Part1], ca = d.C0, cb = d.C1 })
			end
		end
	end
	local S = { ordre = { racine }, racine = racine, torse = racine, pieds = {} }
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
				autre.j0 = c0:Inverse() * e.w0:Inverse() * autre.w0 * c1 -- (l'angle de l'articulation au moment du kill)
				table.insert(S.ordre, autre)
			end
		end
		i = i + 1
	end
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
	for _, e in ipairs(S.ordre) do
		local n = e.p.Name
		if n == "Head" then S.tete = e elseif n == "UpperTorso" or n == "Torso" then S.torse = e end
		if not e.suit and (string.find(n, "Foot", 1, true) or string.find(n, "Leg", 1, true)) then table.insert(S.pieds, e) end
	end
	if #S.pieds == 0 then -- (pas d'articulations : elle reste d'une pièce)
		S.pieds = S.ordre
	end
	return S
end
-- les angles du moment (degrés) : S.angles[articulation] = { x, y, z }
local function angles(S, t)
	local a, b, u = POSES[1], POSES[1], 0
	for i = 2, #POSES do
		if t < POSES[i][1] then
			a, b = POSES[i - 1], POSES[i]
			u = (t - a[1]) / (b[1] - a[1])
			if b[3] then u = b[3](u) end
			break
		end
	end
	for _, nom in ipairs(ARTICULATIONS) do
		local x, y, r = a[2][nom], b[2][nom], S.angles[nom]
		r[1], r[2], r[3] = x[1] + (y[1] - x[1]) * u, x[2] + (y[2] - x[2]) * u, x[3] + (y[3] - x[3]) * u
	end
end
-- place tous les membres à partir du bassin (S.racine.w) ; garde = ce qui reste de la pose du kill (1 -> 0)
local function plier(S, garde)
	for _, e in ipairs(S.ordre) do
		if e.c0 then
			local a = S.angles[e.nom]
			local j = a and CFrame.Angles(rad(a[1]), rad(a[2]), rad(a[3])) or CFrame.identity
			if garde > 0 then j = j * CFrame.identity:Lerp(e.j0, garde) end
			e.w = e.parent.w * e.c0 * j * e.c1inv
		elseif e.parent then
			e.w = e.parent.w * e.rel
		end
	end
end
local function semelle(S) -- le point le plus bas de ses pieds
	local y = math.huge
	for _, e in ipairs(S.pieds) do
		local r, d = e.w, e.demi
		y = math.min(y, r.Position.Y - math.abs(r.RightVector.Y) * d.X - math.abs(r.UpVector.Y) * d.Y - math.abs(r.LookVector.Y) * d.Z)
	end
	return y
end
local function opacite(f, k) -- k = 0 : comme avant ; 1 : invisible
	if f.opaque == k then return end
	f.opaque = k
	for _, e in ipairs(f.S.ordre) do
		e.p.Transparency = e.t0 + (1 - e.t0) * k
		for _, d in ipairs(e.decals) do d.p.Transparency = d.t0 + (1 - d.t0) * k end
	end
end

---------------------------------------------------------------------------
-- LA PLACE LIBRE
---------------------------------------------------------------------------
local N_DIR, PORTEE = 16, 6.6
local function direction(i) return V3(math.cos(i / N_DIR * 2 * PI), 0, math.sin(i / N_DIR * 2 * PI)) end
local function rayon(f, p, d, portee)
	local r = workspace:Raycast(p, d * portee, f.params)
	return r and r.Distance or portee
end
-- distances libres autour d'un axe vertical (genoux, poitrine, cheveux) ; la même forme de liste que O.placerCercle
local function autour(f, x, z)
	local l = {}
	for i = 0, N_DIR - 1 do
		local d, r = direction(i), PORTEE
		for _, y in ipairs(f.hauteurs) do r = math.min(r, rayon(f, V3(x, y, z), d, PORTEE)) end
		l[i + 1] = r
	end
	return l
end
-- jusqu'où peut aller un point (x, z compté depuis le centre du contour) ? Entre deux rayons, le mur est la corde qui les joint
local function borne(l, x, z)
	local u = math.atan2(z, x) / (2 * PI) * N_DIR
	local i = math.floor(u)
	local a, b = l[i % N_DIR + 1], l[(i + 1) % N_DIR + 1]
	local w = (u - i) / N_DIR * 2 * PI
	local pas = 2 * PI / N_DIR
	return a * b * math.sin(pas) / (a * math.sin(w) + b * math.sin(pas - w))
end
local function pire(l)
	local m = PORTEE
	for _, r in ipairs(l) do m = math.min(m, r) end
	return m
end
-- la place de l'aile droite et de l'aile gauche, tout droit et un peu vers l'arrière
local function cotes(l, droite)
	return math.min(O.libreVers(l, droite), O.libreVers(l, -droite))
end
-- dans la chrysalide, personne ne voit qu'elle se décale : on l'écarte des murs et on la met au milieu du passage
local function placer(f, droite, dos)
	local c = f.centre
	local l = autour(f, c.X, c.Z)
	local besoin = f.rC + 0.25
	local demi = cotes(l, droite)
	local recul = math.max(3 - O.libreVers(l, dos), 0)
	if pire(l) < besoin or demi < 3.7 or recul > 0 then
		local function note(x) return math.min(cotes(x, droite), 3.7) + 3 * math.min(pire(x) - besoin, 0) + 0.7 * math.min(O.libreVers(x, dos), 3) end
		local meilleur, n0 = nil, note(l) + 0.15
		local d, g = O.libreVers(l, droite), O.libreVers(l, -droite)
		local pousse = V3(0, 0, 0)
		for i = 0, N_DIR - 1 do pousse = pousse - direction(i) * math.max(besoin - l[i + 1], 0) end
		if pousse.Magnitude > 1.3 then pousse = pousse.Unit * 1.3 end
		for _, v in ipairs({ droite * math.clamp((d - g) / 2, -1.3, 1.3), pousse, dos * -math.min(recul, 1.3), pousse + droite * math.clamp((d - g) / 2, -0.8, 0.8),
			droite * math.clamp((d - g) / 2, -1, 1) - dos * math.min(recul, 1) }) do
			if v.Magnitude > 0.15 then
				local p = c + v
				if O.libre(f, c, p + v.Unit * 0.5) and (f.enLair or rayon(f, V3(p.X, f.y0 + 1, p.Z), V3(0, -1, 0), 2) < 1.6) then
					local l2 = autour(f, p.X, p.Z)
					local n = note(l2)
					if n > n0 then meilleur, n0, l = p, n, l2 end
					if n0 >= 5.79 then break end -- (la meilleure note possible)
				end
			end
		end
		c = meilleur or c
	end
	return V3(c.X, f.y0, c.Z), l
end

---------------------------------------------------------------------------
-- IMAGE PAR IMAGE
---------------------------------------------------------------------------
-- jamais devant les yeux d'un joueur : trop près, c'est presque transparent
local function voir(f, e, p, tr, marge)
	O.voir(e, math.max(tr, 0.85 * (1 - seg((p - f.cam).Magnitude - (marge or 0), 1.0, 3.2))))
end
local function jouerSon(f, t)
	if f.son or t > 0.28 or not B.pret(SON.normal) then return end -- (le premier clac est à 0,30 s)
	f.son = B.jouer(SON.normal, 1.1 * f.volume, f.vitesse, C.FIN / f.vitesse + 0.5, f.dossier)
	if t > 0.02 then f.son.TimePosition = t end
end
local function bruit(f, nom, t, t0, id, volume, hauteur) -- (tant que le vrai son n'est pas en ligne)
	if t >= t0 and not f.son and unique(f, nom, 1) then B.jouer(id, volume * f.volume, hauteur, 1.4, f.dossier) end
end

local function dessinerSoie(f, t)
	local a, b = C.SOIE[1], C.SOIE[2]
	local u = seg(t, a, b)
	for i, e in ipairs(f.soie) do
		if u <= 0 or t >= C.CRANS[3] then
			O.voir(e, 1)
		else
			-- elle part des pieds, large, monte en tournant et se serre
			local r = math.min((1.95 - 0.95 * doux(u)) * f.kC, f.rC)
			local h = math.max(6.0 * out3(u), 0.4) * f.kC
			local cf = f.V * CFrame.new(0, 0.1, 0) * CFrame.Angles(0, -(2.2 * u + 1.6 * u * u) * 2 * PI + (i - 1) * PI, 0)
			local G = e.g
			local s = G.rel.Rotation:Inverse() * V3(r, h, r)
			e.p.Size = G.taille * V3(math.abs(s.X), math.abs(s.Y), math.abs(s.Z))
			table.insert(f.bulkP, e.p)
			table.insert(f.bulkC, cf * CFrame.new(G.rel.Position * V3(r, h, r)) * G.rel.Rotation)
			voir(f, e, cf.Position + HAUT * 3, 0.10 + 0.9 * (1 - seg(u, 0, 0.12)), 1)
		end
	end
end

-- un morceau du bas roule sur son ventre : de combien le remonter pour qu'il pose au sol sans s'y enfoncer
local VENTRE = { { 0, 0.32 }, { 0.15, 0.55 }, { 0.55, 0.92 }, { 1.15, 1.19 }, { 1.95, 1.39 }, { 2.80, 1.50 } }
local function appui(b)
	local y, c, s = 0, math.cos(b), math.sin(b)
	for _, p in ipairs(VENTRE) do y = math.max(y, p[2] * s - p[1] * c) end
	return y
end
local TIERS = { PI, rad(-60), rad(60) } -- le premier se ferme derrière elle, les deux autres comme deux portes : on voit son visage jusqu'au dernier clac
-- un adversaire que cet écran verrait, sans la chrysalide, est-il derrière elle ? (le trait de l'oeil à l'adversaire passe-t-il dans ce cylindre ?)
local PLAT = V3(1, 0, 1)
local function derriere(f, t)
	local r, y0, y1 = f.rC + 0.8 + (t > C.FEND and 1.1 or 0), f.y0 - 1, f.y0 + 6.7 * f.kC + 1
	return O.adversaireDerriere(f, function(p)
		local d = (p - f.cam) * PLAT
		local s = ((f.pied - f.cam) * PLAT):Dot(d) / math.max(d:Dot(d), 0.01)
		if s <= 0 or s >= 1 then return false end
		local q = f.cam + (p - f.cam) * s
		return ((q - f.pied) * PLAT).Magnitude < r and q.Y > y0 and q.Y < y1
	end)
end
local function translucide(f, t, dt)
	if t >= (f.verif or 0) then
		f.verif = t + 1 / 15
		if derriere(f, t) then f.libreA = t + 0.25 end
	end
	local but = t < (f.libreA or 0) and 1 or 0
	f.fantome = but > f.fantome and math.min(f.fantome + dt / 0.09, 1) or math.max(f.fantome - dt / 0.20, but)
	return DERRIERE * f.fantome
end
local function dessinerChrysalide(f, t, dt)
	local k0 = f.kC
	if t >= C.POUSSIERE or t < C.CRANS[1] - 0.14 then
		if t >= C.POUSSIERE and unique(f, "finie", 1) then
			for _, c in ipairs(f.coques) do for _, e in ipairs(c.toutes) do O.voir(e, 1) end end
			O.voir(f.fente, 1)
		end
		return
	end
	-- les crans : tout tourne de 60 degrés, d'un coup, et s'arrête net
	local cran, choc = 0, 0
	for _, x in ipairs(C.CRANS) do
		cran = cran + in2(seg(t, x - 0.10, x))
		choc = math.max(choc, pic(t - x, 0.012, 0.10))
	end
	-- « toc toc » : elle bascule d'un côté, puis de l'autre, son chapeau saute
	local toc, penche = 0, 0
	for i, x in ipairs(C.TOCS) do
		local d = t - x
		if d > 0 then
			local a = math.exp(-13 * d)
			toc = math.max(toc, pic(d, 0.015, 0.13))
			penche = penche + (i == 1 and 1 or -1.25) * a * math.sin(d * 46)
		end
	end
	local lueur = doux(seg(t, C.CRANS[3], 0.74))
	local pousse = in2(seg(t, 0.93, C.FEND)) -- elle force : la fente s'ouvre
	local d = t - C.FEND
	local base = f.V * CFrame.Angles(rad(1.2) * math.sin(t * 90) * pousse, 0, rad(9) * f.libreToc * penche)
	-- (le vert s'éteint pendant que la braise monte : mélangés, ils feraient du kaki)
	local braise, vert = math.min(0.42 * lueur * (0.88 + 0.12 * math.sin(t * 9)) + 0.6 * math.max(toc, pousse), 1), 1 - lueur
	local verre = Color3.new(NUIT.R * vert + BRAISE.R * braise, NUIT.G * vert + BRAISE.G * braise, NUIT.B * vert + BRAISE.B * braise):Lerp(VIF, math.max(0.6 * toc, pousse))
	local eclair = math.max(choc, 0.7 * toc)
	local dore = OR:Lerp(BLANC, 0.45 * eclair)
	local yFente = 4.66 * k0
	local laisse = translucide(f, t, dt)
	for i, c in ipairs(f.coques) do
		local clac = C.CRANS[i]
		if t < clac - 0.13 then
			for _, e in ipairs(c.toutes) do O.voir(e, 1) end
		else
			-- elle arrive de côté, en tournant, et claque contre les autres
			local u = in2(seg(t, clac - 0.13, clac))
			local k = k0 * (0.78 + 0.22 * u)
			local naissance = 1 - seg(t, clac - 0.13, clac - 0.085)
			local a = TIERS[i] + rad(-60) * (3 - cran) * (t < C.CRANS[3] and 1 or 0)
			local cote = CFrame.Angles(0, a, 0)
			local bas = base * cote * CFrame.new(0, 0, -f.elan * (1 - u))
			local haut = bas * CFrame.new(0, (0.24 * toc + 0.34 * pousse) * k0, 0)
			local trB, trH = naissance, naissance
			if d > 0 then
				-- FENDUE : le bas s'écarte comme deux portes et s'abat, le haut saute et culbute ; tout finit en poussière
				local x = c.ecart * (1 - math.exp(-6.5 * d))
				local b = c.chute * in2(seg(d, 0, 0.44))
				bas = base * cote * CFrame.new(0, appui(b) * k0, -x) * CFrame.Angles(-b, 0, 0)
				local y = (0.34 + 6.5 * d) * k0 - 17 * d * d
				y = math.min(y, f.saut)
				local p = V3(0, 5.4 * k0, -0.6 * k0)
				haut = base * cote * CFrame.new(0, y, -c.ecartH * (1 - math.exp(-4.5 * d))) * CFrame.new(p) * CFrame.Angles(-4.4 * d, c.vrille * d, 0) * CFrame.new(-p)
				trB, trH = doux(seg(d, 0.10, 0.52)), doux(seg(d, 0.08, 0.42))
			end
			local p1, p2 = bas * V3(0, 2.4 * k0, -1.1 * k0), haut * V3(0, 5.3 * k0, -0.8 * k0)
			for _, e in ipairs(c.bas) do
				O.pose(f, e, bas, k)
				voir(f, e, p1, math.max(trB, laisse), 0.9)
			end
			for _, e in ipairs(c.haut) do
				O.pose(f, e, haut, k)
				voir(f, e, p2, math.max(trH, laisse), 0.9)
			end
			if d <= 0 then
				c.verre.p.Color = verre
				c.or1.p.Color, c.or2.p.Color = dore, dore
			elseif unique(f, "eteint" .. i, 1) then
				c.verre.p.Color = BRAISE
				c.or1.p.Color, c.or2.p.Color = OR, OR
			end
		end
	end
	-- la lumière qui passe par la fente, le long de l'anneau
	local ouvre = math.max(0.5 * toc, pousse)
	if d <= 0 and ouvre > 0.02 then
		f.fente.p.Color = BRAISE:Lerp(part(AMBRE, 0.8), ouvre)
		table.insert(f.bulkP, f.fente.p)
		table.insert(f.bulkC, base * CFrame.new(0, yFente + 0.22 * k0, 0) * CFrame.Angles(0, 0, PI / 2))
		voir(f, f.fente, base * V3(0, yFente, 0), 0, 1)
	else
		O.voir(f.fente, 1)
	end
end

-- deux paires d'ailes à charnière ; rend la transparence du moment
local LONG, PENTE = 4.34, rad(40.9) -- le bout de l'aile avant, vu de la charnière
local BOUTS = { -- les points qui dépassent, de chaque aile (repère de sa charnière)
	avant = { { 3.16, 2.90 }, { 3.44, 2.74 }, { 3.52, 2.51 }, { 2.82, 0 } },
	arriere = { { 0.87, -2.42 }, { 1.52, -2.74 }, { 2.46, -2.30 }, { 2.58, -0.02 }, { 2.60, -0.32 }, { 3.04, -1.12 } },
}
local function dessinerAiles(f, t, dos)
	local k = f.kA * (0.34 + 0.66 * doux(seg(t, C.FEND, 1.375)))
	local parti = seg(t, C.ECLAT, C.ECLAT + 0.05)
	local y = dos.Position.Y
	local function aile(cote, s, x, avant)
		local a, z = cle(AILES[cote], x, 3)
		if avant then z = z + 5 + f.leve else a, z = a * 0.93 + 2, z * 0.72 - 3 end
		z = rad(z)
		local charniere = dos * CFrame.new(s * 0.24 * k, 0, 0.14 * k)
		if avant then -- (le bout ne passe pas dans le plafond)
			local place = (f.yPlafond - charniere.Position.Y - 0.2) / (LONG * k)
			if place < 1 then z = math.min(z, math.asin(math.max(place, -0.8)) - PENTE - s * math.asin(math.clamp(dos.RightVector.Y, -1, 1))) end
		end
		local leve = CFrame.Angles(0, 0, s * z)
		if not f.serree then return charniere * CFrame.Angles(0, -s * rad(a), 0) * leve, k end
		-- un mur tout près : l'aile se replie, juste ce qu'il faut ; au pire, elle se fait plus petite
		local points, c = avant and BOUTS.avant or BOUTS.arriere, charniere.Position - f.pied
		local function juge(angle) -- la part de l'aile qui tient (1 : toute)
			local cf = charniere * CFrame.Angles(0, -s * rad(angle), 0) * leve
			local part = 1
			for _, p in ipairs(points) do
				local v = cf:VectorToWorldSpace(V3(s * p[1] * k, p[2] * k, 0))
				local x, z2 = c.X + v.X, c.Z + v.Z
				local d = math.sqrt(x * x + z2 * z2)
				local trop = d - borne(f.contour, x, z2) + 0.10
				if trop > 0 then part = math.min(part, math.max(1 - trop / math.max(math.sqrt(v.X * v.X + v.Z * v.Z), 0.1), 0.15)) end
				local dessus = f.yPlafond - 0.08 - charniere.Position.Y
				if v.Y > dessus then part = math.min(part, math.max(dessus / v.Y, 0.15)) end
				local dessous = charniere.Position.Y - f.y0 - 0.05
				if -v.Y > dessous then part = math.min(part, math.max(dessous / -v.Y, 0.15)) end
			end
			return part, cf
		end
		local meilleur, cf = juge(a)
		for i = 1, 12 do
			if meilleur >= 1 then break end
			for _, sens in ipairs({ 7, -7 }) do
				local angle = a + sens * i
				if angle < 86 and angle > -60 then
					local m, c2 = juge(angle)
					if m > meilleur + 0.02 then meilleur, cf = m, c2 end
				end
			end
		end
		return cf, k * meilleur
	end
	for _, c in ipairs(f.ailes) do
		local plein = 0
		for _, x in ipairs(FEUX[c.cote]) do plein = math.max(plein, seg(t, x[1], x[2]) * (1 - seg(t, x[3], x[4]))) end
		local verre = VERRE + (PLEIN - VERRE) * plein
		c.plein = plein
		local av, kv = aile(c.cote, c.s, t, true)
		local ar, kr = aile(c.cote, c.s, t - RETARD, false)
		local pv, pr = av * V3(c.s * 1.9 * k, 1.4 * k, 0), ar * V3(c.s * 1.7 * k, -1.2 * k, 0)
		for _, x in ipairs({ { c.cadreV, av, pv, 0, kv }, { c.verreV, av, pv, verre, kv }, { c.cadreR, ar, pr, 0, kr }, { c.verreR, ar, pr, verre, kr } }) do
			O.pose(f, x[1], x[2], x[5])
			voir(f, x[1], x[3], 1 - (1 - x[4]) * (1 - parti), 0.4)
		end
	end
	if f.attache then
		O.pose(f, f.attache, dos, f.kA)
		voir(f, f.attache, dos.Position, parti)
	end
	-- les vitraux s'allument quand elles claquent, et encore avant de s'éparpiller
	local feu = math.max(0.5 * pic(t - C.FLAP, 0.02, 0.30), 0.8 * seg(t, C.ENVOL, C.ECLAT))
	for _, c in ipairs(f.ailes) do
		local teinte = VITRAIL:Lerp(ORANGE, c.plein):Lerp(AMBRE, feu)
		if c.teinte ~= teinte then
			c.teinte = teinte
			c.verreV.p.Color, c.verreR.p.Color = teinte, teinte
		end
	end
	return parti
end

-- les antennes : un ressort, secoué par tout ce qui lui arrive
local SECOUSSES = { { 1.38, 34 }, { 1.53, 16 }, { 1.67, -18 }, { 1.845, 30 }, { 2.015, -30 } }
local function dessinerAntennes(f, t, parti)
	if not f.antennes then return end
	local a = -72 + 72 * doux(seg(t, 1.22, 1.36))
	for _, s in ipairs(SECOUSSES) do
		local d = t - s[1]
		if d > 0 then a = a + s[2] * math.exp(-8 * d) * math.sin(d * 34) end
	end
	a = a + 62 * doux(seg(t, C.ENVOL, C.ENVOL + 0.10)) -- (couchées par la vitesse)
	local cf = f.S.tete.w * CFrame.new(0, f.sommet, 0) * CFrame.Angles(rad(a), 0, 0)
	O.pose(f, f.antennes, cf, f.kH * (0.25 + 0.75 * seg(t, 1.18, 1.34)))
	voir(f, f.antennes, cf.Position, math.max(t < 1.16 and 1 or 0, parti))
end

local function dessiner(f, t, dt)
	f.cam = workspace.CurrentCamera.CFrame.Position
	jouerSon(f, t)
	local S = f.S

	dessinerSoie(f, t)
	dessinerChrysalide(f, t, dt)

	-- LA VICTIME ------------------------------------------------------------------
	local dy, place = 0, nil
	if t < C.CRANS[3] then
		-- figée, puis serrée par la soie : tout se ramasse vers l'axe de la chrysalide
		angles(S, t)
		local pr = out3(seg(t, 0, 0.14))
		local va = doux(seg(t, 0.10, 0.46))
		local tourne = doux(seg(t, 0.20, 0.50))
		local decale = (f.pied - f.pied0) * va + HAUT * (0.5 * f.kC * doux(seg(t, 0.20, 0.46)))
		if f.chute > 0 then decale = decale - HAUT * (f.chute * (in2(seg(t, 0, 0.26)) - va)) end
		S.racine.w = CFrame.new(decale + f.pied0) * CFrame.fromAxisAngle(f.cote, -0.13 * f.recule * pr * (1 - tourne)) * CFrame.new(-f.pied0) * S.racine.w0
		plier(S, 1 - tourne)
		local serre, tasse = 1 - 0.52 * va, 1 - (1 - f.tasse) * va
		local axe = f.pied0:Lerp(f.pied, va)
		for _, e in ipairs(S.ordre) do
			local p = e.w.Position
			if e.p.Parent then -- (la victime peut réapparaître ou partir pendant l'effet)
				table.insert(f.bulkP, e.p)
				table.insert(f.bulkC, CFrame.new(axe.X + (p.X - axe.X) * serre, f.y0 + (p.Y - f.y0) * tasse, axe.Z + (p.Z - axe.Z) * serre) * e.w.Rotation)
			end
		end
	elseif t < C.FEND then
		opacite(f, 1) -- (l'émail est opaque, on ne la voit pas : rien à calculer pendant le silence)
	elseif t < C.ECLAT then
		-- remise à neuf : debout, face au tueur, ses ailes dans le dos
		opacite(f, t < 2.34 and 0 or 0.7 * seg(t, 2.34, C.ECLAT))
		angles(S, t)
		local gigote = seg(t, 1.79, 1.83) * (1 - seg(t, 2.03, 2.08)) + 0.5 * seg(t, 2.20, 2.26)
		if gigote > 0 then
			local a, b = math.sin(t * 38), math.sin(t * 38 + 2.1)
			local A = S.angles
			A.RightShoulder[1], A.LeftShoulder[1] = A.RightShoulder[1] + 62 * a * gigote, A.LeftShoulder[1] + 62 * b * gigote
			A.RightShoulder[3], A.LeftShoulder[3] = A.RightShoulder[3] + 26 * b * gigote, A.LeftShoulder[3] + 26 * a * gigote
			A.RightHip[1], A.LeftHip[1] = A.RightHip[1] + 34 * a * gigote, A.LeftHip[1] - 34 * a * gigote
			A.Neck[2], A.Neck[3] = A.Neck[2] + 20 * math.sin(t * 24) * gigote, A.Neck[3] + 8 * a * gigote
		end
		if f.bras < 1 then -- (un mur tout près : les bras restent le long du corps)
			for _, j in ipairs({ "RightShoulder", "LeftShoulder" }) do S.angles[j][3] = math.clamp(S.angles[j][3], -80 * f.bras, 80 * f.bras) end
		end
		local h, roulis, tangage, ecart = cle(VOL, t, 5)
		local vole = seg(t, C.ENVOL, C.ECLAT)
		roulis, ecart = roulis * f.balance, ecart * f.balance
		h = h * f.hop + (f.montee - 0.667 * f.hop) * (1 - (1 - vole) ^ 1.25)
		S.racine.w = f.V * CFrame.new(ecart, f.hNeutre, 0) * CFrame.Angles(0, 0, rad(roulis)) * CFrame.Angles(rad(tangage), 0, 0)
		plier(S, 0)
		-- les pieds restent au sol tant qu'elle ne vole pas
		local sol = 1 - seg(t, C.BATS[1], C.BATS[1] + 0.05)
		dy = h + (f.y0 - semelle(S)) * sol
		local serre = 1 - 0.42 * (1 - doux(seg(t, C.FEND, C.FEND + 0.17))) -- (encore tassé, le temps que les portes s'écartent)
		for _, e in ipairs(S.ordre) do
			e.w = e.w + HAUT * dy
			if serre < 1 then
				local p = e.w.Position
				e.w = CFrame.new(f.pied.X + (p.X - f.pied.X) * serre, p.Y, f.pied.Z + (p.Z - f.pied.Z) * serre) * e.w.Rotation
			end
			if e.p.Parent then
				table.insert(f.bulkP, e.p)
				table.insert(f.bulkC, e.w)
			end
		end
	elseif unique(f, "cache", 1) then
		O.cacherCorps(f.modele)
		if f.voile then f.voile:Destroy() f.voile = nil end
	end
	if f.voile then
		local dehors = pic(t - C.FEND, 0.02, 0.34)
		local fin = seg(t, 2.16, C.ECLAT)
		f.voile.FillTransparency = 1 - 0.22 * pic(t, 0.02, 0.22) - 0.26 * dehors - 0.55 * fin
		f.voile.OutlineTransparency = 1 - 0.6 * math.max(pic(t, 0.02, 0.24), dehors) - 0.5 * fin
	end

	-- SES AILES ---------------------------------------------------------------------
	if t >= C.FEND and t < C.ECLAT + 0.06 then
		local T = S.torse
		local dos = T.w * CFrame.new(0, T.demi.Y * 0.30, T.demi.Z + 0.01)
		local parti = dessinerAiles(f, t, dos)
		dessinerAntennes(f, t, parti)
		place = dos
		f.dos = dos
		local file = t > C.ENVOL + 0.12 and t < C.ECLAT -- (une fois les ailes ramenées : sinon, un crochet au départ)
		if f.traine ~= file then
			f.traine = file
			for _, tr in ipairs(f.trainees) do tr.Enabled = file end
		end
	elseif t >= C.ECLAT + 0.06 and unique(f, "sansAiles", 1) then
		for _, c in ipairs(f.ailes) do for _, e in ipairs({ c.cadreV, c.verreV, c.cadreR, c.verreR }) do O.voir(e, 1) end end
		if f.attache then O.voir(f.attache, 1) end
		if f.antennes then O.voir(f.antennes, 1) end
	end

	-- LUMIÈRE ET PARTICULES ------------------------------------------------------------
	if f.lum then
		local toc = math.max(pic(t - C.TOCS[1], 0.02, 0.12), pic(t - C.TOCS[2], 0.02, 0.12))
		f.lum.Brightness = (0.35 * seg(t, 0.56, 0.75) + 0.5 * toc) * (t < C.FEND and 1 or 0) + 1.2 * pic(t - C.FEND, 0.03, 0.5)
			+ (0.35 + 1.1 * f.ombre) * seg(t, 1.2, 1.38) * (1 - seg(t, C.ENVOL, 2.25))
	end
	for i, x in ipairs(C.CRANS) do
		if t >= x and unique(f, "cran" .. i, 1) then emettre(f.eOr, 5 * f.lod) end
		bruit(f, "sCran" .. i, t, x, O.PSE.CLAC, 0.5, 1.05 - 0.14 * i)
	end
	for i, x in ipairs(C.TOCS) do
		if t >= x and unique(f, "toc" .. i, 1) then emettre(f.eEclats, 3 * f.lod) end
		bruit(f, "sToc" .. i, t, x, O.PSE.CLUNK, 0.35, 1.7)
	end
	if t >= C.FEND then
		if unique(f, "fend", 1) then
			emettre(f.eEclats, 16 * f.lod)
			emettre(f.eLueur, 1)
		end
		for i = 1, 4 do -- les morceaux s'effritent en tombant
			if t >= C.FEND + 0.10 + 0.09 * i and unique(f, "effrite" .. i, 1) then emettre(f.ePoudre, 6 * f.lod) end
		end
	end
	bruit(f, "sFend", t, C.FEND, O.PSE.CLAC, 0.5, 1.5)
	bruit(f, "sFlap", t, C.FLAP, O.PSE.WHOOSH, 0.45, 1.3)
	bruit(f, "sEnvol", t, C.ENVOL, O.PSE.WHOOSH, 0.6, 0.8)
	if t >= C.ENVOL and unique(f, "souffle", 1) then emettre(f.eSouffle, 7 * f.lod) end
	if place then
		-- (les hôtes sont sur ses ailes : ils sèment pendant la montée, puis tout part d'un coup, en forme de papillon)
		for i, h in ipairs(f.hotes) do
			table.insert(f.bulkP, h)
			table.insert(f.bulkC, CFrame.new(place.Position) * f.V.Rotation * CFrame.new((i == 1 and -1 or 1) * f.hoteX, 0.1 * f.kA, 0) * CFrame.Angles(0, 0, (i == 1 and 1 or -1) * (f.serree and 0 or 0.45)))
		end
	end
	if t >= C.ENVOL + 0.03 and t < C.ECLAT then
		f.dus = f.dus + dt * 7 * f.lod / (C.ECLAT - C.ENVOL)
		if f.dus >= 1 then
			f.dus = f.dus - 1
			f.cote2 = not f.cote2
			emettre(f.eEcailles[f.cote2 and 1 or 2], 1)
		end
	elseif t >= C.ECLAT and unique(f, "eclat", 1) then
		for _, e in ipairs(f.eEcailles) do emettre(e, math.max(22 * f.lod, 8)) end
		f.hC.CFrame = CFrame.new(f.dos.Position) -- (elle part de son dos)
		emettre(f.eHalo, 1)
	end
end
local function maj(f, t, dt) O.image(f, dessiner, t, dt) end

---------------------------------------------------------------------------
-- DÉMARRAGE
---------------------------------------------------------------------------
-- le dessus de la tête, cheveux compris, dans la limite du raisonnable : là où poussent les antennes
local function sommetTete(S)
	local tete = S.tete
	local h = tete.demi.Y
	local limite = h + 0.45
	for _, e in ipairs(S.ordre) do
		if e.suit and e.parent == tete then
			local r, d = e.rel, e.demi
			local y = r.Position.Y + math.abs(r.RightVector.Y) * d.X + math.abs(r.UpVector.Y) * d.Y + math.abs(r.LookVector.Y) * d.Z
			if math.abs(r.Position.X) < 0.7 and math.abs(r.Position.Z) < 0.7 then h = math.max(h, math.min(y, limite)) end
		end
	end
	return h
end

local function preparer(f, posTueur)
	f.maj = maj
	f.cam = workspace.CurrentCamera.CFrame.Position
	f.dus, f.fantome = 0, 0
	local D = f.dossier
	local taille = math.clamp(f.haut - f.bas, 3.5, 9)
	f.S = squelette(f)
	local S = f.S
	S.angles = {}
	for _, nom in ipairs(ARTICULATIONS) do S.angles[nom] = { 0, 0, 0 } end

	-- LE SOL : elle y retombe si elle en est tout près ; sinon tout se passe en l'air, à sa hauteur
	local vide = f.bas - f.ySol
	f.enLair = vide > 3.2
	f.y0 = f.enLair and f.bas - 0.2 or f.ySol
	f.pied0 = V3(f.centre.X, f.bas, f.centre.Z)
	f.chute = f.enLair and 0 or math.max(vide, 0)
	f.creux = not f.enLair and O.creux(f, V3(f.centre.X, f.ySol, f.centre.Z))

	-- LES TAILLES : la chrysalide suit l'avatar, et tient sous le plafond
	local plafond = O.plafond(f, f.centre, 24) + (f.centre.Y - f.y0)
	f.kC = math.clamp(taille * 1.23 / 6.7, 0.72, 1.35)
	f.kC = math.min(f.kC, math.max((plafond - 0.25) / 6.75, 0.5))
	f.rC = RAYON * f.kC
	f.hauteurs = { f.y0 + 0.9, f.y0 + math.min(3.2 * f.kC, plafond - 0.4), f.y0 + math.min(5.9 * f.kC, plafond - 0.2) }

	-- LA PLACE : elle fait face au tueur (à peine de trois quarts), ses ailes sont donc étalées pour lui
	local face = CFrame.lookAt(V3(0, 0, 0), -f.away) * CFrame.Angles(0, rad(LACET), 0)
	local pied, libre = placer(f, face.RightVector, -face.LookVector)
	f.pied = pied
	f.V = CFrame.new(pied) * face
	local droite = face.RightVector
	f.libreD, f.libreG = O.libreVers(libre, droite) - 0.12, O.libreVers(libre, -droite) - 0.12
	local demi = math.min(f.libreD, f.libreG)
	-- la coquille ne touche pas les murs
	f.kC = math.min(f.kC, math.max((pire(libre) - 0.05) / RAYON, 0.45))
	f.rC = RAYON * f.kC
	-- l'envergure : celle de l'avatar, moins près d'un mur, moins quand le tueur est tout contre (elle lui boucherait la vue)
	local voulue = ENVERGURE / 7 * math.clamp(taille / 5.3, 0.8, 1.35)
	if typeof(posTueur) == "Vector3" then voulue = voulue * math.clamp(((posTueur - pied) * V3(1, 0, 1)).Magnitude / 5.5, MINI / ENVERGURE, 1) end
	f.kA = math.clamp(demi / 3.80, math.min(MINI / 7, voulue), voulue) -- (plus étroit que 4 studs : elles restent à demi repliées)
	f.serree = pire(libre) < 5.2 * f.kA + 0.5
	f.contour = libre
	f.leve = math.clamp((0.95 - f.kA) * 60, 0, 24) -- (petites ailes : plus hautes, au-dessus de ses épaules)
	f.balance = math.clamp((demi - 2.2) / 2.2, 0, 1)
	f.bras = math.clamp((demi - 0.42 * taille) / 1.8, 0, 1)
	f.recule = math.clamp((rayon(f, f.centre, f.away, 4) - 2.2) / 1.2, 0, 1)

	-- debout, au repos : à quelle hauteur est son bassin ?
	S.racine.w = f.V.Rotation
	plier(S, 0)
	f.hNeutre = -semelle(S)
	f.kA = math.min(f.kA, (S.torse.w.Position.Y + S.torse.demi.Y * 0.3 + f.hNeutre) / 3.25) -- (le bas des ailes ne traîne pas par terre)
	f.sommet = S.tete and sommetTete(S) or 0
	f.kH = math.clamp(taille / 5.3, 0.8, 1.35)
	local haut = (S.tete and (S.tete.w.Position.Y + f.sommet + f.hNeutre) or taille) + 0.35
	f.tasse = math.min(1, (6.1 * f.kC - 0.5 * f.kC) / math.max(haut, 1)) -- (elle doit tenir dans la chrysalide)

	-- L'ENVOL : jusqu'où ? le plafond est mesuré au-dessus d'elle et de ses deux ailes
	for _, x in ipairs({ -0.9, -0.45, 0.45, 0.9 }) do
		local p = V3(pied.X, f.centre.Y, pied.Z) + droite * (x * math.min(demi, 3.6 * f.kA))
		plafond = math.min(plafond, O.plafond(f, p, 24) + (f.centre.Y - f.y0))
	end
	plafond = math.min(plafond, O.plafond(f, V3(pied.X, f.centre.Y, pied.Z), 24) + (f.centre.Y - f.y0))
	f.yPlafond = f.y0 + plafond
	f.serree = f.serree or plafond < 11
	local vue = O.libre(f, f.cam, f.centre) -- (un mur entre cet écran et elle : elle ne monte pas par-dessus)
	local reste = plafond - haut
	local monte = MONTEE
	if typeof(posTueur) == "Vector3" then -- (l'éclat reste à 31 degrés au-dessus de son regard, au plus : sinon il ne le verrait pas)
		monte = math.clamp(posTueur.Y + 1.6 + ((posTueur - pied) * V3(1, 0, 1)).Magnitude * 0.6 - f.y0 - 3.2, 6, MONTEE)
	end
	f.montee = plafond < 8 and math.clamp(reste - 0.3, 0, 1) or math.clamp(reste - 1, 0, vue and monte or 4)
	f.hop = math.min(HOP, f.montee * (f.montee > 1 and 1 or 1.2), math.max(reste - 0.2, 0))
	f.saut = math.max(plafond - 7.1 * f.kC, 0)

	-- LES PIÈCES ------------------------------------------------------------------------
	f.leger = f.lod < 0.75
	local N, P = Enum.Material.Neon, Enum.Material.SmoothPlastic
	local function objet(nom, couleur, matiere, brillant)
		return O.cloner(gab, nom, D, { Transparency = 1, Material = matiere or P, Color = couleur, Reflectance = brillant or 0 })
	end
	f.soie = {}
	for i = 1, f.leger and 1 or 2 do f.soie[i] = objet("Soie", FIL, N) end
	f.elan = math.clamp(pire(libre) - f.rC - 0.1, 0, 1.5 * f.kC) -- (d'où arrivent les coques)
	f.libreToc = math.clamp(f.elan / 0.8, 0.15, 1)
	f.coques = {}
	for i = 1, 3 do
		local c = {
			b = objet("Coque_Bas", JADE, P, 0.08), or1 = objet("Or_Bas", OR, P, 0.12), verre = objet("Vitrail_Bas", NUIT, N), h = objet("Coque_Haut", JADE, P, 0.08),
			or2 = objet("Or_Haut", OR, P, 0.12), vrille = i == 1 and 0.8 or (i == 2 and -2.2 or 2.2),
		}
		c.bas, c.haut, c.toutes = { c.b, c.or1, c.verre }, { c.h, c.or2 }, { c.b, c.or1, c.verre, c.h, c.or2 }
		-- jusqu'où ce morceau peut s'écarter : un mur l'arrête
		local d = (f.V * CFrame.Angles(0, TIERS[i], 0)).LookVector
		local cote = V3(-d.Z, 0, d.X) * 0.6
		local r = math.min(O.libreVers(libre, d), O.libreVers(libre, (d + cote).Unit), O.libreVers(libre, (d - cote).Unit)) - 0.2
		c.ecart = math.clamp((r - f.rC) * 0.5, 0, 1.1)
		c.ecartH = math.clamp(r - 2.2 * f.kC, 0, 2)
		c.chute = 0 -- (le haut du morceau, qui bascule, s'arrête avant le mur)
		for b = 4, 46, 3 do
			if c.ecart + (4.79 * math.sin(rad(b)) + 1.6 * math.cos(rad(b))) * f.kC < r then c.chute = rad(b) end
		end
		f.coques[i] = c
	end
	local fente = O.piece(V3(0.56 * f.kC, 2.35 * f.kC, 2.35 * f.kC), CFrame.new(0, -5000, 0), BRAISE, N, D, Enum.PartType.Cylinder)
	fente.Transparency = 1
	f.fente = { p = fente }
	f.ailes, f.trainees = {}, {}
	for _, x in ipairs({ { "G", -1 }, { "D", 1 } }) do
		local cote, s = x[1], x[2]
		local c = {
			cote = cote, s = s, cadreV = objet("Aile_Av_" .. cote, BLANC), verreV = objet("Vitrail_Av_" .. cote, ORANGE), cadreR = objet("Aile_Ar_" .. cote, BLANC),
			verreR = objet("Vitrail_Ar_" .. cote, ORANGE),
		}
		f.ailes[#f.ailes + 1] = c
		-- une traînée au bout de chaque aile, pendant l'envol
		local g = c.cadreV.g
		local tr = Instance.new("Trail")
		for i, q in ipairs({ V3(s * 3.30, 2.66, 0.085), V3(s * 3.02, 2.40, 0.085) }) do
			local a = Instance.new("Attachment")
			a.Position = (g.rel:Inverse() * q) * f.kA
			a.Parent = c.cadreV.p
			tr["Attachment" .. (i - 1)] = a
		end
		tr.Lifetime, tr.MinLength, tr.FaceCamera = 0.26, 0.05, true
		tr.LightEmission, tr.LightInfluence = 0.4, 0
		tr.Color = ColorSequence.new(AMBRE, ORANGE)
		tr.Transparency, tr.WidthScale = suite(0, 0.35, 1, 1), suite(0, 1, 1, 0.1)
		tr.Enabled = false
		tr.Parent = c.cadreV.p
		f.trainees[#f.trainees + 1] = tr
	end
	f.traine = false
	if not f.leger then f.attache = objet("Attache", OR, P, 0.10) end
	f.kH = math.min(f.kH, (reste - f.montee - (f.montee <= 1 and f.hop * 0.34 or 0)) / 1.42)
	if ANTENNES and S.tete and f.kH > 0.3 then f.antennes = objet("Antennes", OR) end
	f.voile = O.voile(f, AMBRE, AMBRE)

	-- LUMIÈRE ET PARTICULES ----------------------------------------------------------------
	local milieu = V3(pied.X, f.y0 + 3.4 * f.kC, pied.Z)
	f.ombre = O.ombre(f, milieu)
	local hC = O.hote(CFrame.new(milieu) * f.V.Rotation, V3(1.9, 3.4, 1.9) * f.kC, D)
	if not f.leger then f.lum = O.lumiereFinisher(f, hC, AMBRE, 12) end
	local hA = O.hote(f.V * CFrame.new(0, 4.4 * f.kC, 0), V3(2.7, 0.3, 2.7) * f.kC, D)
	local hS = O.hote(f.V * CFrame.new(0, 0.3, 0), V3(1.6, 0.2, 1.6), D)
	-- (l'élan s'arrête avant le mur : avec Drag 3, une particule lancée à v parcourt v / 2,1 studs au plus)
	local serre = math.clamp((pire(libre) - f.rC) * 2.1, 0.6, 7)
	local function emetteur(hote, props)
		local p = {
			Lifetime = nombre(0.3, 0.55), Speed = nombre(serre * 0.3, serre), SpreadAngle = Vector2.new(180, 180), Drag = 3, Rotation = nombre(0, 360),
			RotSpeed = nombre(-260, 260), Shape = Enum.ParticleEmitterShape.Box, ShapeStyle = Enum.ParticleEmitterShapeStyle.Volume, LightEmission = 0.1,
			Transparency = suite(0, 0, 0.6, 0.1, 1, 1),
		}
		for k, v in pairs(props) do p[k] = v end
		return O.emetteur(hote, p)
	end
	local function avecPlanche(props) -- (SW_Eclat : 16 images ; la lueur de secours n'en a qu'une)
		if IMAGES.eclat ~= AUCUNE then
			props.FlipbookLayout, props.FlipbookMode = Enum.ParticleFlipbookLayout.Grid4x4, Enum.ParticleFlipbookMode.Loop
			props.FlipbookFramerate, props.FlipbookStartRandom = nombre(18, 34), true
		end
		return props
	end
	f.eOr = emetteur(hA, {
		Texture = image("lueur"), Color = ColorSequence.new(AMBRE, OR), LightEmission = 0.6, Lifetime = nombre(0.16, 0.30), SpreadAngle = Vector2.new(180, 20),
		Size = suite(0, 0.34, 1, 0.05),
	})
	f.eEclats = emetteur(hC, avecPlanche({
		Texture = image("eclat"), Color = ColorSequence.new(JADE, JADE_F), LightInfluence = 0.5, Acceleration = V3(0, -9, 0), Lifetime = nombre(0.30, 0.52),
		Size = NumberSequence.new({ NumberSequenceKeypoint.new(0, 0.30, 0.12), NumberSequenceKeypoint.new(1, 0.14, 0.05) }),
	}))
	f.ePoudre = emetteur(O.hote(f.V * CFrame.new(0, 1.9 * f.kC, 0), V3(math.min(5.2, 2 * demi), 2.6, 3) * math.min(f.kC, 1), D), avecPlanche({
		Texture = image("eclat"), Color = ColorSequence.new(JADE, JADE_F), LightInfluence = 0.5, Acceleration = V3(0, -5, 0), Speed = nombre(0.2, 1.4),
		Lifetime = nombre(0.24, 0.42), Size = NumberSequence.new({ NumberSequenceKeypoint.new(0, 0.20, 0.09), NumberSequenceKeypoint.new(1, 0.06, 0.02) }),
	}))
	f.eLueur = emetteur(hC, {
		Texture = image("lueur"), Color = ColorSequence.new(AMBRE), LightEmission = 0.5, Speed = nombre(0, 0), Lifetime = nombre(0.26, 0.26), RotSpeed = nombre(0, 0),
		Size = suite(0, 2 * f.kC, 0.35, math.min(5.2 * f.kC, 2 * pire(libre)), 1, math.min(6 * f.kC, 2 * pire(libre))), Transparency = suite(0, 0.45, 0.4, 0.7, 1, 1),
	})
	f.eSouffle = emetteur(hS, {
		Texture = image("lueur"), Color = ColorSequence.new(SOIE, AMBRE), LightEmission = 0.1, LightInfluence = 0.6, EmissionDirection = Enum.NormalId.Top, SpreadAngle = Vector2.new(84, 84),
		Speed = nombre(serre * 0.5, serre), Lifetime = nombre(0.22, 0.40), Size = suite(0, 0.5, 1, 1.3), Transparency = suite(0, 0.55, 1, 1),
	})
	-- les écailles : deux boîtes à la place de ses deux ailes
	f.hotes, f.eEcailles, f.hC = {}, {}, hC
	local place = math.max(math.min(pire(libre), plafond - haut - f.montee + 0.6), 0)
	local elan = math.clamp(place * 1.4, 0.4, 5)
	f.hoteX = math.min(1.75 * f.kA, demi * 0.5)
	for i = 1, 2 do
		local h = O.hote(CFrame.new(milieu), V3(1.5 * f.hoteX, 4.2 * f.kA, 0.3), D)
		f.hotes[i] = h
		local props = {
			Texture = image("ecaille"), Color = ColorSequence.new(ORANGE, ECAILLE), LightEmission = 0.5, Lifetime = nombre(0.26, 0.395), Speed = nombre(elan * 0.1, elan),
			EmissionDirection = i == 1 and Enum.NormalId.Left or Enum.NormalId.Right, SpreadAngle = Vector2.new(70, 70), Acceleration = V3(0, -2.5, 0), RotSpeed = nombre(-120, 120),
			Size = NumberSequence.new({ NumberSequenceKeypoint.new(0, 0.86, 0.26), NumberSequenceKeypoint.new(0.7, 0.74, 0.22), NumberSequenceKeypoint.new(1, 0.24, 0.10) }),
			Transparency = suite(0, 0, 0.6, 0.05, 1, 1),
			FlipbookLayout = Enum.ParticleFlipbookLayout.Grid4x4, FlipbookMode = Enum.ParticleFlipbookMode.Loop, FlipbookFramerate = nombre(16, 30), FlipbookStartRandom = true,
		}
		f.eEcailles[i] = emetteur(h, props)
	end
	f.eHalo = emetteur(hC, {
		Texture = image("lueur"), Color = ColorSequence.new(AMBRE, ORANGE), LightEmission = 0.5, Speed = nombre(0, 0), Lifetime = nombre(0.24, 0.24), RotSpeed = nombre(0, 0),
		Shape = Enum.ParticleEmitterShape.Box, Size = suite(0, 2, 0.4, math.min(6, 2 * place + 1), 1, math.min(7, 2 * place + 1)), Transparency = suite(0, 0.5, 0.4, 0.75, 1, 1),
	})
	O.retenir(f)
end

function M.demarrer(modele, impact, posTueur, serie, dossierParent, charge)
	if not charger() then return nil end
	serie = math.max(1, math.floor(tonumber(serie) or 1))
	local f = O.finisher("FinisherSheriffWingbeat", C, modele, impact, posTueur, serie, dossierParent, charge)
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
